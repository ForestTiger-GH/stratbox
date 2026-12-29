"""fns / methods / tables / sme."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from collections.abc import Mapping
from stratbox.shared.data.physical import JsonEvidence, TableEvidenceSet
from stratbox.domains.russia.fns.common.selection import selection


def select_records(inputs, settings, context):
    physical = inputs["physical"]
    if not isinstance(physical, JsonEvidence):
        raise StratboxTypeError("fns.sme.json_evidence_required")
    if physical.material.source_id not in {None, settings.source_id}:
        raise StratboxValueError("fns.sme.source_mismatch")
    if not isinstance(physical.value, (tuple, list)) or not physical.value or len(physical.value) > settings.max_records:
        raise StratboxValueError("fns.sme.records_invalid")
    if any(not isinstance(item, Mapping) for item in physical.value):
        raise StratboxValueError("fns.sme.record_not_object")
    fields, scope = selection(context.parameters)
    # Material annotations cannot supply or override decoder evidence.
    metadata = {**dict(physical.material.metadata), "tokens": physical.tokens,
                "fields": fields, "statistical_selection": scope}
    tables = TableEvidenceSet(tuple(physical.value), physical.material, settings.source_id,
        str(metadata.get("issue_id", "")), physical.assessment, metadata)
    return {"tables": tables, "coverage": physical.assessment}
