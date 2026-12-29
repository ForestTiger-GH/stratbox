"""fns / methods / publications / assessment."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.assessment import Assessment, UpdateAssessment
from stratbox.shared.data.publications import PublicationListing
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.codecs.identity import fingerprint


def assess(inputs, settings, context):
    from stratbox.shared.data.materials.carriers import StagedMaterialRef
    from stratbox.shared.data.materials.attribution import IdentifiedMaterial
    from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
    materials = (Material, IdentifiedMaterial, ImmutableMaterialRef, StagedMaterialRef)
    evidence = inputs["evidence"]
    baseline = inputs.get("baseline")
    for value in (evidence, baseline):
        source = getattr(value, "source_id", None)
        if source is not None and source not in {settings.source_id, settings.source_id + ".index"}:
            raise StratboxValueError("fns.source_comparison_conflict")
    from stratbox.core.processing.availability import retained_validation_assessment
    if isinstance(evidence, materials) and inputs.get("query") is not None:
        from stratbox.shared.data.selection import issue_query
        query = issue_query(inputs["query"])
        claim = getattr(evidence, "claim", None)
        metadata = getattr(evidence, "metadata", {})
        issue = getattr(claim, "issue_id", None) or metadata.get("issue_id")
        if hasattr(issue, 'isoformat'):
            issue = issue.isoformat()
        asset = getattr(claim, "asset_id", None) or metadata.get("asset_id")
        if ((query.source_ids and settings.source_id not in query.source_ids)
                or (query.issues and issue and issue not in query.issues)
                or (query.asset_ids and asset and asset not in query.asset_ids)):
            raise StratboxValueError("fns.source_comparison_conflict")
        if (query.issues and not issue or query.asset_ids and not asset
                or len(query.issues) > 1 or len(query.asset_ids) > 1
                or query.date_from and (not issue or issue < query.date_from.isoformat())
                or query.date_to and (not issue or issue > query.date_to.isoformat())):
            return {"assessment": UpdateAssessment("unknown", "unqualified_occurrence",
                ("fns.occurrence_coordinate_missing",))}
    retained = retained_validation_assessment(inputs, context)
    if retained is not None:
        return retained
    if isinstance(evidence, PublicationListing):
        if evidence.domain_id != "fns" or isinstance(baseline, PublicationListing) and baseline.domain_id != "fns":
            raise StratboxValueError("fns.publication_listing_required")
        scope = context.parameters.get("comparison_scope", "selected")
        if scope not in {"selected", "feed"}:
            raise StratboxValueError("fns.comparison_scope_invalid")
        def members(value):
            entries = value.entries
            assessment = value.assessment
            if scope == "selected":
                from stratbox.shared.data.selection import select_publication_assets
                selected, report = select_publication_assets(value, inputs.get("query"), source_ids=(settings.source_id,))
                entries = selected.entries
                assessment = report.assessment
            return tuple(sorted((item.source_id, item.issue_id, item.asset_id, item.locator, item.format) for item in entries)), assessment
        selected, coverage = members(evidence)
        previous, previous_coverage = members(baseline) if isinstance(baseline, PublicationListing) else (None, None)
        candidate = fingerprint((scope, selected))
        prior = fingerprint((scope, previous)) if previous is not None else None
        status = "first_seen" if prior is None else "unknown" if prior == candidate else "changed"
        if (not coverage.complete or previous_coverage is not None and not previous_coverage.complete
                or getattr(evidence, "next_pages", ()) or getattr(baseline, "next_pages", ())):
            status = "unknown"
        return {"assessment": UpdateAssessment(status, "observed_publication_listing",
            ("fns.index_does_not_establish_asset_bytes",), predecessor=prior, candidate=candidate,
            evidence={"scope": scope, "source_id": settings.source_id, "source_coverage": evidence.assessment,
                "selected_coverage": coverage, "previous_selected_coverage": previous_coverage})}
    if isinstance(evidence, materials):
        def coordinates(value):
            if isinstance(value, IdentifiedMaterial):
                return value.claim.source_id, value.claim.issue_id, value.claim.asset_id
            default = "statistics" if settings.method == "POST" else "main"
            return (value.source_id or settings.source_id, str(value.metadata.get("issue_id", "")),
                    str(value.metadata.get("asset_id", default)))
        candidate = evidence.identity.sha256
        previous = baseline.identity.sha256 if isinstance(baseline, materials) else None
        if isinstance(baseline, materials) and coordinates(evidence) != coordinates(baseline):
            return {"assessment": UpdateAssessment("changed", "explicit_publication_coordinates",
                predecessor=fingerprint(coordinates(baseline)), candidate=fingerprint(coordinates(evidence)))}
        status = "first_seen" if baseline is None else "unknown" if previous is None else "unchanged" if previous == candidate else "changed"
        return {"assessment": UpdateAssessment(status, "exact_material_bytes", predecessor=previous, candidate=candidate)}
    candidate = fingerprint(evidence)
    if baseline is None:
        status, predecessor = "new_issue", None
    elif isinstance(baseline, UpdateAssessment):
        predecessor = baseline.candidate
        status = "unchanged" if predecessor == candidate else "changed"
    else:
        predecessor = fingerprint(baseline)
        status = "unchanged" if predecessor == candidate else "changed"
    assessment = getattr(evidence, "assessment", Assessment())
    if not assessment.complete:
        status = "indeterminate"
    return {"assessment": UpdateAssessment(status, "qualified_publication_evidence",
        predecessor=predecessor, candidate=candidate)}
