"""Methods tables project_finance extraction."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.physical import DocumentEvidence, TableEvidenceSet, WorkbookEvidence
from stratbox.domains.cbr.methods.tables.project_finance.evidence import EscrowTable


def extract(inputs, settings, context):
    import pandas as pd
    from stratbox.domains.cbr.methods.tables.project_finance.parser import _find_header_row
    from .historical import historical_columns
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
    issue = str(context.parameters.get("issue_id", material.metadata.get("issue_id", "")))
    historical = isinstance(physical, DocumentEvidence) and bool(issue) and issue < "2022-01-01"
    selected = []
    for name, rows in candidates:
        context.checkpoint()
        if historical:
            # A legacy document must match its full dated layout, even if a
            # subset could pass the current workbook recognition threshold.
            for header_row, headers in enumerate(rows[:25]):
                if historical_columns(headers, issue):
                    break
            else:
                continue
        else:
            try:
                header_row, headers = _find_header_row(pd.DataFrame(rows, dtype=object))
            except ValueError:
                continue
        selected.append(EscrowTable(name, header_row, tuple(headers), tuple(rows[header_row + 1:])))
    if len(selected) != 1:
        raise StratboxValueError("cbr.escrow_table_unresolved" if not selected else "cbr.escrow_table_ambiguous")
    tables = TableEvidenceSet(tuple(selected), material, settings.series_id, issue,
        metadata={"escrow_historical_issue": issue} if historical else {})
    return {"tables": tables, "coverage": tables.assessment}
