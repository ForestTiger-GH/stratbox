"""Adapt reviewed native pilot observations to the regional product grain."""

from decimal import Decimal
from types import SimpleNamespace

from stratbox.actions.products.regional_mart.contracts import XLSX
from stratbox.actions.products.regional_mart.pilot.profile import SHEETS
from stratbox.core.formats.json import json_decode
from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
from stratbox.domains.cbr.series.project_finance.escrow import ESCROW_TABLE
from stratbox.domains.cbr.series.service_network.territorial_offices import TERRITORIAL_OFFICES_TABLE
from stratbox.domains.cbr.methods.interpretation.project_finance import interpret as interpret_escrow
from stratbox.domains.cbr.methods.tables.project_finance.extraction import extract as extract_escrow
from stratbox.domains.cbr.methods.tables.service_network.territorial_offices.observations import territorial_observations
from stratbox.domains.cbr.methods.tables.service_network.territorial_offices.representation import validate_csv
from stratbox.domains.fns.common.semantics import SME_RULES
from stratbox.domains.fns.methods.interpretation.sme import interpret_counters
from stratbox.domains.fns.methods.tables.sme import select_records
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import WorkbookEvidence
from stratbox.shared.reference.geography.names import normalize_region_label

COUNTRY = 'iso3166-1-alpha2:RU'


def _escrow(asset, data, context):
    source_date = asset.source_date.isoformat()
    scoped = SimpleNamespace(parameters={'issue_id': source_date}, checkpoint=context.checkpoint)
    material = Material(data, XLSX, asset.series_id, metadata={'issue_id': source_date})
    physical = WorkbookEvidence(material, read_workbook_cells(data, budget=context.budget,
                                                               checkpoint=context.checkpoint))
    tables = extract_escrow({'physical': physical}, ESCROW_TABLE, scoped)['tables']
    native = interpret_escrow({'tables': tables}, ESCROW_TABLE, scoped)['dataset']
    for row in native.rows:
        if (row['metric'] == 'escrow_balance_mln_rub' and dict(row['dimensions']).get('row_kind') == 'rf_total'
                and row['period'] == source_date and row['unit'] == 'RUB' and row['scale'] == Decimal(1_000_000)):
            yield row['value'], row['raw_token'], row['value_status'], row['evidence_ref']


def _sme(asset, data, context):
    source_date = asset.source_date.isoformat()
    material = Material(data, 'application/json', asset.series_id, metadata={'issue_id': source_date})
    physical = json_decode({'material': material}, {}, {}, context)['physical']
    tables = select_records({'physical': physical}, SME_RULES, context)['tables']
    native = interpret_counters({'tables': tables, 'issue': source_date}, SME_RULES, context)['dataset']
    for row in native.rows:
        if row['geographic_level'] == 2 and row['metric'] == 'cnt_total':
            yield row['value'], row['raw_token'], row['value_status'], row['evidence_ref']


def _offices_workbook(asset, data, context):
    """Use the territorial series' workbook parser, including its date and geometry checks."""
    from stratbox.domains.cbr.methods.tables.service_network.extraction import extract
    settings = TERRITORIAL_OFFICES_TABLE
    scoped = SimpleNamespace(parameters={'issue_id': asset.source_date.isoformat()},
                             checkpoint=context.checkpoint)
    material = Material(data, XLSX, asset.series_id)
    physical = WorkbookEvidence(material, read_workbook_cells(data, budget=context.budget,
                                                              checkpoint=context.checkpoint))
    tables = extract({'physical': physical}, settings, scoped)['tables']
    yield from _offices(asset, tables.metadata['csv'], context)


def _offices(asset, data, context):
    validate_csv(data)
    observations, _ = territorial_observations(data, asset.source_date)
    for item in observations or ():
        context.checkpoint()
        if (item.metric.id == 'всего' and item.perimeter == 'national'
                and normalize_region_label(item.subject.id) == normalize_region_label('Российская Федерация')):
            yield item.value, item.raw_token, item.value_status, item.evidence_ref


_ROUTES = {
    (SHEETS[0].series_id, 'xlsx', 'cbr-escrow-xlsx-v1'): _escrow,
    (SHEETS[1].series_id, 'json', 'fns-sme-json-v1'): _sme,
    (SHEETS[2].series_id, 'xlsx', 'cbr-territorial-offices-xlsx-v1'): _offices_workbook,
    (SHEETS[2].series_id, 'csv', 'cbr-territorial-offices-csv-v1'): _offices,
}


def native_rows(asset, data, geography, context):
    route = _ROUTES.get((asset.series_id, asset.format, asset.schema_id))
    if route is None or asset.perimeter_id != 'source-declared':
        raise ValueError(f'Unsupported native representation of {asset.series_id}: {asset.relative_path}.')
    for value, raw, status, coordinate in route(asset, data, context):
        if COUNTRY in geography:
            yield COUNTRY, {
                'value': value, 'raw': str(raw) if raw is not None else '',
                'status': 'observed' if status == 'reported' else 'suppressed' if status == 'dash' else 'unavailable',
                'source_coordinate': coordinate,
            }
