"""Compact identity of one admissible physical invocation."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, fields, is_dataclass
import sys

from stratbox.actions.model.immutable import fingerprint as metadata_fingerprint
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxError

from stratbox.core.execution.values.identity import code_identity
from stratbox.core.execution.work.reuse import qualification_neutral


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


def physical_input_basis(values, item):
    """Equal bytes retain the authority needed to access their carrier."""
    from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material, StagedMaterialRef
    from stratbox.shared.data.products import EncodedProduct
    descriptor = values.descriptor(item)
    if descriptor is None or descriptor.physical_identity is None or descriptor.contains_enum:
        return None
    material = item.material if isinstance(item, IdentifiedMaterial) else item
    if isinstance(item, IdentifiedMaterial) and (not isinstance(item.claim, SourceClaim)
            or isinstance(material, Material) and material.source_id not in (None, item.claim.source_id)):
        # The normal decoder validates attributed buffers before reading.
        return None
    if type(material) is ImmutableMaterialRef:
        access = ('retained', material.provider_id, material.provider_scope,
            material.location, material.guarantee, material.effect_id, material.accepted_value_id)
    elif type(material) is StagedMaterialRef:
        access = ('staged', material.provider_scope, material.session_id, material.stage_id)
    elif type(material) is Material:
        access = ('buffered',)
    elif type(material) is EncodedProduct:
        access = ('encoded_product',)
    else:
        return None
    return descriptor.physical_identity, getattr(material, 'charset', None), access


def acquisition_basis(values, run_id, command, inputs, parameters, http_provider):
    from stratbox.core.materials.acquisition import acquisition_placement, transport_contract
    from stratbox.shared.data.materials.acquisition import RequestSpec

    name = command.logical_output.input_name
    request = inputs.get(name)
    if type(request) is not RequestSpec or request.freshness != 'observation':
        return None
    placement = acquisition_placement(command.settings, parameters)
    transport = 'declared'  # Pure custom commands may declare logical acquisition output.
    if command.effects or 'http' in command.required_providers or 'http' in command.optional_providers:
        if placement != 'buffered' or 'retained' in inputs:
            return None
        transport = transport_contract(http_provider)
        if transport is None:
            return None
    descriptor = values.descriptor(request)
    if descriptor is None or descriptor.transport_identities is None or descriptor.contains_enum:
        return None
    projected, legacy = descriptor.transport_identities
    request_basis = legacy if transport == 'legacy' else projected
    if request_basis is None:
        return None
    return (transport, request_basis, request.freshness, request.observation_id or run_id, placement,
        {port: values.work_identity(value) for port, value in inputs.items() if port != name})


def input_basis(values, run_id, command, inputs, parameters, http_provider):
    policy = command.logical_output
    if policy.kind == 'acquisition':
        return acquisition_basis(values, run_id, command, inputs, parameters, http_provider)
    if policy.kind == 'material_binding':
        from stratbox.core.materials.access import stable_material_charset

        physical = physical_input_basis(values, inputs.get(policy.input_name))
        if physical is None or not stable_material_charset(physical[1]):
            return None
        return {name: physical if name == policy.input_name else values.work_identity(value)
            for name, value in inputs.items()}
    return {name: values.work_identity(value) for name, value in inputs.items()}


def build_key(values, runtime, python, run, command, inputs, accepted_snapshot, *,
              parameters, implementation, http_provider):
    """Project sealed, invocation-specific inputs onto the physical basis."""
    policy = command.logical_output
    try:
        basis = input_basis(values, run.run_id, command, inputs, parameters, http_provider)
        dependencies = dependency_basis(command.method.work_dependencies, values,
            inputs=inputs, settings=command.settings, parameters=parameters)
        if basis is None or dependencies is None:
            return None
        settings = command.settings
        target = command.target if command.target is not None else run.plan.target
        if command.qualified_method:
            if policy.kind != 'preserve':
                basis = (basis, {name: values.work_identity(value) for name, value in inputs.items()})
        else:
            if policy.neutral_parameters:
                parameters = {name: value for name, value in parameters.items() if name not in policy.neutral_parameters}
            if policy.ignore_settings:
                settings = None
            if policy.ignore_target:
                target = None
        provider_roles = command.required_providers | command.optional_providers
        return WorkBasis(command=command.id,
            method=(command.method.locator, code_identity(implementation)),
            invocation_shape=invocation_shape(command, values), input_kind=policy.kind,
            inputs=(tuple(inputs), basis), settings=values.work_identity(settings),
            parameters=(tuple(parameters), values.work_identity(parameters)),
            target=values.work_identity(target),
            acceptance=None if qualification_neutral(command, inputs) else accepted_snapshot.work_basis(),
            dependencies=dependencies, build=run.plan.build_identity, catalog=run.binding.catalog_identity,
            activation_id=run.binding.runtime_activation_id,
            providers=runtime.work_references(provider_roles),
            python=python).fingerprint()
    except (StratboxError, TypeError, ValueError, RecursionError):
        # Opaque or unsupported identity inputs can execute independently.
        return None
