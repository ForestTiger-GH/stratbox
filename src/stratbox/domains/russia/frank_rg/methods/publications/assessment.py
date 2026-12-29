"""frank rg / methods / publications / assessment."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.assessment import UpdateAssessment
from stratbox.shared.data.publications import PublicationListing
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.codecs.identity import fingerprint


def assess(inputs, settings, context):
    from stratbox.shared.data.materials.carriers import StagedMaterialRef
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
    materials = (Material, IdentifiedMaterial, ImmutableMaterialRef, StagedMaterialRef)
    evidence, baseline = inputs["evidence"], inputs.get("baseline")
    for value in (evidence, baseline):
        if isinstance(value, materials) and settings.source_id and value.source_id not in {None, settings.source_id}:
            raise StratboxValueError("frg.source_comparison_conflict")
    from stratbox.core.processing.availability import retained_validation_assessment
    retained = retained_validation_assessment(inputs, context)
    if retained is not None:
        return retained
    if isinstance(evidence, materials) and isinstance(baseline, materials):
        def coordinates(value):
            if isinstance(value, IdentifiedMaterial):
                return value.claim.source_id, value.claim.issue_id, value.claim.asset_id
            return value.source_id or settings.source_id, str(value.metadata.get("issue_id", "")), str(value.metadata.get("asset_id", "main"))
        before, after = coordinates(baseline), coordinates(evidence)
        if before != after:
            return {"assessment": UpdateAssessment("changed", "explicit_publication_coordinates",
                predecessor=fingerprint(before), candidate=fingerprint(after))}
    if isinstance(evidence, IdentifiedMaterial):
        evidence = evidence.material
    if isinstance(baseline, IdentifiedMaterial):
        baseline = baseline.material
    if isinstance(evidence, materials):
        candidate = evidence.identity.sha256
        previous = baseline.identity.sha256 if isinstance(baseline, materials) else None
        status = "first_seen" if baseline is None else "unknown" if previous is None else "unchanged" if previous == candidate else "changed"
        return {"assessment": UpdateAssessment(status, "exact_material_bytes", predecessor=previous, candidate=candidate)}
    if not isinstance(evidence, PublicationListing):
        raise StratboxTypeError("frg.source_evidence_required")
    if evidence.domain_id != "frank_rg" or isinstance(baseline, PublicationListing) and baseline.domain_id != "frank_rg":
        raise StratboxValueError("frg.publication_listing_required")
    scope = context.parameters.get("comparison_scope", "selected" if settings.source_id else "feed")
    if scope not in {"selected", "feed"}:
        raise StratboxValueError("frg.comparison_scope_invalid")
    def members(value):
        entries = value.entries
        assessment = value.assessment
        if scope == "selected":
            from stratbox.shared.data.selection import select_publication_assets
            selected, report = select_publication_assets(value, inputs.get("query"),
                source_ids=(settings.source_id,) if settings.source_id else ())
            entries = selected.entries
            assessment = report.assessment
        return tuple(sorted((item.source_id, item.issue_id, item.asset_id, item.locator,
            item.format, fingerprint({key: value for key, value in item.metadata.items()
                if key != "inventory_identity"})) for item in entries)), assessment
    selected, coverage = members(evidence)
    before, previous_coverage = members(baseline) if isinstance(baseline, PublicationListing) else (None, None)
    candidate = fingerprint((scope, selected))
    previous = fingerprint((scope, before)) if before is not None else None
    status = "indeterminate" if (previous is None or previous == candidate or not coverage.complete
        or previous_coverage is not None and not previous_coverage.complete) else "changed"
    return {"assessment": UpdateAssessment(status,
        "delivered_metadata_only", ("metadata_cannot_establish_exact_byte_identity",), predecessor=previous, candidate=candidate,
        evidence={"scope": scope, "selected_coverage": coverage, "previous_selected_coverage": previous_coverage})}
