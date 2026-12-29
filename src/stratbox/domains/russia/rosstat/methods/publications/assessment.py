"""rosstat / methods / publications / assessment."""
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
        if isinstance(value, materials) and value.source_id not in {None, settings.source_id}:
            raise StratboxValueError("rosstat.source_comparison_conflict")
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
        state = "first_seen" if baseline is None else "unknown" if previous is None else "unchanged" if previous == candidate else "changed"
        return {"assessment": UpdateAssessment(state, "exact_material_bytes", predecessor=previous, candidate=candidate)}
    if not isinstance(evidence, PublicationListing):
        raise StratboxTypeError("rosstat.source_evidence_required")
    if evidence.domain_id != "rosstat" or isinstance(baseline, PublicationListing) and baseline.domain_id != "rosstat":
        raise StratboxValueError("rosstat.publication_listing_required")
    scope = context.parameters.get("comparison_scope", "selected")
    if scope not in {"selected", "feed"}:
        raise StratboxValueError("rosstat.comparison_scope_invalid")
    def members(value):
        entries = value.entries
        if scope == "selected":
            from stratbox.shared.data.selection import select_publication_assets
            selected, _ = select_publication_assets(value, inputs.get("query"), source_ids=(settings.source_id,))
            entries = selected.entries
        return tuple(sorted((item.source_id, item.issue_id, item.asset_id, item.locator, item.format) for item in entries))
    candidate = fingerprint((scope, members(evidence)))
    previous = fingerprint((scope, members(baseline))) if isinstance(baseline, PublicationListing) else None
    # A partial index cannot establish disappearance or unchanged file bytes.
    # Reordering or relocation is evidence about the index, not a revision proof.
    status = "indeterminate"
    findings = (*evidence.assessment.findings, "publisher_inventory_or_material_bytes_not_established")
    return {"assessment": UpdateAssessment(status, "observed_index_scope", findings,
        predecessor=previous, candidate=candidate)}
