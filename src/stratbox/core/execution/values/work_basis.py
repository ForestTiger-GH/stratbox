"""Compact identity of one admissible physical invocation."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, fields, is_dataclass
import sys

from stratbox.actions.model.immutable import fingerprint as metadata_fingerprint
from stratbox.shared.data.codecs.identity import fingerprint


@dataclass(frozen=True, slots=True)
class WorkBasis:
    command: str
    method: tuple
    invocation_shape: str
    input_kind: str
    inputs: object
    settings: object
    parameters: object
    target: object
    acceptance: object
    dependencies: tuple
    build: str
    catalog: str
    activation_id: str
    providers: tuple
    python: tuple

    def fingerprint(self):
        return fingerprint(('stratbox.work-basis/2', {
            'command': self.command,
            'method': self.method,
            'invocation_shape': self.invocation_shape,
            'input_kind': self.input_kind,
            'inputs': self.inputs,
            'settings': self.settings,
            'parameters': self.parameters,
            'target': self.target,
            'acceptance': self.acceptance,
            'dependencies': self.dependencies,
            'build': self.build,
            'catalog': self.catalog,
            'activation_id': self.activation_id,
            'providers': self.providers,
            'python': self.python,
        }))


def invocation_shape(command, values):
    """Use contract metadata for the parts that can change physical work."""
    return metadata_fingerprint({
        'inputs': command.inputs,
        'outputs': command.outputs,
        'parameters': command.parameter_contracts,
        'parameter_order': tuple(command.parameter_contracts),
        'applicability': command.applicability,
        'effects': command.effects,
        'required_providers': command.required_providers,
        'optional_providers': command.optional_providers,
        'access_requirements': command.access_requirements,
        'logical_output': command.logical_output,
        'qualified_method': command.qualified_method,
        'settlement_only': command.settlement_only,
        'source_requirements': command.source_requirements,
        'semantic_rules': command.semantic_rules,
        'qualification_producers': command.qualification_producers,
        'action_stage': command.action_stage,
        'data_stages': command.data_stages,
        'diagnostics': command.diagnostic_contract,
    }, runtime_descriptor=values.descriptor)


def python_activation():
    """Keep the interpreter limits used by parsing and value serialization."""
    digits = getattr(sys, 'get_int_max_str_digits', None)
    return (sys.implementation.name, tuple(sys.implementation.version),
        digits() if digits is not None else None, sys.getrecursionlimit())


def dependency_basis(dependencies, values, *, inputs, settings, parameters):
    """Resolve declared names against this invocation's owned values."""
    basis = []
    for item in sorted(dependencies, key=lambda dependency: dependency.name):
        if item.kind == 'revision':
            identity = item.ref
        elif item.kind == 'setting' and is_dataclass(settings) and not isinstance(settings, type):
            # The sealed settings record already covers each stored field.
            # Computed attributes have no such guarantee.
            if values.identity(settings) is None or all(field.name != item.ref for field in fields(settings)):
                return None
            identity = ('sealed_setting', values.work_identity(settings), item.ref)
        else:
            source = {'input': inputs, 'setting': settings, 'parameter': parameters}[item.kind]
            if not isinstance(source, Mapping) or item.ref not in source:
                return None
            identity = values.work_identity(source[item.ref])
        basis.append((item.name, item.kind, item.ref, identity))
    return tuple(basis)
