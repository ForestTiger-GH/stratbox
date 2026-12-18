"""Closure, exact expansion order and output demand for one expanded body."""
from itertools import permutations

import pytest

from stratbox.actions.model import (
    Call, CollectCall, Condition, ControlInput, DispatchCall, GraphBody, InputRef,
    MapCall, OutputRef, RepeatUntil,
)
from stratbox.actions.preparation.dependencies import analyze_graph
from stratbox.shared.errors import StratboxValueError


def _scan_order(steps):
    """Reference behavior for a fully requested graph with explicit dependencies."""
    ordered, completed = [], set()
    while len(ordered) < len(steps):
        count = len(ordered)
        for step in steps:
            if step.step_id not in completed and set(step.depends_on) <= completed:
                ordered.append(step.step_id)
                completed.add(step.step_id)
        assert count < len(ordered)
    return tuple(ordered)


def test_dependency_order_matches_the_previous_full_scan_on_permutations():
    # A(B), B, C has order B, C, A. C is still eligible in the first pass.
    steps = tuple(Call(name, 'command.test', depends_on=parents) for name, parents in (
        ('A', ('B',)), ('B', ()), ('C', ()), ('D', ('B',)), ('E', ('A', 'D'))))
    for permuted in permutations(steps):
        body = GraphBody(permuted, {}, required_completions=('C', 'E'))
        analysis = analyze_graph(body, ())
        assert analysis.order == _scan_order(permuted)
        assert analysis.needed == {'A', 'B', 'C', 'D', 'E'}
        assert analysis.dependencies['E'] == {'A', 'D'}


def test_missing_steps_and_cycles_have_typed_diagnostics_only_when_reachable():
    for parents, code in [(('unknown',), 'graph.unknown_step'), (('self',), 'graph.cycle'),
                          (('other',), 'graph.cycle')]:
        body = GraphBody((Call('self', 'work', depends_on=parents),
                          Call('other', 'work', depends_on=('self',))), {'out': OutputRef('self')})
        assert analyze_graph(body, ()).order == ()
        with pytest.raises(StratboxValueError, match=code):
            analyze_graph(body, ('out',))


def test_a_deep_reverse_chain_does_not_consume_a_python_frame_per_step():
    names = tuple(map(str, range(2500)))
    steps = tuple(Call(name, 'work', depends_on=names[i+1:i+2]) for i, name in enumerate(names))
    body = GraphBody(steps, {}, required_checks=(names[0],))
    assert analyze_graph(body, ()).order == names[::-1]


def test_cut_and_unreachable_consumers_do_not_expand_ports_or_prerequisites():
    body = GraphBody((
        Call('source', 'read'),
        Call('supplied', 'load', {'part': OutputRef('source', 'supplied_port')}),
        Call('dead', 'extra', {'part': OutputRef('source', 'unused')}),
        Call('save', 'write', {'value': OutputRef('supplied'), 'source': OutputRef('source', 'live')}),
        Call('audit', 'check'),
        Call('finish', 'work'),
    ), {'unselected': OutputRef('source', 'ignored')}, required_effects=('save',),
        required_checks=('audit',), required_completions=('finish',))
    result = analyze_graph(body, (), {'supplied': {'value': 1}})
    assert result.order == ('source', 'save', 'audit', 'finish')
    assert result.used_ports['source'] == {'live'}
    assert result.dependencies['save'] == {'source', 'supplied'}
    assert 'save' not in result.used_ports
    with pytest.raises(TypeError):
        result.dependencies['save'] = frozenset()


def test_control_operands_and_template_captures_are_indexed_at_their_own_scope():
    def source(port):
        return OutputRef('source', port)

    body = GraphBody((
        Call('source', 'read'),
        Call('child', 'work', inputs={'x': (source('input'),)},
             parameters={'scale': source('parameter')}, target=source('target'),
             condition=Condition(ControlInput(source('enabled')))),
        MapCall('map', 'work', ControlInput(source('items')), inputs={'x': source('map_capture')}),
        DispatchCall('dispatch', ControlInput(source('selector')), {'csv': 'work'},
                     forwarded=source('material'), alternative_parameters={'csv': {'x': source('option')}}),
        RepeatUntil('repeat', GraphBody((), {'state': InputRef('state')}), source('initial'),
                    inputs={'seed': source('repeat_capture')}),
        CollectCall('collect', (OutputRef('child'), OutputRef('map', 'items'),
                                OutputRef('dispatch', 'dataset'), OutputRef('repeat', 'state'))),
    ), {'items': OutputRef('collect', 'items'), 'extra': source('extra')})
    result = analyze_graph(body, ('items', 'extra'))
    assert result.order == ('source', 'child', 'map', 'dispatch', 'repeat', 'collect')
    assert result.used_ports['source'] == {
        'input', 'parameter', 'target', 'enabled', 'items', 'map_capture',
        'selector', 'material', 'option', 'initial', 'repeat_capture', 'extra',
    }
    assert result.dependencies['collect'] == {'child', 'map', 'dispatch', 'repeat'}


def test_fixed_build_and_snapshot_preserve_gates_and_task_order_in_the_sealed_plan(monkeypatch):
    from dataclasses import replace
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import CommandDefinition, MethodRef, OperationDefinition, PortContract
    from stratbox.actions.plan.seal import verify_plan
    from stratbox.actions.preparation import compilation
    from stratbox.actions.preparation.verification import validate_catalog_binding

    value = PortContract('integer', int)
    leaf = CommandDefinition('command.fixture.order', inputs={'value': value},
        outputs={'value': value}, method=MethodRef('operator:neg'))
    steps = (Call('A', leaf.id, {'value': InputRef('value')}, depends_on=('B',)),
             Call('B', leaf.id, {'value': InputRef('value')}),
             Call('C', leaf.id, {'value': InputRef('value')}))
    action = OperationDefinition('operation.fixture.order', inputs={'value': value},
        outputs={'value': value}, body=GraphBody(steps, {'value': OutputRef('A')}, required_checks=('C',)))
    snapshot = catalog_snapshot(actions=ActionCatalog({leaf.id: leaf, action.id: action}),
                                domains=DomainCatalog({}))
    parameters = dict(snapshot=snapshot, inputs={'value': 3}, build_identity='fixture',
                      anchor='2026-01-01T00:00:00+00:00')
    actual = compilation.prepare(action.id, **parameters)

    def reference(body, *args, **kwargs):
        return replace(analyze_graph(body, *args, **kwargs), order=_scan_order(body.steps))

    monkeypatch.setattr(compilation, 'analyze_graph', reference)
    expected = compilation.prepare(action.id, **parameters)
    assert actual.fingerprint == expected.fingerprint
    assert [item.task_id for item in actual.tasks] == ['root/B', 'root/C', 'root/A']
    assert 'root/B' in actual.tasks[-1].deps
    assert 'root/C' in actual.scopes[-1].required_checks
    verify_plan(actual, expected_build='fixture', expected_catalog=snapshot.identity)
    validate_catalog_binding(actual, snapshot)
