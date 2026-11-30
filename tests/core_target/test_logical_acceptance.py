"""Equal payloads keep distinct authority, and private candidates grant none."""
from dataclasses import replace
from datetime import datetime, timezone
from threading import Event
import pytest

from plan_helpers import authored_plan
from test_execution_adversarial import GateJournal
from stratbox.actions.model import LogicalOutputPolicy, MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, PreparedScope, ValueRef
from stratbox.core.execution.service import ExecutionService
from stratbox.core.observability.journal.stream import FileJournal, MemoryJournal
from stratbox.core.observability.projections.source_state import SourceStateIndex
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.errors import StratboxValueError


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def inspection(inputs, settings, context):
    return {'value': MaterialInspection(inputs['material'].identity, 'csv')}


def verify_inspection(inputs, settings, context):
    accepted = context.accepted_input('inspection')
    return {'value': (context.verify_material_inspection(inputs['inspection'], inputs['material']),
        accepted['produced_by'] if accepted else None)}


def two_outputs(inputs, settings, context):
    return {'left': MaterialInspection(inputs['material'].identity, 'csv'), 'right': 2}


def acquisition(inputs, settings, context):
    return {'value': FetchEvidence('request', datetime(2026, 1, 1, tzinfo=timezone.utc),
        200, inputs['material'].identity)}


def two_acquisitions(inputs, settings, context):
    return {'left': acquisition(inputs, settings, context)['value'], 'right': 2}


def identify(inputs, settings, context):
    material = inputs['material']
    use = SourceUse(SourceCoordinate('fixture.source', issue_id='2026-01', asset_id='table',
        material_identity=material.identity), 'material', 'verified')
    return {'value': IdentifiedMaterial(material, SourceClaim('fixture.source', '2026-01', 'table', 'verified'),
        Assessment(qualifications=frozenset({'verified_source'})), (use,))}


def verify_source(inputs, settings, context):
    return {'value': context.verify_source_use(inputs['material'].source_uses[0])}


def command(method, *, authority='none', inputs=None, outputs=None):
    return BoundCommand('command.fixture.' + method + '.' + authority,
        MethodRef(__name__ + ':' + method), {}, inputs or {}, outputs or {'value': PortContract('value')},
        reuse=ReuseContract(shareable=False), logical_output=LogicalOutputPolicy(authority=authority))


def plan(tasks, outputs, scopes=()):
    return authored_plan(PreparedPlan('logical.acceptance', tuple(tasks), tuple(scopes), outputs,
        'logical.acceptance', 'test'))


def test_forwarded_equal_content_keeps_each_producers_accepted_use_identity():
    work = command('echo', inputs={'value': PortContract('integer', int)})
    tasks = (CommandTask('a', work, {'value': 1}, scope_id='a-scope'),
        CommandTask('b', work, {'value': 1}, deps=('a',), scope_id='b-scope'))
    outputs = {'left': ValueRef('a'), 'right': ValueRef('b')}
    scope = PreparedScope('root', 'operation.fixture.equal', 'operation', None, outputs,
        {name: PortContract('integer', int) for name in outputs}, required_tasks=('a', 'b'))
    with ExecutionService() as service:
        with service.run(plan(tasks, outputs, (scope,))) as result:
            assert result.outcome == 'succeeded'
            facts = {(fact.scope_id, fact.output_name): fact.data for fact in
                service.journal.read(run_id=result.run_id) if fact.kind == 'output.accepted'}
            a, b = facts[('a-scope', 'value')], facts[('b-scope', 'value')]
            assert a['value_identity'] == b['value_identity']
            assert a['accepted_value_id'] != b['accepted_value_id']
            assert facts[('root', 'left')]['accepted_value_id'] == a['accepted_value_id']
            assert facts[('root', 'right')]['accepted_value_id'] == b['accepted_value_id']
            for name in ('left', 'right'):
                assert facts[('root', name)]['output_authority_epoch'] == 1
                assert facts[('root', name)]['producer_action_id'] == work.id
            assert len(service._coordinator.acceptance.records) == 2


@pytest.mark.parametrize('trusted_first', (True, False))
def test_equal_content_from_an_unqualified_producer_never_borrows_inspection_authority(trusted_first):
    material = Material(b'a,b\n1,2\n')
    inputs = {'material': PortContract('material', Material)}
    trusted = command('inspection', authority='inspection', inputs=inputs)
    unqualified = command('inspection', inputs=inputs)
    ordered = (('trusted', trusted), ('unqualified', unqualified)) if trusted_first else (
        ('unqualified', unqualified), ('trusted', trusted))
    tasks = [CommandTask(name, work, {'material': material}, deps=(ordered[0][0],) if index else ())
        for index, (name, work) in enumerate(ordered)]
    probe = command('verify_inspection', inputs={'inspection': PortContract('inspection', MaterialInspection),
        'material': PortContract('material', Material)})
    tasks.extend(CommandTask(name + '-check', probe, {'inspection': ValueRef(name), 'material': material},
        deps=tuple(key for key, _ in ordered)) for name in ('trusted', 'unqualified'))
    with ExecutionService() as service:
        with service.run(plan(tasks, {name: ValueRef(name + '-check') for name in ('trusted', 'unqualified')})) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('trusted') == (True, trusted.id)
            assert result.output('unqualified') == (False, unqualified.id)


def test_source_claim_qualification_follows_its_input_use_even_when_durable_content_matches():
    material = Material(b'published table')
    material_port = {'material': PortContract('material', Material)}
    acquired = command('acquisition', authority='acquisition', inputs=material_port)
    qualified = replace(command('identify', authority='identification', inputs={**material_port,
        'evidence': PortContract('evidence', FetchEvidence)}), qualified_method=True)
    asserted = command('identify', inputs=material_port)
    check = command('verify_source', inputs={'material': PortContract('identified', IdentifiedMaterial)})
    tasks = (CommandTask('acquire', acquired, {'material': material}),
        CommandTask('qualified', qualified, {'material': material, 'evidence': ValueRef('acquire')}, deps=('acquire',)),
        CommandTask('asserted', asserted, {'material': material}, deps=('qualified',)),
        CommandTask('check-qualified', check, {'material': ValueRef('qualified')}, deps=('asserted',)),
        CommandTask('check-asserted', check, {'material': ValueRef('asserted')}, deps=('asserted',)))
    class HistoricalState:
        def has_source_use(self, identity):
            return True
    with ExecutionService(providers={'source_state': HistoricalState()}) as service:
        with service.run(plan(tasks, {'qualified': ValueRef('check-qualified'),
                'asserted': ValueRef('check-asserted')})) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('qualified') is True
            assert result.output('asserted') is False


class RefuseSecondOutput(MemoryJournal):
    def __init__(self):
        super().__init__()
        self.output_count = 0

    def append(self, **record):
        if record['kind'] == 'output.accepted':
            self.output_count += 1
            if self.output_count == 2:
                raise StratboxValueError('journal.record_limit', context={'actual_bytes': 2048, 'limit_bytes': 1024})
        return super().append(**record)


def candidate_plan(material):
    work = command('two_outputs', authority='inspection', inputs={'material': PortContract('material', Material)},
        outputs={'left': PortContract('inspection', MaterialInspection), 'right': PortContract('integer', int)})
    probe = command('verify_inspection', inputs={'inspection': PortContract('inspection', MaterialInspection),
        'material': PortContract('material', Material)})
    return plan((CommandTask('candidate', work, {'material': material}),
        CommandTask('downstream', probe, {'inspection': ValueRef('candidate', 'left'), 'material': material},
            deps=('candidate',))), {'value': ValueRef('downstream')})


def test_failure_between_output_facts_keeps_history_without_candidate_authority():
    journal, material = RefuseSecondOutput(), Material(b'a,b\n1,2\n')
    with ExecutionService(journal=journal) as service:
        handle = service.submit(candidate_plan(material))
        with handle.result(3) as result:
            assert result.outcome == 'failed' and not result.outputs
            assert handle.snapshot()['tasks']['downstream'] == 'blocked'
            facts = [fact for fact in journal.read(run_id=result.run_id) if fact.kind == 'output.accepted']
            assert len(facts) == 1 and facts[0].output_name == 'left'
            assert facts[0].data['accepted_value_id'] not in service._coordinator.acceptance.records
            assert not service._coordinator.acceptance.records
            assert 'journal.publication_failed' in result.diagnostic_codes
        probe = command('verify_inspection', inputs={'inspection': PortContract('inspection', MaterialInspection),
            'material': PortContract('material', Material)})
        with service.run(plan((CommandTask('probe', probe, {'inspection': MaterialInspection(material.identity, 'csv'),
                'material': material}),), {'value': ValueRef('probe')})) as subsequent:
            assert subsequent.output() == (False, None)


def test_cancellation_during_output_append_cannot_publish_later_output_or_authority():
    journal = GateJournal('output.accepted')
    with ExecutionService(journal=journal) as service:
        handle = service.submit(candidate_plan(Material(b'a,b\n1,2\n')))
        try:
            assert journal.entered.wait(3)
            assert handle.cancel() is True
            assert not service._coordinator.acceptance.records
        finally:
            journal.release.set()
        with handle.result(3) as result:
            assert result.outcome == 'cancelled' and not result.outputs
            facts = [fact for fact in journal.read(run_id=result.run_id) if fact.kind == 'output.accepted']
            assert len(facts) == 1 and facts[0].output_name == 'left'
            assert not service._coordinator.acceptance.records


@pytest.mark.parametrize('interruption', ('second_append_failure', 'cancellation'))
def test_durable_first_output_remains_qualified_history_after_later_logical_interruption(tmp_path, interruption):
    material, entered, release = Material(b'observed body'), Event(), Event()
    first_evidence = acquisition({'material': material}, {}, None)['value']
    work = command('two_acquisitions', authority='acquisition',
        inputs={'material': PortContract('material', Material)},
        outputs={'left': PortContract('evidence', FetchEvidence), 'right': PortContract('integer', int)})
    prepared = plan((CommandTask('candidate', work, {'material': material}),),
        {'left': ValueRef('candidate', 'left'), 'right': ValueRef('candidate', 'right')})
    with FileJournal(tmp_path / 'journal') as journal:
        append = journal.append
        count = 0
        def interrupted_append(**record):
            nonlocal count
            if record['kind'] == 'output.accepted':
                count += 1
                if interruption == 'cancellation' and count == 1:
                    entered.set()
                    assert release.wait(5)
                if interruption == 'second_append_failure' and count == 2:
                    raise StratboxValueError('journal.record_limit', context={'actual_bytes': 2048, 'limit_bytes': 1024})
            return append(**record)
        journal.append = interrupted_append
        with ExecutionService(journal=journal) as service:
            handle = service.submit(prepared)
            if interruption == 'cancellation':
                try:
                    assert entered.wait(3)
                    assert handle.cancel() is True
                finally:
                    release.set()
            with handle.result(3) as result:
                assert result.outcome == ('cancelled' if interruption == 'cancellation' else 'failed')
                assert not result.outputs and not service._coordinator.acceptance.records
                facts = [fact for fact in journal.read(run_id=result.run_id) if fact.kind == 'output.accepted']
                assert len(facts) == 1 and facts[0].output_name == 'left'
                assert facts[0].data['producer_authority'] == 'acquisition'
                accepted_id = facts[0].data['accepted_value_id']
                assert accepted_id not in service._coordinator.acceptance.records
    # Output append is an individual durable commitment. An interrupted logical
    # task exposes no private candidates or terminal outputs, while replay keeps
    # the already qualified historical fact; there is no multi-output rollback.
    with FileJournal(tmp_path / 'journal') as replay, SQLiteSourceState(tmp_path / 'projection.sqlite') as state:
        SourceStateIndex(state).advance(replay)
        assert state.has_acquisition_evidence(fingerprint(first_evidence))
        assert len([fact for fact in replay.read() if fact.kind == 'output.accepted']) == 1
