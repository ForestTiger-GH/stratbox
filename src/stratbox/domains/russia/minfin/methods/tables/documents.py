"""minfin / methods / tables / documents."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.data.physical import DocumentEvidence, TableEvidenceSet


def extract(inputs, settings, context):
    physical = inputs["physical"]
    if not isinstance(physical, DocumentEvidence):
        raise StratboxTypeError("minfin.document.evidence_required")
    if physical.material.source_id not in {None, settings.source_id}:
        raise StratboxValueError("minfin.document.source_mismatch")
    document = physical.document
    if document.format != settings.format:
        raise StratboxValueError("minfin.document.reviewed_geometry_required")
    blocks = tuple(document.blocks)
    if not any(block.kind == "table" and block.rows for block in blocks):
        raise StratboxValueError("minfin.document.table_geometry_required")
    tables = TableEvidenceSet(blocks, physical.material, settings.source_id,
        str(physical.material.metadata.get("issue_id", "")), physical.assessment,
        {"format": document.format, **dict(physical.material.metadata)})
    return {"tables": tables, "coverage": tables.assessment}
