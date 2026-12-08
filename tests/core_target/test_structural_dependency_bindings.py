"""Structural selection preserves declared data occurrences and member paths."""
from enum import Enum
from types import SimpleNamespace

import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import (
    BoundCommand, CollectTask, CommandTask, DispatchTask, MapTask,
    PreparedPlan, TemplateInput, ValueRef,
)
from stratbox.core.execution.graph.expressions import resolve
from stratbox.core.execution.service import ExecutionService
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.errors.failures import ExecutionFailure


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def increment(inputs, settings, context):
    return {'value': inputs['value'] + 1}


def pair(inputs, settings, context):
    return {'value': (inputs['value'], inputs['value'])}


def command(method='echo'):
    return BoundCommand('command.fixture.binding-' + method, MethodRef(__name__ + ':' + method), {},
        {'value': PortContract('value')}, {'value': PortContract('value')},
        reuse=ReuseContract(shareable=False, completed=False))


def plan(tasks, output):
    return authored_plan(PreparedPlan('structural-bindings', tuple(tasks), (), {'value': output},
        'structural-bindings', 'build'))


def template(method='increment'):
    return plan((CommandTask('step', command(method), {'value': TemplateInput('item')}),), ValueRef('step'))


def records(journal):
    return {record['origin_uses'][0][2]: record for fact in journal.journal.read(limit=1000)
        if fact.kind == 'acceptance.committed' for record in journal.evidence.acceptance_records(fact)
        if record.get('accepted_value_id') and not record.get('forwarded')}


def assert_binding(journal, record, source, *, path='', identity=None):
    reference = source['accepted_use_ref']
    assert record['dependency_uses'] == (reference,)
    assert tuple(edge.dependency for edge in journal.evidence.dependencies(record['accepted_use_ref']).edges) == (reference,)
    assert record['input_bindings'] == ({'input_name': 'value', 'accepted_use_ref': reference,
        'value_identity': identity or reference.value_identity, 'field_path': path},)


def test_map_preserves_distinct_equal_declared_occurrences_and_excludes_decoy():
    tasks = tuple(CommandTask(name, command(), {'value': 0}) for name in ('left', 'right', 'decoy'))
    mapped = MapTask('map', template(), (ValueRef('left'), ValueRef('right')),
        item_output='value', window=1, deps=('left', 'right', 'decoy'))
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        with service.run(plan((*tasks, mapped), ValueRef('map', 'items'))) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('value') == (1, 1)
            accepted = records(journal)
            assert len({accepted[name]['value_identity'] for name in ('left', 'right', 'decoy')}) == 1
            assert_binding(journal, accepted['map/item0/step'], accepted['left'])
            assert_binding(journal, accepted['map/item1/step'], accepted['right'])
            assert journal.usage()['edges'] == 2


@pytest.mark.parametrize('sequence', ((7, 7), [7, 7]))
def test_map_container_ordinal_records_exact_parent_and_equal_sibling_paths(sequence):
    source = CommandTask('parent', command(), {'value': {'numbers': sequence}})
    mapped = MapTask('map', template(), ValueRef('parent', path='numbers'), item_output='value', window=1)
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        with service.run(plan((source, mapped), ValueRef('map', 'items'))) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('value') == (8, 8)
            accepted = records(journal)
            for index in range(2):
                assert_binding(journal, accepted[f'map/item{index}/step'], accepted['parent'],
                    path='numbers.' + str(index), identity=fingerprint(7))
            assert journal.usage()['edges'] == 2


def test_nested_map_selects_exact_forwarded_equal_container_before_member_projection():
    first = MapTask('first', template('pair'), (0, 0), item_output='value', window=1)
    inner = MapTask('inner', template(), TemplateInput('item'), item_output='value', window=1)
    second = MapTask('second', plan((inner,), ValueRef('inner', 'items')),
        ValueRef('first', 'items'), item_output='value', window=1)
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        with service.run(plan((first, second), ValueRef('second', 'items'))) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('value') == ((1, 1), (1, 1))
            accepted = records(journal)
            assert accepted['first/item0/step']['value_identity'] == accepted['first/item1/step']['value_identity']
            for outer in range(2):
                for inner in range(2):
                    assert_binding(journal, accepted[f'second/item{outer}/inner/item{inner}/step'],
                        accepted[f'first/item{outer}/step'], path=str(inner), identity=fingerprint(0))
            assert journal.usage()['edges'] == 4


def test_map_of_collected_equal_outputs_keeps_exact_membership():
    tasks = tuple(CommandTask(name, command(), {'value': 0}) for name in ('left', 'right'))
    collect = CollectTask('collect', (ValueRef('left'), ValueRef('right')))
    mapped = MapTask('map', template(), ValueRef('collect', 'items'), item_output='value', window=1)
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        with service.run(plan((*tasks, collect, mapped), ValueRef('map', 'items'))) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            accepted = records(journal)
            assert_binding(journal, accepted['map/item0/step'], accepted['left'])
            assert_binding(journal, accepted['map/item1/step'], accepted['right'])
            assert journal.usage()['edges'] == 2


def test_acquisition_dispatch_forwards_the_exact_accepted_request_expression():
    tasks = tuple(CommandTask(name, command(), {'value': 'fixture.dat'}) for name in ('selected', 'decoy'))
    dispatch = DispatchTask('dispatch', ValueRef('selected'), {'file': template('echo')},
        input_name='item', output_port='value', selector_kind='acquisition_kind', deps=('selected', 'decoy'))
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        with service.run(plan((*tasks, dispatch), ValueRef('dispatch', 'value'))) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('value') == 'fixture.dat'
            accepted = records(journal)
            assert_binding(journal, accepted['dispatch/file/step'], accepted['selected'])
            assert journal.usage()['edges'] == 1


class FixtureFormat(str, Enum):
    CSV = 'csv'
    __str__ = str.__str__


@pytest.mark.parametrize('format_name', ('csv', FixtureFormat.CSV), ids=('text', 'text-enum'))
def test_material_dispatch_binds_forwarded_data_without_promoting_selector_authority(format_name):
    material = Material(b'a,b\n1,2\n')
    tasks = (CommandTask('material', command(), {'value': material}),
        CommandTask('decoy', command(), {'value': material}),
        CommandTask('inspection', command(), {'value': MaterialInspection(material.identity, format_name)}))
    dispatch = DispatchTask('dispatch', ValueRef('inspection'), {'csv': template('echo')},
        input_name='item', output_port='value', forwarded=ValueRef('material'),
        deps=('material', 'decoy', 'inspection'))
    with StateEvidenceStore.memory() as journal, ExecutionService(store=journal) as service:
        handle = service.submit(plan((*tasks, dispatch), ValueRef('dispatch', 'value')))
        with handle.result(3) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('value').data == material.data
            workload = handle.workload_snapshot()
            assert workload.expansion.registered_dispatch_branches == 1
            assert workload.workload.outcomes.succeeded == workload.workload.total_commands == 4
            accepted = records(journal)
            assert_binding(journal, accepted['dispatch/csv/step'], accepted['material'])
            assert accepted['inspection']['accepted_use_ref'] not in accepted['dispatch/csv/step']['dependency_uses']
            assert journal.usage()['edges'] == 1


@pytest.mark.parametrize('path', ('-1', '01', '2', '1.0', '１', '1' * 10000))
def test_sequence_projection_accepts_only_an_existing_canonical_ordinal(path):
    run = SimpleNamespace(tasks={'parent': SimpleNamespace(outputs={'value': (10, 20)})})
    with pytest.raises(ExecutionFailure, match='value.field_projection_required'):
        resolve(run, ValueRef('parent', path=path))
