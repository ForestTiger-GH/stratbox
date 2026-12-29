"""minfin / methods / interpretation / documents."""
from stratbox.shared.errors import StratboxValueError
from datetime import date
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.domains.russia.minfin.common.numbers import quantity
from stratbox.domains.russia.minfin.statistics.documents import anchored_fields
from stratbox.domains.russia.minfin.common.evidence import interpreted_use
from stratbox.domains.russia.minfin.common.evidence import issue_id
from dataclasses import replace


def interpret(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.source_id:
        raise StratboxValueError("minfin.document.source_mismatch")
    tables = replace(tables, issue_id=issue_id(inputs, tables, context, settings.source_id))
    if settings.scope == "reviewed_fields_required":
        fields, anchors = settings.fields, settings.required_text
    else:
        fields, anchors = anchored_fields(tables, settings)
    if not fields or not anchors:
        raise StratboxValueError("minfin.document.reviewed_fields_required")
    text = "\n".join(block.text if block.kind != "table" else "\n".join(" | ".join(row) for row in block.rows)
                     for block in tables.tables)
    if not all(anchor in text for anchor in anchors):
        raise StratboxValueError("minfin.document.layout_unsupported")
    rows, keys = [], set()
    digest = tables.material.identity.sha256 if tables.material else "unretained"
    for field in fields:
        context.checkpoint()
        if min(field.block, field.row, field.column, field.label_column) < 0 or field.scale <= 0:
            raise StratboxValueError("minfin.document.field_invalid")
        day = date.fromisoformat(field.as_of)
        try:
            block = tables.tables[field.block]
            if block.kind != "table":
                raise StratboxValueError("minfin.document.table_geometry_required")
            source_row = block.rows[field.row]
            if " ".join(source_row[field.label_column].split()) != " ".join(field.row_label.split()):
                raise StratboxValueError("minfin.document.row_label_mismatch")
            literal = source_row[field.column]
        except IndexError:
            raise StratboxValueError("minfin.document.layout_unsupported") from None
        if field.measure_kind != "stock":
            raise StratboxValueError("minfin.document.explicit_interval_rules_required")
        key = (field.metric, field.subject, day, field.perimeter)
        if key in keys:
            raise StratboxValueError("minfin.document.duplicate_semantic_grain")
        keys.add(key)
        number, status = quantity(literal, field.unit)
        rows.append({"metric": field.metric, "subject": field.subject, "subject_namespace": (
            "geography" if field.subject == "RU" else "minfin.placement"),
            "period": day.isoformat(), "period_kind": "as_of", "frequency": "as_reported",
            "measure_kind": "ratio" if field.unit == "percent" else field.measure_kind,
            "value_basis": "ratio" if field.unit == "percent" else "stock", "unit": field.unit, "scale": field.scale,
            "perimeter": field.perimeter, "value": number, "value_status": status,
            "raw_token": literal,
            "evidence_ref": f"sha256:{digest}#block={field.block}&row={field.row}&column={field.column}&issue={tables.issue_id}"})
    # A matched grid establishes its bounded extraction only.
    finding = ("minfin.document.reviewed_fields_only" if settings.scope == "reviewed_fields_required"
               else "minfin.document.anchored_grid_only")
    assessment = Assessment("partial", (finding,),
        expected=tuple(field.metric for field in fields), observed=tuple(row["metric"] for row in rows))
    dataset = SourceDataset(settings.source_id, tuple(rows),
        {"grain": ("metric", "subject", "period", "unit", "perimeter"), "scope": settings.scope},
        tables.issue_id, (tables.material.identity,) if tables.material else (), assessment,
        source_uses=interpreted_use(tables, settings.source_id, "minfin.nwf",
            tuple((block.kind, block.ordinal, tuple(len(row) for row in block.rows)) for block in tables.tables),
            (settings, fields, anchors)))
    return {"dataset": dataset, "assessment": assessment}
