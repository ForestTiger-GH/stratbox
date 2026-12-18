"""Managed execution, batch semantics and publisher synchronization without live network."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.space.execution.batch import resume
from stratbox.sdk.space.acquisition.indexes import IndexPool
from stratbox.sdk.space.results.receipts import receipt
from stratbox.sdk.space.session import ManagedRun, new_progress
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.selection import IssueQuery
from stratbox.shared.errors.failures import ExecutionFailure
from tests.domains_target.fns.fixtures import encoded, fixture
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes


SME = {'target': 'fns.sme', 'issue': '2026-11-10'}
REFRESH = 'scenario.series.refresh'
BATCH = 'sources_batch'


def _sme(space):
    path = space.incoming('fns.sme') / 'manual.json'
    path.write_bytes(encoded(fixture(count=2)))
    return path


def test_retired_action_key_reopens_receipts_only(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        name = 'cascade.sources.refresh'
        old = receipt(space, name, ())
        assert space.open_result(name, old.run_id).actions() == ()
        with pytest.raises(ValueError, match=BATCH):
            space.prepare(name, members=[SME])
        assert space.describe_batch()['kind'] == 'space_task'
        with pytest.raises(ValueError, match='boolean'):
            space.prepare(BATCH, members=[dict(SME, required='false')])


def test_batch_prepares_each_child_once_and_binds_required(tmp_path, monkeypatch):
    with DataSpace.open(tmp_path, mode='offline') as space:
        _sme(space)
        args = [dict(SME), dict(target='fns.1yur', issue='2026-11-01', required=False)]
        plan = space.prepare(BATCH, members=args)
        args[1]['required'] = True
        assert space.prepare(BATCH, members=args).digest != plan.digest
        with pytest.raises(ValueError, match='binding'):
            space.run(replace(plan, children=tuple(reversed(plan.children))))
        monkeypatch.setattr(space, 'prepare', lambda *a, **k: pytest.fail('A frozen child was re-prepared'))
        space.preflight(plan)
        result = space.run(plan)
        assert result.outcome == 'partial'
        assert result.manifest['outcome']['coverage'] == 'partial'
        child, = result.children
        branch = child.manifest['space_lineage']
        assert branch['parent_id'] == result.run_id and branch['ordinal'] == 0
        assert branch['request_digest'] == plan.children[0][1].digest
        assert child.actions() and child.actions() == space.open_result(REFRESH, child.run_id).actions()
        assert space.open_batch_child(result.run_id, 0).run_id == child.run_id
        with pytest.raises(LookupError):
            space.open_batch_child(result.run_id, 1)
        with pytest.raises(ValueError):
            space.open_batch_child(result.run_id, -1)


def test_no_delivery_is_not_partial_success(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        run = space.run(BATCH, members=[dict(SME, required=False)])
        assert run.manifest['outcome'] == {'execution': 'failed', 'coverage': 'none'}


def test_session_observer_is_optional_and_reuse_invents_no_action(tmp_path):
    blocked, release = Event(), Event()
    seen = []

    def observe(fact):
        if fact.run_id:
            seen.append(fact.run_id)
            blocked.set()
            release.wait(10)
        raise RuntimeError('Optional consumer is broken.')

    try:
        with DataSpace.open(tmp_path, mode='offline') as space:
            path = _sme(space)
            handle = space.submit(REFRESH, observe=observe, **SME)
            assert blocked.wait(10)
            run = handle.result(timeout=10)
            assert run.outcome == 'succeeded' and run.run_id == handle.run_id
            actions = run.actions()
            assert actions and all(row['stream_id'] and row['retention'] == 'session' for row in actions)
            assert seen and set(seen) <= {row['run_id'] for row in actions}
            path.unlink()
            local = space.acquire(**SME)
            assert local.actions() == ()
            assert local.manifest['space_lineage']['basis'] == 'verified_selection'
    finally:
        release.set()


def test_profile_run_ids_belong_to_the_persistent_journal(tmp_path):
    fired = Event()
    with DataSpace.open(tmp_path, mode='offline') as space:
        sample = space.incoming('rosstat.short_term_indicators') / '2025-01.xlsx'
        sample.write_bytes(synthetic_kep2_bytes())
        handle = space.submit('kep2', issue='2025-01', observe=lambda fact: fired.set())
        result = handle.result(timeout=90)
        assert fired.wait(2)
        assert result.run_id == handle.run_id
        profile = [row for row in result.actions() if row['retention'] == 'profile']
        assert profile and {row['stream_id'] for row in profile} == {result.manifest['journal']['stream_id']}


def test_large_action_inventory_verifies_separate_attachment(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        plan = space.prepare(REFRESH, **SME)
        run = ManagedRun(space, plan, new_progress(plan.task))
        run._actions.extend({'run_id': str(index), 'stream_id': 'test'} for index in range(40))
        with run.activate():
            result = receipt(space, REFRESH, ())
        assert 'actions' not in result.manifest['space_lineage']
        assert len(space.open_result(REFRESH, run.run_id).actions()) == 40
        result.manifest_path.with_name('actions.json').write_text('[]')
        with pytest.raises(ValueError, match='inventory'):
            space.open_result(REFRESH, run.run_id)


@pytest.mark.parametrize('outcome', ['unknown', 'cancelled'])
def test_unsettled_outcome_preserves_previous_children_and_stops_admission(tmp_path, monkeypatch, outcome):
    with DataSpace.open(tmp_path, mode='offline') as space:
        _sme(space)
        series, calls = space._series, []

        def intercept(task, args):
            calls.append(task)
            if len(calls) == 2:
                raise ExecutionFailure('execution.result_unsuccessful', outcome=outcome)
            return series(task, args)

        monkeypatch.setattr(space, '_series', intercept)
        plan = space.prepare(BATCH, members=[SME, SME, SME])
        handle = space.submit(plan)
        with pytest.raises(ExecutionFailure) as caught:
            handle.result(timeout=30)
        assert caught.value.batch_run_id == handle.run_id
        saved = space.open_result(BATCH, caught.value.batch_run_id)
        assert saved.outcome == outcome and len(calls) == 2
        child, = saved.manifest['children']
        assert space.open_result(child['task'], child['run_id']).snapshot_id == child['snapshot']
        if outcome == 'unknown':
            assert saved.manifest['retry'] == 'reconcile_before_retry'
            with pytest.raises(ValueError, match='Reconcile'):
                resume(space, plan, saved.run_id)
            assert len(calls) == 2
        else:
            changed = space.prepare(BATCH, members=[SME, SME])
            with pytest.raises(ValueError, match='changed'):
                resume(space, changed, saved.run_id)
            assert len(calls) == 2
            monkeypatch.setattr(space, '_series', series)
            completed = resume(space, plan, saved.run_id)
            assert completed.run_id != saved.run_id and len(completed.children) == 3
            assert completed.children[0].run_id != child['run_id']
            assert completed.children[0].original_ref == saved.original_ref


@pytest.mark.parametrize('first_outcome', ['success', 'cancelled', 'failed', 'exception'])
def test_concurrent_readers_share_one_final_attempt_and_recover_after_cancellation(first_outcome):
    pool = IndexPool()
    entered, follower = Event(), Event()
    calls = []

    def read(inputs):
        calls.append('index' in inputs)
        if len(calls) == 1:
            entered.set()
            assert follower.wait(5)
            if first_outcome == 'exception':
                raise RuntimeError('unexpected interruption')
            if first_outcome != 'success':
                raise ExecutionFailure('http.forbidden', outcome=first_outcome)
        return {'evidence': inputs.get('index') or Material(b'index', 'text/html', 'first')}

    def second():
        follower.set()
        return pool.check('other', IssueQuery(ambiguity='report'), read, locator='page')

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(pool.check, 'first', IssueQuery(), read, locator='page')
        assert entered.wait(5)
        last = executor.submit(second)
        if first_outcome == 'success':
            assert first.result(5)['evidence'].source_id == 'first'
            assert last.result(5)['evidence'].source_id is None
            assert calls == [False, True]
        else:
            with pytest.raises(RuntimeError):
                first.result(5)
            if first_outcome == 'failed':
                with pytest.raises(ExecutionFailure):
                    last.result(5)
                assert calls == [False]
            else:
                assert last.result(5)['evidence'].data == b'index'
                assert calls == [False, False]


def test_mixed_batch_returns_each_requested_result_after_reopen(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        _sme(space)
        plan = space.prepare(BATCH, members=[
            dict(SME, action_id='operation.series.acquire'), dict(SME, product=True),
        ])
        result = space.run(plan)
        first, second = result.children
        expected = first.downloads() + second.downloads()
        assert len(expected) == 2 and result.downloads() == expected
        assert space.open_result(BATCH, result.run_id).downloads() == expected


def test_batch_cancel_reaches_active_analytical_member(tmp_path, monkeypatch):
    from stratbox.sdk.analytical.execution.progress import TaskCancelled
    from stratbox.sdk.space.execution import analytical

    active, release = Event(), Event()
    calls = []

    def delayed(space, task, args, observe, progress):
        calls.append(task)
        active.set()
        assert release.wait(10)
        progress.check()
        pytest.fail('A batch cancellation did not reach its analytical member.')

    monkeypatch.setattr(analytical, 'run_analytical', delayed)
    with DataSpace.open(tmp_path, mode='offline') as space:
        handle = space.submit(BATCH, members=[{'action_id': 'kep2'}, {'action_id': 'kep2'}])
        try:
            assert active.wait(10)
            status = handle.progress()
            assert status.run_id == handle.run_id and status.status == 'running'
            assert handle.cancel()
        finally:
            release.set()
        with pytest.raises(TaskCancelled) as caught:
            handle.result(timeout=15)
        assert calls == ['kep2']
        assert space.open_result(BATCH, caught.value.batch_run_id).outcome == 'cancelled'
        assert handle.progress().status == 'cancelled' and not handle.cancel()


def test_last_child_commit_survives_cancel_before_batch_receipt(tmp_path, monkeypatch):
    from stratbox.sdk.space.execution import batch

    with DataSpace.open(tmp_path, mode='offline') as space:
        _sme(space)
        original = batch._child

        def interrupt(space, branch):
            result = original(space, branch)
            assert branch.parent.progress.cancel()
            return result

        monkeypatch.setattr(batch, '_child', interrupt)
        handle = space.submit(BATCH, members=[SME])
        result = handle.result(timeout=30)
        assert result.outcome == 'cancelled' and not result.downloads()
        assert space.open_batch_child(result.run_id, 0).outcome == 'succeeded'
        assert handle.progress().logical['settled'] > 0
        assert not handle.cancel()
