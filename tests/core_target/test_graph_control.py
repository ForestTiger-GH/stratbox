"""Graph decisions verify exact inputs and authorize bounded child registration."""

from threading import Event

import pytest

from plan_helpers import authored_plan
from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (
    Call, CommandDefinition, Condition, DispatchCall, GraphBody, InputRef, MapCall, MethodRef,
    OperationDefinition, OutputRef, PortContract, RepeatUntil, ReuseContract,
    SemanticPredicate,
)
from stratbox.actions.plan.models import PreparedPlan, PreparedScope
from stratbox.core.execution.graph.control import GraphControl
from stratbox.core.execution.service import ExecutionService
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk import StrategyBox


VALUE = PortContract('value')
ITEMS = PortContract('items', tuple)
WAIT = 10


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def next_state(inputs, settings, context):
    current = inputs['state']['index'] + 1
    return {'state': {'index': current, 'converged': current == 3}}


def no_value(inputs, settings, context):
    return {}


def command(method='echo', *, ports=None):
    return CommandDefinition(f'command.fixture.control-{method}',
        method=MethodRef(f'{__name__}:{method}'), inputs=ports or {'value': VALUE},
        outputs=ports or {'value': VALUE}, reuse=ReuseContract(shareable=False, completed=False))


def operation(name, steps, outputs, *, inputs=None, ports=None, obligations=()):
    return OperationDefinition(f'operation.fixture.control-{name}', inputs=inputs or {},
        outputs=ports or {'value': VALUE}, body=GraphBody(steps, outputs, required_completions=obligations))


def fixture_box(store, *definitions):
    return StrategyBox(catalog=ActionCatalog({item.id: item for item in definitions}),
        domains=DomainCatalog({}), store=store)


def history(store, run_id):
    return store.journal.read(run_id=run_id, limit=1000)


def receipts(facts):
    return tuple(fact for fact in facts if fact.kind == 'graph.control_decided')


def test_condition_only_dependency_and_one_receipt_for_commands_and_scope():
    work = command()
    member = operation('chain', (Call('first', work.id, {'value': 11}),
        Call('second', work.id, {'value': OutputRef('first')})), {'value': OutputRef('second')})
    source = operation('predicate', (Call('predicate', work.id, {'value': {'enabled': True}}),
        Call('unused', work.id, {'value': False})),
        {'gate': OutputRef('predicate'), 'unused': OutputRef('unused')}, ports={'gate': VALUE, 'unused': VALUE})
    route = operation('inherited', (Call('source', source.id), Call('selected', member.id,
        condition=Condition(OutputRef('source', 'gate'), path='enabled'))), {'value': OutputRef('selected')})

    with StateEvidenceStore.memory() as store, fixture_box(store, work, member, source, route) as box:
        handle = box.submit(route.id)
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assert result.output('value') == 11
            assert not any('unused' in name for name in handle.snapshot()['tasks'])
            facts = history(store, result.run_id)
            decision, = receipts(facts)
            assert decision.data['kind'] == 'condition'
            assert decision.data['outcome'] == 'true'
            decision_id = decision.data['decision_id']
            linked = tuple(fact for fact in facts if decision_id in fact.data.get('control_decision_ids', ()))
            assert len([fact for fact in linked if fact.kind == 'scope.completed']) >= 1
            assert len([fact for fact in linked if fact.kind == 'work.started']) == 2


@pytest.mark.parametrize(('value', 'expected', 'outcome'), ((False, 0, 'false'), (0, False, 'false'),
    (None, None, 'true'), (False, False, 'true'), ('a', 'a', 'true')))
def test_condition_scalars_are_typed_and_none_is_present(value, expected, outcome):
    work = command()
    route = operation('scalar', (Call('fallback', work.id, {'value': 1}),
        Call('candidate', work.id, {'value': 2}, required=False,
            condition=Condition(value, equals=expected))),
        {'value': OutputRef('fallback')}, obligations=('candidate',))
    with StateEvidenceStore.memory() as store, fixture_box(store, work, route) as box:
        handle = box.submit(route.id)
        with handle.result(WAIT) as result:
            decision, = receipts(history(store, result.run_id))
            assert decision.data['outcome'] == outcome
            states = handle.snapshot()['tasks']
            state, = (status for task, status in states.items() if task.endswith('/candidate'))
            assert state == ('succeeded' if outcome == 'true' else 'skipped')


@pytest.mark.parametrize(('source_method', 'value', 'path', 'code'), (
    ('no_value', None, '', 'input.condition_unavailable'),
    ('echo', {'visible': True}, 'missing', 'graph.control_invalid'),
    ('echo', {'visible': True}, '', 'graph.control_invalid'),
))
def test_bad_condition_closes_locally(source_method, value, path, code):
    work, source = command(), command(source_method)
    route = operation('bad-input', (Call('source', source.id, {'value': value}, required=False),
        Call('candidate', work.id, {'value': 2}, required=False,
            condition=Condition(OutputRef('source'), path=path)),
        Call('independent', work.id, {'value': 17})),
        {'value': OutputRef('independent')}, obligations=('candidate',))
    definitions = {item.id: item for item in (work, source, route)}
    with StateEvidenceStore.memory() as store, fixture_box(store, *definitions.values()) as box:
        handle = box.submit(route.id)
        with handle.result(WAIT) as result:
            assert code in result.diagnostic_codes, result.diagnostics
            assert 'internal.error' not in result.diagnostic_codes
            states = handle.snapshot()['tasks']
            assert any(task.endswith('/independent') and state == 'succeeded' for task, state in states.items())
            assert not receipts(history(store, result.run_id))


def test_outer_false_does_not_evaluate_inner_condition():
    work = command()
    child = operation('inner', (Call('work', work.id, {'value': 3},
        condition=Condition(InputRef('gate'), path='would.be.invalid')),),
        {'value': OutputRef('work')}, inputs={'gate': VALUE})
    route = operation('short-circuit', (Call('selected', child.id, {'gate': {'unused': True}},
        condition=Condition(False), required=False), Call('fallback', work.id, {'value': 4})),
        {'value': OutputRef('fallback')}, obligations=('selected',))
    with StateEvidenceStore.memory() as store, fixture_box(store, work, child, route) as box:
        handle = box.submit(route.id)
        with handle.result(WAIT) as result:
            decision, = receipts(history(store, result.run_id))
            assert decision.data['outcome'] == 'false'
            assert 'graph.control_invalid' not in result.diagnostic_codes
            assert any(task.endswith('/selected/work') and state == 'skipped'
                for task, state in handle.snapshot()['tasks'].items())


def test_scope_only_condition_is_evaluated_when_finishing():
    scope = PreparedScope('outer', 'fixture.scope', 'operation', None, {'value': 1},
        {'value': VALUE}, condition=Condition(True))
    plan = authored_plan(PreparedPlan('scope-condition', (), (scope,), {'value': 1},
        'scope-condition', 'test'))
    with StateEvidenceStore.memory() as store, ExecutionService(store=store) as service:
        with service.run(plan, timeout=WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assert result.output('value') == 1
            facts = history(store, result.run_id)
            decision, = receipts(facts)
            assert decision.data['outcome'] == 'true'
            assert decision.scope_id == scope.scope_id
            assert any(fact.kind == 'scope.completed' and fact.scope_id == scope.scope_id
                and decision.data['decision_id'] in fact.data['control_decision_ids'] for fact in facts)


def map_fixture():
    work = command()
    route = operation('map', (Call('source', work.id, {'value': InputRef('items')}),
        MapCall('members', work.id, OutputRef('source'), item_input='value', output_port='value',
            max_items=60, window=3)), {'items': OutputRef('members', 'items')},
        inputs={'items': VALUE}, ports={'items': ITEMS})
    return work, route


@pytest.mark.parametrize('count', (0, 60, 61))
def test_map_has_one_bounded_membership_receipt_and_distinct_duplicate_indices(count, monkeypatch):
    work, route = map_fixture()
    values = tuple('https://fixture.invalid/private-body' for _ in range(count))
    identify = GraphControl.identity
    member_counts = []

    def count_membership_hash(control, value):
        if type(value) is tuple and value == values:
            member_counts.append(len(value))
        return identify(control, value)

    monkeypatch.setattr(GraphControl, 'identity', count_membership_hash)
    with StateEvidenceStore.memory() as store, fixture_box(store, work, route) as box:
        handle = box.submit(route.id, inputs={'items': values})
        with handle.result(WAIT) as result:
            facts = history(store, result.run_id)
            decisions = receipts(facts)
            admitted = tuple(fact for fact in facts if fact.kind == 'instance.admitted')
            snapshot = handle.workload_snapshot()
            if count > 60:
                assert result.outcome == 'failed' and 'map.item_limit' in result.diagnostic_codes
                assert not decisions and not admitted
                assert member_counts == []
                assert snapshot.expansion.registered_map_members == 0
                return
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assert result.output('items') == values
            decision, = decisions
            assert decision.data['kind'] == 'map' and decision.data['outcome'] == 'membership'
            assert decision.data['selection']['count'] == count
            assert member_counts == [count]
            assert 'https://fixture.invalid' not in repr(decision.data)
            assert len(repr(decision.data)) < 4096
            assert len(admitted) == snapshot.expansion.registered_map_members == count
            assert all(fact.data['decision_id'] == decision.data['decision_id'] for fact in admitted)
            assert [fact.data['member_index'] for fact in admitted] == list(range(count))
            completed, = (fact for fact in facts if fact.kind == 'map.completed')
            assert completed.scope_id == decision.scope_id and completed.scope_id


@pytest.mark.parametrize(('max_record_bytes', 'admitted'), [(16_384, False), (65_536, True)])
def test_composed_map_evidence_obeys_the_journal_record_budget(max_record_bytes, admitted):
    work = command()
    count = 65
    route = operation('composed-map', (
        Call('source', work.id, {'value': 7}),
        MapCall('members', work.id, (OutputRef('source'),) * count,
            item_input='value', output_port='value', window=4)),
        {'items': OutputRef('members', 'items')}, ports={'items': ITEMS})

    with StateEvidenceStore.memory(max_record_bytes=max_record_bytes) as store:
        with fixture_box(store, work, route) as box:
            with box.submit(route.id).result(WAIT) as result:
                facts = history(store, result.run_id)
                instances = tuple(fact for fact in facts if fact.kind == 'instance.admitted')
                if admitted:
                    assert result.outcome == 'succeeded', result.diagnostic_codes
                    decision, = receipts(facts)
                    occurrences = decision.data['sources'][0]['occurrences']
                    assert tuple(item['at'] for item in occurrences) == tuple((i,) for i in range(count))
                    assert result.output('items') == (7,) * count
                    assert len(instances) == count
                else:
                    assert result.outcome == 'failed'
                    assert 'graph.control_limit' in result.diagnostic_codes
                    assert not receipts(facts) and not instances


def test_unordered_map_is_rejected_without_a_membership_receipt():
    work, route = map_fixture()
    with StateEvidenceStore.memory() as store, fixture_box(store, work, route) as box:
        with box.submit(route.id, inputs={'items': {'first': 1, 'second': 2}}).result(WAIT) as result:
            assert result.outcome == 'failed'
            assert 'graph.control_invalid' in result.diagnostic_codes
            assert not receipts(history(store, result.run_id))


def test_nested_dispatch_receipts_are_scoped_to_their_map_instances():
    work = command()
    member = operation('dispatch', (DispatchCall('choose', InputRef('value'), {'file': work.id},
        input_name='value', output_port='value', selector_kind='acquisition_kind'),),
        {'value': OutputRef('choose')}, inputs={'value': VALUE})
    route = operation('nested-map', (MapCall('members', member.id, ('a.csv', 'b.csv'),
        item_input='value', output_port='value', window=1),), {'items': OutputRef('members', 'items')},
        ports={'items': ITEMS})
    with StateEvidenceStore.memory() as store, fixture_box(store, work, member, route) as box:
        with box.submit(route.id).result(WAIT) as result:
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assert result.output('items') == ('a.csv', 'b.csv')
            facts = history(store, result.run_id)
            decisions = receipts(facts)
            assert [fact.data['kind'] for fact in decisions] == ['map', 'dispatch', 'dispatch']
            branches = decisions[1:]
            assert len({fact.scope_id for fact in branches}) == 2
            assert len({fact.data['decision_id'] for fact in branches}) == 2
            assert all(fact.data['selection']['key'] == 'file' for fact in branches)
            admitted = {fact.data['decision_id'] for fact in facts if fact.kind == 'instance.admitted'}
            assert admitted == {fact.data['decision_id'] for fact in decisions}


@pytest.mark.parametrize(('max_passes', 'last_outcome'), ((3, 'converged'), (2, 'limit')))
def test_repeat_correlates_passes_and_stopping_reason_after_reopen(tmp_path, max_passes, last_outcome):
    commands = {'state': VALUE}
    work = command('next_state', ports=commands)
    route = operation('repeat', (RepeatUntil('loop', GraphBody((Call('next', work.id,
        {'state': InputRef('state')}),), {'state': OutputRef('next', 'state')}), {'index': 0},
        stop=SemanticPredicate('converged', 'equals', True), max_passes=max_passes),),
        {'state': OutputRef('loop', 'state')}, ports=commands)
    directory = tmp_path / 'journal'
    with StateEvidenceStore.open(directory) as store, fixture_box(store, work, route) as box:
        with box.submit(route.id).result(WAIT) as result:
            run_id = result.run_id
            if last_outcome == 'limit':
                assert result.outcome == 'failed'
                assert 'iteration.limit_without_convergence' in result.diagnostic_codes
            else:
                assert result.outcome == 'succeeded', result.diagnostic_codes
                assert result.output('state')['index'] == max_passes
    with StateEvidenceStore.open(directory) as store:
        facts = history(store, run_id)
        decisions = receipts(facts)
        assert [fact.data['outcome'] for fact in decisions] == ['start'] + ['continue'] * (max_passes - 1) + [last_outcome]
        admissions = tuple(fact for fact in facts if fact.kind == 'instance.admitted')
        assert [fact.data['decision_id'] for fact in admissions] == [fact.data['decision_id'] for fact in decisions[:-1]]
        assert all(facts.index(decision) < facts.index(admitted) for decision, admitted in zip(decisions, admissions))
        assessments = tuple(fact for fact in facts if fact.kind == 'iteration.assessed')
        assert [fact.data['decision_id'] for fact in assessments] == [fact.data['decision_id'] for fact in decisions[1:]]
        assert all(fact.scope_id for fact in assessments)


def test_cancellation_during_receipt_append_never_registers_map_members(monkeypatch):
    work, route = map_fixture()
    entered, release = Event(), Event()
    with StateEvidenceStore.memory() as store, fixture_box(store, work, route) as box:
        append = store._backend.append

        def gated_append(**fact):
            if fact['kind'] == 'graph.control_decided':
                entered.set()
                assert release.wait(WAIT), 'Control publication gate was never released'
            return append(**fact)

        monkeypatch.setattr(store._backend, 'append', gated_append)
        handle = box.submit(route.id, inputs={'items': (1, 2, 3)})
        try:
            assert entered.wait(WAIT)
            assert handle.workload_snapshot().expansion.known_map_members == 0
            handle.cancel()
        finally:
            release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == 'cancelled'
            facts = history(store, result.run_id)
            assert len(receipts(facts)) == 1
            assert not any(fact.kind == 'instance.admitted' for fact in facts)
            assert handle.workload_snapshot().expansion.registered_map_members == 0
        assert store.usage()['work_reservations'] == 0
