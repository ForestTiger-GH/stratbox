"""Use optional dependencies from the installed environment."""

from dataclasses import dataclass
from importlib import import_module
from importlib.metadata import PackageNotFoundError, distribution
from importlib.util import find_spec
from pathlib import Path
import sys
from types import ModuleType

from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.context import safe_reference


class MissingExtra(StratboxError, ImportError):
    def __init__(self, module: str, extra: str, *, reason='missing_module', detail=None,
                 installed=None, loaded=None):
        self.extra = extra
        self.module = module
        self.installed = installed
        self.loaded = loaded
        self.reason = reason
        self.detail = detail or reason
        super().__init__('provider.optional_dependency_missing', context={
            'module': safe_reference(module), 'extra': safe_reference(extra), 'reason': reason})


def _check_origin(module, extra, dist, origin, warm):
    # Notebook requirements are import packages or single-file modules.
    # Checking only a common site-packages directory would admit a shadow.
    stem = module.replace('.', '/')
    names = (stem + '/__init__.py', stem + '.py')
    try:
        actual = Path(origin).resolve() if origin else None
        declared = dist.files
        for name in names:
            if actual == Path(dist.locate_file(name)).resolve() and actual.is_file():
                if declared is None or any(str(row) == name for row in declared):
                    return
    except (OSError, ValueError, TypeError, RuntimeError):
        pass
    raise MissingExtra(module, extra, reason='import_failed',
                       detail='loaded_origin_mismatch' if warm else 'shadowed_module')


def _import(module, extra):
    try:
        return import_module(module)
    except ModuleNotFoundError as error:
        missing = error.name and (module == error.name or module.startswith(error.name + '.'))
        reason = 'missing_module' if missing else 'missing_dependency'
        raise MissingExtra(module, extra, reason=reason) from error
    except (ImportError, OSError, ValueError, RuntimeError, TypeError, AttributeError) as error:
        native = isinstance(error, OSError) or str(getattr(error, 'path', '')).endswith(('.so', '.pyd'))
        raise MissingExtra(module, extra, reason='import_failed',
                           detail='native_import_failed' if native else None) from error


@dataclass(frozen=True)
class CheckedExtra:
    """Versions from the distribution and the actual module admitted in this process."""

    module: ModuleType | None
    installed: str
    loaded: str | None


def inspect_extra(module, extra, distribution_name, *, specifier=None, load=True) -> CheckedExtra:
    """Check origin before execution and again after import.

    Metadata-only checks still reject incompatible versions. This allows callers
    to assess dependants without executing an import with a blocked prerequisite.
    """
    try:
        dist = distribution(distribution_name)
    except PackageNotFoundError as error:
        raise MissingExtra(module, extra, reason='missing_distribution') from error
    warm = module in sys.modules
    loaded = sys.modules.get(module)
    if warm:
        origin = getattr(loaded, '__file__', None)
    else:
        try:
            spec = find_spec(module)
        except (ImportError, OSError, ValueError) as error:
            raise MissingExtra(module, extra, reason='import_failed') from error
        if spec is None:
            raise MissingExtra(module, extra)
        origin = spec.origin
    _check_origin(module, extra, dist, origin, warm)
    if load:
        loaded = _import(module, extra)
        _check_origin(module, extra, dist, getattr(loaded, '__file__', None), warm)
    try:
        from packaging.version import Version
        installed = Version(dist.version)
        visible = getattr(loaded, '__version__', None)
        actual = Version(str(visible)) if visible is not None else None
    except ImportError as error:
        raise MissingExtra('packaging', 'notebooks', reason='import_failed') from error
    except (ValueError, TypeError, AttributeError) as error:
        raise MissingExtra(module, extra, reason='version_incompatible', detail='invalid_version') from error
    versions = dict(installed=str(installed), loaded=str(actual) if actual is not None else None)
    if actual is not None and actual != installed:
        raise MissingExtra(module, extra, reason='version_incompatible', **versions,
                           detail='loaded_version_mismatch' if warm else 'module_version_mismatch')
    if specifier is not None and not specifier.contains(installed):
        raise MissingExtra(module, extra, reason='version_incompatible', **versions)
    return CheckedExtra(loaded, **versions)


def require_extra(module: str, extra: str, *, requirement=None, distribution_name=None) -> ModuleType:
    """Ordinary optional imports remain independent of packaging."""
    if requirement is None and distribution_name is None:
        return _import(module, extra)
    name = requirement.name if requirement is not None else distribution_name
    specifier = requirement.specifier if requirement is not None else None
    return inspect_extra(module, extra, name, specifier=specifier).module
