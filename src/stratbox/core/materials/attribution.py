"""Logical material identity and consumer-specific attribution over shared bytes."""
from __future__ import annotations
from dataclasses import replace
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.materials.acquisition import FetchEvidence, ReadEvidence, RequestSpec, request_identity
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim, resolve_material_semantics
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material, StagedMaterialRef
from stratbox.shared.data.publications import PublicationAsset
from stratbox.shared.data.configuration import field_value, parameter
from stratbox.core.materials.access import physical_material as _carrier
from stratbox.core.materials.acquisition import request_material_defaults


def buffered_material(value):
    """An explicit buffered entrance preserving all qualified logical uses."""
    from dataclasses import replace
    from stratbox.shared.data.materials.attribution import resolve_material_semantics
    semantics = resolve_material_semantics(value)
    carrier = semantics.carrier
    if not isinstance(carrier, Material):
        raise ExecutionFailure("material.buffered_required")
    if semantics.attribution is not None and carrier.source_id not in (None, semantics.attribution.source_id):
        raise ExecutionFailure("source.context_conflict")
    return replace(carrier, source_id=semantics.source_id,
                   metadata=semantics.metadata, source_uses=semantics.source_uses)

def evidence_original(value):
    """Retain the original carrier and its logical attribution in physical evidence."""
    semantics = resolve_material_semantics(value)
    if not isinstance(semantics.carrier, Material):
        return value
    material = buffered_material(value)
    if semantics.attribution is not None:
        return IdentifiedMaterial(material, semantics.attribution,
            getattr(value, 'assessment', Assessment()), semantics.source_uses)
    return material

def _request_identity(request):
    return request_identity(request)

def material_identify(inputs, settings, parameters, context):
    original, claim = inputs["material"], inputs.get("claim") or field_value(settings, "claim")
    if isinstance(original, IdentifiedMaterial):
        if claim and original.claim.source_id != claim.source_id:
            raise ExecutionFailure("source.context_conflict")
        return {"material": original, "assessment": original.assessment}
    original = _carrier(original)
    if claim is None and inputs.get("request") is not None:
        request, evidence, asset = inputs["request"], inputs.get("evidence"), inputs.get("asset")
        if (not isinstance(request, RequestSpec) or not isinstance(evidence, FetchEvidence)
                or evidence.material_identity != original.identity or evidence.request_identity != _request_identity(request)):
            raise ExecutionFailure("source.acquisition_evidence_conflict")
        if isinstance(asset, PublicationAsset):
            if asset.locator != request.url or request.source_id not in {None, asset.source_id}:
                raise ExecutionFailure("source.selected_asset_conflict")
            claim = SourceClaim(asset.source_id, asset.issue_id, asset.asset_id, "recognized")
        elif request.source_id:
            claim = SourceClaim(request.source_id, str(request.metadata.get("issue_id", "")), str(request.metadata.get("asset_id", "main")), "recognized")
    if claim is None and isinstance(inputs.get("evidence"), ReadEvidence) and isinstance(inputs.get("asset"), PublicationAsset):
        evidence, asset = inputs["evidence"], inputs["asset"]
        if evidence.location != asset.locator or evidence.material_identity != original.identity or original.source_id not in {None, asset.source_id}:
            raise ExecutionFailure("source.selected_asset_conflict")
        claim = SourceClaim(asset.source_id, asset.issue_id, asset.asset_id, "recognized")
    if claim is None:
        raise ExecutionFailure("source.claim_required")
    if original.source_id is not None and original.source_id != claim.source_id:
        raise ExecutionFailure("source.context_conflict")
    assessment = Assessment(qualifications=frozenset({"source." + claim.attribution}))
    if inputs.get("evidence") is not None:
        from dataclasses import replace
        if isinstance(original, Material):
            original = replace(original, lineage=(*original.lineage, inputs["evidence"]))
    return {"material": IdentifiedMaterial(original, claim, assessment), "assessment": assessment}

def material_select(inputs, settings, parameters, context):
    formats = frozenset(parameter(parameters, settings, "formats", ()))
    names = frozenset(parameter(parameters, settings, "names", ()))
    accepted, findings, observed, expected = [], [], [], []
    for index, value in enumerate(inputs["materials"]):
        material = _carrier(value)
        name = str(material.metadata.get("member", material.metadata.get("filename", index)))
        expected.append(name)
        suffix = name.rsplit(".", 1)[-1].lower()
        if names and name not in names or formats and suffix not in formats:
            findings.append("material.excluded:" + name)
        else:
            accepted.append(value); observed.append(name)
    return {"materials": tuple(accepted), "assessment": Assessment("complete",
        tuple(findings), tuple(observed), tuple(observed),
        qualifications=frozenset({"selected_scope", "parent_membership_recorded"}))}


def apply_logical_output_policy(policy, *, inputs, outputs):
    """Bind authored logical use without changing physical work or receipts.

    The declaration selects exact input/output ports. Decoder payloads remain
    shared immutable values; only their material reference is rebound for the
    consuming task. Staged and retained descriptors preserve their owner seals.
    """
    from stratbox.shared.data.physical import (
        WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet,
    )
    from stratbox.shared.data.dbf import DbfEvidence
    result = dict(outputs)
    if policy.kind == "preserve":
        return result
    original = inputs.get(policy.input_name)
    if original is None:
        raise StratboxValueError("material.logical_input_required")
    if policy.kind == "acquisition":
        if not isinstance(original, RequestSpec):
            raise StratboxValueError("material.logical_request_required")
        request = result.get(policy.request_output)
        for name in policy.output_names:
            value = result.get(name)
            if value is None:
                continue
            if isinstance(value, Material):
                metadata = dict(value.metadata)
                if isinstance(request, RequestSpec):
                    removed = request.metadata.keys() - original.metadata.keys()
                    defaults = request_material_defaults(original) if removed & {'url', 'filename'} else {}
                    for key in removed:
                        if key in defaults and key in metadata:
                            metadata[key] = defaults[key]
                        else:
                            metadata.pop(key, None)
                metadata.update(original.metadata)
                result[name] = replace(value, source_id=original.source_id,
                    metadata=metadata)
            elif not isinstance(value, (StagedMaterialRef, ImmutableMaterialRef)):
                raise StratboxValueError("material.logical_output_invalid")
        if policy.request_output and policy.request_output in result:
            if not isinstance(request, RequestSpec):
                raise StratboxValueError("material.logical_request_required")
            result[policy.request_output] = replace(request,
                source_id=original.source_id, metadata=original.metadata,
                observation_id=original.observation_id)
        return result
    if policy.kind != "material_binding":
        raise StratboxValueError("material.logical_output_policy_invalid")
    expected = resolve_material_semantics(original).physical_identity
    types = (WorkbookEvidence, JsonEvidence, DocumentEvidence, TableEvidenceSet, DbfEvidence)
    for name in policy.output_names:
        if name not in result:
            continue
        value = result[name]
        if type(value) not in types:
            raise StratboxValueError("material.logical_output_invalid")
        if resolve_material_semantics(value).physical_identity != expected:
            raise StratboxValueError("material.decoded_identity_mismatch")
        # Both complete material chains were validated above. Copy the admitted
        # frozen evidence shell without rerunning __post_init__: JsonEvidence
        # would otherwise recursively copy its entire immutable decoded payload.
        # Exact known types keep this operation outside arbitrary object hooks.
        from dataclasses import fields
        rebound = object.__new__(type(value))
        for descriptor in fields(value):
            object.__setattr__(rebound, descriptor.name,
                original if descriptor.name == "material" else getattr(value, descriptor.name))
        result[name] = rebound
    return result
