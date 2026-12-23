"""minfin / methods / validation / budget."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from stratbox.domains.minfin.statistics.controls import checks


def validate(inputs, settings, context):
    dataset = inputs["dataset"]
    if dataset.source_id != settings.source_id:
        raise StratboxValueError("minfin.dataset.source_mismatch")
    seen, totals = set(), {}
    for row in dataset.rows:
        key = (row["metric"], row["subject"], row["period"], row["perimeter"])
        if key in seen:
            raise StratboxValueError("minfin.dataset.duplicate_semantic_grain")
        seen.add(key)
        semantics = dataset.semantics.get("row_semantics", {}).get(row["metric"])
        if semantics is None or row["unit"] != semantics["unit"] or row["scale"] != semantics["scale"] or row["value_basis"] != semantics["basis"]:
            raise StratboxValueError("minfin.dataset.reviewed_unit_mismatch")
        if row["measure_kind"] == "stock" and row["period_kind"] != "as_of" or row["measure_kind"] == "flow" and row["period_kind"] != "interval":
            raise StratboxValueError("minfin.dataset.period_basis_mismatch")
        totals.setdefault(row["period"], {})[row["metric"]] = row
    for period, metrics in totals.items():
        if all(name in metrics and metrics[name]["value_status"] == "reported" for name in ("nwf.total", "nwf.other_assets")):
            total, other = (metrics[name]["value"] for name in ("nwf.total", "nwf.other_assets"))
            if total < 0 or other < 0 or other > total:
                raise StratboxValueError("minfin.dataset.fund_balance_invalid")
    if all("period_id" in row for row in dataset.rows):
        violations = tuple((period, kind) for period, kind, status, _ in checks(dataset)
                           if status == "inconsistent")
        if violations:
            findings = (*dataset.assessment.findings,
                        *(f"minfin.control.{kind}:{period}" for period, kind in violations))
            dataset = replace(dataset, assessment=replace(dataset.assessment, status="partial",
                              findings=tuple(dict.fromkeys(findings))))
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
