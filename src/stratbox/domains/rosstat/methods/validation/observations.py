"""rosstat / methods / validation / observations."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.datasets.models import SourceDataset


def validate(inputs, settings, context):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != settings.source_id:
        raise StratboxValueError("rosstat.dataset_source_conflict")
    seen = set()
    for row in dataset.rows:
        context.checkpoint()
        key = (row["metric"], row["subject_namespace"], row["subject"], row["period"],
            row["frequency"], row["perimeter"], tuple(row.get("dimensions", ())))
        if key in seen:
            raise StratboxValueError("rosstat.duplicate_semantic_key")
        seen.add(key)
        if row["measure_kind"] == "index" and row["unit"] != "percent":
            raise StratboxValueError("rosstat.index_unit_invalid")
        if row["value_status"] == "unparsed" or row["unit"] is None:
            raise StratboxValueError("rosstat.unresolved_semantics")
        if settings.kind == "population" and (row["period_kind"] != "as_of" or row["unit"] != "person"):
            raise StratboxValueError("rosstat.population_stock_semantics_required")
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
