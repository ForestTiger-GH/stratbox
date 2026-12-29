"""rosstat / methods / alignment / geography."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from dataclasses import replace
from stratbox.shared.data.datasets.models import IntegratedDataset, SourceDataset


def align(inputs, settings, context):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != settings.source_id:
        raise StratboxValueError("rosstat.dataset_source_conflict")
    # Source-native addressing is explicit. No TERSON-MO/OKTMO equivalence is
    # implied by placing the observations in a shared queryable dataset.
    if context.parameters.get("require_canonical_geography") and any(
            row.get("subject_namespace", "").startswith("rosstat.") for row in dataset.rows):
        raise StratboxValueError("rosstat.reviewed_geography_crosswalk_required")
    assessment = replace(dataset.assessment,
        qualifications=dataset.assessment.qualifications | {"source_native_addressing"})
    result = IntegratedDataset(dataset.source_id, dataset.rows,
        {**dataset.semantics, "geography_mode": "source_native"}, dataset.issue_id,
        dataset.lineage, assessment, dataset.native, source_uses=dataset.source_uses)
    return {"dataset": result, "assessment": assessment}
