"""Preserve the CBR industry calculation and all five operands of its LPK/APK chain."""

from datetime import date
from decimal import Decimal
import json
from types import SimpleNamespace

from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
from stratbox.domains.cbr.calculations.industry.actions import REQUIRED, calculate
from stratbox.domains.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection
from stratbox.domains.cbr.methods.tables.corporate_lending.observations import cell_number
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.time.reporting_dates import reporting_date

from ..catalog import CORP

_DEBT = CORP + 'debt_0105a'
_ISSUANCE = CORP + 'issuance_0104a'
INDUSTRY = frozenset((_DEBT, _ISSUANCE))
_CURRENCY = {'rubles': 'rub', 'foreign_currency_and_precious_metals': 'source_fx', 'total': 'total'}
_MEASURE = {'debt': 'debt', 'overdue_debt': 'overdue', 'new_loans': 'issued'}


def _original(source, sink):
    """Use the verified publication geometry, including the reference month of 01_04_A."""
    if source.target == _DEBT:
        from stratbox.domains.cbr.methods.tables.corporate_lending.debt.parser import (
            parse_cbr_0105a_debt_corp_excel_bytes as parse,
        )
    else:
        from stratbox.domains.cbr.methods.tables.corporate_lending.issuance.parser import parse_workbook as parse
    book = read_workbook_cells(source.data(), checkpoint=sink.checkpoint)
    parsed = parse(book.identity, source_name=source.name, selection=IndustrySelection(tuple(sorted(REQUIRED))),
                   checkpoint=sink.checkpoint, decoded=book)
    cells = {sheet.name: {cell.coordinate: cell for cell in sheet.cells} for sheet in book.sheets}
    for row in parsed.df_stream.itertuples(index=False):
        if row.unit != 'million_rubles':
            raise ValueError('Invalid CBR industry unit.')
        coordinate = f'{row.source_column}{row.source_row}'
        # Re-read the exact numeric lexeme just as the domain interpreter does.
        # The stream frame is the geometry authority, not a decimal carrier.
        number, _ = cell_number(cells[row.source_sheet_name].get(coordinate))
        yield {
            'metric': row.industry_code, 'subject': row.region_code, 'subject_label': row.region_name,
            'reporting_date': row.report_date,
            'value': number,
            'evidence_ref': f'{row.source_sheet_name}!{coordinate}',
        }, {'measure': row.measure, 'currency_scope': row.currency_scope}


def _persisted(records, issue, month, flow):
    """Check both the published report date and the effective interval of the values."""
    expected = [month.replace(day=1).isoformat(), month.isoformat()]
    for row, dimensions in records:
        if row['metric'] not in REQUIRED:
            continue
        if (row['subject_namespace'] != 'cbr.published_region' or row['unit'] != 'RUB'
                or row['scale'] == '' or Decimal(row['scale']) != 1_000_000
                or row['perimeter'] != 'CORPORATE_TOTAL'
                or row['measure_kind'] != ('flow' if flow else 'stock')
                or row['period_kind'] != ('interval' if flow else 'as_of')
                or (flow and json.loads(row['period']) != expected)
                or (not flow and row['period'] != issue)
                or row['reference_period'] != (expected[0][:7] if flow else issue)):
            raise ValueError('Incompatible CBR industry records.')
        if row['value_status'] == 'reported':
            row['value'] = Decimal(row['value'])
        elif row['value_status'] in ('missing', 'blank', 'dash', 'withheld') and not row['value']:
            row['value'] = None
        else:
            raise ValueError('Invalid CBR industry record value.')
        yield row, dimensions


def extract_industry(source, sink, records):
    """Feed only complete groups to the original calculation, separately by issue and basis."""
    day = source.day
    if day is None:
        raise ValueError('An industry publication requires its reporting date.')
    month = reporting_date(day, 'next_month_start')
    flow = source.target == _ISSUANCE
    start = sink.months[0]
    if month > sink.months[-1] or month < (start.replace(month=1, day=1) if flow else start):
        return
    issue = day.isoformat()
    rows = _original(source, sink) if records is None else _persisted(records, issue, month, flow)
    groups = {}
    labels = {}
    for row, dims in rows:
        code = row['subject']
        label = row['subject_label']
        measure = _MEASURE.get(dims.get('measure'))
        scope = _CURRENCY.get(dims.get('currency_scope'))
        if (not code or not label or not row['evidence_ref'] or row['reporting_date'] != issue
                or not scope or not measure or (measure == 'issued') != flow
                or labels.setdefault(code, label) != label):
            raise ValueError('Incompatible CBR industry component.')
        metric = f'credit.apk.{measure}.{scope}'
        group = groups.setdefault((code, metric), {})
        if row['metric'] in group:
            raise ValueError('Duplicate CBR industry component.')
        group[row['metric']] = row['value'], row['evidence_ref']
    if not groups:
        raise ValueError('No CBR industry components for APK.')
    operands = []
    origins = {}
    for (code, metric), components in groups.items():
        row_id = sink.row(labels[code], code=code, as_of=day)
        if not row_id:
            continue
        coordinate = ' + '.join(components[key][1] for key in sorted(components))
        if set(components) != REQUIRED or any(value is None for value, _ in components.values()):
            sink.emit(metric, row_id, month, None, coordinate=coordinate, source_date=day,
                      method='apk_missing_operand', status='unavailable')
            continue
        origins[code, metric] = row_id, coordinate
        for industry, (value, ref) in components.items():
            operands.append({'subject': code, 'metric': industry, 'value': value, 'period': month.isoformat(),
                             'dimensions': (('regional_metric', metric),), 'evidence_ref': ref})
    if not operands:
        return
    dataset = SourceDataset(source.target, tuple(operands), issue_id=issue)
    settings = SimpleNamespace(series_id=source.target, kind='industry_issuance' if flow else 'industry_debt')
    context = SimpleNamespace(checkpoint=sink.checkpoint)
    # Request both calculations. AGR cancels in the simplified APK formula,
    # but is required for LPK and must be present in the published source.
    result = calculate({'dataset': dataset}, settings, context)['dataset']
    for row in result.rows:
        if row['metric'] == 'apk':
            metric = dict(row['dimensions'])['regional_metric']
            row_id, coordinate = origins[row['subject'], metric]
            sink.emit(metric, row_id, month, row['value'], coordinate=coordinate, source_date=day,
                      method='industry_apk', status='calculated')
