"""fns / methods / alignment / sme."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.datasets.models import IntegratedDataset


def align_observations(inputs, settings, context):
    dataset = inputs["dataset"]
    if dataset.source_id != settings.source_id:
        raise StratboxValueError("fns.sme.source_mismatch")
    aliases = dict(settings.aliases)
    rows = []
    for row in dataset.rows:
        if row["metric"] not in aliases or row["measure_kind"] != "stock" or row["unit"] != "count":
            raise StratboxValueError("fns.sme.unreviewed_metric")
        rows.append({**row, "metric": aliases[row["metric"]], "source_field": row["metric"]})
    value = IntegratedDataset(dataset.source_id, tuple(rows), dataset.semantics,
        dataset.issue_id, (*dataset.lineage, dataset.identity), dataset.assessment,
        source_uses=dataset.source_uses)
    return {"dataset": value, "assessment": value.assessment}
