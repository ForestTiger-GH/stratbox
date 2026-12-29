"""frank rg / methods / alignment / observations."""
from __future__ import annotations
from stratbox.shared.data.datasets.models import IntegratedDataset
from stratbox.domains.russia.frank_rg.methods.validation.observations import validate


def align(inputs, settings, context):
    dataset = inputs["dataset"]
    validate(inputs, settings, context)
    result = IntegratedDataset(dataset.source_id, dataset.rows,
        {**dataset.semantics, "alignment": "explicit_native_semantics"}, dataset.issue_id,
        dataset.lineage, dataset.assessment, source_uses=dataset.source_uses)
    return {"dataset": result, "assessment": result.assessment}
