"""minfin / methods / validation / budget."""
from stratbox.shared.errors import StratboxValueError
from decimal import Decimal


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
        if all(name in metrics and metrics[name]["value_status"] == "reported" for name in ("budget.revenue", "budget.expenditure", "budget.balance")):
            if abs(metrics["budget.balance"]["value"] - (metrics["budget.revenue"]["value"] - metrics["budget.expenditure"]["value"])) > Decimal("0.05"):
                raise StratboxValueError("minfin.dataset.budget_balance_inconsistent")
        if all(name in metrics and metrics[name]["value_status"] == "reported" for name in ("nwf.total", "nwf.other_assets")):
            total, other = (metrics[name]["value"] for name in ("nwf.total", "nwf.other_assets"))
            if total < 0 or other < 0 or other > total:
                raise StratboxValueError("minfin.dataset.fund_balance_invalid")
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
