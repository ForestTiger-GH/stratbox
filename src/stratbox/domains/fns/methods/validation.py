"""Shared FNS observation-grain and count validation."""
from stratbox.shared.errors import StratboxValueError
def validate(inputs, settings, context):
    dataset = inputs["dataset"]
    if dataset.source_id != settings.source_id:
        raise StratboxValueError("fns.source_mismatch")
    seen = set()
    for row in dataset.rows:
        key = tuple(row.get(name) for name in ("subject_namespace", "subject", "metric", "period", "perimeter", "legal_kind"))
        if key in seen:
            raise StratboxValueError("fns.duplicate_semantic_grain")
        seen.add(key)
        if row["unit"] != "count" or type(row["value"]) is not int or row["value"] < 0:
            raise StratboxValueError("fns.count_invalid")
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
