"""Literal controls do not inherit unrelated accepted uses of equal values."""
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from enum import Enum
from types import SimpleNamespace

import pytest

from test_logical_acceptance import command as evidence_command, identify, plan
from test_component_acceptance import bind, container_record, seed
from stratbox.actions.model import EvidenceRequirement, MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, ValueRef
from stratbox.core.execution.service import ExecutionService
from stratbox.core.execution.acceptance.index import AcceptedIndex
from stratbox.core.execution.values.owned import OwnedValues
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import Material


class Choice(str, Enum):
    selected = 'selected'


MATERIAL = Material(b'qualified scalar provenance fixture')
USE = identify({'material': MATERIAL}, None, None)['value'].source_uses[0]
CALLS = []


def emit(inputs, settings, context):
    return {'value': inputs['value']}


def inspect_use(inputs, settings, context):
    return {'value': (context.accepted_input('value') is not None,
        context.verify_source_use(USE))}


def counted_echo(inputs, settings, context):
    CALLS.append(1)
    return {'value': inputs['value']}


def work(method, *, source=False, reuse=False):
    return BoundCommand('command.fixture.scalar_provenance.' + method,
        MethodRef(__name__ + ':' + method, work_dependencies=() if reuse else None), {},
        {'value': PortContract('value'), **({'source': PortContract('source', IdentifiedMaterial)} if source else {})},
        {'value': PortContract('value')}, reuse=ReuseContract.deterministic_work(completed=True) if reuse else ReuseContract(),
        evidence_requirements=(EvidenceRequirement('source_use', ('value',)),) if method == 'inspect_use' else ())


def source_tasks():
    ports = {'material': PortContract('material', Material)}
    acquisition = evidence_command('acquisition', authority='acquisition', inputs=ports)
    qualified = replace(evidence_command('identify', authority='identification', inputs={**ports,
        'evidence': PortContract('evidence', FetchEvidence)}), qualified_method=True)
    return (CommandTask('acquire', acquisition, {'material': MATERIAL}),
        CommandTask('source', qualified, {'material': MATERIAL, 'evidence': ValueRef('acquire')},
            deps=('acquire',)))


SCALARS = (
    pytest.param(lambda: None, id='none'),
    pytest.param(lambda: 'ordinary', id='string'),
    pytest.param(lambda: b'ordinary', id='bytes'),
    pytest.param(lambda: True, id='boolean'),
    pytest.param(lambda: 7, id='integer'),
    pytest.param(lambda: 1.25, id='float'),
    pytest.param(lambda: Decimal('1.50'), id='decimal'),
    pytest.param(lambda: date(2026, 1, 2), id='date'),
    pytest.param(lambda: datetime(2026, 1, 2, tzinfo=timezone.utc), id='datetime'),
    pytest.param(lambda: time(12, 30), id='time'),
    pytest.param(lambda: timedelta(days=3, seconds=4), id='duration'),
    pytest.param(lambda: Choice.selected, id='string-enum'),
    pytest.param(lambda: pytest.importorskip('numpy').int64(7), id='numpy-integer'),
    pytest.param(lambda: pytest.importorskip('numpy').float64(1.25), id='numpy-float'),
    pytest.param(lambda: pytest.importorskip('numpy').bool_(True), id='numpy-boolean'),
    pytest.param(lambda: pytest.importorskip('numpy').complex64(1 + 2j), id='numpy-complex'),
    pytest.param(lambda: pytest.importorskip('numpy').datetime64('2026-01-02'), id='numpy-datetime'),
    pytest.param(lambda: pytest.importorskip('numpy').timedelta64(3, 'D'), id='numpy-duration'),
    pytest.param(lambda: pytest.importorskip('pandas').Timestamp('2026-01-02T00:00:00Z'), id='pandas-timestamp'),
    pytest.param(lambda: pytest.importorskip('pandas').Timedelta(days=3), id='pandas-duration'),
    pytest.param(lambda: pytest.importorskip('pandas').NA, id='pandas-missing'),
    pytest.param(lambda: pytest.importorskip('pandas').NaT, id='pandas-missing-time'),
)


@pytest.mark.parametrize('make_scalar', SCALARS)
def test_detached_scalar_has_no_incidental_authority_but_explicit_reference_keeps_it(make_scalar):
    scalar = make_scalar()
    values = OwnedValues(max_bytes=4 * 1024**2)
    source = values.seal(replace(MATERIAL, source_uses=(USE,)), 'fixture')
    record = container_record(values, 'scalar', scalar,
        {'source': (source, seed(values, source, 'source', True))})
    index = AcceptedIndex()
    index[record['id']] = record
    producer = SimpleNamespace(output_records={'value': record},
        output_uses={'value': SimpleNamespace(disposition='accepted', outcome='succeeded')})
    literal = bind(index, values, {'value': scalar})
    explicit = bind(index, values, {'value': scalar},
        references={'value': ValueRef('scalar')}, tasks={'scalar': producer})
    assert literal.records == ()
    assert literal.single('value', values.identity(scalar)) is None
    assert not literal.verify(USE, field='trusted_source_use_ids')
    assert explicit.single('value', values.identity(scalar))['id'] == record['id']
    assert explicit.verify(USE, field='trusted_source_use_ids')


@pytest.mark.parametrize('scalar', (7, Decimal('1.50'), date(2026, 1, 2)), ids=('integer', 'decimal', 'date'))
def test_runtime_scalar_context_preserves_only_explicit_producing_use(scalar):
    tasks = (*source_tasks(),
        CommandTask('scalar', work('emit', source=True),
            {'value': scalar, 'source': ValueRef('source')}, deps=('source',)),
        CommandTask('literal', work('inspect_use'), {'value': scalar}, deps=('scalar',)),
        CommandTask('reference', work('inspect_use'), {'value': ValueRef('scalar')}, deps=('scalar',)))
    with ExecutionService() as service:
        with service.run(plan(tasks, {'literal': ValueRef('literal'), 'reference': ValueRef('reference')})) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('literal') == (False, False)
            assert result.output('reference') == (True, True)


@pytest.mark.parametrize('container', ('direct', 'mapping', 'list'))
def test_detached_typed_material_keeps_qualified_use_among_plain_container_controls(container):
    with ExecutionService() as service:
        with service.run(plan(source_tasks(), {'value': ValueRef('source')})) as origin:
            assert origin.outcome == 'succeeded', origin.diagnostics
            material = origin.output()
            value = material if container == 'direct' else (
                {'payload': (7, {'material': material}), 'day': date(2026, 1, 2)} if container == 'mapping'
                else [None, b'control', Decimal('1.50'), (material, False)])
            with service.run(plan((CommandTask('probe', work('inspect_use'), {'value': value}),),
                    {'value': ValueRef('probe')})) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output()[1] is True
                if container == 'direct':
                    assert result.output()[0] is True


@pytest.mark.parametrize('value', (7, {'controls': (7, False, None, b'control'), 'day': date(2026, 1, 2)}),
    ids=('scalar', 'nested-controls'))
def test_completed_work_reuses_literal_controls_after_the_first_result_is_closed(value):
    CALLS.clear()
    prepared = plan((CommandTask('work', work('counted_echo', reuse=True), {'value': value}),),
        {'value': ValueRef('work')})
    with ExecutionService() as service:
        with service.run(prepared) as first:
            assert first.outcome == 'succeeded', first.diagnostics
            assert first.output() == value
        with service.run(prepared) as second:
            assert second.outcome == 'succeeded', second.diagnostics
            assert second.output() == value
            assert CALLS == [1]
            assert any(fact.kind == 'work.reused'
                for fact in service.journal.read(run_id=second.run_id))
