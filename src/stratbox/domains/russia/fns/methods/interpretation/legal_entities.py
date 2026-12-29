"""fns / methods / interpretation / legal entities."""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from decimal import Decimal
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.archives import ArchiveInventory
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.domains.russia.fns.common.mappings import mapping
from stratbox.domains.russia.fns.common.selection import native_roles, selection
from stratbox.domains.russia.fns.methods.tables.legal_rows import project_book
from stratbox.domains.russia.fns.common.dates import parse_day
from stratbox.domains.russia.fns.common.evidence import interpreted_use
from stratbox.domains.russia.fns.common.workbooks import CellBook


def interpret(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.source_id or len(tables.tables) != 1:
        raise StratboxValueError("fns.1yur.source_mismatch")
    parameters = getattr(context, 'parameters', {})
    issue = inputs.get("issue") or tables.issue_id or parameters.get("as_of") or parameters.get("issue_id")
    declared = None
    if isinstance(issue, Mapping):
        if issue.get("source_id", settings.source_id) != settings.source_id:
            raise StratboxValueError("fns.1yur.issue_source_mismatch")
        declared = issue.get("issue_id")
        issue = issue.get("as_of") or declared
    elif issue is not None and hasattr(issue, "issue_id"):
        if getattr(issue, "source_id", settings.source_id) != settings.source_id:
            raise StratboxValueError("fns.1yur.issue_source_mismatch")
        issue = issue.issue_id
    day = parse_day(issue)
    if day.day != 1 or any(parse_day(item) != day for item in
            (declared, tables.issue_id, parameters.get('as_of'), parameters.get('issue_id')) if item):
        raise StratboxValueError("fns.1yur.reporting_date_invalid")
    fields, scope = selection(parameters, tables.metadata)
    roles = native_roles(settings.source_id, fields, scope, day)
    if scope and set(scope.controls) - {'country', 'orientation', 'partition'}:
        raise StratboxValueError('statistics.invalid_selection')
    book = CellBook(tables.tables[0])
    counts, facts = project_book(book, day, checkpoint=context.checkpoint, fields=roles)
    controls = facts.pop('controls')
    material_id = tables.material.identity.sha256 if tables.material else "unretained"
    member = tables.metadata.get('member', 'main')
    base = f"sha256:{material_id}#member={member}"
    observations, supplemental = [], []
    selected = set(facts['selected_fields'])
    disputed = set(facts['disputed'])
    for item in counts:
        region, label, field = item.region, item.label, item.field
        perimeter = "published_territory" if region else (
            "published_national" if label.strip().casefold() == "российская федерация" else "published_district")
        indicator, kind = field.split("_", 1)
        subject = region + ":" + label if region else label
        row = {"metric": field, "subject": subject,
            "subject_namespace": "fns.1yur.geography", "region_code": region,
            "published_label": label, "source_indicator": indicator, "source_legal_kind": kind,
            "source_row": item.row, "source_column": item.column, "source_caption": item.caption,
            "period": day.isoformat(), "period_kind": "as_of", "frequency": "monthly",
            "measure_kind": "count", "unit": "count", "scale": Decimal(1),
            "perimeter": perimeter, "value": item.value, "value_status": "reported",
            "control_status": "disputed" if (subject, field) in disputed else "observed",
            "raw_token": item.token, "evidence_ref": f"{base}&sheet={kind}&cell={item.coordinate}"}
        (observations if field in selected else supplemental).append(row)
    observed = {row['metric'] for row in observations}
    actual_fields = tuple(field for field in facts['source_fields'] if field in observed)
    gaps = [{**gap, 'evidence_ref': f"{base}&sheet={gap['field'].split('_')[1]}&cell={gap['coordinate']}"}
            for gap in facts.pop('gaps')]
    for field in sorted(selected - set(facts['source_fields'])):
        kind = field.split('_')[1]
        gaps.append({'field': field, 'subject': '', 'raw_token': None,
                     'evidence_ref': f'{base}&sheet={kind}', 'status': 'unavailable'})
    findings = list(tables.assessment.findings)
    for name in ('national_territorial_differences', 'overlapping_territory_codes',
                 'excluded_incomplete_kind_sheets', 'excluded_source_non_entity_sheets',
                 'orientation_disagreements_count'):
        if facts.get(name):
            findings.append('fns.1yur.' + name)
    if not facts['layout_reviewed']:
        findings.append('fns.1yur.future_layout_candidate_only')
    if any(item['code'] == 'partition' and item['status'] == 'conflict' for item in controls):
        findings.append('fns.1yur.partition_conflict')
    if gaps:
        findings.append('fns.1yur.selection_gaps')
    findings.append("fns.1yur.reviewed_part_i_fields_only")
    # Keep selected publication scope independent of omitted parts and quality restrictions.
    facts['selected_complete'] = selected == observed and not any(g['field'] in selected for g in gaps)
    assessment = Assessment("partial", tuple(findings), expected=facts['selected_fields'],
                            observed=actual_fields)
    inventory = tables.metadata.get('inventory')
    archive = ({'archive_identity': inventory.parent_identity.sha256, 'archive_coverage': inventory.coverage}
        if isinstance(inventory, ArchiveInventory) else {})
    lineage = (tables.material.identity,) if tables.material else ()
    if archive:
        lineage = (*lineage, inventory.parent_identity)
    dataset = SourceDataset(settings.source_id, tuple(observations),
        {"release_schema": "fns.1yur.part-i.v1", "grain": ("subject", "metric", "period", "perimeter"),
         "layout": facts['layout'], "coverage": facts, "source_fields": actual_fields,
         "selected_fields": facts['selected_fields'], "control_fields": facts['control_fields'],
         "controls": controls, "control_rows": tuple(supplemental), "gaps": tuple(gaps),
         "scope": "reviewed_part_i", **archive},
        day.isoformat(), lineage, assessment,
        source_uses=interpreted_use(tables, settings.source_id, day.isoformat(),
            (facts['layout'], facts['field_anchors']),
            (settings, tuple((field, mapping(day, field)) for field in actual_fields))))
    return {"dataset": dataset, "assessment": assessment}
