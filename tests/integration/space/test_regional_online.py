"""One complete registered-publisher run, then a pinned rebuild with the network disabled."""
from collections import Counter
from contextlib import closing
from datetime import date

from openpyxl import load_workbook

from stratbox.actions.products.regional_mart.periods.catalog import sheets_for, targets_for
from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES
from stratbox.domains.russia.cbr.common.publications import ESCROW_INDEX, SORS_INDEX
from stratbox.domains.russia.cbr.domain import DOMAIN
from stratbox.domains.russia.fns.common.access import LEGAL_INDEX, SME_DATA, SME_INDEX
from stratbox.sdk import DataSpace
from tests.domains_target.fns.fixtures import FORM_EPOCHS, encoded, fixture, form_workbook
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import archive_bytes
from tests.integration.space.test_population_records import january
from tests.integration.standard_routes.test_regional_economy import (
    industrial_archive, project_finance_workbook,
)
from tests.integration.standard_routes.test_regional_finance import _AXES, _debt_tabs, _history
from tests.integration.space.test_regional_manual import _cell

_ROLLING = 'cbr.household_lending.new_loans_ind'


def _link(url):
    return f'<a href="{url}">Publication</a>'.encode(), 'text/html'


def _rolling(target):
    prefix = 'МСП ' if target.endswith('subj_f') else 'ИП ' if target.endswith('subj_i') else ''
    sheets = [prefix + axis for axis in _AXES]
    if target.endswith('escrow_accounts'):
        sheets = ('в рублях',)
    elif 'debt' in target:
        sheets = tuple(_debt_tabs(prefix))
    flow = 'new_loans' in target or 'quantity' in target
    return _history(sheets, flow=flow, count='quantity' in target), 'application/octet-stream'


def _resources(targets):
    day, _, indicators, kinds = FORM_EPOCHS[-1]
    legal = 'https://www.nalog.gov.ru/files/docs/gosreg/release.zip'
    label = day.strftime('%d.%m.%Y')
    legal_index = f'<li>регистрации юридических лиц {label} <a href="{legal}">ZIP</a></li>'
    population = 'https://rosstat.gov.ru/storage/mediabank/BUL_MO_2024.xlsx'
    industry = 'https://rosstat.gov.ru/storage/mediabank/info-stat-06-2026.zip'
    escrow = 'https://www.cbr.ru/vfs/statistics/bank_sector/escrow_01082026.xlsx'
    assets = {
        SORS_INDEX: _link('https://www.cbr.ru/statistics/test'),
        ESCROW_INDEX: _link(escrow), escrow: (project_finance_workbook(), 'application/octet-stream'),
        SME_INDEX: (b'<select id="statDate"><option value="10.11.2026">November</option></select>', 'text/html'),
        SME_DATA: (encoded(fixture(count=2)), 'application/json'),
        LEGAL_INDEX: (legal_index.encode(), 'text/html'),
        legal: (archive_bytes({'report_I.xlsx': form_workbook(indicators, kinds)}), 'application/zip'),
        'https://rosstat.gov.ru/compendium/document/13282': _link(population),
        'https://rosstat.gov.ru/folder/12781': _link('https://rosstat.gov.ru/storage/mediabank/Chisl_MO_01-01-2025.xlsx'),
        'https://rosstat.gov.ru/storage/mediabank/Chisl_MO_01-01-2025.xlsx': (january(), 'application/octet-stream'),
        population: (january(2024), 'application/octet-stream'),
        'https://rosstat.gov.ru/folder/11109/document/13259': _link(industry),
        industry: (industrial_archive(), 'application/zip'),
    }
    for target in targets:
        if target.startswith('cbr.') and DOMAIN.series[target].publication.kind == 'fixed':
            assets[DOMAIN.series[target].publication.locator] = _rolling(target)
    return assets


def test_registered_sources_to_three_workbooks_and_offline_replay_after_revision(tmp_path):
    targets = targets_for(sheets_for('ru-macro'))
    resources = _resources(targets)
    http = ResourceHTTP(resources)
    with DataSpace.open(tmp_path, network='registered', providers={'http': http}) as space:
        plan = space.prepare('regional_mart', profile='ru-macro', as_of='2026-12-17')
        report = space.preflight(plan, discover=True)
        assert not space.store.list('originals') and not space.store.list('records')
        assert {d.issue for d in report.items if d.target.startswith('rosstat.') and d.action == 'fetch'} == {
            '2024', '2025', '2026-06'}
        assert 'https://rosstat.gov.ru/storage/mediabank/BUL_MO_2024.xlsx' not in http.requests
        assert 'https://rosstat.gov.ru/storage/mediabank/info-stat-06-2026.zip' not in http.requests
        result = space.run(plan)
        assert result.outcome == 'partial'
        assert len(targets) == 22
        assert len(resources) == 28 and Counter(http.requests) == Counter(resources.keys())
        assert not result.original_refs and len(result.records_refs) == 21
        assert sum(ref.member == 'regions/part-0001.csv' for ref in result.records_refs) == 2
        assert all(ref.role == 'records' for ref in result.records_refs)
        assert set(result.manifest['missing']) == {
            'cbr.corporate_lending.debt_0105a', 'cbr.corporate_lending.issuance_0104a',
        }
        paths = {path.name: path for path in result.files()}
        assert paths.keys() == set(BOOK_NAMES.values())
        with closing(load_workbook(paths[BOOK_NAMES['monthly']], read_only=True, data_only=True)) as book:
            assert 'Кол_Ипотека_мес' not in book.sheetnames
            assert _cell(book, 'ПФ_ОстатокЭскроу', 'sb-ru:belgorod@subject', date(2026, 7, 31)) == 0.00725
            assert _cell(book, 'Население', 'sb-ru:adygea@subject', date(2023, 12, 31)) == 501
            assert _cell(book, 'Население', 'sb-ru:adygea@subject', date(2024, 12, 31)) == 501
        initial = space.resolve(_ROLLING)
        digests = {ref.member: ref.sha256 for ref in result.product_refs}

    blocked = ResourceHTTP({})
    with DataSpace.open(tmp_path, mode='offline', providers={'http': blocked}) as space:
        revised = _history(('в рублях', 'Итого'), flow=True, count=True)
        space.capture(_ROLLING, None, revised, filename=initial.metadata['filename'])
        assert space.resolve(_ROLLING).sha256 != initial.sha256
        replay = space.run('regional_mart', snapshot_id=result.snapshot_id)
        assert not blocked.requests
        assert replay.outcome == result.outcome
        assert replay.original_refs == result.original_refs
        assert replay.records_refs == result.records_refs
        assert replay.manifest['input_snapshot'] == result.manifest['input_snapshot']
        assert len(replay.files()) == 3
        assert {ref.member: ref.sha256 for ref in replay.product_refs} == digests
