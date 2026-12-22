"""Diagnostic applicability from actual execution boundaries and contracts.

These profiles name failures of shared mechanisms. Functional handlers declare
their own failures in ``direct_errors``; a namespace never grants applicability.
Resolved ports and providers refine the same profiles during preparation.
"""
from dataclasses import replace

from stratbox.shared.errors import DiagnosticContract, error_refs
from stratbox.shared.errors.contracts import PORTABLE_VALUE_ERROR_CODES


LIFECYCLE = frozenset({
    'internal.error', 'diagnostic.contract_violation', 'execution.cancelled',
    'execution.coordinator_failed', 'execution.dependency_failed',
    'journal.publication_failed', 'input.condition_unavailable',
    'acceptance.commit_unknown', 'acceptance.commit_conflict',
    'evidence.object_limit', 'evidence.capacity_exhausted', 'evidence.object_missing',
    'evidence.object_corrupt', 'evidence.commit_conflict', 'evidence.accepted_use_conflict',
    'evidence.dependency_missing', 'evidence.dependency_cycle', 'evidence.ledger_corrupt',
    'evidence.physical_capacity_exhausted', 'evidence.manifest_invalid',
    'evidence.reservation_invalid', 'evidence.reservation_conflict',
    'evidence.reservation_missing', 'evidence.projection_cut_invalid',
    'evidence.projection_capacity_exhausted', 'source_state.capacity_exhausted',
    'journal.record_limit', 'journal.data_nesting_limit', 'journal.data_cycle',
    'journal.capacity_exhausted', 'journal.byte_capacity_exhausted',
    'journal.closed', 'journal.writer_namespace_closed',
    'journal.writer_already_owned', 'journal.writer_state_stale_reopen_required',
    'acceptance.condition_not_satisfied', 'acceptance.output_unavailable',
    'acceptance.output_outcome_not_admitted', 'value.retention_capacity_exhausted',
    'value.acceptance_metadata_capacity_exhausted', 'value.field_projection_required',
    'value.input_metadata_limit', 'value.source_metadata_limit',
    'admission.rejected', 'admission.decision_required', 'admission.decision_mismatch',
})
COMMAND = frozenset({
    'completion.invalid_outcome', 'completion.partial_not_allowed',
    'completion.typed_findings_required', 'output.mapping_required',
    'output.unknown', 'output.required', 'input.required',
    'resource.invalid_claim', 'resource.impossible_claim',
})
PROVIDERS = frozenset({
    'provider.missing', 'provider.unavailable', 'provider.undeclared', 'provider.capability_missing',
    'provider.not_configured', 'provider.guarantee_missing', 'provider.binding_conflict',
    'provider.configuration_invalid', 'binding.provider_changed',
})
EFFECTS = frozenset({
    'effect.inactive_authority',
    'effect.identity_conflict', 'effect.state_capacity_exhausted',
    'effect.authority_changed', 'effect.authority_disappeared',
    'effect.acknowledgement_persistence_failed', 'effect.unknown',
    'effect.rejected', 'admission.effect_constraint',
    'admission.destination_constraint', 'admission.deletion_constraint',
    'admission.replacement_constraint',
})
CANONICAL_INPUT = frozenset({
    'evidence.accepted_use_invalid', 'evidence.accepted_use_missing',
    'evidence.authority_query_invalid', 'evidence.payload_unavailable',
    'evidence.page_limit', 'evidence.cursor_invalid', 'evidence.query_invalid',
    'evidence.realm_mismatch', 'evidence.reference_invalid',
})
GRAPH_CONTROL = CANONICAL_INPUT | frozenset({
    'graph.control_unavailable', 'graph.control_invalid', 'graph.control_read_failed',
    'graph.control_limit', 'evidence.provider_unsupported', 'evidence.payload_codec_unavailable',
    'evidence.payload_codec_conflict', 'qualification.authority_required', 'qualification.required',
    'value.owner_objects_exhausted', 'budget.deadline', 'budget.clock_unavailable',
    'budget.decoded_bytes',
})
DYNAMIC_CONTROLS = frozenset({'map', 'dispatch', 'repeat'})
INSTANCE_ADMISSION = frozenset({
    'admission.plan_nodes', 'admission.plan_bytes', 'admission.plan_depth', 'admission.plan_objects',
    'admission.total_nodes', 'admission.total_plan_bytes', 'resource.impossible_claim',
})
SOURCE = frozenset({
    'source.context_conflict', 'source.issue_conflict',
    'source.attribution_required', 'source.typed_uses_required',
    'source.qualified_use_required', 'source.undeclared_use',
    'source.identified_attribution_required', 'source.evidence_required',
})
RETAINED_READER = frozenset({
    'storage.immutable_provider_required', 'storage.provider_scope_conflict',
    'storage.confirmed_retention_required', 'storage.streaming_read_required',
    'storage.seekable_reader_required', 'storage.read_limit',
    'storage.identity_mismatch',
})
STAGED_READER = frozenset({
    'stage.reference_required', 'stage.foreign_session',
    'stage.expired_reference', 'stage.descriptor_mismatch', 'stage.reader_limit',
})
MATERIAL_BINDING_CODEC = frozenset({'codec.cyclic_value', 'codec.invalid_limits', 'codec.structure_limit'})
PARAMETERS = frozenset({'parameter.type_mismatch', 'parameter.nonfinite',
    'parameter.choice', 'parameter.minimum', 'parameter.maximum',
    'parameter.required', 'parameter.unknown'})
STRUCTURAL = {
    'map': frozenset({'map.item_limit', 'map.membership_unavailable',
        'acceptance.dynamic_scope_rejected'}),
    'dispatch': frozenset({'format.unsupported', 'format.inspection_required',
        'format.inspection_identity_mismatch', 'acquisition.unsupported_locator',
        'acquisition.unsupported_delivery', 'material.readable_carrier_required',
        'acceptance.dynamic_scope_rejected'}),
    'repeat': frozenset({'iteration.limit_without_convergence',
        'acceptance.dynamic_scope_rejected'}),
    'collect': frozenset({'collection.minimum_members_not_met'}),
}


def material_reader_codes(port):
    """Qualify only reader mechanisms reachable through a declared carrier."""
    from stratbox.shared.data.materials.attribution import IdentifiedMaterial
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, StagedMaterialRef
    accepted = port.value_type if isinstance(port.value_type, tuple) else (port.value_type,)
    wrapper = any(issubclass(IdentifiedMaterial, item) for item in accepted)
    codes = set()
    if wrapper or any(issubclass(ImmutableMaterialRef, item) for item in accepted):
        codes.update(RETAINED_READER)
    if wrapper or any(issubclass(StagedMaterialRef, item) for item in accepted):
        codes.update(STAGED_READER)
    return codes


def system_error_codes(definition, *, inputs=None, outputs=None,
                       structural_kinds=(), obligations=False):
    """Return exact shared failure codes justified by the supplied contract."""
    codes = set(LIFECYCLE)
    inputs = definition.inputs if inputs is None else inputs
    outputs = definition.outputs if outputs is None else outputs
    ports = (*inputs.values(), *outputs.values())
    if hasattr(definition, 'method'):
        codes.update(COMMAND)
        if inputs:
            codes.update(CANONICAL_INPUT)
    if getattr(definition, 'parameters', None):
        codes.update(PARAMETERS)
    if getattr(definition, 'required_providers', ()) or getattr(definition, 'optional_providers', ()):
        codes.update(PROVIDERS)
    if 'http' in (set(getattr(definition, 'required_providers', ())) |
                  set(getattr(definition, 'optional_providers', ()))):
        codes.add('http.read_only_request_required')
    if getattr(definition, 'effects', ()):
        codes.update(EFFECTS)
    if any(item.role == 'lifecycle' and item.operation == 'processing_evidence'
           for item in getattr(definition, 'access_requirements', ())):
        codes.update(PORTABLE_VALUE_ERROR_CODES)
    if any(item.operation in {'retention_read', 'retention_write'}
           for item in getattr(definition, 'evidence_requirements', ())):
        codes.update(('effect.retention_basis_invalid', 'effect.retention_basis_size_limit'))
    if getattr(definition, 'scientific_limitations', ()):
        codes.add('scientific.binding_unavailable')
    applicability = getattr(definition, 'applicability', None)
    if applicability is not None:
        if applicability.formats:
            codes.add('applicability.format')
        if applicability.source_ids:
            codes.add('applicability.source_id')
        if applicability.date_from or applicability.date_until:
            codes.add('applicability.date')
        if applicability.predicates:
            codes.add('applicability.predicate')
    if ports:
        codes.add('acceptance.value_type_mismatch')
    for port in ports:
        if port.source:
            codes.update(SOURCE)
        if port.element_types:
            codes.add('acceptance.collection_element_type_mismatch')
        if port.expected_coverage or port.qualifications or port.expected_coordinates:
            codes.add('acceptance.assessment_required')
        if port.expected_coverage:
            codes.add('acceptance.coverage_missing')
        if port.expected_coordinates:
            codes.add('acceptance.coordinate_coverage_missing')
        if port.qualifications:
            codes.add('acceptance.qualification_missing')
        if port.qualification_requirements:
            codes.update(('qualification.authority_required', 'qualification.required'))
    if getattr(definition, 'qualification_producers', ()) or getattr(definition, 'semantic_rules', ()):
        codes.update(('qualification.producer_not_competent', 'qualification.authority_required'))
    policy = getattr(definition, 'source_binding', None)
    if policy and (set(policy.asserted_inputs + policy.identified_inputs + policy.specialization_inputs) & inputs.keys()
                   or set(policy.identified_outputs) & outputs.keys()):
        codes.update(SOURCE)
    logical = getattr(definition, 'logical_output', None)
    if logical is not None and logical.authority == 'validation':
        codes.add('validation.certificate_authority_or_binding_required')
    if logical is not None and logical.kind != 'preserve':
        codes.update(('material.logical_input_required', 'material.logical_output_invalid',
                      'material.logical_output_policy_invalid'))
        if logical.kind == 'acquisition':
            codes.add('material.logical_request_required')
        elif logical.kind == 'material_binding':
            if logical.input_name in inputs:
                codes.update(material_reader_codes(inputs[logical.input_name]))
                codes.update(MATERIAL_BINDING_CODEC)
            codes.update(('material.decoded_identity_mismatch', 'material.readable_carrier_required',
                          'material.byte_identity_required', 'material.acquisition_evidence_required',
                          'material.wrapper_cycle',
                          'material.wrapper_depth_limit', 'source.context_conflict',
                          'source.claim_required', 'source.typed_uses_required'))
    acceptance = definition.acceptance
    if getattr(definition, 'fulfillment', ()):
        codes.add('acceptance.fulfillment_blocked')
    alternatives = getattr(definition, 'transitions', ())
    if any(need.targets for case in alternatives for need in case.needs):
        codes.add('source.context_conflict')
    if any(need.properties or need.representations or need.port == 'profile'
           for case in alternatives for need in case.needs) or any(
               item.properties or item.representation for case in alternatives for item in case.produces):
        codes.add('acceptance.qualification_missing')
    if any(port.collection for port in inputs.values()) and alternatives:
        codes.add('acceptance.coverage_missing')
    if acceptance.coherent_outputs or any(case.together for case in alternatives):
        codes.add('acceptance.coherent_outputs_missing')
    if obligations or acceptance.required_checks or acceptance.required_effects:
        codes.update(('acceptance.unknown_obligation', 'acceptance.required_obligation_failed'))
    for kind in structural_kinds:
        if kind == 'condition' or kind in DYNAMIC_CONTROLS:
            codes.update(GRAPH_CONTROL)
        if kind in DYNAMIC_CONTROLS:
            codes.update(INSTANCE_ADMISSION)
        codes.update(STRUCTURAL.get(kind, ()))
    return frozenset(codes)


def diagnostic_contract(definition, errors, *, direct_errors=None, children=(),
                        dynamic_actions=(), inputs=None, outputs=None,
                        structural_kinds=(), obligations=False):
    """Compose one immutable contract without importing runtime implementations."""
    direct = tuple(definition.direct_errors if direct_errors is None else direct_errors)
    # An authored predicate is itself an explicit declaration of its own
    # failure, rather than authorization for an unrelated shared mechanism.
    ports = (*(definition.inputs if inputs is None else inputs).values(),
             *(definition.outputs if outputs is None else outputs).values())
    direct += error_refs(predicate.code for predicate in (
        *definition.acceptance.predicates, *(p for port in ports for p in port.predicates)))
    direct_codes = {ref.code for ref in direct}
    applicable = system_error_codes(definition, inputs=inputs, outputs=outputs,
        structural_kinds=structural_kinds, obligations=obligations)
    system = error_refs(code for code in applicable - direct_codes if code in errors.definitions)
    transitive = tuple(ref for child in children
        for ref in (*child.direct_errors, *child.transitive_errors, *child.system_errors))
    return DiagnosticContract(direct, transitive, system, tuple(dynamic_actions))


def control_diagnostics(contract, errors):
    """Add the mechanism used by a directly applied or inherited condition."""
    direct = {ref.code for ref in contract.direct_errors}
    controls = GRAPH_CONTROL.intersection(errors.definitions)
    system = (*contract.system_errors, *error_refs(controls - direct))
    transitive = tuple(ref for ref in contract.transitive_errors if ref.code not in controls)
    return replace(contract, system_errors=system, transitive_errors=transitive)


def graph_kinds(body):
    from stratbox.actions.model import MapCall, DispatchCall, RepeatUntil, CollectCall
    names = {MapCall: 'map', DispatchCall: 'dispatch', RepeatUntil: 'repeat', CollectCall: 'collect'}
    result = {names[type(step)] for step in getattr(body, 'steps', ()) if type(step) in names}
    for step in getattr(body, 'steps', ()):
        if getattr(step, 'condition', None) is not None:
            result.add('condition')
        if isinstance(step, RepeatUntil):
            result.update(graph_kinds(step.body))
    return frozenset(result)
