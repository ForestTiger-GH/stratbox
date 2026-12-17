"""One complete registered-publisher run, then a pinned rebuild with the network disabled."""
from collections import Counter
from contextlib import closing
from dataclasses import replace
from datetime import date, datetime, timezone

from openpyxl import load_workbook

from stratbox.actions.products.regional_mart.catalog import BANK, SECTOR, sheets_for, targets_for
from stratbox.actions.products.regional_mart.profile import BOOK_NAMES
from stratbox.domains.cbr.common.publications import ESCROW_INDEX, OFFICES_PAGE, SORS_INDEX, TERRITORIAL_INDEX
from stratbox.domains.cbr.domain import DOMAIN
from stratbox.domains.fns.common.access import LEGAL_INDEX, SME_DATA, SME_INDEX
from stratbox.sdk import DataSpace
from tests.domains_target.fns.fixtures import FORM_EPOCHS, encoded, fixture, form_workbook
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import archive_bytes
from tests.integration.standard_routes.test_regional_economy import (
    industrial_archive, population_workbook, project_finance_workbook,
)
from tests.integration.standard_routes.test_regional_finance import _AXES, _debt_tabs, _history
from tests.unit.cbr_offices.helpers import HTML
from tests.integration.space.test_regional_manual import _cell

_MORTGAGE = 'cbr.household_lending.mortgage_quantity'


class _ObservedHTTP(ResourceHTTP):
    """Keep the live office clock independent of the suite's execution date."""
    def _response(self, request, body, media, *, wire_size=None):
        value = super()._response(request, body, media, wire_size=wire_size)
        return replace(value, observed_at_utc=datetime(2026, 12, 17, 7, tzinfo=timezone.utc))


def _link(url):
    return f'<a href="{url}">Publication</a>'.encode(), 'text/html'


def _rolling(target):
    prefix = 'МСП ' if target.endswith('subj_f') else 'ИП ' if target.endswith('subj_i') else ''
    sheets = [prefix + axis for axis in _AXES]
    if target.endswith('escrow_accounts'):
        sheets = ('в рублях',)
    elif target.endswith(('mortgage_debt', 'mortgage_scpa_debt')):
        sheets = ('в рублях', 'Итого', 'в т.ч. просроч.', 'по приобр. правам итого',
                  'с учетом приобр. прав итого', 'в инвалюте', 'в т.ч. просроч. в инвалюте')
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
        OFFICES_PAGE: (HTML.read_bytes(), 'text/html'),
        # Both history pages lack the requested releases. No synthetic observations.
        SORS_INDEX: _link('https://www.cbr.ru/statistics/test'),
        TERRITORIAL_INDEX: _link('https://www.cbr.ru/statistics/test'),
        ESCROW_INDEX: _link(escrow), escrow: (project_finance_workbook(), 'application/octet-stream'),
        SME_INDEX: (b'<option value="10.11.2026">November</option>', 'text/html'),
        SME_DATA: (encoded(fixture(count=2)), 'application/json'),
        LEGAL_INDEX: (legal_index.encode(), 'text/html'),
        legal: (archive_bytes({'report_I.xlsx': form_workbook(indicators, kinds)}), 'application/zip'),
        'https://rosstat.gov.ru/compendium/document/13282': _link(population),
        population: (population_workbook(), 'application/octet-stream'),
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
    http = _ObservedHTTP(resources)
    with DataSpace.open(tmp_path, network='registered', providers={'http': http}) as space:
        result = space.run('regional_mart', profile='ru-macro', as_of='2026-12-17')
        assert result.outcome == 'partial'
        assert len(targets) == 30
        assert len(resources) == 34 and Counter(http.requests) == Counter(resources.keys())
        assert len(result.original_refs) == 26
        office, = result.records_refs
        assert office.metadata['target'] == BANK and office.metadata['captured_on'] == '2026-12-17'
        assert set(result.manifest['missing']) == {
            SECTOR, 'cbr.corporate_lending.debt_0105a', 'cbr.corporate_lending.issuance_0104a',
        }
        paths = {path.name: path for path in result.files()}
        assert paths.keys() == set(BOOK_NAMES.values())
        with closing(load_workbook(paths[BOOK_NAMES['monthly']], read_only=True, data_only=True)) as book:
            assert _cell(book, 'Кол_Ипотека_мес', 'sb-ru:ru@source-declared', date(2019, 12, 31)) == 1
            assert _cell(book, 'ПФ_ОстатокЭскроу', 'sb-ru:belgorod@subject', date(2026, 7, 31)) == 7.25
            assert _cell(book, 'Население', 'sb-ru:adygea@subject', date(2023, 12, 31)) == 501
        initial = space.resolve(_MORTGAGE)
        digests = {ref.member: ref.sha256 for ref in result.product_refs}

    blocked = ResourceHTTP({})
    with DataSpace.open(tmp_path, mode='offline', providers={'http': blocked}) as space:
        revised = _history(('в рублях', 'Итого'), flow=True, count=True)
        space.capture(_MORTGAGE, None, revised, filename=initial.metadata['filename'])
        assert space.resolve(_MORTGAGE).sha256 != initial.sha256
        replay = space.run('regional_mart', snapshot_id=result.snapshot_id)
        assert not blocked.requests
        assert replay.outcome == result.outcome
        assert replay.original_refs == result.original_refs
        assert replay.records_refs == result.records_refs
        assert replay.manifest['input_snapshot'] == result.manifest['input_snapshot']
        assert len(replay.files()) == 3
        assert {ref.member: ref.sha256 for ref in replay.product_refs} == digests
