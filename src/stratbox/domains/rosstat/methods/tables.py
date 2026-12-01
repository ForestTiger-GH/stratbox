"""Reviewed Rosstat table procedures over supplied physical evidence only."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from dataclasses import dataclass, replace

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import IntegratedDataset, SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet, WorkbookEvidence
from stratbox.domains.rosstat.methods.types import TableRules, Kep2Settings, bind_workbook, as_dataset


def extract(inputs, settings: TableRules, context):
    physical = inputs.get("physical", inputs.get("workbook"))
    if not isinstance(physical, WorkbookEvidence):
        raise StratboxTypeError("rosstat.workbook_evidence_required")
    if physical.workbook.identity != physical.material.identity:
        raise StratboxValueError("rosstat.physical_material_identity_conflict")
    source = physical.material.source_id
    if source not in {None, settings.source_id, settings.publication_id}:
        raise StratboxValueError("rosstat.source_context_conflict")
    context.checkpoint()
    issue = str(context.parameters.get("issue_id", physical.material.metadata.get("issue_id", "")))
    tables = TableEvidenceSet((physical,), physical.material, settings.source_id, issue,
        physical.assessment, {"publication_id": settings.publication_id, "table_kind": settings.kind})
    return {"tables": tables, "coverage": physical.assessment}


def interpret(inputs, settings: TableRules, context):
    workbook = bind_workbook(inputs["tables"], settings, context.parameters)
    context.checkpoint()
    if settings.kind == "kep2":
        from stratbox.domains.rosstat.methods.kep2 import extract_kep2
        table = extract_kep2(Kep2Settings(workbook,
            str(context.parameters.get("duplicate_year_policy", settings.duplicate_year_policy)),
            tuple(context.parameters.get("required_indicators", settings.required_indicators))),
            checkpoint=context.checkpoint)
    elif settings.kind == "population":
        from stratbox.domains.rosstat.methods.editions import extract_population
        table = extract_population(workbook, selected_rows=tuple(context.parameters.get("selected_rows", settings.selected_rows)),
            checkpoint=context.checkpoint)
    elif settings.kind == "regional_industry":
        from stratbox.domains.rosstat.methods.editions import extract_regional_industrial_indices
        table = extract_regional_industrial_indices(workbook,
            selected_rows=tuple(context.parameters.get("selected_rows", settings.selected_rows)),
            selected_years=tuple(context.parameters.get("selected_years", settings.selected_years)), checkpoint=context.checkpoint)
    else:
        raise StratboxValueError("rosstat.reviewed_table_rules_missing")
    context.checkpoint()
    dataset = as_dataset(table, source_id=settings.source_id)
    return {"dataset": dataset, "assessment": dataset.assessment}


def validate(inputs, settings, context):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != settings.source_id:
        raise StratboxValueError("rosstat.dataset_source_conflict")
    seen = set()
    for row in dataset.rows:
        context.checkpoint()
        key = (row["metric"], row["subject_namespace"], row["subject"], row["period"],
            row["frequency"], row["perimeter"], tuple(row.get("dimensions", ())))
        if key in seen:
            raise StratboxValueError("rosstat.duplicate_semantic_key")
        seen.add(key)
        if row["measure_kind"] == "index" and row["unit"] != "percent":
            raise StratboxValueError("rosstat.index_unit_invalid")
        if row["value_status"] == "unparsed" or row["unit"] is None:
            raise StratboxValueError("rosstat.unresolved_semantics")
        if settings.kind == "population" and (row["period_kind"] != "as_of" or row["unit"] != "person"):
            raise StratboxValueError("rosstat.population_stock_semantics_required")
    from stratbox.domains.lifecycle import certify_observed_rows
    dataset = certify_observed_rows(dataset, settings, context, producer=__name__ + ':validate')
    return {"dataset": dataset, "assessment": dataset.assessment}


def align(inputs, settings, context):
    dataset = inputs["dataset"]
    if not isinstance(dataset, SourceDataset) or dataset.source_id != settings.source_id:
        raise StratboxValueError("rosstat.dataset_source_conflict")
    # Source-native addressing is explicit. No TERSON-MO/OKTMO equivalence is
    # implied by placing the observations in a shared queryable dataset.
    if context.parameters.get("require_canonical_geography") and any(
            row.get("subject_namespace", "").startswith("rosstat.") for row in dataset.rows):
        raise StratboxValueError("rosstat.reviewed_geography_crosswalk_required")
    assessment = replace(dataset.assessment,
        qualifications=dataset.assessment.qualifications | {"source_native_addressing"})
    result = IntegratedDataset(dataset.source_id, dataset.rows,
        {**dataset.semantics, "geography_mode": "source_native"}, dataset.issue_id,
        dataset.lineage, assessment, dataset.native, source_uses=dataset.source_uses)
    return {"dataset": result, "assessment": assessment}
