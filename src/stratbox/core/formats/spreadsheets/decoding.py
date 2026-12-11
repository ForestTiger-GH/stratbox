"""Workbook physical decoding and evidence."""
from __future__ import annotations

from dataclasses import replace

from stratbox.core.materials.access import open_material
from stratbox.core.execution.context import command_progress
from stratbox.core.materials.attribution import evidence_original
from stratbox.shared.data.configuration import parameter
from stratbox.core.materials.access import bounded_material_bytes
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import WorkbookEvidence, workbook_read_attestation
from stratbox.shared.errors.failures import ExecutionFailure


def workbook_decode(inputs, settings, parameters, context, *, sheet_selector=None):
    from stratbox.core.formats.spreadsheets.cells import read_workbook_cells_stream
    from stratbox.core.formats.spreadsheets.workbook_input import workbook_profile, workbook_profile_stream
    from stratbox.shared.data.workbook_cells import SelectedWorkbookCells, WorkbookCells
    original = inputs["material"]
    material = evidence_original(original)
    budget = getattr(context, "budget", None)
    progress = command_progress(context)
    assessment = Assessment("complete", qualifications=frozenset({"decoded_physical"}))
    max_cells = parameter(parameters, settings, "max_cells", 5_000_000)
    require_exact = parameter(parameters, settings, "workbook_read_profile", "available") == "exact_source"
    selective = parameter(parameters, settings, "workbook_sheet_scope", "all") == "method"
    if selective and sheet_selector is None:
        raise ExecutionFailure("workbook.read_profile_unsatisfied")
    with open_material(original, context) as stream:
        signature = stream.read(8)
        stream.seek(0)
        if signature.startswith(b"PK"):
            progress.report(phase='workbook_inspect', unit='sheets', completed=0)
            admission = workbook_profile_stream(stream, material.identity.size, budget=budget,
                checkpoint=context.checkpoint)
            if admission.observed_cells is not None and admission.observed_cells > max_cells:
                raise ExecutionFailure("workbook.cell_limit")
            if require_exact and admission.kind not in {"xlsx", "xlsm"}:
                raise ExecutionFailure("workbook.read_profile_unsatisfied")
            if admission.kind in {"xlsx", "xlsm"}:
                value = read_workbook_cells_stream(stream, material.identity, budget=budget,
                    checkpoint=context.checkpoint, _profile=admission, selector=sheet_selector if selective else None,
                    progress=lambda completed, total: progress.report(phase='workbook_read', unit='sheets',
                        completed=completed, total=total))
            else:
                from stratbox.core.formats.spreadsheets.binary_cells import _xlsb_stream
                stream.seek(0)
                progress.report(phase='workbook_read', unit='sheets', completed=0)
                value = WorkbookCells(_xlsb_stream(stream, budget, context.checkpoint), material.identity)
    if not signature.startswith(b"PK"):
        data = bounded_material_bytes(original, context,
            max_bytes=parameter(parameters, settings, "max_materialized_bytes", 32 * 1024**2))
        admission = workbook_profile(data, budget=budget)
        if require_exact:
            raise ExecutionFailure("workbook.read_profile_unsatisfied")
        from stratbox.core.formats.spreadsheets.binary_cells import _xls
        progress.report(phase='workbook_read', unit='sheets', completed=0)
        value = WorkbookCells(_xls(data, budget, context.checkpoint), material.identity)
    if admission.kind in {"xls", "xlsb"}:
        assessment = Assessment("partial", ("Binary decoded values retained; source numeric text and formula expressions are unavailable.",), qualifications=frozenset({"decoded_binary"}))
    if sum(len(sheet.cells) for sheet in value.sheets) > max_cells:
        raise ExecutionFailure("workbook.cell_limit")
    selected = isinstance(value, SelectedWorkbookCells)
    if selected:
        observed = tuple(sheet.name for sheet in value.sheets)
        assessment = Assessment("complete" if observed == value.sheet_inventory else "partial",
            ("Materialized the selected sheets from the admitted workbook.",),
            expected=value.sheet_inventory, observed=observed,
            qualifications=assessment.qualifications)
    attestation = workbook_read_attestation(admission.kind, selected=selected)
    assessment = replace(assessment, qualifications=assessment.qualifications | {
        f"{attestation.revision}.{attestation.format}",
    })
    return {"physical": WorkbookEvidence(material, value, assessment)}
