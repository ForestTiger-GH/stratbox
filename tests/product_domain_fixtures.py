"""Controlled publisher-shaped inputs admitted through actual domain Actions.

These fixtures establish execution and selected-scope behavior. They make no
claim about live publisher completeness, freshness, or an entire source universe.
"""
from dataclasses import replace
from datetime import date, datetime, timezone
from hashlib import sha256
from importlib.resources import files
from io import BytesIO, StringIO
import csv

from openpyxl import Workbook

from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.identity import ByteIdentity
from stratbox.core.network.contracts import HttpResponse, HttpStreamResponse


class FixtureHTTP:
    """Finite local transport observations; no real publisher request is sent."""
    def __init__(self):
        self.payloads = {}

    def exchange_into(self, request, sink, *, cancelled):
        data, media_type = self.payloads[request.url]
        sink.write(data)
        response = HttpResponse(200, b'', {'Content-Type': media_type}, datetime.now(timezone.utc),
            'https://fixture.invalid/', target_sha256=sha256(request.url.encode()).hexdigest(),
            wire_size=len(data))
        return HttpStreamResponse(response, ByteIdentity.of(data))

    def exchange(self, request, *, cancelled=None):
        data, media_type = self.payloads[request.url]
        return HttpResponse(200, data, {'Content-Type': media_type}, datetime.now(timezone.utc),
            'https://fixture.invalid/', target_sha256=sha256(request.url.encode()).hexdigest(),
            wire_size=len(data))


BASELINE_PRODUCT_PROFILES = (
    ('cbr.escrow.history', 'cbr.escrow.history', 'xlsx'),
    ('cbr.forms.workbook', 'cbr.forms.workbook', 'xlsx'),
    ('cbr.industries.workbook', 'cbr.industries.workbook', 'xlsx'),
    ('cbr.industries.issue_workbook', 'cbr.industries.issue_workbook', 'xlsx'),
    ('cbr.offices.table', 'cbr.offices.table', 'xlsx'),
    ('cbr.statistics.table', 'cbr.statistics.table', 'xlsx'),
    ('cbr.sors.workbook', 'cbr.sors.workbook', 'xlsx'),
    ('fns.sme.regional', 'fns.sme.regional', 'csv'),
    ('fns.1yur.regional', 'fns.1yur.regional', 'csv'),
    ('minfin.budget.overview', 'minfin.budget.overview', 'csv'),
    ('minfin.nwf.overview', 'minfin.nwf.overview', 'csv'),
    ('rosstat.kep2.monthly', 'rosstat.kep2.monthly', 'csv'),
    ('rosstat.kep2.monthly.xlsx', 'rosstat.kep2.monthly', 'xlsx'),
)


def workbook(rows, *, sheet='Selected publication'):
    book = Workbook()
    book.active.title = sheet
    for row in rows:
        book.active.append(row)
    stream = BytesIO()
    book.save(stream)
    book.close()
    return stream.getvalue()


def extract(box, source, data, issue, *, action='operation.series.extract_workbook',
            parameters=None, media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'):
    parameters = dict(parameters or {})
    url = 'https://fixture.invalid/' + source + '/' + issue
    box.providers['http'].payloads[url] = data, media_type
    from stratbox.shared.data.materials.attribution import SourceClaim
    claim = SourceClaim(source, issue, 'main', 'asserted')
    from stratbox.actions.model import Call, GraphBody, InputRef, OperationDefinition, OutputRef, PortContract
    # Transport carriers deliberately retain no canonical request/evidence body.
    # One ordinary graph keeps their exact accepted acquisition edge through the
    # domain decoder while the final scientific value remains durably readable.
    operation = OperationDefinition('operation.test.product.extract',
        inputs={'locator': PortContract('locator'), 'claim': PortContract('claim', SourceClaim),
                'issue': PortContract('issue')},
        outputs={'dataset': box.catalog.get(action).outputs['dataset']},
        body=GraphBody((Call('request', 'command.request.prepare', {'locator': InputRef('locator')},
                            target=None),
                       Call('fetch', 'command.material.fetch', {'request': OutputRef('request', 'request')},
                            {'placement': 'buffered'}, target=None),
                       Call('inspect', 'command.material.inspect', {'material': OutputRef('fetch', 'material')},
                            target=None),
                       Call('identify', 'command.material.identify',
                            {'material': OutputRef('fetch', 'material'), 'claim': InputRef('claim'),
                             'request': OutputRef('fetch', 'request'), 'evidence': OutputRef('fetch', 'evidence'),
                             'inspection': OutputRef('inspect', 'inspection')}, target=None),
                       Call('extract', action, {'material': OutputRef('identify', 'material'),
                            'issue': InputRef('issue')}, parameters)),
                       {'dataset': OutputRef('extract', 'dataset')}))
    result = box.invoke(operation, target=source, inputs={'locator': url, 'claim': claim, 'issue': issue})
    assert result.outcome == 'succeeded', result.diagnostics
    assert result.output('dataset').rows
    return result


def calculate(box, target, result):
    calculated = box.invoke('command.calculate.formula', target=target,
        inputs={'dataset': box.evidence.bind(result.accepted_use('dataset'))})
    assert calculated.outcome == 'succeeded', calculated.diagnostics
    return calculated


def domain_content(box, product_id):
    """Return exact accepted dataset outputs, keyed by authored member role."""
    if product_id == 'cbr.escrow.history':
        from stratbox.domains.russia.cbr.common.escrow import ESCROW_INDICATOR_SPECS
        source = 'cbr.project_finance.escrow'
        values = tuple('7.25' if spec.value_kind == 'percent' else '12.25'
            for spec in ESCROW_INDICATOR_SPECS)
        data = workbook((('No.', 'Субъект Российской Федерации (федеральный округ)',
            *(spec.canonical_name for spec in ESCROW_INDICATOR_SPECS)),
            ('Центральный ФО', None, *values), (1, 'Example region', *values),
            ('Итого', None, *values)), sheet='Regions')
        result = extract(box, source, data, '2026-06-01')
    elif product_id == 'cbr.forms.workbook':
        from tests.unit.macrobanks.cbr_forms.support import character_dbf
        text = files('stratbox.domains.russia.cbr.calculations.reporting_forms.models').joinpath('form802.csv').read_text()
        codes = tuple(dict.fromkeys(row['source_code'] for row in csv.DictReader(StringIO(text))
            if row['source_code'] and row['source_code'] != '*'))
        data = character_dbf(('REGN_GKO', 'STR', 'VSEGO'),
            tuple(('1000', code, '100.0000') for code in codes))
        source = extract(box, 'cbr.reporting_forms.f802', data, '2026-04-01',
            action='operation.series.extract_structured', parameters={'format': 'dbf'},
            media_type='application/x-dbf')
        result = calculate(box, 'cbr.forms.f802.model', source)
    elif product_id == 'cbr.industries.workbook':
        from tests.unit.macrobanks.test_cbr_industries_0105a_debt_corp import _workbook_bytes
        data = _workbook_bytes(report_date='01.02.2019', kemerovo_name='Кемеровская область')
        result = extract(box, 'cbr.corporate_lending.debt_0105a', data, '2019-02-01',
            parameters={'source_name': '01_05_A_Debt_corp_20190201.xlsx'})
    elif product_id == 'cbr.industries.issue_workbook':
        from tests.unit.macrobanks.test_cbr_industries_0104a_issuance import _book
        result = extract(box, 'cbr.corporate_lending.issuance_0104a', _book(), '2019-02-01',
            parameters={'source_name': '01_04_A_New_loans_corp_20190201.xlsx'})
    elif product_id == 'cbr.offices.table':
        from tests.unit.cbr_offices.helpers import HTML, BANK, CAPTURED, OFFICIAL
        result = extract(box, BANK, HTML.read_bytes(), '2026-11-01',
            action='operation.series.extract_document',
            parameters={'captured_on': CAPTURED, 'official_as_of': OFFICIAL}, media_type='text/html')
    elif product_id == 'cbr.statistics.table':
        data = workbook((('Monetary aggregate, млрд руб.', date(2026, 1, 1), date(2026, 2, 1)),
            ('M2', 123, 456)), sheet='Денежные агрегаты')
        result = extract(box, 'cbr.monetary_statistics.monetary_agg', data, 'capture-1')
    elif product_id == 'cbr.sors.workbook':
        result = sors_content(box)
    elif product_id == 'fns.sme.regional':
        from tests.domains_target.fns.fixtures import encoded, fixture
        regional = fixture(count=1)[-1]
        rows = (regional, {**regional, 'cnt_level': 1, 'cnt_name': 'Fixture district'},
            {**regional, 'cnt_level': 2, 'cnt_name': 'Fixture country'})
        result = extract(box, 'fns.sme', encoded(rows), '2026-11-10',
            action='operation.series.extract_structured', parameters={'format': 'json'},
            media_type='application/json')
    elif product_id == 'fns.1yur.regional':
        from tests.domains_target.fns.fixtures import FORM_EPOCHS, form_workbook
        day, _, indicators, kinds = FORM_EPOCHS[-1]
        result = extract(box, 'fns.1yur', form_workbook(indicators, kinds), day.isoformat())
    elif product_id == 'minfin.budget.overview':
        from tests.integration.standard_routes.test_domain_lifecycle_qualification import _case
        source, action, original, parameters, issue = _case('minfin')
        result = extract(box, source, original.data, issue, action=action, parameters=parameters)
    elif product_id == 'minfin.nwf.overview':
        data = workbook((('Code', 'Indicator', '01.10.2025', '01.10.2026'),
            ('2', 'Объем на конец периода', '100', '120'),
            ('5', 'Размещено в иные разрешенные активы на конец периода', '30', '40')))
        result = extract(box, 'minfin.nwf.flows', data, 'issue-42')
        derived = calculate(box, 'minfin.nwf.liquid_assets', result)
        return {'source_balances': result, 'liquid_assets': derived}
    elif product_id == 'rosstat.kep2.monthly':
        from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
        result = extract(box, 'rosstat.short_term_indicators', synthetic_kep2_bytes(), '2025-01')
    else:
        raise AssertionError(product_id)
    return {'content': result}


def sors_content(box):
    """Enter a finite numerical fixture after the publisher admission boundary.

    The unchanged named constraint, closure, solver and certification commands
    process one declared region/class and all ten explicit source roles.
    """
    import pandas as pd
    from stratbox.actions.model import InputRef, PortContract
    from stratbox.actions.operations.calculations.constraints.restore import DEFINITION as RESTORE
    from stratbox.domains.russia.cbr.calculations.sors import stages
    from stratbox.domains.russia.cbr.calculations.sors.assembly import _identities
    from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig
    from stratbox.domains.russia.cbr.calculations.sors.identity import seal_content
    from stratbox.domains.russia.cbr.calculations.sors.inputs.common import source_manifest_record
    from stratbox.domains.russia.cbr.calculations.sors.inputs.contracts import SorsSourceInputs
    from stratbox.domains.russia.cbr.calculations.sors.inputs.dependencies import (
        DEPENDENCIES, dependency_manifest, original_input,
    )
    from stratbox.shared.data.coverage import SnapshotCoverage
    from stratbox.shared.evidence import SourcePayload
    from tests.cbr_sors_restoration.test_crosswalk_operations import _strict_with_bundle
    from tests.cbr_sors_restoration.test_identity_provenance import _classifier

    base = _strict_with_bundle().source_bundle
    config = SorsRunConfig('2026-06-01')
    sources = SorsSourceInputs(**{item.input_name: SourcePayload(
        ('controlled publication ' + item.source_series).encode(), source_id=item.source_series)
        for item in DEPENDENCIES if item.required})
    records, grids, manifest = [], {}, []
    for item in DEPENDENCIES:
        if not item.required:
            continue
        scope = ('SME_IE' if item.input_name.startswith('sme_ie_')
            else 'SME' if item.input_name.startswith('sme_') else 'CORPORATE_TOTAL')
        value = {'CORPORATE_TOTAL': 100.0, 'SME': 50.0, 'SME_IE': 20.0}[scope]
        activity = ('01' if item.source_series in {'01_02_C', '01_11_F', '01_11_I'}
            else 'A' if item.source_series in {'01_03_C', '01_12_A'} else 'total')
        geo = ('fd1' if item.source_series in {'01_03_C', '01_12_A'}
            else 'r1' if 'regional' in item.input_name else 'country')
        row = {'observation_id': item.source_series + ':fixture', 'source_series': item.source_series,
            'geography_node_id': geo, 'activity_code': activity, 'metric': 'debt_rub',
            'portfolio_scope': scope, 'value': value, 'published_lower': value - .5,
            'published_upper': value + .5, 'published_lower_attained': True,
            'published_upper_attained': False, 'source_sheet': 'controlled', 'source_row': 3,
            'source_column': 2, 'as_of_date': config.as_of_date, 'unit': 'million_rubles',
            'source_role': item.source_role, 'record_origin': 'PUBLISHED'}
        records.append(row)
        grids[item.input_name + '_grid'] = pd.DataFrame([row])
        manifest.append({**source_manifest_record(item.source_series, getattr(sources, item.input_name),
            1, required=True, role=item.source_role), 'series_id': item.series_id,
            'method_fingerprint': item.method_fingerprint, 'as_of_date': config.as_of_date})
    lineage = tuple(original_input(getattr(sources, item.input_name), item.source_series)
        for item in DEPENDENCIES if item.required) + (_classifier(),)
    bundle = seal_content(replace(base, **grids, source_grid=pd.DataFrame(records),
        source_manifest_grid=pd.DataFrame(manifest),
        geography_nodes_grid=pd.DataFrame([{'geography_node_id': name,
            'atomic_region_codes': ('r1',), 'geography_kind': kind}
            for name, kind in (('country', 'country_total'), ('fd1', 'federal_district'), ('r1', 'region'))]),
        okved2_classes_grid=base.okved2_classes_grid[base.okved2_classes_grid['class_code'].eq('01')].copy(),
        publication_categories_grid=base.publication_categories_grid[
            base.publication_categories_grid['member_class_code'].eq('01')].copy(),
        lineage=lineage, as_of_date=config.as_of_date, publication_step=config.publication_step,
        dependency_manifest_grid=dependency_manifest(sources, config.as_of_date, config.publication_step),
        coverage=SnapshotCoverage('partial', 'Controlled one-region numerical fixture; source identities are synthetic.')))
    built_step = replace(RESTORE.body.steps[1], inputs={'bundle': InputRef('bundle')})
    operation = replace(RESTORE, id='operation.test.product.sors.kernel',
        function=None, transitions=(),
        inputs={'bundle': PortContract('model_inputs')},
        body=replace(RESTORE.body, steps=(built_step, *RESTORE.body.steps[2:])))
    result = box.invoke(operation, inputs={'bundle': stages.SorsModelInputs(bundle, config,
        _identities(bundle, config))}, target='cbr.sors')
    assert result.outcome == 'succeeded', result.diagnostics
    assert result.output('dataset').native.summary.strict_status == 'OPTIMAL'
    return result
