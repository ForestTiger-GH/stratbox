"""minfin / methods / alignment / budget."""
from stratbox.shared.data.datasets.models import IntegratedDataset
from stratbox.domains.minfin.methods.validation.budget import validate


def align(inputs, settings, context):
    result = validate(inputs, settings, context)
    dataset = result["dataset"]
    value = IntegratedDataset(dataset.source_id, dataset.rows, dataset.semantics, dataset.issue_id,
        (*dataset.lineage, dataset.identity), dataset.assessment, source_uses=dataset.source_uses)
    return {"dataset": value, "assessment": value.assessment}
