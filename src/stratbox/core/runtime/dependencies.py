"""Use optional dependencies from the installed environment."""

from importlib import import_module
from types import ModuleType
from stratbox.shared.errors import StratboxError
from stratbox.shared.errors.context import safe_reference


class MissingExtra(StratboxError, ImportError):
    def __init__(self, module: str, extra: str):
        self.extra = extra
        self.module = module
        super().__init__('provider.optional_dependency_missing', context={
            'module': safe_reference(module), 'extra': safe_reference(extra)})


def require_extra(module: str, extra: str) -> ModuleType:
    try:
        return import_module(module)
    except ImportError as error:
        raise MissingExtra(module, extra) from error
