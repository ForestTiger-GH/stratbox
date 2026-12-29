"""fns / methods / validation / observations."""
from stratbox.shared.errors import StratboxValueError


def validate(inputs, settings, context):
    dataset = inputs["dataset"]
    if dataset.source_id != settings.source_id:
        raise StratboxValueError("fns.source_mismatch")
    seen = set()
    selected = set(dataset.semantics.get('selected_fields', ())) if dataset.history_membership is None else set()
    support = set(dataset.semantics.get('control_fields', ()))
    if selected & support:
        raise StratboxValueError('fns.source_mismatch')
    for row in dataset.rows:
        context.checkpoint()
        if selected and (row.get('source_field', row['metric']) not in selected
                or row.get('period') != dataset.issue_id or not row.get('evidence_ref')):
            raise StratboxValueError('fns.source_mismatch')
        key = tuple(row.get(name) for name in ("subject_namespace", "subject", "metric", "period", "perimeter", "legal_kind"))
        if key in seen:
            raise StratboxValueError("fns.duplicate_semantic_grain")
        seen.add(key)
        if row["unit"] != "count" or type(row["value"]) is not int or row["value"] < 0:
            raise StratboxValueError("fns.count_invalid")
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
