"""Select a single layout and retain explicit date and Excel unit evidence."""
from datetime import date
import re

from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.physical import DocumentEvidence, TableEvidenceSet, WorkbookEvidence
from stratbox.domains.russia.cbr.methods.tables.project_finance.evidence import EscrowTable


def _declared_issue(issue, metadata):
    dates = [metadata.get('issue_id'), metadata.get('as_of')]
    for key in ('name', 'filename', 'source_name'):
        label = str(metadata.get(key) or '')
        match = re.fullmatch(r'(?:escrow[_-])?(\d\d)(\d\d)(\d{4})[.](?:xlsx|html?)', label, re.I)
        if match:
            dates.append('-'.join(reversed(match.groups())))
        elif re.fullmatch(r'\d{4}-\d\d-\d\d[.](?:xlsx|html?)', label, re.I):
            dates.append(label[:10])
    for declared in dates:
        if declared and issue and str(declared) != issue:
            raise StratboxValueError("cbr.issue_input_conflict")
        if declared:
            issue = str(declared)
    return issue


def _check_date(issue, cells):
    for value in cells:
        if isinstance(value, date):
            reported = value.isoformat()[:10]
        elif isinstance(value, str):
            match = re.search(r'(?:^|\bна\s+)(\d\d)\.(\d\d)\.(\d{4})\b', value.strip(), re.I)
            if not match:
                continue
            reported = '-'.join(reversed(match.groups()))
        else:
            continue
        if issue and reported != issue:
            raise StratboxValueError("cbr.issue_input_conflict")
        issue = reported
    return issue


def extract(inputs, settings, context):
    import pandas as pd
    from stratbox.domains.russia.cbr.methods.tables.project_finance.parser import _find_header_row
    from .historical import historical_columns
    physical = inputs["physical"]
    if isinstance(physical, WorkbookEvidence):
        from stratbox.domains.russia.cbr.methods.tables.decoded_workbooks import decoded_sheets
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
    issue = _declared_issue(str(context.parameters.get("issue_id") or ""), material.metadata)
    if isinstance(physical, DocumentEvidence):
        issue = _check_date(issue, (block.text for block in blocks if block.kind == "paragraph"))
    historical = bool(issue) and issue < "2022-01-01"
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
            except StratboxValueError as error:
                if error.context.get("condition") != "header_unresolved":
                    raise
                continue
        issue = _check_date(issue, (cell for before in rows[:header_row] for cell in before))
        selected.append(EscrowTable(name, header_row, tuple(headers), tuple(rows[header_row + 1:])))
    if len(selected) != 1:
        raise StratboxValueError("cbr.escrow_table_unresolved" if not selected else "cbr.escrow_table_ambiguous")
    metadata = {"escrow_historical_issue": issue} if historical else {}
    if isinstance(physical, WorkbookEvidence):
        sheet = next(sheet for sheet in physical.workbook.sheets if sheet.name == selected[0].name)
        # Excel percentages store proportions. Quoted and escaped percent
        # signs are literal labels, not a multiplier.
        metadata["percent_cells"] = tuple((cell.row, cell.column) for cell in sheet.cells
            if '%' in re.sub(r'"[^"]*"|\\.', '', cell.number_format.split(';', 1)[0]))
    tables = TableEvidenceSet(tuple(selected), material, settings.series_id, issue, metadata=metadata)
    return {"tables": tables, "coverage": tables.assessment}
