"""rosstat / methods / interpretation / tables."""
from __future__ import annotations
from dataclasses import replace
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.physical import WorkbookEvidence
from stratbox.shared.data.workbook_cells import SelectedWorkbookCells
from stratbox.domains.russia.rosstat.common.tables import TableRules, Kep2Settings, bind_workbook, as_dataset


def interpret(inputs, settings: TableRules, context):
    tables = inputs["tables"]
    workbook = bind_workbook(tables, settings, context.parameters)
    context.checkpoint()
    if settings.kind == "kep2":
        from stratbox.domains.russia.rosstat.methods.interpretation.kep2 import extract_kep2
        physical = tables.tables[0]
        cells = physical.workbook if isinstance(physical, WorkbookEvidence) else physical
        table = extract_kep2(Kep2Settings(workbook,
            str(context.parameters.get("duplicate_year_policy", settings.duplicate_year_policy)),
            tuple(context.parameters.get("required_indicators", settings.required_indicators))),
            checkpoint=context.checkpoint,
            sheet_inventory=cells.sheet_inventory if isinstance(cells, SelectedWorkbookCells) else None)
    elif settings.kind == "population":
        from stratbox.domains.russia.rosstat.methods.interpretation.population import extract_population
        table = extract_population(workbook, selected_rows=tuple(context.parameters.get("selected_rows", settings.selected_rows)),
            checkpoint=context.checkpoint)
    elif settings.kind == "regional_industry":
        from stratbox.domains.russia.rosstat.methods.interpretation.regional_industry import extract_regional_industrial_indices
        table = extract_regional_industrial_indices(workbook,
            selected_rows=tuple(context.parameters.get("selected_rows", settings.selected_rows)),
            selected_years=tuple(context.parameters.get("selected_years", settings.selected_years)), checkpoint=context.checkpoint)
    else:
        raise StratboxValueError("rosstat.reviewed_table_rules_missing")
    context.checkpoint()
    dataset = as_dataset(table, source_id=settings.source_id)
    if settings.kind == 'kep2' and isinstance(physical, WorkbookEvidence):
        attestation = physical.read_attestation
        if attestation is not None:
            dataset = replace(dataset, semantics={**dataset.semantics, 'workbook_read_attestation': (
                attestation.revision, attestation.format, tuple(sorted(attestation.properties)))})
    return {"dataset": dataset, "assessment": dataset.assessment}
