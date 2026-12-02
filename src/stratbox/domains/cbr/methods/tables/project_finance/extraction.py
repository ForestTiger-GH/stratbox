"""Methods tables project_finance extraction."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.physical import DocumentEvidence, TableEvidenceSet, WorkbookEvidence
from stratbox.domains.cbr.methods.tables.project_finance.evidence import EscrowTable


def extract(inputs, settings, context):
    import pandas as pd
    from stratbox.domains.cbr.methods.tables.project_finance.parser import _find_header_row
    physical = inputs["physical"]
    if isinstance(physical, WorkbookEvidence):
        from stratbox.domains.cbr.methods.tables.decoded_workbooks import decoded_sheets
        material = physical.material
        candidates = tuple((name, tuple(rows)) for name, rows in decoded_sheets(
            physical.workbook, material.identity, formulas=True, checkpoint=context.checkpoint))
    elif isinstance(physical, DocumentEvidence):
        material = physical.material
        blocks = getattr(physical.document, "blocks", ())
        candidates = tuple((f"table-{index}", tuple(block.rows))
            for index, block in enumerate(blocks) if getattr(block, "kind", None) == "table")
    else:
        raise StratboxValueError("cbr.escrow_physical_evidence_required")
    if material.source_id not in {None, settings.series_id}:
        raise StratboxValueError("cbr.escrow_source_mismatch")
    selected = []
    for name, rows in candidates:
        context.checkpoint()
        try:
            header_row, headers = _find_header_row(pd.DataFrame(rows, dtype=object))
        except ValueError:
            continue
        selected.append(EscrowTable(name, header_row, tuple(headers), tuple(rows[header_row + 1:])))
    if len(selected) != 1:
        raise StratboxValueError("cbr.escrow_table_unresolved" if not selected else "cbr.escrow_table_ambiguous")
    tables = TableEvidenceSet(tuple(selected), material, settings.series_id,
        str(context.parameters.get("issue_id", material.metadata.get("issue_id", ""))))
    return {"tables": tables, "coverage": tables.assessment}
