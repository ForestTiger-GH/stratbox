"""Public entry points and lifetime of physical work accounting."""

from dataclasses import FrozenInstanceError, replace
import json
from threading import Event

import pytest

from stratbox.actions.catalog import ActionCatalog
from stratbox.actions.catalog.domains import DomainCatalog
from stratbox.actions.model import CommandDefinition, MethodRef, PortContract
from stratbox.core import execution
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox import sdk


def echo(inputs, settings, context):
    return {'value': inputs['value']}


_GATES = None


def blocked_echo(inputs, settings, context):
    started, release = _GATES
    started.set()
    assert release.wait(5), 'Work accounting test did not release its command'
    return echo(inputs, settings, context)


def command(method='echo'):
    value = PortContract('test.accounting.number', int)
    return CommandDefinition('command.test.echo', inputs={'value': value}, outputs={'value': value},
                             method=MethodRef(f'{__name__}:{method}'), action_stage='calculate')


def box_for(definition):
    return sdk.StrategyBox(catalog=ActionCatalog({definition.id: definition}), domains=DomainCatalog({}))


def sdk_compiles(snapshot):
    return sum(detail.totals.samples for detail in snapshot.total.details
               if detail.phase == 'preparation' and detail.kind == 'sdk_compile')


def test_sdk_and_core_export_the_same_accounting_types():
    for name in ('SessionWorkAccountingSnapshot', 'WorkAccountingCounts', 'WorkAccountingRow',
                 'WorkAccountingSnapshot', 'WorkPhase', 'WorkPhases', 'WorkPhaseTotals', 'WorkTimingDetail'):
        assert name in sdk.__all__ and name in execution.__all__
        assert getattr(sdk, name) is getattr(execution, name)


@pytest.mark.parametrize(('route', 'compiles'), (
    ('submit_action', 1), ('invoke', 1), ('submit_plan', 0), ('run', 0), ('direct_service', 0),
))
def test_sdk_measures_only_compilation_owned_by_the_run(route, compiles):
    definition = command()
    inputs = {'value': 13}
    with box_for(definition) as box:
        if route == 'submit_action':
            result = box.submit(definition.id, inputs=inputs).result(timeout=5)
        elif route == 'invoke':
            result = box.invoke(definition.id, inputs=inputs)
        else:
            plan = box.prepare(definition.id, inputs=inputs)
            if route == 'direct_service':
                with execution.ExecutionService(build_identity=box.build_identity,
                        catalog_identity=box.snapshot.identity) as service:
                    result = service.run(plan)
            elif route == 'submit_plan':
                result = box.submit(plan).result(timeout=5)
            else:
                result = box.run(plan)
        with result:
            snapshot = result.work_accounting
            assert isinstance(snapshot, sdk.WorkAccountingSnapshot)
            assert result.output() == 13
            assert snapshot.phase == 'finished'
            assert snapshot.run_outcome == 'succeeded'
            assert snapshot.elapsed_ns >= snapshot.total.phases.preparation.sum_ns
            assert sdk_compiles(snapshot) == compiles
            assert snapshot.total.counts.logical_commands_registered == 1
            assert snapshot.total.counts.invocations_started == 1
            assert snapshot.total.counts.invocations_finished == 1
            assert snapshot.total.phases.invocation.samples == 1
            assert snapshot.rows == () and snapshot.group_by is None


def test_live_and_final_accounting_are_detached_and_survive_result_close(monkeypatch):
    definition = command('blocked_echo')
    started, release = Event(), Event()
    monkeypatch.setitem(globals(), '_GATES', (started, release))
    with box_for(definition) as box:
        service = box.session
        empty = service.physical_work_accounting()
        assert isinstance(empty, sdk.SessionWorkAccountingSnapshot)
        assert empty.producer_handoffs == empty.invocations_started == empty.invocations_finished == 0
        handle = box.submit(definition.id, inputs={'value': 21})
        try:
            assert started.wait(5)
            live = handle.work_accounting(group_by='stage', key='calculate')
            by_id = service.work_accounting(handle.run_id, group_by='stage', key='calculate')
            assert (live.revision, live.state_revision) == (by_id.revision, by_id.state_revision)
            assert live.rows == by_id.rows
            assert live.total.phases.invocation.active == live.rows[0].phases.invocation.active == 1
            assert live.total.phases.invocation.samples == 0
            assert service.physical_work_accounting().invocation.active == 1
        finally:
            release.set()

        with handle.result(timeout=5) as result:
            final = result.work_accounting
            assert final == handle.work_accounting(group_by=None)
            assert final == service.work_accounting(handle.run_id, group_by=None)
            assert final.elapsed_ns >= live.elapsed_ns
            assert live.total.phases.invocation.active == 1
            assert final.total.phases.invocation.active == 0
            scope = handle.work_accounting(group_by='scope', key='root')
            assert scope.rows[0].counts.logical_commands_registered == 1
            payload = scope.as_dict()
            assert json.loads(json.dumps(payload)) == payload
            payload['rows'][0]['counts']['logical_commands_registered'] = 999
            assert scope.rows[0].counts.logical_commands_registered == 1
            with pytest.raises(FrozenInstanceError):
                scope.rows[0].key = 'replacement'
            session = service.physical_work_accounting()
            assert session.invocations_finished == session.invocation.samples == 1

        assert result.work_accounting is final
        assert handle.work_accounting(group_by='scope', key='root') == scope
        assert service.physical_work_accounting() == session
        with pytest.raises(KeyError):
            service.work_accounting(handle.run_id)
    assert handle.work_accounting(group_by=None) == final
    assert service.physical_work_accounting().state == 'closed'
    with box_for(definition) as fresh:
        assert fresh.session.physical_work_accounting() == empty


def test_facades_attached_to_one_local_profile_share_physical_totals(tmp_path):
    definition = command()
    with sdk.LocalProfile(tmp_path / 'state', artifact_root=tmp_path / 'files',
            catalog=ActionCatalog({definition.id: definition}), domains=DomainCatalog({})) as profile:
        first = profile.box
        second = sdk.StrategyBox._from_profile(profile._runtime, first.snapshot)
        assert first.session is second.session
        with first.invoke(definition.id, inputs={'value': 34}) as result:
            assert result.work_accounting.total.counts.invocations_finished == 1
        assert first.session.physical_work_accounting() == second.session.physical_work_accounting()
        assert second.session.physical_work_accounting().invocations_finished == 1


def test_rejected_preparation_and_admission_publish_no_run_accounting():
    definition = command()
    with box_for(definition) as source:
        with pytest.raises(ValueError, match='catalog.unknown_action'):
            source.submit('command.test.unknown')
        with pytest.raises(TypeError, match='sdk.action_required'):
            source.invoke(object())
        assert source._session is None
        plan = source.prepare(definition.id, inputs={'value': 55})
        different = replace(definition, summary='Distinct catalog')
        with box_for(different) as target, execution.ExecutionService(
                build_identity=source.build_identity, catalog_identity=target.snapshot.identity) as service:
            with pytest.raises(ExecutionFailure, match='plan.catalog_mismatch'):
                service.submit(plan)
            assert not service.journal.read()
            assert service.physical_work_accounting().invocations_started == 0
