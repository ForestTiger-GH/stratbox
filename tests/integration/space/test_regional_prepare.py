"""Portable regional preparation with finite HTTP fixtures and real managed storage."""
from dataclasses import replace
from datetime import date
import json

import pytest

from stratbox.domains.russia.cbr.common.publications import ESCROW_INDEX, SORS_INDEX, TERRITORIAL_INDEX
from stratbox.domains.russia.fns.common.access import LEGAL_INDEX, SME_DATA, SME_INDEX
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.regional.prepare import _issues, prepare
from tests.domains_target.fns.fixtures import encoded, fixture
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import archive_bytes
from tests.integration.notebook_tasks.test_originals import workbook_bytes
from tests.unit.cbr_offices.helpers import BANK


CUTOFF = date(2026, 12, 17)
DEBT = 'cbr.corporate_lending.debt_0105a'
ISSUANCE = 'cbr.corporate_lending.issuance_0104a'
TERRITORY = 'cbr.service_network.territorial_offices'
ESCROW = 'cbr.project_finance.escrow'
MORTGAGE = 'cbr.household_lending.mortgage_quantity'
INDUSTRY = 'rosstat.socioeconomic_regions.industrial_production'
POPULATION = 'rosstat.population_municipalities'


def _index(*urls):
    return ''.join(f'<a href="{url}">Publication</a>' for url in urls).encode(), 'text/html'


def _body():
    return workbook_bytes('Indicators'), 'application/octet-stream'


def test_regional_dates_support_previous_calendar_year_without_projecting_an_extra_month():
    assert min(_issues(ISSUANCE, CUTOFF)) == '2019-02-01'
    assert min(_issues(DEBT, CUTOFF)) == '2020-01-01'
    assert max(_issues(DEBT, CUTOFF)) == '2026-12-01'
    assert min(_issues('fns.sme', CUTOFF)) == '2019-12-10'
    assert max(_issues('fns.sme', CUTOFF)) == '2026-11-10'
    assert len(_issues('fns.1yur', CUTOFF)) == 84
    assert not _issues(INDUSTRY, CUTOFF)
    assert _issues(INDUSTRY, date(2026, 8, 30), ('2026-06', '2026-07', '2026-08')) == {'2026-06', '2026-07'}
    assert _issues(POPULATION, date(2023, 1, 1), ('2022', '2023', '2024')) == {'2022', '2023'}


@pytest.mark.parametrize('mode,network', [('offline', 'registered'), ('rebuild', 'registered'),
                                          ('update', 'offline'), ('refresh', 'offline')])
def test_local_policy_does_not_create_source_directories_or_attempt_network(tmp_path, mode, network):
    http = ResourceHTTP({})
    with DataSpace.open(tmp_path, mode=mode, network=network, providers={'http': http}) as space:
        targets = DEBT, MORTGAGE, 'fns.sme', INDUSTRY, BANK
        warnings = prepare(space, cutoff=CUTOFF, targets=targets, refresh=True)
        assert all(any(target in item for item in warnings) for target in (DEBT, 'fns.sme', INDUSTRY))
        assert not any(target in item for target in (BANK, MORTGAGE) for item in warnings)
        assert not http.requests
        assert not (tmp_path / 'originals').exists()
        assert not (tmp_path / 'records').exists()


def test_shared_index_exact_issues_and_explicit_refresh(tmp_path):
    base = 'https://www.cbr.ru/vfs/statistics/bank_sector/sors/'
    debt = base + '01_05_A_Debt_corp_20260101.xlsx'
    issuance = base + '01_04_A_New_loans_corp_20190201.xlsx'
    future = base + '01_04_A_New_loans_corp_20270101.xlsx'
    http = ResourceHTTP({SORS_INDEX: _index(debt, issuance, future), debt: _body(), issuance: _body()})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        targets = (DEBT, ISSUANCE, DEBT, 'fns.sme')
        warnings = prepare(space, cutoff=CUTOFF, targets=targets)
        assert http.requests == [SORS_INDEX, debt, issuance], warnings
        assert any('fns.sme' in warning for warning in warnings)
        for target in (DEBT, ISSUANCE):
            assert space.inventory(target), (target, warnings)
            ref, = space.inventory(target)
            assert ref.metadata['origin'] == 'network'
            assert ref.metadata['index_identity'] and ref.metadata['request_identity']
        http.requests.clear()
        prepare(space, cutoff=CUTOFF, targets=targets)
        assert http.requests == [SORS_INDEX]
        http.requests.clear()
        prepare(space, cutoff=CUTOFF, targets=targets, refresh=True)
        assert http.requests == [SORS_INDEX, debt, issuance]


def test_escrow_uses_dated_publisher_links_and_excludes_all_offices(tmp_path):
    url = 'https://www.cbr.ru/vfs/statistics/bank_system/DivisionsPerRegion_011226.xlsx'
    older = url.replace('011226', '011126')
    unrelated = url.replace('DivisionsPerRegion', 'Other')
    escrow = 'https://www.cbr.ru/vfs/statistics/bank_sector/escrow_01122026.xlsx'
    http = ResourceHTTP({TERRITORIAL_INDEX: _index(unrelated, older, url), url: _body(),
                         ESCROW_INDEX: _index(escrow), escrow: _body()})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        (space.incoming(TERRITORY) / 'DivisionsPerRegion_011126.xlsx').write_bytes(_body()[0])
        earlier, = space.admit(TERRITORY)
        assert earlier.metadata['issue'] == '2026-11-01'
        warnings = prepare(space, cutoff=CUTOFF, targets=(TERRITORY, ESCROW))
        assert http.requests == [ESCROW_INDEX, escrow], warnings
        assert any('calendar=84, indexed=1' in notice for notice in warnings)
        assert space.resolve(TERRITORY) == earlier
        assert space.resolve(ESCROW).metadata['issue'] == '2026-12-01'


def test_retired_inputs_are_filtered_before_any_source_access(tmp_path):
    http = ResourceHTTP({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        warnings = prepare(space, cutoff=CUTOFF, targets=(MORTGAGE, BANK, TERRITORY), refresh=True)
        assert not warnings and not http.requests
        assert not (tmp_path / 'originals').exists() and not (tmp_path / 'records').exists()


def test_registered_profile_uses_only_reviewed_fns_and_rosstat_sources(tmp_path):
    legal = 'https://www.nalog.gov.ru/files/docs/gosreg/release.xlsx'
    legal_index = f'<li>регистрации юридических лиц 01.11.2026 <a href="{legal}">PDF</a></li>'
    population_index = 'https://rosstat.gov.ru/compendium/document/13282'
    industry_index = 'https://rosstat.gov.ru/folder/11109/document/13259'
    assets = 'https://rosstat.gov.ru/storage/mediabank/'
    population = assets + 'BUL_MO_2024.xlsx'
    industry = assets + 'info-stat-06-2026.zip'
    http = ResourceHTTP({
        SME_INDEX: (b'<select id="statDate"><option value="10.11.2026">November</option></select>', 'text/html'),
        SME_DATA: (encoded(fixture(count=2)), 'application/json'),
        LEGAL_INDEX: (legal_index.encode(), 'text/html'), legal: _body(),
        population_index: _index(population, assets + 'BUL_MO_2025.xlsx'), population: _body(),
        'https://rosstat.gov.ru/folder/12781': _index(assets + 'national-average-2025.xlsx'),
        industry_index: _index(industry, assets + 'info-stat-07-2026.zip'),
        industry: (archive_bytes({'01-01.xlsx': _body()[0]}), 'application/zip'),
    })
    with DataSpace.open(tmp_path, network='registered', providers={'http': http}) as space:
        targets = ('fns.sme', 'fns.1yur', POPULATION, INDUSTRY)
        warnings = prepare(space, cutoff=CUTOFF, targets=targets)
        assert http.requests == [SME_INDEX, SME_DATA, LEGAL_INDEX, legal,
                                 population_index, population, 'https://rosstat.gov.ru/folder/12781',
                                 industry_index, industry], warnings
        assert any('unsupported layout' in item and '2025' in item for item in warnings)
        assert any('unsupported layout' in item and '2026-07' in item for item in warnings)
        for target, issue in zip(targets, ('2026-11-10', '2026-11-01', '2024', '2026-06')):
            assert space.inventory(target), (target, warnings)
            ref, = space.inventory(target)
            assert ref.metadata['issue'] == issue


def test_additive_route_versions_reopen_older_roots_and_reject_rewrites(tmp_path):
    with DataSpace.open(tmp_path) as space:
        manifest = space.routes.manifest()
        previous = replace(space.routes, entries=tuple(
            entry for entry in space.routes.entries if entry.target != MORTGAGE)).manifest()
    registry = tmp_path / '_registry' / 'routes'
    old = registry / 'routes-0001.json'
    new = registry / 'routes-0002.json'
    old.write_text(json.dumps(previous))
    with DataSpace.open(tmp_path) as space:
        assert json.loads(new.read_text()) == manifest
        assert json.loads(old.read_text()) == previous
    with DataSpace.open(tmp_path):
        assert len(list(registry.glob('routes-*.json'))) == 2
    previous['entries'][0]['prefix'] = 'moved'
    new.write_text(json.dumps(previous))
    with pytest.raises(ValueError, match='routes_changed'):
        DataSpace.open(tmp_path)


def test_regional_cancellation_leaves_the_completed_issues_available_for_resume(tmp_path):
    from stratbox.sdk.analytical.execution.progress import TaskCancelled

    base = 'https://www.cbr.ru/vfs/statistics/bank_sector/sors/'
    first = base + '01_05_A_Debt_corp_20260101.xlsx'
    second = base + '01_05_A_Debt_corp_20260201.xlsx'
    http = ResourceHTTP({SORS_INDEX: _index(first, second), first: _body(), second: _body()})
    observed = []

    def cancel_after_first():
        if first in http.requests:
            raise TaskCancelled()

    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        with pytest.raises(TaskCancelled):
            prepare(space, cutoff=CUTOFF, targets=(DEBT,), checkpoint=cancel_after_first, observe=observed.append)
        assert observed
        assert http.requests == [SORS_INDEX, first]
        assert space.resolve(DEBT).metadata['issue'] == '2026-01-01'
        prepare(space, cutoff=CUTOFF, targets=(DEBT,))
        assert http.requests == [SORS_INDEX, first, SORS_INDEX, second]


def test_offline_preparation_counts_feed_aliases_and_excludes_unknown_records(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        space.capture('rosstat.socioeconomic_regions', '2026-06', archive_bytes({'table.xlsx': _body()[0]}),
                      asset_id='regional_archive', filename='info-stat-06-2026.zip')
        space.capture('fns.1yur', '2020-01-01', b'invalid', role='records', filename='file.csv')
        warnings = prepare(space, cutoff=CUTOFF, targets=(INDUSTRY, 'fns.1yur'))
        assert not any(INDUSTRY in message for message in warnings)
        assert any('fns.1yur unavailable issues (84)' in message for message in warnings)


def test_coordinator_failure_stops_only_its_history_and_preserves_accepted_issues(tmp_path, monkeypatch):
    from stratbox.sdk.analytical.regional import prepare as _regional_prepare
    from stratbox.shared.errors.failures import ExecutionFailure

    base = 'https://www.cbr.ru/vfs/statistics/bank_sector/sors/'
    urls = [base + '01_05_A_Debt_corp_2026' + stamp + '.xlsx' for stamp in ('0101', '0201', '0301')]
    issuance = base + '01_04_A_New_loans_corp_20190201.xlsx'
    http = ResourceHTTP({SORS_INDEX: _index(*urls, issuance), urls[0]: _body(), issuance: _body()})
    obtain, calls = _regional_prepare._obtain, []

    def interrupted(space, box, route, issue, **options):
        calls.append((box, issue))
        if issue == '2026-02-01':
            raise ExecutionFailure('execution.coordinator_failed', cause_refs=('cause-1',))
        return obtain(space, box, route, issue, **options)

    monkeypatch.setattr(_regional_prepare, '_obtain', interrupted)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        notices = prepare(space, cutoff=CUTOFF, targets=(DEBT, ISSUANCE))
        assert [issue for _, issue in calls] == ['2026-01-01', '2026-02-01', '2019-02-01']
        assert calls[0][0] is calls[1][0] and calls[1][0] is not calls[2][0]
        assert space.resolve(DEBT).metadata['issue'] == '2026-01-01'
        assert space.resolve(ISSUANCE).metadata['issue'] == '2019-02-01'
        assert len([message for message in notices if 'execution.coordinator_failed [cause-1]' in message]) == 1
        assert any('stopped at 2026-02-01. Last accepted: 2026-01-01. Not attempted: 1.' in message for message in notices)


def test_regional_preview_separates_unchecked_issues_and_recovers_for_the_next_target(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from stratbox.sdk.space.planning import review as _space_preflight
    from stratbox.shared.errors.failures import ExecutionFailure

    calls = []

    def interrupted(box, action, inputs, target):
        calls.append((box, target))
        if target == DEBT:
            raise ExecutionFailure('execution.coordinator_failed', cause_refs=('preview-id',))
        return {'listing': SimpleNamespace(entries=())}

    monkeypatch.setattr(_space_preflight, 'invoke', interrupted)
    with DataSpace.open(tmp_path) as space:
        report = space.preflight('regional_mart', discover=True, as_of=CUTOFF)
        assert [target for _, target in calls] == [DEBT, ISSUANCE, ESCROW]
        assert calls[0][0] is not calls[1][0] and calls[1][0] is calls[2][0]
        assert sum(d.action == 'unchecked' and d.target == DEBT for d in report.items) == 84
        assert sum(d.action == 'missing' and d.target == ISSUANCE for d in report.items) == 95
        failure, = (d for d in report.items if d.action == 'need_index')
        assert failure.target == DEBT and 'execution.coordinator_failed [preview-id]' in failure.reason
