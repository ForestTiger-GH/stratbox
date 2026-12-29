"""Methods interpretation service_network."""
from stratbox.shared.errors import StratboxValueError
from datetime import date
from stratbox.domains.russia.cbr.common.provenance import source_use
from stratbox.domains.russia.cbr.common.issues import issue_parameters
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.shared.data.datasets.models import SourceDataset


def interpret(inputs, settings, context):
    from stratbox.domains.russia.cbr.methods.interpretation.statistics import observation_row
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.series_id or tables.material is None:
        raise StratboxValueError("cbr.office_table_evidence_required")
    source_identity = tables.material.identity
    parameters = issue_parameters(inputs, context, tables.issue_id)
    if settings.kind == "bank_offices":
        from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.observations import _observations
        captured = parameters.get("captured_on")
        official = parameters.get("official_as_of")
        if captured is None:
            raise StratboxValueError("cbr.office_capture_date_required")
        captured = date.fromisoformat(str(captured))
        official = date.fromisoformat(str(official)) if official is not None else None
        observations = _observations(tables.tables, captured, official)
        excluded = ()
    else:
        from stratbox.domains.russia.cbr.methods.tables.service_network.territorial_offices.observations import territorial_observations
        observed = parameters.get("as_of") or tables.issue_id
        observations, excluded = territorial_observations(tables.metadata["csv"], date.fromisoformat(str(observed)),
            unresolved=tuple(tables.metadata.get("unresolved_fields", ())))
        if observations is None:
            raise StratboxValueError("cbr.office_indicators_unresolved")
    rows = []
    for value in observations:
        row = observation_row(value)
        row["measure_kind"] = "count"
        row["evidence_ref"] = "sha256:" + source_identity.sha256 + "#" + row["evidence_ref"]
        rows.append(row)
    qualifications = set(tables.assessment.qualifications)
    if settings.kind == "bank_offices" and official is None:
        qualifications.add("capture_date_is_not_official_as_of")
    losses = sum(row["value_status"] == "unparsed" for row in rows)
    findings = (*tables.assessment.findings, *(str(item) for item in excluded))
    if losses:
        findings += (f"office.unparsed_counts:{losses}",)
    assessment = Assessment("partial" if excluded or losses else tables.assessment.status,
        findings,
        qualifications=frozenset(qualifications))
    semantics = {"source": settings.kind, "measure_kind": "count",
        "source_scope": dict(tables.metadata), "excluded_fields": tuple(excluded)}
    if settings.kind == "bank_offices":
        semantics.update(captured_on=captured.isoformat(),
            official_as_of=official.isoformat() if official is not None else None,
            period_basis="official_as_of" if official is not None else "capture")
    else:
        semantics.update(official_as_of=date.fromisoformat(str(observed)).isoformat(),
            period_basis="official_as_of")
    dataset = SourceDataset(settings.series_id, tuple(rows), semantics, str(parameters.get("issue_id", tables.issue_id)),
        (source_identity,), assessment, source_uses=(source_use(settings.series_id, tables.issue_id or semantics.get("official_as_of") or semantics.get("captured_on"), source_identity),))
    return {"dataset": dataset, "assessment": assessment}
