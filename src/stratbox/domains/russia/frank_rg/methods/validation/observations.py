"""frank rg / methods / validation / observations."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.domains.russia.frank_rg.common.layouts import TableRules


def validate(inputs, settings: TableRules, context):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != settings.source_id:
        raise StratboxValueError("frg.dataset_source_conflict")
    keys = set()
    for row in dataset.rows:
        context.checkpoint()
        key = tuple((name, row.get(name)) for name in ("metric", "subject_namespace", "subject", "period", "frequency", "perimeter", "dimensions"))
        if key in keys:
            raise StratboxValueError("frg.duplicate_semantic_key")
        keys.add(key)
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
