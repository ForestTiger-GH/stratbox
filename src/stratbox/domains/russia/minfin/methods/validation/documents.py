"""minfin / methods / validation / documents."""
from stratbox.shared.errors import StratboxValueError


def validate(inputs, settings, context):
    dataset = inputs["dataset"]
    if dataset.source_id != settings.source_id:
        raise StratboxValueError("minfin.document.source_mismatch")
    seen = set()
    for row in dataset.rows:
        key = tuple(row.get(name) for name in ("metric", "subject", "period", "unit", "perimeter"))
        if key in seen:
            raise StratboxValueError("minfin.document.duplicate_semantic_grain")
        seen.add(key)
        if (row["measure_kind"] != ("ratio" if row["unit"] == "percent" else "stock")
                or row["period_kind"] != "as_of" or not row["unit"]):
            raise StratboxValueError("minfin.document.semantic_basis_invalid")
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
