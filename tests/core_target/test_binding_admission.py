"""Actual root, member and external effect boundaries share one admission contract."""
from dataclasses import replace
from io import BytesIO
from threading import Event, Thread

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (AccessRequirement, Call, CommandDefinition, Condition, GraphBody,
    MapCall, MethodRef, OperationDefinition, OutputRef, PortContract)
from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.core.execution.admission.binding import AdmissionDecision
from stratbox.core.runtime.capabilities import CapabilityRequirement, ProviderBinding
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.sdk import StrategyBox

MUTATIONS = []


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def mutate(inputs, settings, context):
    def apply():
        MUTATIONS.append(inputs['value'])
        return inputs['value']
    context.effect('test.write', 'effect-' + str(inputs['value']), apply,
                   resource=inputs['value'], intent={'value': inputs['value']})
    return {'value': inputs['value']}


def catalog(method='echo', *, providers=()):
    command = CommandDefinition('command.test.bound', inputs={'value': PortContract('value')},
        outputs={'value': PortContract('value')}, method=MethodRef(__name__ + ':' + method),
        effects=frozenset({'test.write'}) if method == 'mutate' else frozenset(),
        required_providers=frozenset(providers))
    operation = OperationDefinition('operation.test.bound', outputs={'items': PortContract('items', tuple)},
        body=GraphBody((MapCall('members', command.id, (1, 2, 3), item_input='value', output_port='value', window=1),),
                       {'items': OutputRef('members', 'items')}))
    return ActionCatalog({command.id: command, operation.id: operation})


def test_guard_sees_bound_root_and_each_member_before_registration():
    calls = []
    def guard(context):
        calls.append((context.phase, context.binding.binding_id))
        if context.phase == 'instance' and context.plan.tasks[0].inputs['value'] == 2:
            return AdmissionDecision.reject(context, 'admission.instance_rejected')
        return AdmissionDecision.accept(context)
    with StrategyBox(catalog=catalog(), domains=DomainCatalog({}), admission_guard=guard) as box:
        handle = box.submit('operation.test.bound')
        with handle.result(5) as result:
            assert result.outcome == 'failed'
            assert calls[0][0] == 'plan'
            assert sum(phase == 'instance' for phase, _ in calls) >= 2
            assert len({binding for _, binding in calls}) == len(calls)
            assert all('/1/' not in name for name in box.session._coordinator._runs[result.run_id].tasks)
        assert box.session._coordinator.admission.plan_bytes == box.session._coordinator.admission.plan_nodes == 0


def test_rejected_effect_performs_no_mutation_and_creates_no_unknown_receipt():
    MUTATIONS.clear()
    phases = []
    def guard(context):
        phases.append(context.phase)
        if context.phase == 'effect':
            assert context.effect.resource == 'safe/item'
            assert context.effect.intent_identity
            return AdmissionDecision.reject(context, 'admission.effect_rejected')
        return AdmissionDecision.accept(context)
    with StrategyBox(catalog=catalog('mutate'), domains=DomainCatalog({}), admission_guard=guard) as box:
        with box.invoke('command.test.bound', inputs={'value': 'safe/item'}) as result:
            assert result.outcome == 'failed'
        assert phases == ['plan', 'effect']
        assert not MUTATIONS and box.session.statistics()['effects']['cached_receipts'] == 0


def test_resolved_destination_is_checked_even_after_preflight():
    MUTATIONS.clear()
    with StrategyBox(catalog=catalog('mutate'), domains=DomainCatalog({})) as box:
        plan = box.prepare('command.test.bound', inputs={'value': 'outside/item'},
                           constraints=ExecutionConstraints(destination_scopes=('safe',)))
        assert box.preflight(plan).admissible
        with box.run(plan) as result:
            assert result.outcome == 'failed'
            assert 'admission.destination_constraint' in result.diagnostic_codes
        assert not MUTATIONS


def test_explicit_readonly_goal_rejects_an_effectful_plan_before_admission():
    with StrategyBox(catalog=catalog('mutate'), domains=DomainCatalog({})) as box:
        plan = box.prepare('command.test.bound', inputs={'value': 'safe/item'},
                           constraints=ExecutionConstraints(allowed_effects=frozenset()))
        assert not box.preflight(plan).admissible
        with pytest.raises(ExecutionFailure, match='admission.rejected') as failure:
            box.run(plan)
        assert tuple(reason.code for reason in failure.value.admission_decision.reasons) == ('admission.effect_constraint',)
        assert failure.value.diagnostic.cause_refs == (failure.value.diagnostics[0].diagnostic_id,)
        assert not box.session.journal.read()


def test_provider_changed_while_guard_runs_is_rejected_atomically(monkeypatch):
    selected = object()
    holder = {}
    def guard(context):
        assert context.binding.providers[0].role == 'test'
        assert not hasattr(context.binding.providers[0], 'provider')
        runtime = holder['box'].session._coordinator.admission.runtime
        peek = type(runtime).peek

        def changed(owner, role):
            selection = peek(owner, role)
            if owner is runtime and role == 'test':
                return replace(selection, reference=replace(selection.reference, instance_identity='changed'))
            return selection

        monkeypatch.setattr(type(runtime), 'peek', changed)
        return AdmissionDecision.accept(context)
    with StrategyBox(catalog=catalog(providers=('test',)), domains=DomainCatalog({}),
                     providers={'test': selected}, admission_guard=guard) as box:
        holder['box'] = box
        with pytest.raises(ExecutionFailure, match='provider_changed'):
            box.invoke('command.test.bound', inputs={'value': 1})
        assert not box.session._coordinator._runs and not box.session.journal.read()
        assert box.session._coordinator.admission.plan_nodes == box.session._coordinator.admission.plan_bytes == box.session._coordinator._admitting == 0


def test_guard_must_return_a_decision_for_the_actual_binding():
    with StrategyBox(catalog=catalog(), domains=DomainCatalog({}), admission_guard=lambda context: None) as box:
        with pytest.raises(ExecutionFailure, match='decision_required'):
            box.invoke('command.test.bound', inputs={'value': 1})


def constrained_mutation(inputs, settings, context):
    def apply():
        MUTATIONS.append(inputs['destination'])
        return 'stored'
    context.effect('storage.write', 'constrained-effect', apply,
        resource=inputs['destination'], intent=inputs['intent'])
    return {'value': 1}


@pytest.mark.parametrize('intent,constraints,code', (
    ({'expected_token': 'previous-revision'}, ExecutionConstraints(allow_replacement=False),
        'admission.replacement_constraint'),
    ({'policy': 'replace_if_matches'}, ExecutionConstraints(allow_replacement=False),
        'admission.replacement_constraint'),
    ({'operation': 'delete'}, ExecutionConstraints(allow_deletion=False),
        'admission.deletion_constraint'),
    ({'operation': 'move'}, ExecutionConstraints(allow_deletion=False),
        'admission.deletion_constraint'),
))
def test_concrete_replacement_and_deletion_contracts_are_enforced_before_claim(intent, constraints, code):
    MUTATIONS.clear()
    definition = CommandDefinition('command.test.constraint',
        inputs={'intent': PortContract('effect_intent'), 'destination': PortContract('destination', str)},
        outputs={'value': PortContract('integer', int)},
        method=MethodRef(__name__ + ':constrained_mutation'), effects=frozenset({'storage.write'}))
    with StrategyBox(catalog=ActionCatalog({definition.id: definition}), domains=DomainCatalog({})) as box:
        with box.invoke(definition.id, inputs={'intent': intent, 'destination': 'safe/item'},
                constraints=constraints) as result:
            assert result.outcome == 'failed' and code in result.diagnostic_codes
            assert not result.effect_ids and not result.effects
        assert not MUTATIONS


@pytest.mark.parametrize('destination', ('safe/../outside', 'safe/./item', r'safe\..\outside'))
def test_destination_scope_never_admits_dot_segment_escape(destination):
    MUTATIONS.clear()
    with StrategyBox(catalog=catalog('mutate'), domains=DomainCatalog({})) as box:
        with box.invoke('command.test.bound', inputs={'value': destination},
                constraints=ExecutionConstraints(destination_scopes=('safe',))) as result:
            assert result.outcome == 'failed' and 'admission.destination_constraint' in result.diagnostic_codes
        assert not MUTATIONS and box.session.statistics()['effects']['cached_receipts'] == 0


def binding_probe(inputs, settings, context):
    context.provider('selected')
    selected_binding = context.binding
    context.effect('test.write', context.task_id, lambda: 'stored', resource='safe/item')
    return {'value': selected_binding.binding_id}


def test_dynamic_effect_observes_instance_binding_and_late_provider_refinement():
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.core.limits import ExecutionBudget
    definition = CommandDefinition('command.test.binding_probe',
        inputs={'item': PortContract('integer', int)}, outputs={'value': PortContract('identity', str)},
        method=MethodRef(__name__ + ':binding_probe'), effects=frozenset({'test.write'}),
        optional_providers=frozenset({'selected'}))
    operation = OperationDefinition('operation.test.binding_probe', outputs={'items': PortContract('items', tuple)},
        body=GraphBody((MapCall('members', definition.id, (1, 2), output_port='value', window=1),),
            {'items': OutputRef('members', 'items')}))
    decisions = []
    def guard(context):
        decisions.append((context.phase, context.binding))
        assert context.binding.budget_profile['objects'] == 20
        return AdmissionDecision.accept(context)
    with StrategyBox(catalog=ActionCatalog({item.id: item for item in (definition, operation)}),
            domains=DomainCatalog({}), providers={'selected': object()}, admission_guard=guard,
            settings=ExecutionSettings(run_limits=ExecutionBudget(objects=20))) as box:
        with box.invoke(operation.id) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            root = decisions[0][1]
            instances = {binding.binding_id: binding for phase, binding in decisions if phase == 'instance'}
            effects = [binding for phase, binding in decisions if phase == 'effect']
            assert len(instances) == len(effects) == 2
            assert all(binding.runtime_activation_id == result.binding.runtime_activation_id
                for _, binding in decisions)
            assert all(binding.parent_binding_id == root.binding_id for binding in instances.values())
            assert all(binding.deferred_providers == ('selected',) and not binding.providers
                for binding in instances.values())
            for binding in effects:
                assert binding.parent_binding_id in instances
                assert binding.plan_identity == instances[binding.parent_binding_id].plan_identity
                assert tuple(reference.role for reference in binding.providers) == ('selected',)
                assert not binding.deferred_providers
            assert result.output('items') == tuple(binding.binding_id for binding in effects)
            facts = box.session.journal.read(run_id=result.run_id)
            admitted = next(fact for fact in facts if fact.kind == 'run.admitted')
            assert admitted.data['runtime_activation_id'] == result.binding.runtime_activation_id
            assert {fact.data['parent_binding_id'] for fact in facts if fact.kind == 'instance.admitted'} == {root.binding_id}


def test_optional_provider_failure_keeps_the_runtime_diagnostic():
    selected = ProviderBinding('unconfigured', CapabilityRequirement('selected'), 'not_configured', None)
    definition = CommandDefinition('command.test.optional_provider',
        inputs={}, outputs={'value': PortContract('identity', str)},
        method=MethodRef(__name__ + ':binding_probe'),
        optional_providers=frozenset({'selected'}))
    with StrategyBox(catalog=ActionCatalog({definition.id: definition}), domains=DomainCatalog({}),
                     providers={'selected': selected}, provider_discovery=False) as box:
        with box.invoke(definition.id) as result:
            assert result.outcome == 'failed', result.diagnostics
            assert result.binding.deferred_providers == ('selected',)
            assert not result.binding.providers
            diagnostic = next(item for item in result.diagnostics if item.code == 'provider.not_configured')
            assert diagnostic.context == {'subject': 'selected', 'phase': 'selection'}
            assert 'diagnostic.contract_violation' not in result.diagnostic_codes


def test_cancel_dynamic_instance_during_provider_resolution_prevents_registration(monkeypatch):
    entered, release, cancelled = Event(), Event(), Event()
    with StrategyBox(catalog=catalog(providers=('selected',)), domains=DomainCatalog({}),
                     providers={'selected': object()}, provider_discovery=False) as box:
        runtime = box.session._coordinator.admission.runtime
        resolve = type(runtime).resolve

        def delayed(owner, role):
            if owner is runtime and role == 'selected':
                entered.set()
                assert release.wait(5)
            return resolve(owner, role)

        monkeypatch.setattr(type(runtime), 'resolve', delayed)
        handle = box.submit('operation.test.bound')

        def cancel():
            handle.cancel()
            cancelled.set()

        request = Thread(target=cancel)
        try:
            assert entered.wait(3)
            request.start()
            assert cancelled.wait(3)
        finally:
            release.set()
            if request.ident is not None:
                request.join(3)
        with handle.result(5) as result:
            assert result.outcome == 'cancelled', result.diagnostics
            facts = box.session.journal.read(run_id=result.run_id)
            assert not any(fact.kind in {'instance.admitted', 'work.started'} for fact in facts)


class _ReaderOnly:
    def __init__(self):
        self.calls = []

    def open_read(self, location):
        self.calls.append(location)
        return BytesIO(b'data')


def read_file(inputs, settings, context):
    with context.provider('filestore').open_read('example') as stream:
        return {'value': stream.read()}


def enumerate_files(inputs, settings, context):
    return {'value': tuple(context.provider('filestore').list('example'))}


def _file_commands():
    reader = CommandDefinition('command.test.file_read', outputs={'value': PortContract('value')},
        method=MethodRef(__name__ + ':read_file'), required_providers=frozenset({'filestore'}),
        access_requirements=(AccessRequirement('filestore', 'read'),))
    inventory = CommandDefinition('command.test.file_enumerate', inputs={'item': PortContract('integer', int)},
        outputs={'value': PortContract('value')}, method=MethodRef(__name__ + ':enumerate_files'),
        required_providers=frozenset({'filestore'}),
        access_requirements=(AccessRequirement('filestore', 'enumerate'),))
    return reader, inventory


def test_static_admission_checks_every_command_for_the_same_adapter():
    raw = _ReaderOnly()
    reader, inventory = _file_commands()
    operation = OperationDefinition('operation.test.file_static',
        outputs={'value': PortContract('value')},
        body=GraphBody((Call('read', reader.id),
            Call('enumerate', inventory.id, {'item': 1}, depends_on=('read',))),
            {'value': OutputRef('enumerate')}))
    catalog = ActionCatalog({item.id: item for item in (reader, inventory, operation)})
    with StrategyBox(catalog=catalog, domains=DomainCatalog({}), providers={'filestore': raw}) as box:
        plan = box.prepare(operation.id)
        assert [task.command.id for task in plan.tasks] == [reader.id, inventory.id]
        with pytest.raises(ExecutionFailure, match='provider.capability_missing') as failure:
            box.run(plan)
        assert failure.value.context == {'subject': 'filestore.enumerate', 'phase': 'selection'}
        assert not box.session.journal.read() and not raw.calls
        # The selection succeeds independently of the incompatible command.
        with box.run(box.prepare(reader.id)) as result:
            assert result.outcome == 'succeeded' and result.output('value') == b'data'
    assert raw.calls == ['example']


@pytest.mark.parametrize('selected', (False, True))
def test_dynamic_file_requirement_is_checked_only_in_selected_members(selected):
    raw = _ReaderOnly()
    reader, inventory = _file_commands()
    operation = OperationDefinition('operation.test.file_dynamic', outputs={'items': PortContract('items', tuple)},
        body=GraphBody((MapCall('members', inventory.id, (1,), item_input='item', output_port='value',
            condition=Condition(selected)),), {'items': OutputRef('members', 'items')}))
    catalog = ActionCatalog({item.id: item for item in (reader, inventory, operation)})
    with StrategyBox(catalog=catalog, domains=DomainCatalog({}), providers={'filestore': raw}) as box:
        with box.run(box.prepare(operation.id)) as result:
            codes = result.diagnostic_codes
            facts = box.session.journal.read(run_id=result.run_id)
            assert ('provider.capability_missing' in codes) is selected
            assert all(fact.kind not in {'instance.admitted', 'work.started'} for fact in facts)
            if selected:
                diagnostic = next(item for item in result.diagnostics if item.code == 'provider.capability_missing')
                assert diagnostic.context == {'subject': 'filestore.enumerate', 'phase': 'selection'}
    assert not raw.calls


def test_lazy_missing_operation_does_not_refine_the_binding():
    raw = _ReaderOnly()
    _, inventory = _file_commands()
    inventory = replace(inventory, required_providers=frozenset(), optional_providers=frozenset({'filestore'}))
    catalog = ActionCatalog({inventory.id: inventory})
    with StrategyBox(catalog=catalog, domains=DomainCatalog({}), providers={'filestore': raw}) as box:
        with box.run(box.prepare(inventory.id, inputs={'item': 1})) as result:
            assert result.outcome == 'failed' and 'provider.capability_missing' in result.diagnostic_codes
            assert result.binding.deferred_providers == ('filestore',) and not result.binding.providers
            facts = box.session.journal.read(run_id=result.run_id)
            assert not any(fact.kind == 'binding.resolved' for fact in facts)
    assert not raw.calls
