"""fns / methods / alignment / legal entities."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import IntegratedDataset
from stratbox.domains.fns.common.mappings import mapping
from stratbox.domains.fns.common.dates import parse_day


def align(inputs, settings, context):
    dataset = inputs["dataset"]
    if dataset.source_id != settings.source_id:
        raise StratboxValueError("fns.1yur.source_mismatch")
    day = parse_day(dataset.issue_id)
    rows, findings = [], list(dataset.assessment.findings)
    for row in dataset.rows:
        target, reason = mapping(day, row["metric"])
        if target is None:
            findings.append("fns.1yur." + reason + ":" + row["metric"])
            continue
        measure, kind = target[3:].split("__", 1)
        quantity = "stock" if measure in {"not_ceased", "bankruptcy_proceedings"} else "count"
        updated = {**row, "metric": measure, "source_field": row["metric"],
                   "legal_kind": kind, "measure_kind": quantity}
        if quantity == "count":
            updated["time_basis"] = "published_reporting_date_unspecified_accumulation"
            findings.append("fns.1yur.event_period_basis_unresolved")
        rows.append(updated)
    assessment = Assessment("partial", tuple(dict.fromkeys(findings)),
        dataset.assessment.expected, tuple(row["source_field"] for row in rows))
    value = IntegratedDataset(dataset.source_id, tuple(rows), dataset.semantics,
        dataset.issue_id, (*dataset.lineage, dataset.identity), assessment,
        source_uses=dataset.source_uses)
    return {"dataset": value, "assessment": assessment}
