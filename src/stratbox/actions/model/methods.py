"""Explicit lazy trusted-code references; there is no method registry."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import dataclass, field
from importlib import import_module

from stratbox.actions.model.activity import ProgressSpec
from stratbox.actions.model.reuse import WorkDependency


@dataclass(frozen=True, slots=True)
class MethodRef:
    """A lazy locator with optional attestation of exact work dependencies.

    None leaves dependency coverage undeclared. An empty tuple attests that
    the ordinary bound inputs and execution environment cover the method.
    """

    locator: str
    work_dependencies: tuple[WorkDependency, ...] | None = field(default=None, kw_only=True)

    # Absent declarations receive the finite standard technical vocabulary.
    # An explicit declaration replaces it and participates in the plan seal.
    progress: ProgressSpec | None = field(default=None, kw_only=True)

    def __post_init__(self):
        if self.progress is not None and type(self.progress) is not ProgressSpec:
            raise StratboxValueError('method.invalid_progress')
        module, sep, name = self.locator.partition(':')
        if not sep or not all(p.isidentifier() and not p.startswith('__') for p in module.split('.')) or not name.isidentifier() or name.startswith('_'):
            raise StratboxValueError('method.invalid_locator')
        dependencies = self.work_dependencies
        if dependencies is not None:
            if not isinstance(dependencies, tuple) or len(dependencies) > 32:
                raise StratboxValueError('reuse.invalid_dependencies')
            if not all(isinstance(item, WorkDependency) for item in dependencies):
                raise StratboxTypeError('reuse.dependency_required')
            if len({item.name for item in dependencies}) != len(dependencies):
                raise StratboxValueError('reuse.invalid_dependencies')
            object.__setattr__(self, 'work_dependencies', tuple(sorted(dependencies, key=lambda item: item.name)))

    def resolve(self):
        module, name = self.locator.split(':')
        result = getattr(import_module(module), name)
        if not callable(result):
            raise StratboxTypeError('method.not_callable')
        return result
