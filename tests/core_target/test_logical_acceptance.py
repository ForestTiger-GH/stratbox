"""Equal payloads keep distinct authority, and private candidates grant none."""
from concurrent.futures import TimeoutError
from dataclasses import replace
from datetime import datetime, timezone
import sys
from threading import Event
from time import monotonic, sleep
from unittest.mock import Mock
import pytest

from plan_helpers import authored_plan
from stratbox.actions.model import EvidenceRequirement, LogicalOutputPolicy, MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, PreparedScope, ValueRef
from stratbox.core.execution.service import ExecutionService
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.sqlite import SQLiteStateEvidence
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.data.materials.acquisition import FetchEvidence
from stratbox.shared.data.materials.attribution import IdentifiedMaterial, SourceClaim
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery


def echo(inputs, settings, context):
    return {'value': inputs['value']}


SHARED_ENTERED, SHARED_RETURN = Event(), Event()


def shared_echo(inputs, settings, context):
    SHARED_ENTERED.set()
    assert SHARED_RETURN.wait(6)
    return echo(inputs, settings, context)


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


def verify_persisted_acquisition(inputs, settings, context):
    evidence = inputs['evidence']
    return {'value': (context.verify_acquisition_evidence(evidence),
        context.verify_acquisition_evidence(evidence, accepted_use_ref=inputs['reference']))}


PROOF_ENTERED, PROOF_QUERY, PROOF_READ, PROOF_RETURN = (Event() for _ in range(4))


def shared_persisted_acquisition(inputs, settings, context):
    PROOF_ENTERED.set()
    assert PROOF_QUERY.wait(8)
    output = verify_persisted_acquisition(inputs, settings, context)
    PROOF_READ.set()
    assert PROOF_RETURN.wait(8)
    return output


def command(method, *, authority='none', inputs=None, outputs=None, reusable=False):
    operations = {'verify_inspection': ('inspection', ('inspection',)),
        'verify_source': ('source_use', ('material',)),
        'verify_persisted_acquisition': ('acquisition', ('evidence', 'reference')),
        'shared_persisted_acquisition': ('acquisition', ('evidence', 'reference'))}
    requirement = operations.get(method)
    return BoundCommand('command.fixture.' + method + '.' + authority,
        MethodRef(__name__ + ':' + method, work_dependencies=() if reusable else None),
        {}, inputs or {}, outputs or {'value': PortContract('value')},
        reuse=ReuseContract.deterministic_work(completed=True) if reusable else ReuseContract(),
        evidence_requirements=(EvidenceRequirement(*requirement),) if requirement else (),
        logical_output=LogicalOutputPolicy(authority=authority))


def plan(tasks, outputs, scopes=()):
    return authored_plan(PreparedPlan('logical.acceptance', tuple(tasks), tuple(scopes), outputs,
        'logical.acceptance', 'test'))


def wait_for_task(handle, task_id, stage):
    deadline = monotonic() + 3
    while handle.snapshot()['tasks'][task_id] != stage and monotonic() < deadline:
        sleep(.002)
    assert handle.snapshot()['tasks'][task_id] == stage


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
            facts = {(fact.scope_id, record['output_name']): record for fact in
                service.journal.read(run_id=result.run_id) if fact.kind == 'acceptance.committed'
                for record in service.evidence.acceptance_records(fact)}
            a, b = facts[('a-scope', 'value')], facts[('b-scope', 'value')]
            assert a['value_identity'] == b['value_identity']
            assert a['accepted_value_id'] != b['accepted_value_id']
            assert facts[('root', 'left')]['accepted_value_id'] == a['accepted_value_id']
            assert facts[('root', 'right')]['accepted_value_id'] == b['accepted_value_id']
            for name in ('left', 'right'):
                assert facts[('root', name)]['output_authority_epoch'] == 2
                assert facts[('root', name)]['forwarded']
                assert 'source_uses' not in facts[('root', name)]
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


class RefuseAcceptance(SQLiteStateEvidence):
    def __init__(self):
        super().__init__(None, capacity=10000, minimum_free_bytes=0)
        self.output_count = 0

    def commit_acceptance(self, **record):
        self.output_count += 1
        if self.output_count == 1:
            raise StratboxValueError('journal.record_limit', context={'actual_bytes': 2048, 'limit_bytes': 1024})
        return super().commit_acceptance(**record)


def candidate_plan(material):
    work = command('two_outputs', authority='inspection', inputs={'material': PortContract('material', Material)},
        outputs={'left': PortContract('inspection', MaterialInspection), 'right': PortContract('integer', int)})
    probe = command('verify_inspection', inputs={'inspection': PortContract('inspection', MaterialInspection),
        'material': PortContract('material', Material)})
    return plan((CommandTask('candidate', work, {'material': material}),
        CommandTask('downstream', probe, {'inspection': ValueRef('candidate', 'left'), 'material': material},
            deps=('candidate',))), {'value': ValueRef('downstream')})


def test_atomic_acceptance_refusal_leaves_no_member_prefix_or_runtime_authority():
    journal, material = StateEvidenceStore(RefuseAcceptance()), Material(b'a,b\n1,2\n')
    with ExecutionService(store=journal) as service:
        handle = service.submit(candidate_plan(material))
        with handle.result(3) as result:
            assert result.outcome == 'failed' and not result.outputs
            assert handle.snapshot()['tasks'] == {'candidate': 'failed', 'downstream': 'blocked'}
            facts = [fact for fact in journal.journal.read(run_id=result.run_id) if fact.kind == 'acceptance.committed']
            assert not facts
            assert journal._backend.output_count == 1
            assert not service._coordinator.acceptance.records
            assert 'journal.publication_failed' in result.diagnostic_codes
            assert not journal._backend._prepared
        probe = command('verify_inspection', inputs={'inspection': PortContract('inspection', MaterialInspection),
            'material': PortContract('material', Material)})
        with service.run(plan((CommandTask('probe', probe, {'inspection': MaterialInspection(material.identity, 'csv'),
                'material': material}),), {'value': ValueRef('probe')})) as subsequent:
            assert subsequent.output() == (False, None)


def test_refused_acceptance_does_not_change_other_consumers_of_shared_work(monkeypatch):
    SHARED_ENTERED.clear()
    SHARED_RETURN.clear()
    work = command('shared_echo', reusable=True, inputs={'value': PortContract('integer', int)})
    request = plan((CommandTask('echo', work, {'value': 11}),), {'value': ValueRef('echo')})
    journal = StateEvidenceStore.memory()
    commit = journal.acceptance.commit_acceptance
    attempted = []

    with ExecutionService(store=journal) as service:
        rejected = service.submit(request)

        def refuse_one(**record):
            attempted.append(record['run_id'])
            if record['run_id'] == rejected.run_id:
                raise StratboxValueError('journal.record_limit', context={
                    'actual_bytes': 2048, 'limit_bytes': 1024})
            return commit(**record)

        monkeypatch.setattr(journal.acceptance, 'commit_acceptance', refuse_one)
        try:
            assert SHARED_ENTERED.wait(3)
            first = service.submit(request)
            second = service.submit(request)
            wait_for_task(first, 'echo', 'waiting_shared')
            wait_for_task(second, 'echo', 'waiting_shared')
        finally:
            SHARED_RETURN.set()

        with rejected.result(3) as refused, first.result(3) as left, second.result(3) as right:
            assert refused.outcome == 'failed' and not refused.outputs
            assert left.outcome == right.outcome == 'succeeded'
            assert left.output() == right.output() == 11
            left_ref, right_ref = left.accepted_use(), right.accepted_use()
            assert left_ref.accepted_value_id != right_ref.accepted_value_id
            assert left_ref.value_identity == right_ref.value_identity

        facts = journal.journal.read()
        start, = (fact for fact in facts if fact.kind == 'work.started')
        joined = [fact for fact in facts if fact.kind == 'work.joined']
        assert {fact.run_id for fact in joined} == {first.run_id, second.run_id}
        assert all(fact.physical_work_id == start.physical_work_id for fact in joined)
        assert {fact.run_id for fact in facts if fact.kind == 'acceptance.committed'} == {
            first.run_id, second.run_id}
        assert sorted(attempted) == sorted((rejected.run_id, first.run_id, second.run_id))
        assert journal.usage()['reserved_accepted_uses'] == 0
    values = service.value_statistics()
    assert values['working_bytes'] == values['resident_bytes'] == 0


class GateAcceptance(SQLiteStateEvidence):
    def __init__(self):
        super().__init__(None, capacity=10000, minimum_free_bytes=0)
        self.entered, self.release = Event(), Event()

    def commit_acceptance(self, **record):
        self.entered.set()
        assert self.release.wait(5)
        return super().commit_acceptance(**record)


def test_cancellation_after_reservation_keeps_the_complete_commit_and_stops_dependants():
    journal = StateEvidenceStore(GateAcceptance())
    with ExecutionService(store=journal) as service:
        handle = service.submit(candidate_plan(Material(b'a,b\n1,2\n')))
        try:
            assert journal._backend.entered.wait(3)
            assert handle.snapshot()['tasks']['candidate'] == 'committing'
            committing = handle.progress(group_by='command', key='command.fixture.two_outputs.inspection')
            row, = committing.rows
            assert row.counts.workload.active == row.counts.remaining_known_commands == 1
            assert row.counts.settled_fraction == committing.total.settled_fraction == 0
            assert committing.run_outcome is None
            with pytest.raises(TimeoutError):
                handle.result(0)
            assert handle.cancel() is True
            assert handle.snapshot()['tasks']['candidate'] == 'committing'
            cancelling = service.progress(handle.run_id, group_by='command', key=row.key)
            assert cancelling.cancel_requested and cancelling.run_outcome is None
            assert cancelling.rows == committing.rows
            assert not service._coordinator.acceptance.records
        finally:
            journal._backend.release.set()
        with handle.result(3) as result:
            assert result.outcome == 'cancelled' and not result.outputs
            facts = [fact for fact in journal.journal.read(run_id=result.run_id) if fact.kind == 'acceptance.committed']
            assert len(facts) == 1
            members = tuple(journal.evidence.acceptance_records(facts[0]))
            assert {item['output_name'] for item in members} == {'left', 'right'}
            assert {item['producer_outcome'] for item in members} == {'succeeded'}
            assert len(service._coordinator.acceptance.records) == 2
            assert handle.snapshot()['tasks'] == {'candidate': 'succeeded', 'downstream': 'cancelled'}
            terminal = handle.progress(group_by='command', key=row.key)
            assert terminal.run_outcome == 'cancelled'
            assert terminal.total.settled_fraction == terminal.rows[0].counts.succeeded_fraction == 1
            assert terminal.total.succeeded_fraction == 0.5
            assert terminal.total.workload.outcomes.cancelled == 1
            assert not journal._backend._prepared


@pytest.mark.parametrize('interruption', ('group_failure', 'cancellation'))
def test_durable_multiport_group_has_no_prefix_and_cancel_cannot_revoke_reserved_commit(tmp_path, interruption):
    material, entered, release = Material(b'observed body'), Event(), Event()
    first_evidence = acquisition({'material': material}, {}, None)['value']
    work = command('two_acquisitions', authority='acquisition',
        inputs={'material': PortContract('material', Material)},
        outputs={'left': PortContract('evidence', FetchEvidence), 'right': PortContract('integer', int)})
    prepared = plan((CommandTask('candidate', work, {'material': material}),),
        {'left': ValueRef('candidate', 'left'), 'right': ValueRef('candidate', 'right')})
    reference = None
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        commit = journal.acceptance.commit_acceptance
        def interrupted_commit(**record):
            if interruption == 'cancellation':
                entered.set()
                assert release.wait(5)
            else:
                raise StratboxValueError('journal.record_limit', context={'actual_bytes': 2048, 'limit_bytes': 1024})
            return commit(**record)
        journal.acceptance.commit_acceptance = interrupted_commit
        with ExecutionService(store=journal) as service:
            handle = service.submit(prepared)
            if interruption == 'cancellation':
                try:
                    assert entered.wait(3)
                    assert handle.snapshot()['tasks'] == {'candidate': 'committing'}
                    with pytest.raises(TimeoutError):
                        handle.result(0)
                    assert handle.cancel() is True
                finally:
                    release.set()
            with handle.result(3) as result:
                assert result.outcome == ('cancelled' if interruption == 'cancellation' else 'failed')
                facts = [fact for fact in journal.journal.read(run_id=result.run_id) if fact.kind == 'acceptance.committed']
                if interruption == 'group_failure':
                    assert not result.outputs and not service._coordinator.acceptance.records and not facts
                    assert handle.snapshot()['tasks']['candidate'] == 'failed'
                else:
                    assert set(result.outputs) == {'left', 'right'}
                    assert handle.snapshot()['tasks']['candidate'] == 'succeeded'
                    assert len(service._coordinator.acceptance.records) == 2 and len(facts) == 1
                    members = tuple(journal.evidence.acceptance_records(facts[0]))
                    assert len(members) == 2 and members[0]['producer_authority'] == 'acquisition'
                    reference = result.accepted_use('left')
    with StateEvidenceStore.open(tmp_path / 'journal') as replay:
        assert replay.evidence.authority(AuthorityQuery('acquisition', fingerprint(first_evidence),
            accepted_use=reference)).authorized == (interruption == 'cancellation')
        assert len([fact for fact in replay.journal.read() if fact.kind == 'acceptance.committed']) == (
            1 if interruption == 'cancellation' else 0)


def test_cancellation_before_reservation_exposes_no_private_member(monkeypatch):
    entered, release = Event(), Event()
    with ExecutionService() as service:
        prepare = service._coordinator.acceptance.prepare
        def held_prepare(*args):
            prepared = prepare(*args)
            entered.set()
            assert release.wait(5)
            return prepared
        monkeypatch.setattr(service._coordinator.acceptance, 'prepare', held_prepare)
        handle = service.submit(candidate_plan(Material(b'private')))
        try:
            assert entered.wait(3)
            assert handle.snapshot()['tasks']['candidate'] == 'accepting'
            with pytest.raises(TimeoutError):
                handle.result(0)
            assert handle.cancel()
        finally:
            release.set()
        with handle.result(3) as result:
            assert result.outcome == 'cancelled' and not result.outputs
            assert not service._coordinator.acceptance.records
            assert not any(fact.kind == 'acceptance.committed' for fact in service.journal.read())
            assert not service.store._backend._prepared


@pytest.mark.parametrize('resolution_available', (True, False))
def test_lost_commit_response_never_reexecutes_or_exposes_an_unconfirmed_output(
        monkeypatch, resolution_available):
    committed, release = Event(), Event()
    producer = Mock(wraps=two_outputs)
    consumer = Mock(wraps=verify_inspection)
    module = sys.modules[__name__]
    monkeypatch.setattr(module, 'two_outputs', producer)
    monkeypatch.setattr(module, 'verify_inspection', consumer)

    class LostReply(SQLiteStateEvidence):
        candidate = None

        def commit_acceptance(self, **record):
            if record['command_id'] != 'command.fixture.two_outputs.inspection':
                return super().commit_acceptance(**record)
            self.candidate = record
            writes.append(record['commit_id'])
            super().commit_acceptance(**record)
            committed.set()
            assert release.wait(5)
            raise OSError('simulated response loss after durable commit')

        def resolve_commit(self, commit_id, **expected):
            if self.candidate is not None and commit_id == self.candidate['commit_id']:
                resolutions.append((committed.is_set(), expected))
                if committed.is_set() and not resolution_available:
                    raise OSError('simulated resolution failure')
            return super().resolve_commit(commit_id, **expected)

    writes, resolutions = [], []
    with StateEvidenceStore(LostReply(None, capacity=10000, minimum_free_bytes=0)) as journal, ExecutionService(store=journal) as service:
        prepared = candidate_plan(Material(b'body'))
        handle = service.submit(plan(prepared.tasks,
            {**prepared.outputs, 'right': ValueRef('candidate', 'right')}))
        try:
            assert committed.wait(3)
            assert handle.snapshot()['tasks']['candidate'] == 'committing'
            with pytest.raises(TimeoutError):
                handle.result(0)
            group, = (fact for fact in journal.journal.read(run_id=handle.run_id) if fact.kind == 'acceptance.committed')
            assert consumer.call_count == 0
            pending_confirmation = handle.progress(group_by='command', key=group.command_id)
            assert pending_confirmation.rows[0].counts.workload.active == 1
            assert pending_confirmation.total.workload.settled == 0
            assert pending_confirmation.run_outcome is None
        finally:
            release.set()
        with handle.result(3) as result:
            facts = journal.journal.read(run_id=handle.run_id)
            groups = tuple(fact for fact in facts if fact.kind == 'acceptance.committed')
            assert groups[0] == group
            assert writes == [group.data['commit_id']]
            assert producer.call_count == 1
            assert [after_write for after_write, _ in resolutions] == [False, True]
            _, expected = resolutions[-1]
            assert expected == {name: value for name, value in journal._backend.candidate.items()
                if name not in {'commit_id', 'reservation_id'}}
            if resolution_available:
                assert result.outcome == 'succeeded', result.diagnostics
                assert handle.snapshot()['tasks'] == {'candidate': 'succeeded', 'downstream': 'succeeded'}
                assert consumer.call_count == 1 and len(groups) == 2
                assert journal.evidence.value(result.accepted_use('right')) == 2
                assert result.output('value') == (True, journal._backend.candidate['command_id'])
            else:
                assert result.outcome == 'unknown'
                assert 'acceptance.commit_unknown' in result.diagnostic_codes
                assert handle.snapshot()['tasks'] == {'candidate': 'unknown', 'downstream': 'blocked'}
                assert not result.outputs and not result.accepted_uses
                assert consumer.call_count == 0 and groups == (group,)
                assert not service._coordinator.acceptance.records
            terminal = handle.progress(group_by='command', key=group.command_id)
            producer_counts = terminal.rows[0].counts
            assert terminal.run_outcome == result.outcome
            assert terminal.total.remaining_known_commands == 0
            assert producer_counts.settled_fraction == terminal.total.settled_fraction == 1
            assert producer_counts.succeeded_fraction == int(resolution_available)
            assert producer_counts.workload.outcomes.unknown == int(not resolution_available)
            assert terminal.total.workload.outcomes.blocked == int(not resolution_available)
            assert not journal._backend._prepared


def test_historical_authority_requires_the_exact_returned_use_after_runtime_restart(tmp_path):
    material = Material(b'published evidence')
    acquired = command('acquisition', authority='acquisition', inputs={'material': PortContract('material', Material)})
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        with ExecutionService(store=journal) as service:
            with service.run(plan((CommandTask('acquire', acquired, {'material': material}),),
                    {'value': ValueRef('acquire')})) as result:
                evidence, reference = result.output(), result.accepted_use()
        # Output payload ownership has ended. The compact commitment remains a
        # historical reference, while an equal detached payload proves none.
        assert result.accepted_use() == reference
        verify = command('verify_persisted_acquisition', inputs={
            'evidence': PortContract('evidence', FetchEvidence),
            'reference': PortContract('accepted_use', AcceptedUseRef)})
        with ExecutionService(store=journal) as service:
            with service.run(plan((CommandTask('verify', verify,
                    {'evidence': evidence, 'reference': reference}),), {'value': ValueRef('verify')})) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() == (False, True)
                record = journal.evidence.accepted_record(result.accepted_use())
                assert record['dependency_uses'] == (reference,)
                assert record['authority_queries'][0].accepted_use == reference
                assert journal.evidence.dependencies(result.accepted_use()).edges[0].dependency == reference


@pytest.mark.parametrize('authorized', (True, False))
def test_persistent_authority_reads_do_not_enter_completed_work_cache(authorized):
    material, journal = Material(b'historical proof'), StateEvidenceStore.memory()
    acquired = command('acquisition', authority='acquisition', inputs={'material': PortContract('material', Material)})
    with ExecutionService(store=journal) as producer:
        with producer.run(plan((CommandTask('acquire', acquired, {'material': material}),),
                {'value': ValueRef('acquire')})) as source:
            evidence, reference = source.output(), source.accepted_use()
    if not authorized:
        reference = replace(reference, value_identity='different-value')
    verify = command('verify_persisted_acquisition', reusable=True, inputs={
        'evidence': PortContract('evidence', FetchEvidence),
        'reference': PortContract('accepted_use', AcceptedUseRef)})
    prepared = plan((CommandTask('verify', verify, {'evidence':evidence, 'reference':reference}),),
        {'value':ValueRef('verify')})
    with ExecutionService(store=journal) as service:
        for _ in range(2):
            with service.run(prepared) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() == (False, authorized)
                record = journal.evidence.accepted_record(result.accepted_use())
                assert record['dependency_uses'] == ((reference,) if authorized else ())
        facts = journal.journal.read()
        assert sum(fact.kind == 'work.started' and fact.command_id == verify.id for fact in facts) == 2
        assert not any(fact.kind == 'work.reused' and fact.command_id == verify.id for fact in facts)


@pytest.mark.parametrize('authorized', [True, False])
def test_joined_consumers_inherit_persistent_proof_and_later_arrivals_run_again(monkeypatch, authorized):
    for gate in (PROOF_ENTERED, PROOF_QUERY, PROOF_READ, PROOF_RETURN):
        gate.clear()
    material, journal = Material(b'shared historical proof'), StateEvidenceStore.memory()
    acquired = command('acquisition', authority='acquisition', inputs={'material':PortContract('material', Material)})
    with ExecutionService(store=journal) as producer:
        with producer.run(plan((CommandTask('acquire', acquired, {'material':material}),),
                {'value':ValueRef('acquire')})) as source:
            evidence, reference = source.output(), source.accepted_use()
    if not authorized:
        reference = replace(reference, value_identity='different-value')
    verify = command('shared_persisted_acquisition', reusable=True, inputs={
        'evidence':PortContract('evidence', FetchEvidence),
        'reference':PortContract('accepted_use', AcceptedUseRef)})
    prepared = plan((CommandTask('verify', verify, {'evidence':evidence, 'reference':reference}),),
        {'value':ValueRef('verify')})
    authority_entered, authority_release = Event(), Event()
    authority = journal.evidence.authority

    def held_authority(query):
        if query.accepted_use == reference:
            authority_entered.set()
            assert authority_release.wait(6)
        return authority(query)

    monkeypatch.setattr(journal.evidence, 'authority', held_authority)
    with ExecutionService(store=journal) as service:
        try:
            first = service.submit(prepared)
            assert PROOF_ENTERED.wait(3)
            joined = service.submit(prepared)
            wait_for_task(joined, 'verify', 'waiting_shared')
            PROOF_QUERY.set()
            assert authority_entered.wait(3)
            later = service.submit(prepared)
            wait_for_task(later, 'verify', 'running')
            authority_release.set()
            assert PROOF_READ.wait(3)
            assert reference.accepted_value_id not in service._coordinator.acceptance.records
            assert service.protected_accepted_uses((reference,
                replace(reference, stream_id='another-stream'))) == ((reference,) if authorized else ())
        finally:
            PROOF_QUERY.set()
            authority_release.set()
            PROOF_RETURN.set()
        for handle in (first, joined, later):
            with handle.result(3) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output() == (False, authorized)
                record = journal.evidence.accepted_record(result.accepted_use())
                assert record['dependency_uses'] == ((reference,) if authorized else ())
                assert tuple(query.accepted_use for query in record['authority_queries']) == (
                    (reference,) if authorized else ())
        facts = journal.journal.read()
        assert sum(fact.kind == 'work.started' and fact.command_id == verify.id for fact in facts) == 2
        assert sum(fact.kind == 'work.joined' and fact.command_id == verify.id for fact in facts) == 1
        assert service.statistics()['completed_work'] == 0


def test_retirement_invalidates_exact_runtime_qualification_before_admission_resumes():
    journal, material = StateEvidenceStore.memory(), Material(b'retirable proof')
    acquired = command('acquisition', authority='acquisition', reusable=True,
        inputs={'material':PortContract('material', Material)})
    with ExecutionService(store=journal) as service:
        result = service.run(plan((CommandTask('acquire', acquired, {'material':material}),),
            {'value':ValueRef('acquire')}))
        evidence, reference = result.output(), result.accepted_use()
        with service.admission_pause():
            with pytest.raises(ValueError, match='evidence.retention_protected'):
                service.invalidate_accepted_uses((reference,))
        result.close()
        assert service.statistics()['completed_work'] == 1
        with pytest.raises(ValueError, match='evidence.retention_protected'):
            service.invalidate_accepted_uses((reference,))
        journal.journal.register_consumer('fixture.retirement')
        journal.journal.acknowledge('fixture.retirement', journal.journal.read_page())
        from stratbox.core.storage.source_state.projection import SourceStateIndex
        SourceStateIndex(service.providers['source_state']).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        with service.admission_pause():
            journal.retire_accepted((reference,))
            assert service.invalidate_accepted_uses((replace(reference, value_identity='other'),)) == 0
            assert reference.accepted_value_id in service._coordinator.acceptance.records
            assert service.invalidate_accepted_uses((reference,)) == 1
            assert service.invalidate_accepted_uses((reference,)) == 0
            assert service.statistics()['completed_work'] == 0
            with pytest.raises(ValueError, match='evidence.query_invalid'):
                service.invalidate_accepted_uses((reference,) * 1001)
        verify = command('verify_persisted_acquisition', inputs={
            'evidence':PortContract('evidence', FetchEvidence),
            'reference':PortContract('accepted_use', AcceptedUseRef)})
        with service.run(plan((CommandTask('verify', verify, {'evidence':evidence, 'reference':reference}),),
                {'value':ValueRef('verify')})) as checked:
            assert checked.outcome == 'succeeded', checked.diagnostics
            assert checked.output() == (False, False)


def test_a_prior_independent_commit_survives_failure_of_a_later_group(tmp_path):
    material = Material(b'independent result')
    acquired = command('acquisition', authority='acquisition', inputs={'material': PortContract('material', Material)})
    later = command('two_outputs', inputs={'material': PortContract('material', Material)},
        outputs={'left': PortContract('inspection', MaterialInspection), 'right': PortContract('integer', int)})
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        commit = journal.acceptance.commit_acceptance
        def refuse_later(**candidate):
            if candidate.get('command_id') == later.id:
                raise StratboxValueError('journal.record_limit', context={'actual_bytes':2048,'limit_bytes':1024})
            return commit(**candidate)
        journal.acceptance.commit_acceptance = refuse_later
        with ExecutionService(store=journal) as service:
            prepared = plan((CommandTask('early', acquired, {'material': material}),
                CommandTask('late', later, {'material': material}, deps=('early',))), {'value': ValueRef('early')})
            with service.run(prepared) as result:
                assert result.outcome == 'failed'
                groups = [fact for fact in journal.journal.read() if fact.kind == 'acceptance.committed']
                assert len(groups) == 1 and groups[0].command_id == acquired.id
                member, = journal.evidence.acceptance_records(groups[0])
                reference = member['accepted_use_ref']
                assert reference.accepted_value_id in service._coordinator.acceptance.records
    with StateEvidenceStore.open(tmp_path / 'journal') as replay:
        assert replay.evidence.authority(AuthorityQuery('acquisition',
            fingerprint(acquisition({'material':material}, {}, None)['value']), accepted_use=reference)).authorized


def test_nested_forwarding_manifest_retains_container_paths_without_child_payloads(tmp_path):
    work = command('echo', inputs={'value': PortContract('integer', int)})
    tasks = (CommandTask('a', work, {'value':1}, scope_id='a'),
        CommandTask('b', work, {'value':2}, scope_id='b'))
    bundle = {'left': ValueRef('a'), 'nested': (ValueRef('b'), {'again': ValueRef('a')})}
    scope = PreparedScope('root', 'operation.fixture.nested', 'operation', None,
        {'bundle':bundle}, {'bundle':PortContract('mapping', dict)}, required_tasks=('a','b'))
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        with ExecutionService(store=journal) as service:
            with service.run(plan(tasks, {'bundle':bundle}, (scope,))) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                fact, = (fact for fact in journal.journal.read() if fact.kind == 'acceptance.committed' and fact.scope_id == 'root')
                assert 'structural_binding' not in fact.data and fact.data['member_count'] == 1
                member, = journal.evidence.acceptance_records(fact)
                binding = member['structural_binding']
                assert binding['kind'] == 'mapping'
                parts = dict(binding['members'])
                assert parts['left']['task_id'] == 'a'
                assert parts['nested']['kind'] == 'tuple'
                assert parts['nested']['members'][0]['task_id'] == 'b'
                again = dict(parts['nested']['members'][1]['members'])['again']
                assert again['accepted_uses'] == parts['left']['accepted_uses']
                assert 'source_uses' not in member and 'value_payload_ref' not in member
                expected = fingerprint(binding)
    with StateEvidenceStore.open(tmp_path / 'journal') as journal:
        fact, = (fact for fact in journal.journal.read() if fact.kind == 'acceptance.committed' and fact.scope_id == 'root')
        member, = journal.evidence.acceptance_records(fact)
        assert fingerprint(member['structural_binding']) == expected
