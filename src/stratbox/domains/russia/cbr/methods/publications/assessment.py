"""Methods publications assessment."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.assessment import UpdateAssessment
from stratbox.shared.data.publications import PublicationListing
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.physical import WorkbookEvidence, TableEvidenceSet
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.domains.russia.cbr.methods.publications._shared import _parameters


def assess(inputs, settings, context):
    from stratbox.shared.data.materials.carriers import StagedMaterialRef
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
    materials = (Material, IdentifiedMaterial, ImmutableMaterialRef, StagedMaterialRef)
    evidence, baseline = inputs.get("evidence"), inputs.get("baseline")
    if isinstance(evidence, PublicationListing):
        if evidence.domain_id != "cbr" or isinstance(baseline, PublicationListing) and baseline.domain_id != "cbr":
            raise StratboxValueError("cbr.publication_listing_required")
        scope = _parameters(context).get("comparison_scope", "selected")
        if scope not in {"selected", "feed"}:
            raise StratboxValueError("cbr.comparison_scope_invalid")
        def members(value):
            entries = value.entries
            assessment = value.assessment
            if scope == "selected":
                from stratbox.shared.data.selection import select_publication_assets
                selection, report = select_publication_assets(value, inputs.get("query"), source_ids=(settings.series_id,))
                entries = selection.entries
                assessment = report.assessment
            return tuple(sorted((item.source_id, item.issue_id, item.asset_id, item.locator, item.format) for item in entries)), assessment
        selected, coverage = members(evidence)
        previous, previous_coverage = members(baseline) if isinstance(baseline, PublicationListing) else (None, None)
        candidate = fingerprint((scope, selected))
        prior = fingerprint((scope, previous)) if previous is not None else None
        status = "first_seen" if prior is None else "unknown" if prior == candidate else "changed"
        if not coverage.complete or previous_coverage is not None and not previous_coverage.complete:
            status = "unknown"
        return {"assessment": UpdateAssessment(status, "observed_publication_listing",
            ("cbr.unchanged_index_does_not_certify_asset_bytes",) if prior == candidate else (),
            predecessor=prior, candidate=candidate,
            evidence={"scope": scope, "source_id": settings.series_id, "source_coverage": evidence.assessment,
                "selected_coverage": coverage, "previous_selected_coverage": previous_coverage})}
    def coordinates(value):
        if value.source_id not in {None, settings.series_id}:
            verify = getattr(context, "verify_source_use", None)
            relation = next((use.coordinate for use in getattr(value, "source_uses", ())
                if use.coordinate.source_id == value.source_id == getattr(settings, "feed_id", None)
                and use.coordinate.asset_id == getattr(settings, "feed_asset_id", None)
                and use.coordinate.material_identity == value.identity
                and use.input_role == "publication_acquisition" and verify is not None and verify(use)), None)
            if relation is None:
                raise StratboxValueError("cbr.source_assessment_source_mismatch")
            return settings.series_id, relation.issue_id or "", relation.asset_id or "main"
        if isinstance(value, IdentifiedMaterial):
            return value.claim.source_id, value.claim.issue_id, value.claim.asset_id
        return value.source_id or settings.series_id, str(value.metadata.get("issue_id", "")), str(value.metadata.get("asset_id", "main"))
    for value in (evidence, baseline):
        if isinstance(value, materials):
            coordinates(value)
        elif isinstance(value, (TableEvidenceSet, SourceDataset)) and value.source_id not in {None, settings.series_id}:
            raise StratboxValueError("cbr.source_assessment_source_mismatch")
        elif isinstance(value, WorkbookEvidence):
            coordinates(value.material)
    from stratbox.core.processing.availability import retained_validation_assessment
    retained = retained_validation_assessment(inputs, context)
    if retained is not None:
        return retained
    if baseline is None:
        result = UpdateAssessment("first_seen", "exact_material_bytes" if isinstance(evidence, materials) else "no_baseline",
            candidate=evidence.identity.sha256 if isinstance(evidence, materials) else fingerprint(evidence))
    elif isinstance(evidence, (WorkbookEvidence, TableEvidenceSet)) and isinstance(baseline, type(evidence)):
        from stratbox.domains.russia.cbr.methods.comparison.workbooks import compare_workbooks
        comparison = compare_workbooks(baseline, evidence, checkpoint=context.checkpoint)
        result = UpdateAssessment(comparison.source_change, "physical_workbook_evidence",
            (comparison.issue_change,), comparison.before.sha256, comparison.after.sha256, comparison)
    elif isinstance(evidence, SourceDataset) and isinstance(baseline, SourceDataset):
        if evidence.source_id != baseline.source_id:
            raise StratboxValueError("cbr.dataset_comparison_source_mismatch")
        def facts(value):
            return tuple({key: field for key, field in row.items() if key not in {"raw_token", "evidence_ref"}}
                for row in value.rows)
        same = facts(evidence) == facts(baseline)
        result = UpdateAssessment("facts_changed" if not same else "unchanged" if evidence.identity == baseline.identity else "representation_changed",
            "interpreted_source_observations", predecessor=baseline.identity, candidate=evidence.identity)
    elif isinstance(evidence, materials) and isinstance(baseline, materials) and coordinates(evidence) != coordinates(baseline):
        result = UpdateAssessment("changed", "explicit_publication_coordinates",
            ("cbr.same_bytes_do_not_erase_distinct_publication_coordinates",),
            fingerprint(coordinates(baseline)), fingerprint(coordinates(evidence)))
    elif isinstance(evidence, materials) and isinstance(baseline, materials):
        result = UpdateAssessment("unchanged" if evidence.identity == baseline.identity else "changed",
            "exact_material_bytes", predecessor=baseline.identity.sha256, candidate=evidence.identity.sha256)
    else:
        result = UpdateAssessment("unknown", "insufficient_comparable_evidence")
    return {"assessment": result}
