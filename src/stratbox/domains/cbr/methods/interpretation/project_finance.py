"""Methods interpretation project_finance."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.context import reference_context
from datetime import date, timedelta
from decimal import Decimal
from stratbox.domains.cbr.common.escrow import CUMULATIVE_BASIS, MONTHLY_BASIS, REVEALED_INDICATORS
from stratbox.domains.cbr.common.provenance import source_use
from stratbox.domains.cbr.common.issues import issue_parameters
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.physical import TableEvidenceSet
from stratbox.shared.data.datasets.models import SourceDataset


def _column_period(column, reporting_date):
    from stratbox.domains.cbr.methods.tables.project_finance.columns import normalize_header_text

    spec = column.spec
    observed = reporting_date.isoformat()
    if spec.code not in REVEALED_INDICATORS:
        return observed, 'as_of', 'as_of', spec.quantity_kind
    if 'за месяц' not in normalize_header_text(column.source_name):
        return observed, 'as_of', CUMULATIVE_BASIS, spec.quantity_kind
    if reporting_date.day != 1:
        raise StratboxValueError('cbr.escrow_source_invalid', context={
            'condition': 'date_invalid', **reference_context(value_ref=observed)})
    end = reporting_date - timedelta(days=1)
    period = end.replace(day=1).isoformat(), end.isoformat()
    return period, 'interval', MONTHLY_BASIS, spec.quantity_kind or 'flow'


def interpret(inputs, settings, context):
    import pandas as pd
    from stratbox.domains.cbr.methods.tables.project_finance.columns import probe_indicator_columns
    from stratbox.domains.cbr.methods.tables.project_finance.parser import decode_cell
    from stratbox.domains.cbr.methods.tables.project_finance.rows import parse_escrow_rows
    tables = inputs["tables"]
    if not isinstance(tables, TableEvidenceSet) or tables.source_id != settings.series_id or tables.material is None:
        raise StratboxValueError("cbr.escrow_table_evidence_required")
    source_identity = tables.material.identity
    parameters = issue_parameters(inputs, context, tables.issue_id)
    observed = str(parameters.get("as_of") or parameters.get("issue_id") or tables.issue_id)
    try:
        reporting_date = date.fromisoformat(observed)
    except ValueError as error:
        raise StratboxValueError('cbr.escrow_source_invalid', context={
            'condition': 'date_invalid', **reference_context(value_ref=observed)}) from error
    output, findings, unmapped = [], set(), set()
    for table in tables.tables:
        columns, unknown = probe_indicator_columns(table.headers, allow_unknown=True)
        unmapped.update(str(label) for _, label in unknown)
        findings.update("cbr.escrow.unmapped_header:" + str(label) for _, label in unknown)
        data = pd.DataFrame(table.rows, dtype=object)
        readings = tuple((column, *_column_period(column, reporting_date)) for column in columns)
        for region in parse_escrow_rows(data):
            context.checkpoint()
            for column, period, period_kind, period_basis, measure_kind in readings:
                token, kind, status, number = decode_cell(data.iat[region.source_row_index, column.source_index])
                if status == "unparsed" or status == "formula_unresolved":
                    findings.add("cbr.escrow.unparsed_cell")
                mapped_status = "reported" if number is not None else "dash" if status == "marker" else "blank" if status == "blank" else "missing"
                spec = column.spec
                output.append({"metric": spec.code, "subject": region.entity_name,
                    "subject_order": region.display_order,
                    "subject_namespace": "cbr.published_territory", "period": period, "period_kind": period_kind,
                    "reporting_date": observed, "unit": spec.unit, "scale": Decimal(spec.scale),
                    "measure_kind": measure_kind,
                    "perimeter": "national" if region.row_kind == "rf_total" else "published_territory",
                    "value": number, "value_status": mapped_status, "raw_token": token,
                    "dimensions": (("row_kind", region.row_kind),
                        ("federal_district", region.federal_district_name or ""),
                        ("source_period_basis", period_basis)),
                    "evidence_ref": f"sha256:{source_identity.sha256}#{table.name}!row={table.header_row + region.source_row_index + 2}&column={column.source_index + 1}"})
    if not output:
        raise StratboxValueError("cbr.escrow_no_observations")
    assessment = Assessment("partial" if findings else "complete", tuple(sorted(findings)))
    dataset = SourceDataset(settings.series_id, tuple(output), {"source": "escrow", "unmapped_headers": tuple(sorted(unmapped))}, observed,
        (source_identity,), assessment, source_uses=(source_use(settings.series_id, observed, source_identity),))
    return {"dataset": dataset, "assessment": assessment}
