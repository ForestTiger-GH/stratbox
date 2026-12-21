"""Use optional dependencies from the installed environment."""

from importlib import import_module
from importlib.metadata import PackageNotFoundError, distribution
from importlib.util import find_spec
from pathlib import Path
import sys
from types import ModuleType

from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.context import safe_reference


class MissingExtra(StratboxError, ImportError):
    def __init__(self, module: str, extra: str, *, reason='missing_module', detail=None):
        self.extra = extra
        self.module = module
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


def require_extra(module: str, extra: str, *, requirement=None, distribution_name=None) -> ModuleType:
    """Import a feature, optionally checking installed and already loaded code.

    The unqualified path stays independent of packaging. Admission can supply a
    distribution name alone to verify packaging itself before parsing metadata.
    """
    dist = None
    warm = module in sys.modules
    if requirement is not None or distribution_name is not None:
        try:
            dist = distribution(requirement.name if requirement is not None else distribution_name)
        except PackageNotFoundError as error:
            raise MissingExtra(module, extra, reason='missing_distribution') from error
        if not warm:
            try:
                spec = find_spec(module)
            except (ImportError, OSError, ValueError) as error:
                raise MissingExtra(module, extra, reason='import_failed') from error
            if spec is None:
                raise MissingExtra(module, extra)
            _check_origin(module, extra, dist, spec.origin, False)
    try:
        loaded = import_module(module)
    except ModuleNotFoundError as error:
        missing = error.name and (module == error.name or module.startswith(error.name + '.'))
        reason = 'missing_module' if missing else 'missing_dependency'
        raise MissingExtra(module, extra, reason=reason) from error
    except (ImportError, OSError, ValueError, RuntimeError, TypeError, AttributeError) as error:
        native = isinstance(error, OSError) or str(getattr(error, 'path', '')).endswith(('.so', '.pyd'))
        raise MissingExtra(module, extra, reason='import_failed',
                           detail='native_import_failed' if native else None) from error
    if dist is not None:
        _check_origin(module, extra, dist, getattr(loaded, '__file__', None), warm)
        try:
            from packaging.version import Version
            installed = Version(dist.version)
            visible = getattr(loaded, '__version__', None)
            if visible is not None and Version(str(visible)) != installed:
                raise MissingExtra(module, extra, reason='version_incompatible',
                                   detail='loaded_version_mismatch' if warm else 'module_version_mismatch')
            if requirement is not None and not requirement.specifier.contains(installed):
                raise MissingExtra(module, extra, reason='version_incompatible')
        except (ValueError, TypeError) as error:
            raise MissingExtra(module, extra, reason='version_incompatible', detail='invalid_version') from error
    return loaded
