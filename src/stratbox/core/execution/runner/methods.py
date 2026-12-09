"""Bind the concrete callable selected for a physical invocation."""
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import TypeAlias

from stratbox.actions.model.methods import MethodRef
from stratbox.core.execution.context import CommandContext
from stratbox.core.execution.values.identity import code_identity
from stratbox.shared.errors import StratboxError


PythonMethod: TypeAlias = Callable[[Mapping[str, object], object, CommandContext], object]
MethodBasis: TypeAlias = tuple[str, str]


@dataclass(frozen=True, slots=True, eq=False)
class BoundMethod:
    handler: PythonMethod = field(repr=False)
    reuse_basis: MethodBasis | None = None


@dataclass(frozen=True, slots=True, eq=False)
class MethodBindingFailure:
    error: Exception = field(repr=False)


MethodBinding: TypeAlias = BoundMethod | MethodBindingFailure


def bind_method(reference: MethodRef) -> BoundMethod:
    return BoundMethod(reference.resolve())


def bind_for_reuse(reference: MethodRef) -> MethodBinding:
    try:
        bound = bind_method(reference)
    except Exception as error:
        return MethodBindingFailure(error)

    try:
        digest = code_identity(bound.handler)
    except (StratboxError, TypeError, ValueError, RecursionError):
        return bound
    return BoundMethod(bound.handler, (reference.locator, digest))
