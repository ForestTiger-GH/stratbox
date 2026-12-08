"""Repeated state keeps its exact preceding accepted occurrence."""
from dataclasses import replace

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract, ReuseContract, SemanticPredicate
from stratbox.actions.model.graph import Condition
from stratbox.actions.plan.models import (
    BoundCommand, CommandTask, PreparedPlan, PreparedScope, RepeatTask, TemplateInput, ValueRef,
)
from stratbox.core.execution.service import ExecutionService
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.observability.projections.source_state import SourceStateIndex


CALLS = []


@pytest.fixture(autouse=True)
def reset_calls():
    CALLS.clear()


def increment(inputs, settings, context):
    CALLS.append(inputs['state'])
    return {'state': inputs['state'] + 1}


def unchanged(inputs, settings, context):
    return {'state': inputs['state']}


def command(method):
    return BoundCommand('command.fixture.repeat-' + method, MethodRef(__name__ + ':' + method), {},
        {'state': PortContract('state', int)}, {'state': PortContract('state', int)},
        reuse=ReuseContract(shareable=False, completed=False))


def plan(tasks, outputs):
    return authored_plan(PreparedPlan('repeat-dependencies', tuple(tasks), (), outputs,
        'repeat-dependencies', 'build'))


def repeated(*, initial=0, method='increment', passes=4, deps=()):
    template = plan((CommandTask('step', command(method), {'state': TemplateInput('state')}),),
        {'state': ValueRef('step', 'state')})
    return RepeatTask('repeat', template, initial, max_passes=passes,
        stop=SemanticPredicate('', 'minimum', passes), deps=deps)


def command_records(journal):
    return tuple(record for fact in journal.journal.read(limit=1000) if fact.kind == 'acceptance.committed'
        for record in journal.evidence.acceptance_records(fact)
        if record.get('accepted_value_id') and not record.get('forwarded'))


def assert_direct_chain(journal, records, *, initial=None):
    previous = initial
    for record in records:
        expected = () if previous is None else (previous,)
        assert record['dependency_uses'] == expected
        assert tuple(edge.dependency for edge in journal.evidence.dependencies(record['accepted_use_ref']).edges) == expected
        bindings = record['input_bindings']
        assert tuple(binding['accepted_use_ref'] for binding in bindings) == expected
        assert all(binding['input_name'] == 'state' for binding in bindings)
        assert all(binding['value_identity'] == binding['accepted_use_ref'].value_identity for binding in bindings)
        previous = record['accepted_use_ref']


def test_repeat_preserves_each_scalar_predecessor_as_a_direct_dependency():
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        with service.run(plan((repeated(),), {'state': ValueRef('repeat', 'state')})) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('state') == 4
            records = command_records(journal)
            assert len(records) == 4
            assert_direct_chain(journal, records)
            assert result.accepted_use('state') == records[-1]['accepted_use_ref']
            assert journal.usage()['edges'] == 3


def test_repeat_equal_payloads_select_only_the_immediate_accepted_predecessor():
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        loop = repeated(method='unchanged', passes=3)
        with service.run(plan((loop,), {'state': ValueRef('repeat', 'state')})) as result:
            assert result.outcome == 'failed'
            assert 'iteration.limit_without_convergence' in result.diagnostic_codes
            records = command_records(journal)
            assert len(records) == 3
            assert len({record['value_identity'] for record in records}) == 1
            assert len({record['accepted_use_ref'] for record in records}) == 3
            assert_direct_chain(journal, records)
            assert journal.usage()['edges'] == 2


def test_repeat_reserves_its_next_direct_edge_before_executing_another_pass():
    with StateEvidenceStore.memory(max_edges=2) as journal, ExecutionService(store=journal) as service:
        with service.run(plan((repeated(),), {'state': ValueRef('repeat', 'state')})) as result:
            assert result.outcome == 'failed'
            assert 'evidence.capacity_exhausted' in result.diagnostic_codes
            assert CALLS == [0, 1, 2]
            records = command_records(journal)
            assert len(records) == 3
            assert_direct_chain(journal, records)
            assert journal.usage()['edges'] == 2
            assert journal.usage()['work_reservations'] == 0


def test_repeat_keeps_established_convergence_after_scope_diagnostic_append_fails(monkeypatch):
    loop = repeated(passes=3)
    step = loop.template.tasks[0]
    optional = replace(step, task_id='optional', required=False, condition=Condition(False))
    scope = PreparedScope('checks', 'checks', 'operation', None, {}, {}, required_checks=('optional',))
    template = authored_plan(replace(loop.template, tasks=(step, optional), scopes=(scope,)))
    loop = replace(loop, template=template, stop=SemanticPredicate('', 'minimum', 1))

    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        append = journal._backend.append

        def append_fact(**record):
            if record['kind'] == 'diagnostic.emitted' and record['scope_id'] == 'repeat/pass1/checks':
                raise OSError('fixture refused the repeat scope diagnostic')
            return append(**record)

        monkeypatch.setattr(journal._backend, 'append', append_fact)
        handle = service.submit(plan((loop,), {'state': ValueRef('repeat', 'state')}))
        with handle.result(5) as result:
            assert result.outcome == 'failed'
            assert 'journal.publication_failed' in result.diagnostic_codes
            assert service.state == 'running'
            snapshot = handle.workload_snapshot()
            assert snapshot.finalization_status == 'finished'
            assert snapshot.workload.total_status == 'exact'
            assert snapshot.workload.total_commands == snapshot.workload.registered_commands == 2
            assert snapshot.expansion.registered_repeat_passes == 1
            assert snapshot.expansion.closed_unresolved_structures == 0


def test_repeat_chosen_seed_excludes_equal_decoy_and_protects_dependencies_after_reopen(tmp_path):
    directory = tmp_path / 'journal'
    with StateEvidenceStore.open(directory) as journal, ExecutionService(store=journal) as service:
        seed = CommandTask('seed', command('unchanged'), {'state': 0})
        decoy = CommandTask('decoy', command('unchanged'), {'state': 0})
        loop = repeated(initial=ValueRef('seed', 'state'), passes=3, deps=('seed', 'decoy'))
        with service.run(plan((seed, decoy, loop), {'state': ValueRef('repeat', 'state')})) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            records = command_records(journal)
            seed_record = next(record for record in records if record['origin_uses'][0][2] == 'seed')
            decoy_record = next(record for record in records if record['origin_uses'][0][2] == 'decoy')
            passes = tuple(record for record in records if record['origin_uses'][0][2].startswith('repeat/pass'))
            seed_ref, decoy_ref = seed_record['accepted_use_ref'], decoy_record['accepted_use_ref']
            assert seed_ref != decoy_ref and seed_ref.value_identity == decoy_ref.value_identity
            assert len(passes) == 3
            assert_direct_chain(journal, passes, initial=seed_ref)
            assert journal.usage()['edges'] == 3
            final_ref = result.accepted_use('state')
        SourceStateIndex(service.providers['source_state']).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        assert journal.retire_accepted((decoy_ref,)) == 1
        with pytest.raises(ValueError, match='evidence.retention_protected'):
            journal.retire_accepted((seed_ref,))
    with StateEvidenceStore.open(directory) as reopened:
        assert reopened.evidence.value(final_ref, max_bytes=65536) == 3
        assert_direct_chain(reopened, passes, initial=seed_ref)
        with pytest.raises(ValueError, match='evidence.retention_protected'):
            reopened.retire_accepted((seed_ref,))
