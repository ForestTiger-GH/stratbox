"""Pure graph expressions and retained scope origin metadata."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass, replace
from decimal import Decimal
from inspect import getattr_static
from math import isfinite
from types import MappingProxyType, MemberDescriptorType

from stratbox.actions.model.references import CanonicalValueRef
from stratbox.actions.plan.models import ValueRef
from stratbox.shared.errors.failures import ExecutionFailure


def scope_origin(run, scope):
    # Origin describes all work owned by the scope, including optional
    # work and nested composites; completion obligations are a different set.
    tasks = [task.descriptor for task in run.tasks.values() if task.spec.scope_id == scope.scope_id
        or task.spec.scope_id.startswith(scope.scope_id + '/')]
    return "notification" if tasks and all(task.origin == "notification" for task in tasks) else "data"


def graph_member(value, part):
    """Select a member of the containers that carry structural provenance."""
    if isinstance(value, Mapping):
        return value[part]
    if isinstance(value, (tuple, list)):
        if part.isascii() and part.isdecimal() and len(part) <= len(str(len(value))):
            index = int(part)
            if str(index) == part and index < len(value):
                return value[index]
    raise ExecutionFailure('value.field_projection_required')


def _project_member(value, part):
    if isinstance(value, (Mapping, tuple, list)):
        return graph_member(value, part)
    if is_dataclass(value) and not isinstance(value, type):
        if part in {field.name for field in fields(value)}:
            member = getattr_static(value, part)
            if type(member) is MemberDescriptorType:
                return member.__get__(value)
            if not hasattr(type(member), '__get__'):
                return member
    raise ExecutionFailure('value.field_projection_required')

def project(value, path):
    for part in path.split('.') if path else ():
        value = _project_member(value, part)
    return value


def append_control_path(binding, path):
    parts = path.split('.') if path else ()
    for offset, part in enumerate(parts):
        if isinstance(binding, (ValueRef, CanonicalValueRef)):
            suffix = '.'.join(parts[offset:])
            return replace(binding, path='.'.join(filter(None, (binding.path, suffix))))
        binding = _project_member(binding, part)
    return binding


def resolve(run, value):
    if isinstance(value, ValueRef):
        return project(run.tasks[value.task_id].outputs[value.port], value.path)
    if isinstance(value, Mapping):
        return {key: resolve(run, item) for key, item in value.items()}
    if isinstance(value, tuple):
        return tuple(resolve(run, item) for item in value)
    if isinstance(value, list):
        return [resolve(run, item) for item in value]
    return value


def _scalar(value):
    kind = type(value)
    return (kind in {bool, int, str, type(None)}
        or kind is float and isfinite(value)
        or kind is Decimal and value.is_finite())


def scalar_equals(actual, expected):
    if not _scalar(actual) or not _scalar(expected):
        raise ExecutionFailure('graph.control_invalid')
    return type(actual) is type(expected) and actual == expected


def _sequence(value):
    if type(value) not in {tuple, list, frozenset} or len(value) > 10_000:
        raise ExecutionFailure('graph.control_invalid')
    if not all(_scalar(item) for item in value):
        raise ExecutionFailure('graph.control_invalid')
    return value


def predicate_matches(value, predicate):
    """Evaluate the finite Repeat language without implicit conversions."""
    try:
        actual = project(value, predicate.path)
    except (AttributeError, KeyError, ExecutionFailure) as error:
        raise ExecutionFailure('graph.control_invalid') from error
    expected, operator = predicate.expected, predicate.operator
    if operator == 'equals':
        return scalar_equals(actual, expected)
    if operator == 'one_of':
        if not _scalar(actual):
            raise ExecutionFailure('graph.control_invalid')
        return any(scalar_equals(actual, item) for item in _sequence(expected))
    if operator == 'contains':
        if type(actual) is str and type(expected) is str:
            return expected in actual
        if not _scalar(expected):
            raise ExecutionFailure('graph.control_invalid')
        return any(scalar_equals(item, expected) for item in _sequence(actual))
    if operator == 'nonempty':
        if actual is None:
            return False
        if type(actual) not in {str, bytes, tuple, list, dict, MappingProxyType, frozenset}:
            raise ExecutionFailure('graph.control_invalid')
        return len(actual) != 0
    if operator in {'minimum', 'maximum'}:
        numeric_types = {int, float, Decimal}
        if (type(actual) not in numeric_types or type(expected) not in numeric_types
                or not _scalar(actual) or not _scalar(expected)):
            raise ExecutionFailure('graph.control_invalid')
        return actual >= expected if operator == 'minimum' else actual <= expected
    raise ExecutionFailure('graph.control_invalid')
