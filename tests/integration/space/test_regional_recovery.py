"""Regional source availability when the publisher declines calls."""

from dataclasses import replace
from datetime import date

import pytest

from stratbox.domains.russia.cbr.common.publications import ESCROW_INDEX, SORS_INDEX
from stratbox.sdk import DataSpace
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.space.test_regional_archive import _LEGAL, _write
from tests.integration.standard_routes.test_regional_economy import project_finance_workbook
from tests.integration.space.test_regional_prepare import DEBT, ESCROW, ISSUANCE, _index

_AS_OF = '2026-12-17'


class _Denied(ResourceHTTP):
    """Decline both indexes while unrelated workbooks are absent."""
    all_denied = False

    def _value(self, request):
        if request.url in self.resources:
            return super()._value(request)
        self.requests.append(request.url)
        return b'Access denied', 'text/html'

    def _response(self, request, *args, **kwargs):
        response = super()._response(request, *args, **kwargs)
        status = 403 if self.all_denied or request.url in (SORS_INDEX, ESCROW_INDEX) else 404
        return response if request.url in self.resources else replace(response, status_code=status)


def test_refused_indexes_explain_empty_delivery_and_allow_a_fresh_retry(tmp_path):
    http = _Denied({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        plan = space.prepare('regional_mart', as_of=_AS_OF)
        report = space.preflight(plan, discover=True)
        assert any(item.action == 'unchecked' and item.target == ESCROW for item in report.items)
        result = space.run(plan)
        assert result.outcome == 'failed' and not result.downloads()
        assert not (tmp_path / 'wiki').exists()
        assert len(result.manifest['missing']) == 22
        access = result.manifest['metrics']['acquisition']
        assert access['selected'] == {'originals': 0, 'records': 0}
        assert not access['fallback_targets']
        assert set(access['denied_targets']) >= {DEBT, ISSUANCE, ESCROW}
        assert access['failed_targets'][ESCROW] == {'http.forbidden': 1}
        assert 'originals/russia/authorities/cbr/project-finance' in access['folders']
        assert http.requests.count(SORS_INDEX) == http.requests.count(ESCROW_INDEX) == 1
        assert any('HTTP 403' in item for item in result.manifest['warnings'])
        assert space.open_result('regional_mart', result.run_id).manifest['metrics']['acquisition'] == access

        url = 'https://www.cbr.ru/vfs/statistics/bank_sector/escrow_01082026.xlsx'
        http.resources.update({ESCROW_INDEX: _index(url), url: (project_finance_workbook(), 'application/octet-stream')})
        again = space.run('regional_mart', as_of=_AS_OF)
        assert again.outcome == 'partial' and len(again.downloads()) == 3
        assert ESCROW not in again.manifest['metrics']['acquisition']['denied_targets']
        assert http.requests.count(ESCROW_INDEX) == 2 and http.requests.count(url) == 1


def test_refused_refresh_keeps_valid_original_and_archived_records_and_freezes_the_diagnostics(tmp_path):
    http = _Denied({})
    _write(tmp_path / 'regional-archive/2026-12-01_1-YUR.csv', _LEGAL)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        (space.incoming(ESCROW) / '01082026.xlsx').write_bytes(project_finance_workbook())
        result = space.run('regional_mart', as_of=_AS_OF, prepare='refresh')
        assert result.outcome == 'partial' and len(result.downloads()) == 3
        assert not result.original_refs
        assert {ref.metadata['target'] for ref in result.records_refs} == {'fns.1yur', ESCROW}
        access = result.manifest['metrics']['acquisition']
        assert access['selected'] == {'originals': 0, 'records': 2}
        assert access['fallback_targets'] == [ESCROW]
        assert ESCROW in access['denied_targets']
        assert ESCROW not in result.manifest['missing']
        assert all('partial' in path.parts for path in result.downloads())
        requests = list(http.requests)
        replay = space.run('regional_mart', snapshot_id=result.snapshot_id)
        assert replay.manifest['metrics']['acquisition'] == access
        assert replay.downloads() == result.downloads()
        assert http.requests == requests
        strict = space.run('regional_mart', snapshot_id=result.snapshot_id, allow_partial=False)
        assert strict.outcome == 'failed' and not strict.downloads()
        assert all(path.exists() for path in result.downloads())


def _lose_representation(space, ref):
    space.store.path(ref).unlink()
    space.store.checked(f'.stratbox/objects/{ref.sha256[:2]}/{ref.sha256}').unlink()


def test_missing_record_can_fall_back_to_the_exact_original_but_never_override_a_pin(tmp_path):
    from stratbox.sdk.analytical.regional.inputs import sources

    day = '2026-08-01'
    with DataSpace.open(tmp_path, mode='offline') as space:
        result = space.run('scenario.series.refresh', target=ESCROW, issue=day,
                           material=project_finance_workbook(), filename='01082026.xlsx')
        original, = result.original_refs
        record, = result.records_refs
        cutoff = date(2026, 12, 1)
        selected, _ = sources(space, (ESCROW,), cutoff, None)
        assert selected == (record,)
        snapshot = space.store.snapshot(selected, metadata={})
        _lose_representation(space, record)
        selected, _ = sources(space, (ESCROW,), cutoff, None)
        assert selected == (original,)
        with pytest.raises(FileNotFoundError):
            sources(space, (ESCROW,), cutoff, snapshot)
        report = space.preflight('regional_mart', as_of=_AS_OF)
        chosen, = [d for d in report.items if d.target == ESCROW and d.issue == day]
        assert chosen.action == 'compute' and chosen.role == 'originals'
        result = space.run('regional_mart', as_of=_AS_OF)
        assert result.outcome == 'partial'
        assert len(result.downloads()) == 3 and not result.original_refs
        rebuilt, = result.records_refs
        assert rebuilt.metadata['source_sha256'] == original.sha256
        assert any('Using verified originals' in item for item in result.manifest['warnings'])


def test_lost_original_is_a_gap_without_erasing_other_inputs_or_reviving_old_revisions(tmp_path):
    _write(tmp_path / 'regional-archive/2026-12-01_1-YUR.csv', _LEGAL)
    http = _Denied({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        day = '2026-08-01'
        space.capture(ESCROW, day, b'older source', filename='01082026.xlsx')
        latest, = space.capture(ESCROW, day, project_finance_workbook(), filename='01082026.xlsx')
        _lose_representation(space, latest)
        result = space.run('regional_mart', as_of=_AS_OF)
        assert result.outcome == 'partial' and len(result.downloads()) == 3
        assert ESCROW in result.manifest['missing']
        assert not result.original_refs
        assert any('incomplete local deliveries' in message for message in result.manifest['warnings'])
        assert len(result.records_refs) == 1


def test_paused_local_admission_is_distinct_from_publisher_refusal(tmp_path):
    from stratbox.core.network import HttpFailure
    from stratbox.domains.russia.cbr.domain import DOMAIN
    from tests.integration.space.test_regional_online import _ROLLING

    class _Paused(_Denied):
        def exchange(self, request, *, cancelled=None):
            if request.url == DOMAIN.series[_ROLLING].publication.locator:
                return HttpFailure('origin_suspended', 'admission')
            return super().exchange(request, cancelled=cancelled)

        def exchange_into(self, request, sink, *, cancelled=None):
            if request.url == DOMAIN.series[_ROLLING].publication.locator:
                return HttpFailure('origin_suspended', 'admission')
            return super().exchange_into(request, sink, cancelled=cancelled)

    http = _Paused({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('regional_mart', as_of=_AS_OF)
        access = result.manifest['metrics']['acquisition']
        assert access['paused_targets'] == [_ROLLING]
        assert _ROLLING not in access['denied_targets']
        assert access['failed_targets'][_ROLLING] == {'http.origin_suspended': 1}
        assert DOMAIN.series[_ROLLING].publication.locator not in http.requests
        assert ESCROW in access['denied_targets']


def test_whole_host_denial_never_blocks_local_escrow_input(tmp_path):
    http = _Denied({})
    http.all_denied = True
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        (space.incoming(ESCROW) / '01082026.xlsx').write_bytes(project_finance_workbook())
        run = space.run('regional_mart', as_of=_AS_OF, prepare='refresh')
        assert run.outcome == 'partial' and len(run.downloads()) == 3
        access = run.manifest['metrics']['acquisition']
        assert access['fallback_targets'] == [ESCROW]
        assert access['paused_targets'] and access['denied_targets']
        guard = run.manifest['publisher_access']['www.cbr.ru']
        assert len(http.requests) == guard['forbidden'] == 5
        assert guard['suspended'] and guard['skipped'] > 0
