"""The installed history routes preserve exact source and workbook behavior."""

from decimal import Decimal
from io import BytesIO
from zipfile import ZipFile

from openpyxl import load_workbook

from stratbox.sdk import StrategyBox
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.sdk.analytical.escrow import SOURCE
from stratbox.sdk.analytical.industry import SOURCES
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
    assert report.manifest['outcome'] == {'execution': 'succeeded', 'coverage': 'complete'}, report.manifest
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
    assert http.requests == [index, url]
    book = load_workbook(repeated.files()[0], data_only=True)
    assert book['КДКД']['A5'].value == 'Example region'
    assert book['КДКД'].max_row == 5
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


def test_escrow_latest_geography_stays_anchored_when_its_publication_is_missing(tmp_path):
    observed, missing = '2026-06-01', '2026-07-01'
    original = Material(_ten_measure_publication(), source_id=SOURCE, metadata={'issue_id': observed})
    supplied_index = Material(b'<html>No July issue was observed.</html>', 'text/html', SOURCE + '.index')
    workspace = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'out', mode='offline')
    result = workspace.run('escrow_history', issues=(observed, missing), output_format='xlsx',
        original_inputs={observed: original}, source_inputs={'index': supplied_index})
    assert result.manifest['outcome'] == {'execution': 'failed', 'coverage': 'partial'}
    assert result.manifest['metrics']['geography_issue'] == missing
    assert result.manifest['coverage']['units']['geography']['status'] == 'missing'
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
    assert http.requests == [debt_index, debt_url, issuance_url]
    assert result.manifest['metrics']['series']['debt']['requested_issues'] == ['2026-01-01']
    assert result.manifest['metrics']['series']['issuance']['requested_issues'] == ['2026-08-01']
    units = result.manifest['coverage']['units']
    assert units['debt/2026-01-01']['status'] == units['issuance/2026-08-01']['status'] == 'failed'


def test_industry_product_keeps_decimal_financial_values_numeric_in_excel():
    from stratbox.domains.cbr.methods.rendering.industries import render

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
