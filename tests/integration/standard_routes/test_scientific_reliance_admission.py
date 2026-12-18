"""An exact scientific operand governs every logical use of a physical result."""

from dataclasses import replace
from threading import Event, Thread

import pytest

from stratbox.actions.model import (
    Call, CommandDefinition, CommandSpec, GraphBody, InputRef, MethodRef, OperationDefinition,
    OutputRef, PortContract, ReuseContract,
)
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.runner.backends.local import LocalPythonBackend
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.datasets.models import SourceDataset
from tests.integration.standard_routes.test_lifecycle_science import TARGET, scientific_domain, source
from tests.integration.standard_routes.test_required_qualification_reliance import negative_qualification


COMMAND = 'command.fixture.scientific-scalar'


def scientific_scalar(inputs, settings, context):
    return {'size': len(inputs['dataset'].rows), 'constant': 1}


@pytest.fixture(params=('memory', 'file'))
def science_run(tmp_path, request):
    store = (StateEvidenceStore.memory() if request.param == 'memory'
             else StateEvidenceStore.open(tmp_path / 'evidence'))
    method = MethodRef(__name__ + ':scientific_scalar', work_dependencies=())
    definition = CommandDefinition(COMMAND, method=method,
        inputs={'dataset': PortContract('dataset', SourceDataset)},
        outputs={'size': PortContract('size', int), 'constant': PortContract('constant', int)})
    domain = scientific_domain(positive_validator=True)
    calculation = domain.calculations[TARGET]
    spec = CommandSpec(method, {'semantic_profile': 'scientific'},
        reuse=ReuseContract.deterministic_work(completed=True))
    calculation = replace(calculation, commands={**calculation.commands, COMMAND: spec})
    domain = replace(domain, calculations={**domain.calculations, TARGET: calculation})
    with store, StrategyBox(store=store, settings=ExecutionSettings().with_parallelism(3)) as box:
        snapshot = box.overlay(definition, domains=(domain,))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                        snapshot=snapshot) as original:
            assert original.outcome == 'succeeded', original.diagnostic_codes
            reference = original.accepted_use('dataset')
            claim, = box.evidence.qualifications(reference).claims
        plan = box.prepare(COMMAND, target=TARGET, inputs={'dataset': CanonicalValueRef(reference)},
                           snapshot=snapshot)
        yield box, plan, reference, claim


def assert_early_refusal(box, result):
    assert result.outcome == 'failed', result.diagnostic_codes
    assert any(item.code == 'qualification.authority_required'
               and item.location.stage == 'admission.input_reliance' for item in result.diagnostics)
    assert not any(result.accepted_uses.values())
    counts = result.work_accounting.total.counts
    assert counts.cache_hits == counts.joined_consumers == counts.producer_handoffs == counts.invocations_started == 0
    facts = box.session.journal.read(run_id=result.run_id)
    assert not any(item.kind in {'work.started', 'work.joined', 'work.reused', 'acceptance.committed'} for item in facts)


def test_cache_refuses_revoked_scientific_scalar_before_acquisition(science_run, monkeypatch):
    box, plan, reference, claim = science_run
    store = box.session.store
    verify = store.evidence.verify_qualification_reliance
    cuts = []

    def capture_checked_cut(obligations, **bounds):
        cut = verify(obligations, **bounds)
        cuts.append(cut)
        return cut

    monkeypatch.setattr(store.evidence, 'verify_qualification_reliance', capture_checked_cut)
    with box.run(plan, timeout=5) as first:
        first_cuts = tuple(cuts)
        cuts.clear()
        with box.run(plan, timeout=5) as second:
            assert first.outcome == second.outcome == 'succeeded'
            assert first.work_accounting.total.counts.invocations_started == 1
            assert second.work_accounting.total.counts.cache_hits == 1
            assert first.accepted_use('size') != second.accepted_use('size')
            assert len(first_cuts) == 3 and len(cuts) == 2
            assert first_cuts[-1].sequence > first_cuts[0].sequence
            assert cuts[0].sequence > first_cuts[0].sequence
            for result, admission_cut in ((first, first_cuts[0]), (second, cuts[0])):
                for name in ('size', 'constant'):
                    record = box.evidence.accepted(result.accepted_use(name))
                    obligation, = record['required_input_qualifications']
                    assert obligation[0] == reference and obligation[1].rule == claim.rule
                    assert record['basis_cut'] == admission_cut

    work = box.session._coordinator.work
    cache_entries = dict(work._completed)
    assert cache_entries
    acquire_cached = work.acquire_cached
    acquisitions = []

    def observe_acquisition(key, consumer):
        acquisitions.append(consumer)
        return acquire_cached(key, consumer)

    monkeypatch.setattr(work, 'acquire_cached', observe_acquisition)
    negative_qualification(store, claim, 'fail')
    with box.run(plan, timeout=5) as rejected:
        assert_early_refusal(box, rejected)
    assert not acquisitions
    assert work._completed == cache_entries
    assert all(entry.uses == 0 for entry in cache_entries.values())
    assert box.evidence.value(reference).source_id == TARGET


@pytest.mark.parametrize('revoked_during_read', (False, True))
def test_cancellation_during_qualification_read_releases_restored_input_pin(
        science_run, monkeypatch, revoked_during_read):
    box, plan, reference, claim = science_run
    store = box.session.store
    initial_pins = dict(store._backend._pins)
    record_ref = box.evidence.accepted(reference)['record_ref']
    verify = store.evidence.verify_qualification_reliance
    entered, release, cancelled = Event(), Event(), Event()
    control = None
    observed = {}

    def delay_verification(obligations, **bounds):
        observed['pinned'] = any(record_ref in refs for refs in store._backend._pins.values())
        entered.set()
        assert release.wait(10)
        return verify(obligations, **bounds)

    monkeypatch.setattr(store.evidence, 'verify_qualification_reliance', delay_verification)
    handle = box.submit(plan, timeout=10)

    def cancel():
        observed['tasks'] = tuple(handle.snapshot()['tasks'].values())
        observed['cancelled'] = handle.cancel()
        cancelled.set()

    try:
        assert entered.wait(5)
        assert observed['pinned']
        control = Thread(target=cancel, daemon=True)
        control.start()
        assert cancelled.wait(3), 'The qualification reader blocked the snapshot or cancellation'
        assert observed['tasks'] == ('pending',) and observed['cancelled'] is True
        if revoked_during_read:
            negative_qualification(store, claim, 'fail')
    finally:
        release.set()
        if control is not None:
            control.join(5)

    with handle.result(5) as result:
        assert result.outcome == 'cancelled', result.diagnostic_codes
        assert 'qualification.authority_required' not in result.diagnostic_codes
        counts = result.work_accounting.total.counts
        assert counts.producer_handoffs == counts.invocations_started == 0
        assert not any(fact.kind == 'work.started' for fact in box.session.journal.read(run_id=result.run_id))
    assert store._backend._pins == initial_pins
    with box.invoke('command.value.encode', inputs={'value': CanonicalValueRef(reference)}, timeout=5) as result:
        assert result.outcome == 'succeeded', result.diagnostic_codes


@pytest.mark.parametrize('joined_before_revocation', (False, True))
def test_live_generation_enforces_scientific_reliance_at_admission_and_acceptance(
        science_run, monkeypatch, joined_before_revocation):
    box, plan, _, claim = science_run
    store = box.session.store
    entered, release, joined = Event(), Event(), Event()
    execute = LocalPythonBackend.execute

    def held_backend(backend, method, inputs, settings, context):
        if method is scientific_scalar:
            entered.set()
            assert release.wait(10)
        return execute(backend, method, inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', held_backend)
    append = store._backend.append

    def observe_append(**kwargs):
        fact = append(**kwargs)
        if fact.kind == 'work.joined' and fact.command_id == COMMAND:
            joined.set()
        return fact

    monkeypatch.setattr(store._backend, 'append', observe_append)
    producer = box.submit(plan, timeout=10)
    try:
        assert entered.wait(5)
        if joined_before_revocation:
            follower = box.submit(plan, timeout=10)
            assert joined.wait(5)
        negative_qualification(store, claim, 'fail')
        if not joined_before_revocation:
            with box.submit(plan, timeout=5).result(5) as rejected:
                assert_early_refusal(box, rejected)
            assert not joined.is_set()
    finally:
        release.set()

    with producer.result(5) as first:
        assert first.outcome == 'failed', first.diagnostic_codes
        assert 'qualification.authority_required' in first.diagnostic_codes
        assert first.work_accounting.total.counts.invocations_started == 1
        assert not any(first.accepted_uses.values())
    if joined_before_revocation:
        with follower.result(5) as second:
            assert second.outcome == 'failed', second.diagnostic_codes
            assert 'qualification.authority_required' in second.diagnostic_codes
            counts = second.work_accounting.total.counts
            assert counts.joined_consumers == 1 and counts.invocations_started == 0
            assert not any(second.accepted_uses.values())


def test_runner_rechecks_after_confirmed_handoff(science_run, monkeypatch):
    box, plan, _, claim = science_run
    service = box.session
    runner = service._coordinator.runner
    context = runner.context
    entered, release = Event(), Event()

    def delay_invocation(*args):
        entered.set()
        assert release.wait(10)
        return context(*args)

    monkeypatch.setattr(runner, 'context', delay_invocation)
    handle = box.submit(plan, timeout=10)
    try:
        assert entered.wait(5)
        assert handle.work_accounting().total.counts.producer_handoffs == 1
        negative_qualification(service.store, claim, 'fail')
    finally:
        release.set()

    with handle.result(5) as result:
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        accounting = result.work_accounting.total
        assert accounting.counts.producer_handoffs == 1
        assert accounting.counts.invocations_started == accounting.phases.invocation.samples == 0
        assert accounting.phases.input_preparation.active == 0
        assert not any(result.accepted_uses.values())


def test_writer_rejects_all_scalar_outputs_if_scientific_input_is_revoked(science_run, monkeypatch):
    box, plan, reference, claim = science_run
    store = box.session.store
    publish = store._backend.commit_acceptance
    proposed = []

    def invalidate_before_commit(**kwargs):
        if kwargs.get('command_id') == COMMAND and not proposed:
            proposed.extend(kwargs['records'])
            negative_qualification(store, claim, 'fail')
        return publish(**kwargs)

    monkeypatch.setattr(store._backend, 'commit_acceptance', invalidate_before_commit)
    with box.run(plan, timeout=5) as result:
        assert {record['output_name'] for record in proposed} == {'size', 'constant'}
        for record in proposed:
            obligation, = record['required_input_qualifications']
            assert obligation[0] == reference and obligation[1].rule == claim.rule
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())
        assert not any(fact.kind == 'acceptance.committed'
                       for fact in box.session.journal.read(run_id=result.run_id))


def test_graph_consumer_checks_the_actual_local_validator_output(science_run, monkeypatch):
    box, plan, earlier_use, _ = science_run
    validator = 'command.observations.validate'
    base = box._plan_snapshot(plan)
    command = base.actions.get(COMMAND)
    operation = OperationDefinition('operation.fixture.science-graph', inputs=command.inputs,
        outputs=command.outputs, body=GraphBody((
            Call('validate', validator, {'dataset': InputRef('dataset')}),
            Call('consume', COMMAND, {'dataset': OutputRef('validate', 'dataset')}),
        ), {name: OutputRef('consume', name) for name in command.outputs}))
    snapshot = box.overlay(operation, snapshot=base)
    store = box.session.store
    publish = store._backend.commit_acceptance
    verify = store.evidence.verify_qualification_reliance
    earlier_datasets = []
    checked_operands = []

    def invalidate_local_output(**kwargs):
        fact = publish(**kwargs)
        if fact.command_id == validator and fact.kind == 'acceptance.committed':
            record = next(record for record in store.evidence.acceptance_records(fact)
                          if record['output_name'] == 'dataset')
            local = record['accepted_use_ref']
            earlier_datasets.append(local)
            claim, = store.evidence.qualifications(local).claims
            negative_qualification(store, claim, 'fail')
        return fact

    def observe_reliance(obligations, **bounds):
        checked_operands.extend(reference for reference, _, _ in obligations)
        return verify(obligations, **bounds)

    monkeypatch.setattr(store._backend, 'commit_acceptance', invalidate_local_output)
    monkeypatch.setattr(store.evidence, 'verify_qualification_reliance', observe_reliance)
    with box.invoke(operation.id, inputs={'dataset': source()}, target=TARGET, snapshot=snapshot,
                    timeout=5) as result:
        local, = earlier_datasets
        assert local != earlier_use and local.value_identity == earlier_use.value_identity
        assert checked_operands == [local]
        assert result.outcome == 'failed', result.diagnostic_codes
        assert any(item.code == 'qualification.authority_required'
                   and item.location.stage == 'admission.input_reliance' for item in result.diagnostics)
        run_facts = box.session.journal.read(run_id=result.run_id)
        assert any(fact.kind == 'work.started' and fact.command_id == validator for fact in run_facts)
        assert not any(fact.kind == 'work.started' and fact.command_id == COMMAND for fact in run_facts)
        assert not any(result.accepted_uses.values())
