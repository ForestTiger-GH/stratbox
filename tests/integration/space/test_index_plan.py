"""Publisher index lifetime, shared final attempts and recoverable cascade members."""
import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.space.acquisition import indexes as _space_indexes
from stratbox.sdk.notebook import publication_review
from stratbox.shared.errors.failures import ExecutionFailure
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
from tests.integration.space.test_history_index_outage import _blocked
from tests.integration.space.test_history_reuse import (
    SOURCE, SOURCES, _AUGUST, _BASE, _JULY, _MEDIA, _ten_measure_publication, _url,
)


@pytest.mark.parametrize('status,code', [
    (403, 'http.forbidden'), (429, 'http.rate_limited'), (503, 'http.server_error'),
])
def test_one_final_index_failure_per_attempt_with_and_without_discovery(tmp_path, status, code):
    index = _url(SOURCES['debt'])
    http = _blocked(index)
    http.statuses[index] = status
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        plan = space.prepare('industry_apk')
        for stage in ('preflight', 'execution'):
            if stage == 'preflight':
                review = space.preflight(plan, discover=True)
                assert [item.reason for item in review.items] == [code, code]
            result = space.run(plan)
            assert result.outcome == 'failed' and not result.product_refs
            assert result.manifest['publisher_index_failures'] == {stage: {code: 1}}
            assert any(code in line and stage in line for line in publication_review(result.manifest))
            if status == 403:
                assert result.manifest['publisher_access']['www.cbr.ru']['forbidden'] == 1
            assert result.manifest['parallelism']['http_traffic']['calls'] == int(stage == 'execution')
            assert http.requests == [index] * (1 if stage == 'preflight' else 2)


def test_different_selection_rechecks_even_a_recent_denial(tmp_path):
    index, august = _url(SOURCE), _BASE + '01082022.xlsx'
    http = _blocked(index)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        july = space.prepare('escrow_history', issues=(_JULY,))
        review = space.preflight(july, discover=True)
        assert review.counts == {'unchecked': 1, 'need_index': 1}
        http.statuses[index] = 200
        http.resources[index] = f'<a href="{august}">August</a>'.encode(), 'text/html'
        http.resources[august] = _ten_measure_publication(), _MEDIA
        plan = space.prepare('escrow_history', issues=(_AUGUST,))
        assert space.preflight(plan, discover=True).counts == {'fetch': 1}
        result = space.run(plan)
        assert result.outcome == 'succeeded' and len(result.product_refs) == 1
        assert http.requests == [index, index, august]
        assert 'publisher_access' not in result.manifest and 'publisher_index_failures' not in result.manifest


def test_index_age_is_per_observation_and_cache_hits_do_not_refresh_it(tmp_path, monkeypatch):
    now = 1
    monkeypatch.setattr(_space_indexes, 'monotonic', lambda: now)
    index = _url(SOURCE)
    http = _blocked(index)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        plan = space.prepare('escrow_history')
        space.preflight(plan, discover=True)
        now = 60
        space.preflight(plan, discover=True)
        assert http.requests == [index]
        now = 61
        space.preflight(plan, discover=True)
        assert http.requests == [index, index]
        now = 121
        result = space.run(plan)
        assert http.requests == [index] * 3
        assert result.manifest['publisher_index_failures'] == {'execution': {'http.forbidden': 1}}
        assert result.manifest['publisher_access']['www.cbr.ru']['forbidden'] == 1


def test_preview_crossing_a_deadline_does_not_extend_other_entries(monkeypatch):
    from types import SimpleNamespace

    now = 1
    monkeypatch.setattr(_space_indexes, 'monotonic', lambda: now)
    plan = SimpleNamespace(binding='space', digest='plan')
    pool = _space_indexes.IndexPool()
    pool.begin(plan, preview=True)
    from stratbox.shared.data.materials.carriers import Material
    from stratbox.shared.data.selection import IssueQuery

    def observe(address):
        pool.check(address, IssueQuery(), lambda _: {'evidence': Material(b'x', 'text/html')}, locator=address)

    observe('first')
    now = 60
    pool.begin(plan, preview=True)
    assert pool.observed('first') is not None
    now = 62
    observe('second')
    now = 63
    pool.begin(plan, preview=True)
    assert pool.observed('first') is None and pool.observed('second') is not None
    now = 122
    pool.begin(plan, preview=False)
    assert pool.observed('second') is None


def test_successful_index_in_a_series_operation_serves_the_next_selection(tmp_path):
    index = _url(SOURCE)
    july, august = _BASE + '01072022.xlsx', _BASE + '01082022.xlsx'
    http = _blocked(index)
    http.statuses[index] = 200
    http.resources[index] = f'<a href="{july}">July</a><a href="{august}">August</a>'.encode(), 'text/html'
    http.resources[july] = _ten_measure_publication(), _MEDIA
    http.resources[august] = _ten_measure_publication(), _MEDIA
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('sources_batch', members=[
            {'action_id': 'operation.series.acquire', 'target': SOURCE, 'issue': _JULY},
            {'action_id': 'escrow_history', 'issues': (_AUGUST,)},
        ])
        assert result.outcome == 'succeeded' and len(result.original_refs) == 2
        assert http.requests == [index, july, august]


@pytest.mark.parametrize('required', [False, True])
def test_independent_member_runs_after_shared_analytical_and_series_failure(tmp_path, required):
    index = _url(SOURCE)
    http = _blocked(index)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        local = space.incoming('rosstat.short_term_indicators') / '2025-01.xlsx'
        local.write_bytes(synthetic_kep2_bytes())
        plan = space.prepare('sources_batch', members=[
            {'action_id': 'escrow_history', 'required': False},
            {'action_id': 'operation.series.acquire', 'target': SOURCE, 'issue': _JULY, 'required': required},
            {'action_id': 'scenario.series.refresh', 'target': SOURCE, 'issue': _AUGUST, 'required': False},
            {'action_id': 'kep2', 'issue': '2025-01'},
        ])
        result = space.run(plan)
        assert result.outcome == ('failed' if required else 'partial')
        assert http.requests == [index]
        assert [child.outcome for child in result.children] == ['failed', 'failed', 'failed', 'succeeded']
        assert result.children[-1].downloads() and result.product_refs
        assert bool(result.downloads()) is not required
        parent = space.open_result(plan.task, result.run_id)
        assert [row['ordinal'] for row in parent.manifest['failures']] == [0, 1, 2]
        for error in parent.manifest['failures'][1:]:
            assert error['error'] == 'http.forbidden'
            failed = space.open_result(error['action'], error['run_id'])
            assert failed.outcome == 'failed' and not failed.downloads()
            assert failed.manifest['journal']['diagnostic_counts'] == {'http.forbidden': 1}


def test_member_cannot_swallow_cancellation_coordinator_or_integrity_errors(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path) as space:
        plan = space.prepare('sources_batch', members=[
            {'action_id': 'operation.series.acquire', 'target': SOURCE, 'required': False}, SOURCE])
        for failure in (ExecutionFailure('http.forbidden', outcome='cancelled'),
                        ExecutionFailure('execution.coordinator_failed'),
                        ExecutionFailure('http.stream_identity_mismatch'),
                        ExecutionFailure('source.acquisition_evidence_conflict'),
                        ValueError('Retained object identity conflict')):
            calls = []

            def stop(*args):
                calls.append(args)
                raise failure

            monkeypatch.setattr(space, '_series', stop)
            with pytest.raises(type(failure)) as caught:
                space.run(plan)
            assert caught.value is failure and len(calls) == 1


def test_domain_failure_is_scoped_to_its_member(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path) as space:
        def malformed(*args):
            raise ExecutionFailure('cbr.escrow_table_unresolved')

        monkeypatch.setattr(space, '_series', malformed)
        result = space.run('sources_batch', members=[{'target': SOURCE, 'required': False}])
        assert result.manifest['outcome'] == {'execution': 'failed', 'coverage': 'none'}
        assert result.manifest['failures'][0]['error'] == 'cbr.escrow_table_unresolved'
