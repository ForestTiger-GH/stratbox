"""Observe distinct logical wait reasons on the normal coordinator path."""

from stratbox.actions.model import Call, OutputRef
from stratbox.actions.model.references import CanonicalValueRef
from stratbox.core.execution.runner.backends.local import LocalPythonBackend

from test_execution_backend import wait_for
from test_execution_workload import Gate, WAIT, box_for, command, operation


def _waits(handle, scope=None):
    if scope is None:
        row = handle.work_accounting(group_by=None).total
    else:
        row, = handle.work_accounting(group_by='scope', key=scope).rows
    return {detail.kind: detail.totals for detail in row.details if detail.phase == 'waiting'}


def test_dependency_and_claims_waits_are_independent_episodes(monkeypatch):
    gate = Gate()
    execute = LocalPythonBackend.execute

    def hold_first(backend, method, inputs, settings, context):
        if inputs['value'] == 1 and not gate.entered.is_set():
            gate.pause()
        return execute(backend, method, inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', hold_first)
    work = command()
    composed = operation('accounting_waits', (
        Call('producer', work.id, {'value': 1}),
        Call('dependent', work.id, {'value': OutputRef('producer')}),
        Call('independent', work.id, {'value': 2}),
    ), {'value': OutputRef('dependent')}, obligations=('independent',))

    with box_for(work, composed) as box:
        handle = box.submit(composed.id)
        try:
            assert gate.entered.wait(WAIT)
            wait_for(lambda: 'dependencies' in _waits(handle, 'root/dependent')
                and 'claims' in _waits(handle, 'root/independent'))
            dependency = _waits(handle, 'root/dependent')['dependencies']
            claim = _waits(handle, 'root/independent')['claims']
            assert dependency.active == claim.active == 1
            assert dependency.samples == claim.samples == 0
        finally:
            gate.release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded' and result.output() == 1
            dependencies = _waits(handle, 'root/dependent')
            claims = _waits(handle, 'root/independent')
            assert dependencies['dependencies'].samples == claims['claims'].samples == 1
            assert dependencies['dependencies'].active == claims['claims'].active == 0
            assert 'dependencies' not in claims


def test_acceptance_worker_handoff_closes_before_actual_preparation(monkeypatch):
    handoff, preparation = Gate(), Gate()
    work = command()

    with box_for(work) as box:
        coordinator = box.session._coordinator
        submit = coordinator.scheduler.submit
        prepare = coordinator.acceptance.prepare

        def held_submit(phase, claims, operation, *args):
            if phase != 'acceptance':
                return submit(phase, claims, operation, *args)

            def after_gate():
                handoff.pause()
                return operation(*args)

            return submit(phase, claims, after_gate)

        def held_prepare(*args):
            preparation.pause()
            return prepare(*args)

        monkeypatch.setattr(coordinator.scheduler, 'submit', held_submit)
        monkeypatch.setattr(coordinator.acceptance, 'prepare', held_prepare)
        handle = box.submit(work.id, inputs={'value': 8})
        try:
            assert handoff.entered.wait(WAIT)
            queued = _waits(handle)['worker_handoff']
            assert queued.samples == queued.active == 1
            assert handle.work_accounting(group_by=None).total.phases.acceptance.active == 0
            handoff.release.set()
            assert preparation.entered.wait(WAIT)
            working = _waits(handle)['worker_handoff']
            assert working.samples == 2 and working.active == 0
            assert handle.work_accounting(group_by=None).total.phases.acceptance.active == 1
        finally:
            handoff.release.set()
            preparation.release.set()
        with handle.result(WAIT) as result:
            assert result.outcome == 'succeeded' and result.output() == 8
            assert _waits(handle)['worker_handoff'] == working
            assert result.work_accounting.total.phases.acceptance.active == 0


def test_canonical_input_waits_for_worker_then_records_logical_preparation(monkeypatch):
    busy = Gate()
    execute = LocalPythonBackend.execute

    def hold_worker(backend, method, inputs, settings, context):
        if inputs['value'] == 1:
            busy.pause()
        return execute(backend, method, inputs, settings, context)

    monkeypatch.setattr(LocalPythonBackend, 'execute', hold_worker)
    work = command()
    with box_for(work) as box:
        with box.invoke(work.id, inputs={'value': 17}) as original:
            reference = original.accepted_use('value')
        producer = box.submit(work.id, inputs={'value': 1})
        try:
            assert busy.entered.wait(WAIT)
            consumer = box.submit(work.id, inputs={'value': CanonicalValueRef(reference)})
            wait_for(lambda: 'input_worker' in _waits(consumer))
            blocked = _waits(consumer)['input_worker']
            assert blocked.active == 1 and blocked.samples == 0
            assert consumer.work_accounting(group_by=None).total.counts.producer_handoffs == 0
        finally:
            busy.release.set()
        with producer.result(WAIT) as first, consumer.result(WAIT) as restored:
            assert first.outcome == 'succeeded' and first.output() == 1
            assert restored.outcome == 'succeeded' and restored.output() == 17
            waited = _waits(consumer)['input_worker']
            assert waited.samples == 1 and waited.active == 0
            details = {detail.kind: detail.totals for detail in restored.work_accounting.total.details
                       if detail.phase == 'input_preparation'}
            assert details['logical'].samples == details['producer'].samples == 1
