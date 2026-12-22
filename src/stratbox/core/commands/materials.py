"""Bound adapters for qualified material intake, attribution and inspection."""
from stratbox.core.materials import acquisition, attribution, intake, inspection
from stratbox.core.publication import artifacts
from stratbox.shared.data.materials.attribution import resolve_material_semantics
from stratbox.shared.errors.failures import ExecutionFailure


def request_prepare(inputs, settings, context):
    return intake.request_prepare(inputs, settings, context.parameters, context)


def material_read(inputs, settings, context):
    return intake.material_read(inputs, settings, context.parameters, context)


def material_list(inputs, settings, context):
    return intake.material_list(inputs, settings, context.parameters, context)


def material_identify(inputs, settings, context):
    """Check evidence even when the caller supplied an already identified carrier."""
    if context.parameters.get('claim_from_pin'):
        from stratbox.shared.data.materials.acquisition import ReadEvidence
        from stratbox.shared.data.materials.attribution import SourceClaim
        material = inputs['material']
        evidence = inputs.get('evidence')
        if (not isinstance(evidence, ReadEvidence) or evidence.assurance != 'identity_checked'
                or evidence.material_identity != material.identity):
            raise ExecutionFailure('source.acquisition_evidence_conflict')
        meta = material.metadata
        if not inputs.get('claim') and material.source_id and meta.get('asset_id'):
            # Preserve the asserted occurrence. A local read cannot prove publisher currency.
            inputs = dict(inputs, claim=SourceClaim(material.source_id, meta.get('issue_id') or '',
                                                  meta['asset_id'], 'asserted'))
    result = attribution.material_identify(inputs, settings, context.parameters, context)
    value = resolve_material_semantics(inputs['material'])
    for name in ('inspection', 'evidence'):
        proof = inputs.get(name)
        if proof is not None and proof.material_identity != value.physical_identity:
            raise ExecutionFailure('source.acquisition_evidence_conflict')
    assigned = result['material'].claim
    expected = inputs.get('claim')
    asset = inputs.get('asset')
    if (value.carrier.source_id not in (None, assigned.source_id)
            or value.metadata.get('source_id') not in (None, assigned.source_id)):
        raise ExecutionFailure('source.context_conflict')
    for candidate in (expected, asset):
        if candidate is not None and (
                candidate.source_id != assigned.source_id
                or candidate.issue_id and candidate.issue_id != assigned.issue_id
                or candidate.asset_id and candidate.asset_id != assigned.asset_id):
            raise ExecutionFailure('source.context_conflict')
    return result


def material_select(inputs, settings, context):
    return attribution.material_select(inputs, settings, context.parameters, context)


def material_inspect(inputs, settings, context):
    return inspection.material_inspect(inputs, settings, context.parameters, context)


def material_fetch(inputs, settings, context):
    return acquisition.material_fetch(inputs, settings, context.parameters, context)


def material_receive(inputs, settings, context):
    acquired = acquisition.material_fetch(inputs, settings, context.parameters, context, placement="staged")
    retained = artifacts.artifact_commit(
        {"material": acquired["material"], "destination": inputs["destination"]},
        settings, context.parameters, context)
    return {"reference": retained["reference"], "evidence": acquired["evidence"],
            "receipt": retained["receipt"], "request": acquired["request"]}
