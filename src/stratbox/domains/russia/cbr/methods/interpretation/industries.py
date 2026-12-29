"""Methods interpretation industries."""
from stratbox.shared.errors import StratboxValueError
from datetime import date
from dataclasses import replace
from decimal import Decimal
from stratbox.domains.russia.cbr.common.provenance import source_use
from stratbox.domains.russia.cbr.common.issues import issue_parameters
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.physical import TableEvidenceSet


def _currency_checks(rows):
    """Retain exact exceptions without duplicating complete, matching groups."""
    from stratbox.domains.russia.cbr.common.industry_formulas import CURRENCY, currency_residual
    by_role = {}
    for row in rows:
        dims = dict(row['dimensions'])
        point = row['subject'], row['metric'], dims['measure']
        group = by_role.setdefault(point, {})
        scope = dims['currency_scope']
        if scope in group:
            raise StratboxValueError('cbr.industry_table_evidence_required')
        group[scope] = row
    warnings = 0
    for group in by_role.values():
        if len(group) != 3 or any(row['value'] is None for row in group.values()):
            continue
        evidence = tuple((group[scope]['value'], group[scope]['evidence_ref']) for scope in CURRENCY)
        residual = currency_residual(value for value, _ in evidence)
        if residual:
            warnings += int(residual.copy_abs() > 1)
            for row in group.values():
                row['annotations'] = {'currency': (residual, evidence)}
    return warnings


def interpret(inputs, settings, context):
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.series_id or tables.material is None:
        raise StratboxValueError("cbr.industry_table_evidence_required")
    parameters = issue_parameters(inputs, context, tables.issue_id)
    return interpreted(tables.tables[0], tables.material, settings, parameters, context.checkpoint)


def interpreted(workbook, material, settings, parameters, checkpoint):
    """Common verified workbook boundary for table actions and in-memory domain consumers."""
    source_identity = material.identity
    source_name = str(parameters.get("source_name") or material.metadata.get("filename")
        or material.metadata.get("name") or "")
    if not source_name:
        raise StratboxValueError("cbr.industry_source_name_required")
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection
    fields = parameters.get('fields')
    selection = IndustrySelection(None if fields is None else tuple(fields))
    if settings.kind == "industry_debt":
        from stratbox.domains.russia.cbr.methods.tables.corporate_lending.debt.parser import parse_cbr_0105a_debt_corp_excel_bytes
        parsed = parse_cbr_0105a_debt_corp_excel_bytes(source_identity, source_name=source_name,
            decoded=workbook, selection=selection, checkpoint=checkpoint)
    else:
        from stratbox.domains.russia.cbr.methods.tables.corporate_lending.issuance.parser import parse_workbook
        parsed = parse_workbook(source_identity, source_name=source_name,
            decoded=workbook, selection=selection, checkpoint=checkpoint)
    if parameters.get("issue_id") not in {None, "", parsed.report_date}:
        raise StratboxValueError("cbr.industry_issue_date_mismatch")
    frame = parsed.df_stream
    from stratbox.domains.russia.cbr.common.contracts import SourceContentEvidence
    from stratbox.shared.data.tables import table_identity
    from stratbox.shared.evidence import UsedInputReceipt
    seal = SourceContentEvidence(table_identity((("stream", frame),)), (
        UsedInputReceipt("source_workbook", source_identity, material.media_type,
            "inline" if hasattr(material, "data") else "reference_only", settings.series_id),))
    parsed = replace(parsed, evidence=seal)
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.observations import cell_number
    # The parser still validates the complete publication. Bound the exact-token
    # lookup to the columns that actually enter the requested statistical table.
    selected_columns = set(zip(frame["source_sheet_name"], frame["source_column"]))
    cells = {}
    for sheet in workbook.sheets:
        columns = {column for name, column in selected_columns if name == sheet.name}
        cells[sheet.name] = {cell.coordinate: cell for cell in sheet.cells
                             if cell.coordinate.rstrip('0123456789') in columns}
    rows = []
    # Bound temporary dictionaries while preserving pandas scalar conversion.
    sources = (source for start in range(0, len(frame), 1024)
               for source in frame.iloc[start:start + 1024].to_dict("records"))
    for source in sources:
        checkpoint()
        coordinate = str(source["source_column"]) + str(source["source_row"])
        cell = cells[str(source["source_sheet_name"])].get(coordinate)
        value, status = cell_number(cell)
        token = cell.raw_token if cell is not None else None
        if token is None and cell is not None and cell.value is not None:
            token = str(cell.value)
        parent = source.get("federal_district_name")
        parent = "" if parent is None or parent != parent else str(parent)
        point = str(source["report_date"])
        if settings.kind == "industry_issuance":
            import calendar
            year, month = map(int, str(source["reference_period"]).split("-"))
            period = (date(year, month, 1).isoformat(), date(year, month, calendar.monthrange(year, month)[1]).isoformat())
        else:
            period = point
        rows.append({"metric": str(source.get("industry_code")), "subject": str(source.get("region_code")),
            "source_sheet_title": str(source["source_sheet_title"]),
            "industry_source_name": str(source["industry_source_name"]),
            "region_source_name": str(source["region_source_name"]),
            "subject_label": str(source.get("region_name")), "subject_order": int(source.get("region_order")),
            "subject_kind": str(source.get("region_kind")), "subject_parent": parent,
            "metric_label": str(source.get("industry_name_ru")), "metric_order": int(source.get("industry_order")),
            "reporting_date": point, "reference_period": str(source.get("reference_period") or point),
            "subject_namespace": "cbr.published_region", "period": period,
            "period_kind": "interval" if isinstance(period, tuple) else "as_of",
            "measure_kind": "flow" if settings.kind == "industry_issuance" else "stock",
            "unit": "RUB", "scale": Decimal(1000000), "perimeter": "CORPORATE_TOTAL",
            "value": Decimal(str(value)) if value is not None else None,
            "value_status": "reported" if value is not None else "blank" if status == "blank" else "dash" if status == "marker" else "missing",
            "raw_token": token,
            "dimensions": (("measure", str(source.get("measure"))), ("currency_scope", str(source.get("currency_scope")))),
            "evidence_ref": f"sha256:{source_identity.sha256}#{source['source_sheet_name']}!{coordinate}"})
    diagnostics = getattr(parsed, "validation_issues", ())
    findings = {str(getattr(item, 'code', item)) for item in diagnostics}
    warnings = _currency_checks(rows)
    if warnings:
        findings.add('currency_components_do_not_match_total')
    findings = tuple(sorted(findings))
    assessment = Assessment("partial" if findings else "complete", findings)
    # The history contract retains layout per release, excluding byte identities
    # and physical captions from the shared semantic signature across dates.
    layout = {"filename": source_name, "source_size": source_identity.size,
              "source_sha256": source_identity.sha256, "stream_sha256": seal.output.sha256,
              "sheet_names": tuple(sheet.name for sheet in workbook.sheets if sheet.visibility == 'visible'),
              "currency_warnings_in_selection": warnings}
    semantics = {"source": settings.kind, "release_schema": "cbr.industry.v1", "layout": layout,
                 "industry_selection": selection.industry_codes,
                 "source_validation_scope": parsed.source_validation_scope}
    dataset = SourceDataset(settings.series_id, tuple(rows), semantics, parsed.report_date,
        (source_identity,), assessment, native=parsed, source_uses=(source_use(settings.series_id, parsed.report_date, source_identity),))
    return {"dataset": dataset, "assessment": assessment}
