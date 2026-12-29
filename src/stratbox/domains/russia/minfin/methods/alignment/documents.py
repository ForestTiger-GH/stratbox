"""minfin / methods / alignment / documents."""
from stratbox.shared.data.datasets.models import IntegratedDataset
from stratbox.domains.russia.minfin.methods.validation.documents import validate


def align(inputs, settings, context):
    dataset = validate(inputs, settings, context)["dataset"]
    value = IntegratedDataset(dataset.source_id, dataset.rows, dataset.semantics,
        dataset.issue_id, (*dataset.lineage, dataset.identity), dataset.assessment,
        source_uses=dataset.source_uses)
    return {"dataset": value, "assessment": value.assessment}
