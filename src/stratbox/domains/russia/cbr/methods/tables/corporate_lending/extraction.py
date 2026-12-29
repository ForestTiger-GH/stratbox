"""Methods tables corporate_lending extraction."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence


def extract(inputs, settings, context):
    evidence = inputs["physical"]
    if not isinstance(evidence, WorkbookEvidence) or evidence.material.source_id not in {None, settings.series_id}:
        raise StratboxValueError("cbr.industry_workbook_evidence_required")
    if evidence.workbook.identity != evidence.material.identity:
        raise StratboxValueError("cbr.industry_original_identity_mismatch")
    tables = TableEvidenceSet((evidence.workbook,), evidence.material, settings.series_id,
        str(context.parameters.get("issue_id", evidence.material.metadata.get("issue_id", ""))))
    return {"tables": tables, "coverage": tables.assessment}
