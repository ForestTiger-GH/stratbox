"""Use optional dependencies from the installed environment."""

from importlib import import_module
from importlib.metadata import PackageNotFoundError, version
from types import ModuleType
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.context import safe_reference


class MissingExtra(StratboxError, ImportError):
    def __init__(self, module: str, extra: str, *, reason='missing_module'):
        self.extra = extra
        self.module = module
        self.reason = reason
        super().__init__('provider.optional_dependency_missing', context={
            'module': safe_reference(module), 'extra': safe_reference(extra), 'reason': reason})


def require_extra(module: str, extra: str, *, requirement=None) -> ModuleType:
    """Optionally verify a parsed distribution requirement supplied by an installer."""
    try:
        loaded = import_module(module)
    except ModuleNotFoundError as error:
        missing = error.name and (module == error.name or module.startswith(error.name + '.'))
        reason = 'missing_module' if missing else 'missing_dependency'
        raise MissingExtra(module, extra, reason=reason) from error
    except (ImportError, OSError, ValueError, RuntimeError) as error:
        raise MissingExtra(module, extra, reason='import_failed') from error
    if requirement is not None:
        try:
            available = version(requirement.name)
        except PackageNotFoundError as error:
            raise MissingExtra(module, extra, reason='missing_distribution') from error
        if not requirement.specifier.contains(available):
            raise MissingExtra(module, extra, reason='version_incompatible')
    return loaded
