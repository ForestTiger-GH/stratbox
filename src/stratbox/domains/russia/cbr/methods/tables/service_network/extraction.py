"""Methods tables service_network extraction."""
from stratbox.shared.errors import StratboxValueError
from datetime import date
from xml.etree.ElementTree import Element, SubElement
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import DocumentEvidence, TableEvidenceSet, WorkbookEvidence


def _territorial_sheets(workbook, context):
    from stratbox.domains.russia.cbr.methods.tables.service_network.territorial_offices.parser import XML
    result = []
    for sheet in workbook.sheets:
        context.checkpoint()
        by_row, formulas = {}, {}
        for cell in sheet.cells:
            value = cell.raw_token if cell.kind in {"n", "e"} and cell.raw_token is not None else cell.value
            token = "" if value is None else str(value)
            if token:
                by_row.setdefault(cell.row, {})[cell.column] = token
            if cell.formula is not None:
                formulas[cell.row, cell.column] = {"formula": cell.formula, "attributes": dict(cell.formula_attributes),
                    **({"cache_missing": True} if cell.value is None else {})}
            if cell.kind == "e":
                formulas.setdefault((cell.row, cell.column), {})["error_value"] = True
        merges = Element(XML + "worksheet")
        for reference in sheet.merged_ranges:
            SubElement(merges, XML + "mergeCell", {"ref": reference})
        result.append((sheet.name, sorted(by_row.items()), formulas, merges))
    return result


def extract(inputs, settings, context):
    physical = inputs["physical"]
    if settings.kind == "bank_offices":
        from stratbox.domains.russia.cbr.methods.tables.service_network.bank_offices.parser import extract_records
        if not isinstance(physical, DocumentEvidence):
            raise StratboxValueError("cbr.office_document_evidence_required")
        records, count = extract_records(scanned=physical.document)
        selected = tuple(tuple(row) for row in records)
        metadata = {"data_rows": count}
    else:
        from stratbox.domains.russia.cbr.methods.tables.service_network.territorial_offices.parser import convert_xlsx
        from stratbox.domains.russia.cbr.common.csv import csv_rows
        if not isinstance(physical, WorkbookEvidence):
            raise StratboxValueError("cbr.office_workbook_evidence_required")
        if physical.workbook.identity != physical.material.identity:
            raise StratboxValueError("cbr.office_workbook_identity_mismatch")
        metadata = {}
        observed = context.parameters.get("as_of") or context.parameters.get("issue_id")
        if observed is None:
            raise StratboxValueError("cbr.office_as_of_required")
        decoded = _territorial_sheets(physical.workbook, context)
        csv, formula_lineage = convert_xlsx(None, return_formula_lineage=True, expected_date=date.fromisoformat(str(observed)),
            sheet_name=context.parameters.get("sheet"), national_row=context.parameters.get("national_row"),
            last_row=context.parameters.get("last_row"), evidence=metadata, decoded_sheets=decoded,
            checkpoint=context.checkpoint)
        selected = tuple(tuple(row) for row in csv_rows(csv))
        metadata["csv"] = csv
        metadata["formula_lineage"] = formula_lineage
    material = physical.material
    if material.source_id not in {None, settings.series_id}:
        raise StratboxValueError("cbr.office_source_mismatch")
    # Both parsers independently recognize the selected physical table and
    # reject missing rows or unresolved table geometry. This closes that exact
    # table only; publication history and the wider office universe stay open.
    assessment = Assessment('complete', qualifications=frozenset({'selected_table_rows'}))
    tables = TableEvidenceSet(selected, material, settings.series_id,
        str(context.parameters.get("issue_id", "")), metadata=metadata, assessment=assessment)
    return {"tables": tables, "coverage": tables.assessment}
