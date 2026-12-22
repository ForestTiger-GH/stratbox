"""Discover factory metadata without loading code or opening adapters."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from importlib import import_module
from importlib.machinery import PathFinder
from importlib.metadata import EntryPoint, entry_points
from importlib.util import find_spec
from pathlib import Path
import re
import sys
from threading import RLock

_FACTORY = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*:[A-Za-z_]\w*", re.ASCII)
_GROUP = 'stratbox.runtime'
_NAME = 'default'
_LOCK = RLock()
_UNBOUND = object()
_SOURCE = _UNBOUND


class RuntimeProviderError(OSError):
    def __init__(self, code: str, *, phase='discovery'):
        self.code = code
        self.phase = phase
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class ProviderFactoryDescriptor:
    value: str
    installed: bool
    origin: str | None

    def load(self):
        if self.installed:
            return EntryPoint(_NAME, self.value, _GROUP).load()
        module, name = self.value.split(':')
        return getattr(import_module(module), name)


def _check_source(module: str, origin: Path) -> None:
    """Verify every package on the import path without running initializers."""
    parts = module.split('.')
    try:
        if not origin.is_absolute() or origin.resolve(strict=True) != origin:
            raise ValueError
        directory = origin.parents[len(parts) - 1]
        if directory.joinpath(*parts).with_suffix('.py') != origin:
            raise ValueError
        for index, part in enumerate(parts):
            name = '.'.join(parts[:index + 1])
            expected = origin if index == len(parts) - 1 else directory / part / '__init__.py'
            if expected.is_symlink() or not expected.is_file():
                raise ValueError
            # find_spec('a.b') would import a before checking its identity.
            spec = find_spec(name) if not index else PathFinder.find_spec(name, [str(directory)])
            if spec is None or not spec.origin or Path(spec.origin).resolve() != expected:
                raise ValueError
            if name in sys.modules:
                loaded = sys.modules[name]
                if Path(loaded.__file__).resolve() != expected:
                    raise ValueError
                if index < len(parts) - 1 and tuple(map(Path, loaded.__path__)) != (expected.parent,):
                    raise ValueError
            directory = expected.parent
    except (AttributeError, ImportError, IndexError, OSError, RuntimeError, TypeError, ValueError):
        raise RuntimeProviderError('provider.binding_conflict') from None


class _SourceFactory(ProviderFactoryDescriptor):
    __slots__ = ()

    def load(self):
        module, name = self.value.split(':')
        origin = Path(self.origin)
        _check_source(module, origin)
        loaded = import_module(module)
        _check_source(module, origin)
        factory = getattr(loaded, name, None)
        if not callable(factory):
            raise RuntimeProviderError('provider.configuration_invalid')
        return factory


def bind_source_factory(value: str | None, origin: Path | None) -> None:
    """Bind one trusted source file or explicitly skip all automatic discovery.

    The calling host selects the source and establishes its import root first.
    A kernel cannot change provider provenance after selecting a factory.
    """
    global _SOURCE
    with _LOCK:
        selected = None
        if value is not None or origin is not None:
            if not isinstance(value, str) or not _FACTORY.fullmatch(value) or not isinstance(origin, Path):
                raise RuntimeProviderError('provider.configuration_invalid')
            _check_source(value.split(':', 1)[0], origin)
            selected = _SourceFactory(value, False, str(origin))
        if _SOURCE is _UNBOUND:
            if _discover_providers.cache_info().currsize:
                raise RuntimeProviderError('provider.binding_conflict')
            _SOURCE = selected
        elif _SOURCE != selected:
            raise RuntimeProviderError('provider.binding_conflict')


def discover_provider_factory() -> ProviderFactoryDescriptor | None:
    """Discover one uniquely identified provider factory."""
    with _LOCK:
        if _SOURCE is not _UNBOUND:
            return _SOURCE
        return _discover_providers()


@lru_cache(maxsize=1)
def _discover_providers() -> ProviderFactoryDescriptor | None:
    try:
        installed = [entry.value for entry in entry_points(group=_GROUP, name=_NAME)]
        if len(installed) != len(set(installed)):
            raise RuntimeProviderError('provider.binding_conflict')
        candidates = dict.fromkeys(installed)
        root = Path(__file__).resolve().parents[3]
        for marker in root.glob('stratbox_*/_stratbox_runtime.py'):
            package = marker.parent
            candidates[f'{package.name}._stratbox_runtime:create_providers'] = package / '__init__.py'
        if not candidates:
            return None
        if len(candidates) != 1:
            raise RuntimeProviderError('provider.binding_conflict')
        value, origin = next(iter(candidates.items()))
        if not _FACTORY.fullmatch(value):
            raise ValueError('Invalid runtime factory')
        if origin is not None:
            spec = find_spec(value.split('.', 1)[0])
            if spec is None or not spec.origin or Path(spec.origin).resolve() != origin.resolve():
                raise RuntimeProviderError('provider.binding_conflict')
        return ProviderFactoryDescriptor(value, value in installed,
                                         str(origin.resolve()) if origin is not None else None)
    except RuntimeProviderError:
        raise
    except Exception:
        raise RuntimeProviderError('provider.configuration_invalid') from None
