"""Authored operations on command-scoped provider views."""
from collections.abc import Mapping
from dataclasses import dataclass, field
import re

from stratbox.shared.errors import StratboxValueError


FILESTORE_ACCESS_OPERATIONS = frozenset({
    'read', 'enumerate', 'stat', 'inspect', 'scope',
    'validate_destination', 'validate_layout', 'observe_transition',
})
_OPERATIONS = {'filestore': FILESTORE_ACCESS_OPERATIONS}
_IDENTIFIER = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', re.ASCII)


def _invalid(subject):
    return StratboxValueError('definition.invalid_access_requirements', context={'subject': subject})


def _validate_requirement(role, operation, required):
    if type(role) is not str or not _IDENTIFIER.fullmatch(role):
        raise _invalid('role')
    if role not in _OPERATIONS:
        raise _invalid(role)
    if type(operation) is not str or not _IDENTIFIER.fullmatch(operation):
        raise _invalid('operation')
    if operation not in _OPERATIONS[role] or type(required) is not bool:
        raise _invalid(operation)


@dataclass(frozen=True, slots=True)
class AccessRequirement:
    """Access to an operation once this command selects a provider role."""

    role: str
    operation: str
    required: bool = field(default=True, kw_only=True)

    def __post_init__(self):
        _validate_requirement(self.role, self.operation, self.required)


def normalize_access_requirements(requirements, roles) -> tuple[AccessRequirement, ...]:
    if isinstance(requirements, (str, bytes, Mapping)):
        raise _invalid('access_requirements')
    try:
        entries = iter(requirements)
    except TypeError:
        raise _invalid('access_requirements') from None
    pairs = {}
    for requirement in entries:
        if type(requirement) is not AccessRequirement:
            raise _invalid('access_requirements')
        role, operation = requirement.role, requirement.operation
        _validate_requirement(role, operation, requirement.required)
        if role not in roles:
            raise _invalid(role)
        pair = role, operation
        if pair in pairs:
            raise _invalid(operation)
        pairs[pair] = requirement
    return tuple(pairs[pair] for pair in sorted(pairs))
