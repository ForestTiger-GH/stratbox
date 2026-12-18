"""Hierarchy, group slots and completion estimates keep their separate authorities."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import DomainCatalog
from stratbox.actions.model import Call, OutputRef
from stratbox.core.execution.estimation import EstimateJob, schedule_duration
from stratbox.core.observability.timing_history import TimingHistory
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk import ProgressGroup, StrategyBox
from stratbox.sdk.machine import progress_view
from stratbox.shared.data.expectations import AlternativeGroup, CoverageObservation, ExpectationSet

from test_execution_state import registered_run
from test_execution_workload import Gate, VALUE, WAIT, box_for, command, mapped, operation
from test_fulfillment import ACTION, MEMBERS, catalog


def test_nested_occurrences_have_exact_parent_and_keep_one_command_total():
    leaf = command()
    operation_a = operation('branch_a', (Call('echo', leaf.id, {'value': 1}),), {'value': OutputRef('echo')})
    operation_b = operation('branch_b', (Call('echo', leaf.id, {'value': 2}),), {'value': OutputRef('echo')})
    root = operation('publish_tree',
        (Call('a', operation_a.id), Call('b', operation_b.id)),
        {'first': OutputRef('a'), 'second': OutputRef('b')}, ports={'first': VALUE, 'second': VALUE})
    with box_for(leaf, operation_a, operation_b, root) as box:
        handle = box.submit(root.id)
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            top, = handle.scope_progress().rows
            page = handle.scope_progress(top.scope_id, limit=1)
            second = handle.scope_progress(top.scope_id, offset=page.next_offset, limit=1)
            assert page.state_revision == second.state_revision
            branch_a, branch_b = page.rows[0], second.rows[0]
            assert branch_a.parent_id == branch_b.parent_id == top.scope_id
            first, = handle.scope_progress(branch_a.scope_id).rows
            last, = handle.scope_progress(branch_b.scope_id).rows
            assert first.action_id == last.action_id == leaf.id
            assert first.task_id != last.task_id
            assert first.task_state == first.confirmed_outcome == 'succeeded'
            assert top.counts.workload.known_commands == 2
            assert box.session.scope_progress(handle.run_id).rows == (top,)
        assert handle.scope_progress().rows == (top,)
        with pytest.raises(KeyError):
            box.session.scope_progress(handle.run_id)


def test_declared_dynamic_hierarchy_publishes_only_real_branches():
    leaf = command()
    tree = mapped(leaf, (1, 2), window=1)
    with box_for(leaf, tree) as box:
        handle = box.submit(tree.id)
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            top, = handle.scope_progress().rows
            (node,) = handle.scope_progress(top.scope_id).rows
            assert node.kind == 'map' and node.children_known == 2
            assert not node.open_horizon
            children = handle.scope_progress(node.scope_id).rows
            assert len(children) == 2
            assert all(child.parent_id == node.scope_id for child in children)
            assert node.counts.workload.known_commands == 2


def test_operational_inventory_only_promotes_the_committed_record():
    expectation = ExpectationSet('test', 'explicit', MEMBERS[:1],
        alternatives=(AlternativeGroup('latest', MEMBERS[1:]),), closed=True)
    with StrategyBox(catalog=catalog('report'), domains=DomainCatalog({})) as box:
        handle = box.submit(ACTION, inputs={'expected': expectation,
            'observed': CoverageObservation((MEMBERS[0], MEMBERS[2]), True)})
        with handle.result(WAIT) as result:
            obligation, = handle.obligation_progress().rows
            record, = result.fulfillment().records
            assert obligation.expected == 2
            assert obligation.known_required == obligation.alternative_groups == 1
            assert obligation.status == 'recorded'
            assert obligation.counts == record.coverage.counts
            assert obligation.publication_ref == result.fulfillment().publication_refs[0]
            data = progress_view(handle, limit=1)
            assert data['logical']['planned'] == data['logical']['completed'] == 1
            assert data['obligations']['items'][0]['expectation_identity'] == expectation.identity
        assert handle.obligation_progress().rows == (obligation,)


def test_group_counts_slots_independently_of_commands_and_tracks_retries():
    leaf = command()
    group = ProgressGroup()
    group.declare('read', 'Read')
    group.declare('publish', 'Publish', depends_on=('read',), required=False)
    initial = group.progress()
    assert initial['logical']['total_status'] == 'open'
    assert initial['hierarchy']['known_slots'] == 2
    with box_for(leaf) as box:
        first = box.submit(leaf.id, inputs={'value': 1})
        group.attach('read', first)
        with first.result(WAIT) as result:
            assert result.outcome == 'succeeded'
        group.seal()
        progress = group.progress()
        assert progress['logical']['planned'] is None
        assert progress['hierarchy']['completed_slots'] == 1
        second = box.submit(leaf.id, inputs={'value': 2})
        group.attach('read', second, retry=True)
        with second.result(WAIT) as result:
            assert result.outcome == 'succeeded'
        group.skip('publish', 'Optional publication omitted.')
        final = group.progress()
        assert group.done()
        assert final['outcome']['state'] == 'succeeded'
        assert final['logical']['planned'] == 1
        assert final['hierarchy']['completed_slots'] == 2
        assert final['hierarchy']['items'][0]['attempts_retained'][0]['attempt'] == 1
        assert final['physical']['invocations_finished'] == 2
        assert final == group.progress()


def test_calibrated_intervals_account_for_dependencies_and_shared_resource_capacity(tmp_path):
    now = 15 * 86_400_000_000_000
    path = tmp_path / 'history.json'
    history = TimingHistory(path, clock_ns=lambda: now)
    for index in range(5):
        history.observe('f' * 64, str(index), 10)
    history.observe('f' * 64, '0', 100)
    history.observe('f' * 64, 'failed', 1000, successful=False)
    history.close()
    interval = TimingHistory(path, clock_ns=lambda: now).interval('f' * 64)
    assert (interval.p50, interval.p90, interval.sample_count) == (10, 10, 5)
    assert TimingHistory(path, clock_ns=lambda: 2 * now).interval('f' * 64) is None
    read = (('worker', 1), ('network', 1))
    first = EstimateJob('a', frozenset(), read, 10, 12)
    second = replace(first, task_id='b')
    final = EstimateJob('c', frozenset({'a', 'b'}), (('worker', 1),), 5, 6)
    batch = (first, second, final)
    assert schedule_duration(batch, {'worker': 2, 'network': 2}, percentile='p50') == 15
    assert schedule_duration(batch, {'worker': 1, 'network': 2}, percentile='p50') == 25
    assert schedule_duration(batch, {'worker': 2, 'network': 1}, percentile='p90') == 30


def test_run_estimate_requires_comparable_history_and_omits_cancelled_run():
    run = registered_run()
    task = run.tasks['step']
    with box_for(command()) as box:
        owner = box.session._coordinator
        assert owner._run_estimate(run) is None
        run.start_run()
        assert owner._run_estimate(run) is None
        for key in range(5):
            owner.timing_history.observe(run.command_timing_key(task, 'command'), str(key), 10)
            owner.timing_history.observe(run.finalization_timing_key(), str(key), 5)
        owner.timing_history.observe(run.finalization_timing_key(), 'failed', 100, successful=False)
        run.estimate_cache = None
        estimate = owner._run_estimate(run)
        assert estimate.remaining_lower_ns == estimate.remaining_upper_ns == 15
        assert estimate.sample_count == 5
        assert estimate.state_revision == run.revision
        run.request_cancel()
        assert owner._run_estimate(run) is None


def test_publication_gate_does_not_promote_live_coverage(monkeypatch):
    gate = Gate()
    with StateEvidenceStore.memory() as store, StrategyBox(
            catalog=catalog('report'), domains=DomainCatalog({}), store=store) as box:
        coordinator = box.session._coordinator
        commit = coordinator.acceptance_commit

        def gated_commit(**candidate):
            if candidate['data'].get('fulfillment_role') == 'final':
                gate.pause()
            return commit(**candidate)

        monkeypatch.setattr(coordinator, 'acceptance_commit', gated_commit)
        handle = box.submit(ACTION, inputs={'expected': ExpectationSet('test', 'open', MEMBERS),
                                           'observed': CoverageObservation(MEMBERS, True)})
        try:
            assert gate.entered.wait(WAIT)
            obligation, = handle.obligation_progress().rows
            assert obligation.expected is None and obligation.known_required == len(MEMBERS)
            assert obligation.status == 'awaiting_publication'
            assert obligation.counts is obligation.publication_ref is None
            assert not handle.fulfillment().records
        finally:
            gate.release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded'
            assert handle.obligation_progress().rows[0].status == 'recorded'


def _run_with_history(owner):
    run = registered_run()
    run.start_run()
    for sample in range(5):
        owner.timing_history.observe(run.command_timing_key(run.tasks['step'], 'command'), str(sample), 10)
        owner.timing_history.observe(run.finalization_timing_key(), str(sample), 5)
    return run


def test_estimate_cache_expires_when_another_run_acquires_a_worker():
    with box_for(command()) as box:
        owner = box.session._coordinator
        run = _run_with_history(owner)
        assert owner._run_estimate(run) is not None
        with owner._condition:
            foreign = owner.scheduler.acquire({'worker': 1})
        try:
            assert owner._run_estimate(run) is None
        finally:
            with owner._condition:
                owner.scheduler.release(foreign)
        assert owner._run_estimate(run) is not None


@pytest.mark.parametrize('change', ('cancel', 'close', 'resource'))
def test_slow_estimate_does_not_hold_condition_or_return_a_stale_result(monkeypatch, change):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    entered, resume = Event(), Event()
    with box_for(command()) as box, ThreadPoolExecutor(max_workers=1) as pool:
        owner = box.session._coordinator
        run = _run_with_history(owner)
        interval = owner.timing_history.interval

        def slow_interval(key):
            entered.set()
            assert resume.wait(WAIT)
            return interval(key)

        monkeypatch.setattr(owner.timing_history, 'interval', slow_interval)
        estimate = pool.submit(owner._run_estimate, run)
        try:
            assert entered.wait(WAIT)
            if change == 'close':
                box.session.close(wait=False)
            else:
                with owner._condition:
                    if change == 'cancel':
                        run.request_cancel()
                    else:
                        # Even an acquire/release pair invalidates the sampled cut.
                        owner.scheduler.release(owner.scheduler.acquire({'worker': 1}))
        finally:
            resume.set()
        assert estimate.result(WAIT) is None
        assert run.estimate_cache is None
