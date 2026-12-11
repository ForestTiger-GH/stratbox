"""Authored operations on command-scoped provider views."""
from collections.abc import Mapping
from dataclasses import dataclass, field
import re

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.configuration import parameter


FILESTORE_ACCESS_OPERATIONS = frozenset({
    'read', 'enumerate', 'stat', 'inspect', 'scope',
    'validate_destination', 'validate_layout', 'observe_transition',
})
HTTP_ACCESS_OPERATIONS = frozenset({'fetch_buffered', 'fetch_streamed'})
DATASET_ACCESS_OPERATIONS = frozenset({'query', 'storage_scope'})
_OPERATIONS = {
    'filestore': FILESTORE_ACCESS_OPERATIONS,
    'http': HTTP_ACCESS_OPERATIONS,
    'dataset_reader': DATASET_ACCESS_OPERATIONS,
    'dataset_writer': DATASET_ACCESS_OPERATIONS,
}
_IDENTIFIER = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', re.ASCII)
_EVIDENCE_OPERATIONS = frozenset({'source_use', 'acquisition', 'inspection',
    'validation_certificate', 'journal_source', 'journal_member'})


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
    input_name: str | None = field(default=None, kw_only=True)
    when: tuple[str, str, str] | None = field(default=None, kw_only=True)

    def __post_init__(self):
        _validate_requirement(self.role, self.operation, self.required)
        if self.input_name is not None and (type(self.input_name) is not str
                or not _IDENTIFIER.fullmatch(self.input_name)):
            raise _invalid('input_name')
        if self.role == 'http' and self.input_name is None:
            raise _invalid(self.operation)
        if self.when is not None and (self.required or type(self.when) is not tuple
                or len(self.when) != 3 or any(type(item) is not str or not _IDENTIFIER.fullmatch(item)
                                            for item in self.when)):
            raise _invalid('when')

    def selected(self, settings, parameters) -> bool | None:
        """True for a required operation, None while its selector is unresolved."""
        if self.when is None:
            return self.required
        name, expected, default = self.when
        value = parameter(parameters, settings, name, default)
        return value == expected if type(value) is str else None


def normalize_access_requirements(requirements, roles, inputs, parameters) -> tuple[AccessRequirement, ...]:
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
        requirement.__post_init__()
        if role not in roles:
            raise _invalid(role)
        if requirement.input_name is not None and requirement.input_name not in inputs:
            raise _invalid(requirement.input_name)
        if role == 'http':
            from stratbox.shared.data.materials.acquisition import RequestSpec
            port = inputs[requirement.input_name]
            if not port.required or port.value_type is not RequestSpec:
                raise _invalid(requirement.input_name)
        if requirement.when is not None:
            name, expected, default = requirement.when
            choices = getattr(parameters.get(name), 'choices', ())
            if expected not in choices or default not in choices:
                raise _invalid(name)
        pair = role, operation
        if pair in pairs:
            raise _invalid(operation)
        pairs[pair] = requirement
    return tuple(pairs[pair] for pair in sorted(pairs))


@dataclass(frozen=True, slots=True)
class EvidenceRequirement:
    """Allow an evidence operation on the occurrences selected by named inputs."""

    operation: str
    inputs: tuple[str, ...]

    def __post_init__(self):
        if type(self.operation) is not str or self.operation not in _EVIDENCE_OPERATIONS:
            raise _invalid('evidence')
        if (type(self.inputs) is not tuple or not self.inputs
                or any(type(name) is not str or not _IDENTIFIER.fullmatch(name) for name in self.inputs)
                or len(self.inputs) != len(set(self.inputs))):
            raise _invalid(self.operation)


def normalize_evidence_requirements(requirements, inputs=None):
    if not isinstance(requirements, (list, tuple)):
        raise _invalid('evidence')
    operations = {}
    for requirement in requirements:
        if type(requirement) is not EvidenceRequirement:
            raise _invalid('evidence')
        requirement.__post_init__()
        if (requirement.operation in operations
                or inputs is not None and set(requirement.inputs).difference(inputs)):
            raise _invalid(requirement.operation)
        operations[requirement.operation] = requirement
    return tuple(operations[name] for name in sorted(operations))
