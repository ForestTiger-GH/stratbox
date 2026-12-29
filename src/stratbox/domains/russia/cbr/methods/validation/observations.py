"""Methods validation observations."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.datasets.models import SourceDataset


def validate(inputs, settings, context, *, certify=True):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != settings.series_id:
        raise StratboxValueError("cbr.dataset_source_mismatch")
    if dataset.semantics.get('interpretation') == 'corporate_model_input':
        from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import validate_source_dataset
        native = validate_source_dataset(dataset.native)
        if (native.series_id != dataset.source_id or native.issue_id != dataset.issue_id
                or dataset.lineage != (native.source_identity,) or dataset.rows
                or native.evidence.output.sha256 != dataset.semantics.get('native_evidence')
                or native.selected_periods != dataset.semantics.get('selected_periods')):
            raise StratboxValueError('cbr.corporate.observation_identity_mismatch')
    keys = set()
    for row in dataset.rows:
        context.checkpoint()
        key = (row.get("subject_namespace"), row.get("subject"), row.get("metric"),
            str(row.get("period")), row.get("perimeter"), row.get("dimensions", ()))
        if key in keys:
            raise StratboxValueError("cbr.observation_duplicate")
        keys.add(key)
        if not row.get("evidence_ref") or not row.get("unit") or row.get("period") is None:
            raise StratboxValueError("cbr.observation_semantics_incomplete")
        if (row.get("value_status") in {"reported", "derived", "reconstructed"}) != (row.get("value") is not None):
            raise StratboxValueError("cbr.observation_status_mismatch")
    if certify:
        from stratbox.domains.lifecycle import certify_observed_rows
        dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}
