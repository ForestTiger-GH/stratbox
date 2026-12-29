"""The installed history routes preserve exact source and workbook behavior."""

from collections import Counter
from decimal import Decimal
from io import BytesIO
from threading import Event, Lock
from zipfile import ZipFile

from openpyxl import load_workbook

from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.sdk import StrategyBox
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.sdk.analytical.history.naming import SOURCE
from stratbox.sdk.analytical.history.naming import SOURCES
from stratbox.shared.data.materials.carriers import Material
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication
from tests.integration.notebook_tasks.test_industry import originals


def test_escrow_reopens_saved_history_changes_geography_and_retains_originals(tmp_path):
    with StrategyBox() as box:
        index = box.sources.source(SOURCE).publication.locator
    url = 'https://www.cbr.ru/Collection/Collection/File/62109/01062026.xlsx'
    raw = _ten_measure_publication()
    http = ResourceHTTP({index: (f'<html><a href="{url}">Escrow</a></html>'.encode(), 'text/html'),
        url: (raw, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')})
    workspace = tmp_path / 'work'
    output = tmp_path / 'output'
    live = AnalyticalWorkspace(workspace, output_root=output, providers={'http': http})
    report = live.run('escrow_history')
    assert report.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}, report.manifest
    assert report.manifest['coverage']['groups']['publications']['expected'] is None
    with ZipFile(report.files()[0]) as bundle:
        assert bundle.read('sources/2026-06-01/01062026.xlsx') == raw
        with BytesIO(bundle.read('Escrow Accounts.xlsx')) as data:
            book = load_workbook(data, data_only=True)
            assert len(book.sheetnames) == 10
            assert book['КДКД']['B5'].value == 12.25
            book.close()
    offline = AnalyticalWorkspace(workspace, output_root=output, mode='offline')
    repeated = offline.run('escrow_history', regions_mode='custom', custom_regions=('Example region',),
        output_format='xlsx')
    assert repeated.manifest['outcome'] == report.manifest['outcome'], repeated.manifest
    assert repeated.manifest['metrics']['sources'][0]['reused']
    assert repeated.manifest['metrics']['durable_reuse']['operation.observations.history']['hit'] == 1
    assert http.requests == [index, url]
    book = load_workbook(repeated.files()[0], data_only=True)
    assert book['КДКД']['A5'].value == 'Example region'
    assert book['КДКД'].max_row == 5
    book.close()
    renamed = offline.run('escrow_history', regions_mode='custom', custom_regions=('Example region',),
        output_format='xlsx', output_basename='Renamed escrow')
    assert renamed.files()[0].name == 'Renamed escrow.xlsx'
    assert renamed.manifest['metrics']['durable_reuse']['operation.product.retain']['hit'] == 1
    assert renamed.manifest['metrics']['workbook_sha256'] == repeated.manifest['metrics']['workbook_sha256']


def test_escrow_distinguishes_cumulative_and_monthly_publication_columns(tmp_path):
    from stratbox.domains.russia.cbr.common.escrow import CUMULATIVE_BASIS, MONTHLY_BASIS

    issues = ('2026-07-01', '2026-08-01')
    cumulative = _ten_measure_publication()
    with BytesIO() as data:
        book = load_workbook(BytesIO(cumulative))
        book.active['K1'] = 'Кол-во «раскрытых» счетов эскроу за месяц'
        book.active['L1'] = 'Сумма средств, перечисленных с «раскрытых» счетов эскроу за месяц, млн руб.'
        book.save(data)
        book.close()
        monthly = data.getvalue()
    originals = {issue: Material(raw, source_id=SOURCE, metadata={'issue_id': issue})
        for issue, raw in zip(issues, (cumulative, monthly), strict=True)}
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out', mode='offline')
    result = workspace.run('escrow_history', issues=issues, original_inputs=originals, output_format='xlsx')
    assert result.manifest['outcome'] == {'execution': 'succeeded', 'coverage': 'complete'}, result.manifest
    report = result.manifest['metrics']
    assert report['periods'] == list(issues)
    assert report['observations'] == 60
    assert [set(row['revealed_accounts_period_basis'].values()) for row in report['sources']] == [
        {CUMULATIVE_BASIS}, {MONTHLY_BASIS}]
    book = load_workbook(result.files()[0], data_only=True)
    try:
        assert len(book.sheetnames) == 10
        for sheet in ('КРСЭ', 'ССПСРСЭМР'):
            assert tuple(book[sheet].cell(4, column).value for column in (2, 3)) == issues
            assert 'Накопленным итогом' in book[sheet]['B4'].comment.text
            assert 'календарный месяц' in book[sheet]['C4'].comment.text
    finally:
        book.close()


def test_industry_distinguishes_independent_series_dates_and_published_from_derived(tmp_path):
    supplied = originals()
    debt = next(item for item in supplied if item.family == 'debt')
    issuance = next(item for item in supplied if item.family == 'issuance' and item.issue_id != debt.issue_id)
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'output', mode='offline')
    result = workspace.run('industry_apk', include_metadata=True,
        issues={'debt': (debt.issue_id,), 'issuance': (issuance.issue_id,)},
        original_inputs={'debt': {debt.issue_id: debt.material}, 'issuance': {issuance.issue_id: issuance.material}})
    assert result.manifest['outcome'] == {'execution': 'succeeded', 'coverage': 'complete'}, result.manifest
    books = result.manifest['metrics']['series']
    assert books['debt']['requested_issues'] == [debt.issue_id]
    assert books['issuance']['requested_issues'] == [issuance.issue_id]
    with ZipFile(result.files()[0]) as bundle:
        for family in books.values():
            assert family['products']['apk']['origin'] == 'derived'
            assert family['products']['total']['origin'] == 'published'
            for item in family['products'].values():
                with BytesIO(bundle.read(item['name'])) as data:
                    book = load_workbook(data, data_only=True)
                    assert book['Metadata']['B1'].value == 'latest'
                    assert book['итого']['B4'].data_type == 'n'
                    if family is books['issuance']:
                        assert Decimal(str(book['итого']['B4'].value)) == (
                            174 if item['origin'] == 'derived' else 3000)
                    book.close()


def test_industry_preserves_published_total_when_derived_cells_fail(tmp_path):
    from tests.unit.macrobanks.test_cbr_industries_0104a_issuance import _book

    issue = '2019-02-01'
    source = SOURCES['issuance']
    material = Material(_book(blank_component=True), source_id=source,
        metadata={'issue_id': issue, 'name': '01_04_A_New_loans_corp_20190201.xlsx'})
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out', mode='offline')
    result = workspace.run('industry_apk', series=('issuance',), issues={'issuance': (issue,)},
        original_inputs={'issuance': {issue: material}}, allow_missing_values=False)
    series = result.manifest['metrics']['series']['issuance']
    assert list(series['products']) == ['total'], result.manifest
    assert series['sources'][0]['unavailable_metrics'] == ['apk']
    assert result.manifest['coverage']['groups']['issuance_publications']['processed'] == 1
    assert result.manifest['coverage']['groups']['issuance_metrics']['failed'] == 1
    assert result.files()[0].name == 'CBR_Industries_APK_Total_PARTIAL.zip'
    with ZipFile(result.files()[0]) as bundle:
        name = series['products']['total']['name']
        assert set(bundle.namelist()) == {name, 'industry-report.json'}
        book = load_workbook(BytesIO(bundle.read(name)), read_only=True, data_only=True)
        try:
            assert book['итого']['B4'].value == 3000
        finally:
            book.close()


def test_escrow_latest_geography_stays_anchored_when_its_publication_is_missing(tmp_path):
    observed, missing = '2026-06-01', '2026-07-01'
    original = Material(_ten_measure_publication(), source_id=SOURCE, metadata={'issue_id': observed})
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out', mode='offline')
    result = workspace.run('escrow_history', issues=(observed, missing), output_format='xlsx',
        original_inputs={observed: original})
    assert result.manifest['outcome'] == {'execution': 'failed', 'coverage': 'unknown'}
    fulfillment = result.manifest['coverage']['fulfillment']
    assert fulfillment['inventory_links']['publications'][2] == 'population'
    publications = next(row for row in fulfillment['records'] if row['rule_id'] == 'population')
    assert publications['coverage']['counts']['satisfied'] == 1
    assert publications['coverage']['counts']['not_observed'] == 1
    assert publications['coverage']['counts']['missing'] == 0
    assert result.manifest['metrics']['geography_issue'] == missing
    assert result.manifest['coverage']['units']['geography']['status'] == 'missing'
    assert result.manifest['coverage']['units'][missing]['status'] == 'failed'
    assert result.manifest['coverage']['units'][observed]['status'] == 'processed'
    assert not result.files()


def test_industry_shares_a_publisher_index_without_joining_series_inventories(tmp_path):
    with StrategyBox() as box:
        debt_index = box.sources.source(SOURCES['debt']).publication.locator
        issue_index = box.sources.source(SOURCES['issuance']).publication.locator
    assert debt_index == issue_index
    base = 'https://www.cbr.ru/vfs/statistics/bank_sector/sors/'
    debt_url = base + '01_05_A_Debt_corp_20260101.xlsx'
    issuance_url = base + '01_04_A_New_loans_corp_20260801.xlsx'
    malformed = b'<html>Temporary source problem.</html>', 'text/html'
    index = f'<html><a href="{debt_url}">Debt</a><a href="{issuance_url}">Issuance</a></html>'
    http = ResourceHTTP({debt_index: (index.encode(), 'text/html'), debt_url: malformed, issuance_url: malformed})
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out', providers={'http': http})
    result = workspace.run('industry_apk')
    assert http.requests[0] == debt_index
    assert Counter(http.requests[1:]) == Counter((debt_url, issuance_url))
    assert result.manifest['metrics']['series']['debt']['requested_issues'] == ['2026-01-01']
    assert result.manifest['metrics']['series']['issuance']['requested_issues'] == ['2026-08-01']
    units = result.manifest['coverage']['units']
    assert units['debt/2026-01-01']['status'] == units['issuance/2026-08-01']['status'] == 'failed'


def test_industry_product_keeps_decimal_financial_values_numeric_in_excel():
    from stratbox.domains.russia.cbr.methods.rendering.industries import render

    content = {'dates': ('2026-06-01',), 'flow': False, 'name': 'АПК',
        'sheets': (('итого', 'debt', 'total',
            (('RU', 'Российская Федерация', 'country_total', '', Decimal('5279810.125')),)),)}
    with BytesIO(render(content, lambda: None)) as data:
        book = load_workbook(data, data_only=True)
        try:
            cell = book['итого']['B4']
            assert cell.data_type == 'n' and cell.value == 5279810.125
        finally:
            book.close()


class _HistoryAcquisitionHTTP(ResourceHTTP):
    def __init__(self, resources, originals, *, refill_after=None):
        super().__init__(resources)
        self.originals = tuple(originals)
        self.finished = set()
        self.lock = Lock()
        self.refill_after = refill_after
        self.refilled = Event()

    def exchange_into(self, request, sink, *, cancelled=None):
        if self.refill_after is not None:
            if request.url == self.originals[self.refill_after]:
                self.refilled.set()
            if request.url == self.originals[0]:
                assert self.refilled.wait(30), 'A completed slot did not admit the next original.'
        response = super().exchange_into(request, sink, cancelled=cancelled)
        if request.url in self.originals:
            with self.lock:
                self.finished.add(request.url)
        return response


def test_escrow_receives_complete_selection_and_refills_before_slow_first_issue(tmp_path, monkeypatch):
    from stratbox.domains.russia.cbr.methods.tables.project_finance import extraction

    issues = tuple(f'2026-{month:02d}-01' for month in range(1, 7))
    urls = tuple('https://www.cbr.ru/Collection/Collection/File/62109/'
        + f'01{month:02d}2026.xlsx' for month in range(1, 7))
    with StrategyBox() as box:
        index = box.sources.source(SOURCE).publication.locator
    raw = _ten_measure_publication()
    media = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    listing = ''.join(f'<a href="{url}">Escrow</a>' for url in urls).encode()
    http = _HistoryAcquisitionHTTP({index: (listing, 'text/html'),
        **{url: (raw, media) for url in urls}}, urls, refill_after=4)
    observed, extract = [], extraction.extract

    def after_acquisition(inputs, settings, context):
        assert http.finished == set(urls), 'Extraction started before the selected originals arrived.'
        observed.append(inputs['physical'].material.identity)
        return extract(inputs, settings, context)

    monkeypatch.setattr(extraction, 'extract', after_acquisition)
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out',
        providers={'http': http}, parallelism=4)
    report = workspace.run('escrow_history', issues=issues, output_format='xlsx')
    assert report.manifest['outcome'] == {'execution': 'succeeded', 'coverage': 'complete'}, report.manifest
    assert http.refilled.is_set() and len(observed) == len(issues)
    assert Counter(http.requests) == Counter((index, *urls))
    assert report.manifest['metrics']['observations'] == len(issues) * 30


def test_industry_receives_both_families_before_extracting_either(tmp_path, monkeypatch):
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending import extraction

    urls = tuple('https://www.cbr.ru/vfs/statistics/bank_sector/sors/' + name
        for name in ('01_05_A_Debt_corp_20260601.xlsx', '01_04_A_New_loans_corp_20260601.xlsx'))
    with StrategyBox() as box:
        index = box.sources.source(SOURCES['debt']).publication.locator
    listing = ''.join(f'<a href="{url}">Industry</a>' for url in urls).encode()
    media = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    raw = _ten_measure_publication()
    http = _HistoryAcquisitionHTTP({index: (listing, 'text/html'),
        **{url: (raw, media) for url in urls}}, urls)
    observed = set()

    def after_acquisition(inputs, settings, context):
        assert http.finished == set(urls), 'A family was extracted before both acquisition inventories finished.'
        observed.add(settings.series_id)
        raise ValueError('Controlled stop after the acquisition boundary.')

    monkeypatch.setattr(extraction, 'extract', after_acquisition)
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out', providers={'http': http})
    report = workspace.run('industry_apk')
    assert report.manifest['outcome']['execution'] == 'failed', report.manifest
    assert observed == set(SOURCES.values())
    assert Counter(http.requests) == Counter((index, *urls))


def test_local_history_path_is_retained_and_exported_as_exact_original(tmp_path):
    issues = ('2026-06-01', '2026-07-01')
    paths = tuple(tmp_path / 'incoming' / filename for filename in ('01062026.xlsx', '01072026.xlsx'))
    paths[0].parent.mkdir()
    raw = _ten_measure_publication()
    for path in paths:
        path.write_bytes(raw)
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out', mode='offline',
        settings=ExecutionSettings(max_open_runs=2, max_pending_runs=2))
    report = workspace.run('escrow_history', issues=issues, original_inputs=dict(zip(issues, paths, strict=True)))
    assert report.manifest['outcome'] == {'execution': 'succeeded', 'coverage': 'complete'}, report.manifest
    assert report.manifest['metrics']['sources'][0]['entrance'] == 'supplied_original'
    with ZipFile(report.files()[0]) as bundle:
        for issue, path in zip(issues, paths, strict=True):
            assert bundle.read(f'sources/{issue}/{path.name}') == raw


def test_escrow_history_science_and_identity_are_equal_across_worker_profiles():
    from stratbox.sdk.analytical.execution.parallel import completed
    from stratbox.shared.data.history import RevisionPolicy

    issues = ('2026-04-01', '2026-05-01', '2026-06-01')
    original = _ten_measure_publication()
    results, builds = [], []
    stock = ExecutionSettings()
    assert stock.max_workers == 100
    for settings in (stock.with_parallelism(1), stock.with_parallelism(20), stock):
        workers = settings.max_workers
        order = issues if workers == 1 else tuple(reversed(issues))
        with StrategyBox(settings=settings) as box:
            builds.append(box.build_identity)
            jobs = tuple((issue, 'scenario.series.refresh', {'target': SOURCE,
                'inputs': {'material': Material(original, source_id=SOURCE, metadata={'issue_id': issue}),
                    'issue': issue}, 'parameters': {'format': 'xlsx'}}) for issue in order)
            references = {}
            with completed(box, jobs, window=workers) as finished:
                for issue, item in finished:
                    references[issue] = item.require().accepted_use('dataset')
            with box.invoke('operation.observations.history', target=SOURCE, inputs={
                    'datasets': tuple(box.evidence.bind(references[issue]) for issue in issues),
                    'policy': RevisionPolicy(expected_issues=issues)}) as history:
                history.require()
                data, decisions = history.output('dataset'), history.output('decisions')
                assert len(data.rows) == 90 and len(data.source_uses) == 3
                assert data.assessment.complete
                results.append((data.rows, data.history_membership, decisions,
                    history.accepted_use('dataset').value_identity,
                    history.accepted_use('decisions').value_identity))
    assert len(set(builds)) == 1, 'A source edit changed the build between the compared profiles.'
    assert all(result == results[0] for result in results[1:])


def test_escrow_confirmed_gap_is_shared_by_strict_partial_and_reopened_runs(tmp_path):
    issues = ('2026-05-01', '2026-06-01', '2026-07-01')
    original = _ten_measure_publication()
    supplied = {issue: Material(original, source_id=SOURCE, metadata={'issue_id': issue})
                for issue in (issues[0], issues[-1])}
    index = Material(b'<html><body></body></html>', 'text/html', SOURCE + '.index')
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out', mode='offline')
    request = dict(issues=issues, original_inputs=supplied, source_inputs={'index': index}, output_format='xlsx')
    strict = workspace.run('escrow_history', **request, allow_partial=False)
    partial = workspace.run('escrow_history', **request, allow_partial=True)

    def publication_coverage(result):
        fulfillment = result.manifest['coverage']['fulfillment']
        assert fulfillment['inventory_links']['publications'][2] == 'population'
        return next(record['coverage'] for record in fulfillment['records'] if record['rule_id'] == 'population')

    assert strict.manifest['outcome'] == {'execution': 'failed', 'coverage': 'partial'}
    assert partial.manifest['outcome'] == {'execution': 'partial', 'coverage': 'partial'}
    assert not strict.files()
    assert len(partial.files()) == 1
    coverage = publication_coverage(strict)
    assert coverage == publication_coverage(partial)
    assert coverage['counts']['satisfied'] == 2 and coverage['counts']['missing'] == 1
    assert coverage['missing_examples'][0]['coordinate'] == [['identity', issues[1]]]
    reopened = workspace.open_result('escrow_history', partial.manifest['task']['run_id'])
    assert publication_coverage(reopened) == coverage
    assert reopened.files() == partial.files()
