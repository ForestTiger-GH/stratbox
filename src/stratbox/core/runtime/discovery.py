"""Discover factory metadata without loading code or opening adapters."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from importlib import import_module
from importlib.metadata import EntryPoint, entry_points
from importlib.util import find_spec
from pathlib import Path
import re
from threading import RLock

_FACTORY = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*:[A-Za-z_]\w*", re.ASCII)
_GROUP = 'stratbox.runtime'
_NAME = 'default'
_LOCK = RLock()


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


def discover_provider_factory() -> ProviderFactoryDescriptor | None:
    """Discover one uniquely identified provider factory."""
    with _LOCK:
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
