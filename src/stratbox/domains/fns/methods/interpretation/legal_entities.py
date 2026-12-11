"""fns / methods / interpretation / legal entities."""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from decimal import Decimal
from io import StringIO
import csv
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.archives import ArchiveInventory
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.domains.fns.common.mappings import mapping
from stratbox.domains.fns.common.legal_numbers import code
from stratbox.domains.fns.methods.tables.legal_rows import HistoryError, _geography, _header_row, project_book
from stratbox.domains.fns.common.dates import parse_day
from stratbox.domains.fns.common.evidence import interpreted_use
from stratbox.domains.fns.common.workbooks import CellBook


def interpret(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.source_id or len(tables.tables) != 1:
        raise StratboxValueError("fns.1yur.source_mismatch")
    issue = inputs.get("issue") or tables.issue_id or getattr(context, "parameters", {}).get("as_of")
    if isinstance(issue, Mapping):
        if issue.get("source_id", settings.source_id) != settings.source_id:
            raise StratboxValueError("fns.1yur.issue_source_mismatch")
        issue = issue.get("as_of", issue.get("issue_id"))
    elif issue is not None and hasattr(issue, "issue_id"):
        if getattr(issue, "source_id", settings.source_id) != settings.source_id:
            raise StratboxValueError("fns.1yur.issue_source_mismatch")
        issue = issue.issue_id
    day = parse_day(issue)
    if day.day != 1:
        raise StratboxValueError("fns.1yur.reporting_date_invalid")
    book = CellBook(tables.tables[0])
    raw, facts = project_book(book, day, checkpoint=context.checkpoint)
    source_rows = tuple(csv.reader(StringIO(raw.decode("utf-8"))))
    header = source_rows[0]
    lookups = {}
    for field in header[2:]:
        indicator, kind = field.split("_", 1)
        sheet = book.sheet_by_name(kind)
        number_row = _header_row(sheet)
        columns = [column for column in range(2, sheet.ncols)
            if code(sheet.cell_value(number_row, column), 2) == indicator[1:]]
        if len(columns) != 1:
            raise HistoryError('fns.source.source_indicator_column_ambiguous')
        geography = {}
        for row in range(number_row + 1, sheet.nrows):
            geo = _geography(sheet, row)
            if geo is not None:
                if geo in geography:
                    raise HistoryError('fns.source.source_geography_duplicate')
                geography[geo] = row
        lookups[field] = sheet, columns[0], geography
    material_id = tables.material.identity.sha256 if tables.material else "unretained"
    observations = []
    for values in source_rows[1:]:
        region, label = values[:2]
        perimeter = "published_territory" if region else (
            "published_national" if label.strip().casefold() == "российская федерация" else "published_district")
        for field, literal in zip(header[2:], values[2:]):
            sheet, column, geography = lookups[field]
            row = geography[(region, label)]
            cell = sheet.cell(row, column)
            if cell is None:
                raise HistoryError('fns.source.source_selected_cell_missing')
            indicator, kind = field.split("_", 1)
            observations.append({"metric": field, "subject": region + ":" + label if region else label,
                "subject_namespace": "fns.1yur.geography", "region_code": region,
                "published_label": label, "source_indicator": indicator, "source_legal_kind": kind,
                "period": day.isoformat(), "period_kind": "as_of", "frequency": "monthly",
                "measure_kind": "count", "unit": "count", "scale": Decimal(1),
                "perimeter": perimeter, "value": int(literal), "value_status": "reported",
                "raw_token": cell.raw_token,
                "evidence_ref": f"sha256:{material_id}#member={tables.metadata.get('member','main')}&sheet={kind}&cell={cell.coordinate}"})
    findings = list(tables.assessment.findings)
    for name in ("national_territorial_differences", "overlapping_territory_codes", "excluded_incomplete_kind_sheets", "excluded_source_non_entity_sheets", "orientation_disagreements_count"):
        if facts.get(name):
            findings.append("fns.1yur." + name)
    findings.append("fns.1yur.reviewed_part_i_fields_only")
    assessment = Assessment("partial", tuple(findings),
        expected=tuple(header[2:]), observed=tuple(header[2:]))
    inventory = tables.metadata.get('inventory')
    archive = ({'archive_identity': inventory.parent_identity.sha256, 'archive_coverage': inventory.coverage}
        if isinstance(inventory, ArchiveInventory) else {})
    lineage = (tables.material.identity,) if tables.material else ()
    if archive:
        lineage = (*lineage, inventory.parent_identity)
    dataset = SourceDataset(settings.source_id, tuple(observations),
        {"grain": ("subject", "metric", "period", "perimeter"),
         "coverage": facts, "source_fields": tuple(header[2:]), "scope": "reviewed_part_i", **archive},
        day.isoformat(), lineage, assessment,
        source_uses=interpreted_use(tables, settings.source_id, day.isoformat(),
            tuple((sheet.name, sheet.rows, sheet.columns) for sheet in tables.tables[0].sheets),
            (settings, tuple((field, mapping(day, field)) for field in header[2:]))))
    return {"dataset": dataset, "assessment": assessment}
