"""Exact catalog selection survives live artifacts and releases abandoned overlays."""
from dataclasses import replace
import gc
from threading import Barrier
from weakref import ref

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import CommandDefinition, MethodRef, PortContract
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.sdk import StrategyBox, format_diagnostic, format_result
from stratbox.shared.errors import ContextField, ErrorCategory, ErrorDefinition, ErrorRef, StratboxValueError


_CONCURRENT = None
_CALLS = []


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def selected_failure(inputs, settings, context):
    if _CONCURRENT is not None:
        _CALLS.append(context.run_id)
        _CONCURRENT.wait(timeout=5)
    raise StratboxValueError('custom.selected', context={'left': 11, 'right': 22})


def definition(identifier='command.test.selected', method='echo', **changes):
    return CommandDefinition(identifier, inputs={'value': PortContract('integer', int)},
        outputs={'value': PortContract('integer', int)}, method=MethodRef(__name__ + ':' + method), **changes)


def client(*definitions, **kwargs):
    return StrategyBox(catalog=ActionCatalog({value.id: value for value in definitions}),
        domains=DomainCatalog({}), build_identity='selected-snapshot-test', **kwargs)


def error_definition(field, description):
    return ErrorDefinition('custom.selected', ErrorCategory.VALIDATION,
        field.capitalize() + ' interpretation', description, 'custom.tests',
        context_schema={field: ContextField('int', required=True)})


def test_joint_overlay_selects_custom_error_for_all_sdk_consumers():
    base = definition()
    failure = definition('command.test.failure', 'selected_failure', direct_errors=(ErrorRef('custom.selected'),))
    error = error_definition('left', 'The selected left value failed validation.')
    with client(base) as box:
        # Creating the session before the overlay must not freeze its error resolver.
        with box.invoke(base.id, inputs={'value': 1}) as first:
            assert first.output() == 1
        overlay = box.overlay(failure, errors=(error,))
        intent = box.intent(failure.id, inputs={'value': 2}, snapshot=overlay)
        plan = box.prepare(intent)
        report = box.preflight(plan)
        assert report.catalog_identity == plan.catalog_identity == overlay.identity
        assert box.describe(failure.id, snapshot=overlay)['catalog_identity'] == overlay.identity
        assert box.describe_error(error.code, snapshot=overlay)['description'] == error.description
        assert box.discover_errors(query=error.code, snapshot=overlay).entries[0]['code'] == error.code
        assert failure.id in {item['id'] for item in box.discover(snapshot=overlay).entries}
        assert failure.id not in box.catalog.definitions
        with box.run(plan) as result:
            occurrence = next(item for item in result.diagnostics if item.code == error.code)
            assert dict(occurrence.context) == {'left': 11}
            assert occurrence.safe_message == error.description
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes
            assert result.error_catalog is overlay.errors
            view = box.describe_diagnostic(result, occurrence.diagnostic_id)
            assert view['category'] == 'validation' and view['outcome'] == 'failed'
            assert view['description'] == error.description
            assert occurrence.diagnostic_id in format_result(result)
            assert 'Left interpretation' in format_diagnostic(occurrence, catalog=result.error_catalog)
            facts = box.session.journal.read(run_id=result.run_id)
            assert all(fact.data['catalog_identity'] == overlay.identity for fact in facts)


def test_concurrent_overlays_cannot_share_physical_failure_metadata():
    global _CONCURRENT
    failure = definition(method='selected_failure', direct_errors=(ErrorRef('custom.selected'),))
    left = error_definition('left', 'The left catalog owns this failure.')
    right = error_definition('right', 'The right catalog owns this failure.')
    _CALLS.clear()
    _CONCURRENT = Barrier(2)
    try:
        with client(settings=ExecutionSettings(max_workers=2, capacities={'cpu': 2})) as box:
            first, second = (box.overlay(failure, errors=(item,)) for item in (left, right))
            plans = [box.prepare(failure.id, inputs={'value': 9}, snapshot=scope) for scope in (first, second)]
            handles = [box.submit(plan) for plan in plans]
            results = [handle.result(timeout=10) for handle in handles]
            try:
                assert len(_CALLS) == 2
                for result, error, field, expected in zip(results, (left, right), ('left', 'right'), (11, 22)):
                    occurrence = next(item for item in result.diagnostics if item.code == error.code)
                    assert dict(occurrence.context) == {field: expected}
                    assert occurrence.safe_message == error.description
                    assert 'diagnostic.contract_violation' not in result.diagnostic_codes
                assert results[0].catalog_identity != results[1].catalog_identity
            finally:
                for result in results:
                    result.close()
    finally:
        _CONCURRENT = None


def test_live_intent_plan_and_preflight_retain_exact_snapshot_then_release_it():
    base = definition()
    inline = replace(base, id='command.test.overlay')
    with client(base) as box:
        overlay = box.overlay(inline)
        identity, weak = overlay.identity, ref(overlay)
        intent = box.intent(inline.id, inputs={'value': 3}, snapshot=overlay)
        plan = box.prepare(intent)
        report = box.preflight(plan)
        del overlay
        gc.collect()
        assert box._intent_snapshot(intent) is weak()
        assert box._plan_snapshot(plan) is weak()
        del intent, plan
        gc.collect()
        assert weak() is not None and report.error_catalog is weak().errors
        del report
        gc.collect()
        assert weak() is None
        assert identity not in box._snapshots
        assert len(box._snapshots) == 1 and not box._snapshot_owners


def test_many_temporary_overlays_are_bounded_without_evicting_live_plan():
    base = definition()
    with client(base, snapshot_limit=4, snapshot_owner_limit=3) as box:
        live = box.prepare(replace(base, id='command.test.live'), inputs={'value': 5})
        selected = box._plan_snapshot(live)
        for index in range(40):
            plan = box.prepare(replace(base, id='command.test.temporary_' + str(index)), inputs={'value': index})
            assert box.describe_plan(plan)['trust']['integrity'] == 'verified'
            del plan
        gc.collect()
        assert len(box._snapshots) == 2
        assert len(box._snapshot_owners) == 1
        assert box._plan_snapshot(live) is selected
        assert box._session is None


def test_snapshot_and_owner_capacity_are_explicit_and_do_not_evict_active_artifacts():
    base = definition()
    with client(base, snapshot_limit=2, snapshot_owner_limit=1) as box:
        overlay = box.overlay(replace(base, id='command.test.extra'))
        intent = box.intent('command.test.extra', inputs={'value': 1}, snapshot=overlay)
        with pytest.raises(StratboxValueError, match='snapshot_capacity_exhausted') as raised:
            box.prepare(intent)
        assert raised.value.context['dimension'] == 'owners'
        assert box._intent_snapshot(intent) is overlay
        with pytest.raises(StratboxValueError, match='snapshot_capacity_exhausted') as raised:
            box.overlay(replace(base, id='command.test.overflow'))
        assert raised.value.context['dimension'] == 'snapshots'
        assert box._session is None
        del intent
        # The transient normalization artifact transfers its lease to the plan.
        plan = box.prepare('command.test.extra', inputs={'value': 1}, snapshot=overlay)
        assert box._plan_snapshot(plan) is overlay
        assert len(box._snapshot_owners) == 1


def test_foreign_and_tampered_plan_descriptions_reject_before_session_creation():
    base = definition()
    with client(base) as box, client(replace(base, summary='Different contract')) as other:
        plan = box.prepare(base.id, inputs={'value': 1})
        with pytest.raises(ValueError, match='catalog_mismatch'):
            other.describe_plan(plan)
        with pytest.raises(ValueError, match='plan.identity_mismatch'):
            box.describe_plan(replace(plan, intent_id='altered'))
        assert box._session is None and other._session is None


@pytest.mark.parametrize('kwargs', ({'snapshot': object()}, {'snapshot_limit': 0}, {'snapshot_owner_limit': False}))
def test_invalid_snapshot_configuration_has_a_typed_failure(kwargs):
    with pytest.raises((ValueError, TypeError), match='sdk.snapshot_invalid'):
        client(**kwargs)


def test_preflight_rejects_resealed_foreign_method_before_resolving_its_locator(monkeypatch):
    from stratbox.actions.plan.seal import seal_plan
    base = definition()
    with client(base) as box:
        plan = box.prepare(base.id, inputs={'value': 1})
        task = replace(plan.tasks[0], command=replace(plan.tasks[0].command,
            method=MethodRef('unselected_module:foreign_method')))
        tampered = seal_plan(replace(plan, tasks=(task,)))
        resolved = []
        monkeypatch.setattr(MethodRef, 'resolve', lambda self: resolved.append(self.locator))
        report = box.preflight(tampered)
        assert report.status == 'blocked'
        assert report.diagnostics[-1].code == 'plan.catalog_mismatch'
        assert not resolved and box._session is None
