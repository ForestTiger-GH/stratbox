"""Actual root, member and external effect boundaries share one admission contract."""
from dataclasses import replace
from threading import Event

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import CommandDefinition, OperationDefinition, MethodRef, PortContract, GraphBody, MapCall, OutputRef
from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.core.execution.admission.binding import AdmissionDecision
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


def test_provider_changed_while_guard_runs_is_rejected_atomically():
    selected = object()
    holder = {}
    def guard(context):
        assert context.binding.providers[0].role == 'test'
        assert not hasattr(context.binding.providers[0], 'provider')
        holder['box'].session.providers['test'] = object()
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
            instances = {binding.binding_id: binding for phase, binding in decisions if phase == 'instance'}
            effects = [binding for phase, binding in decisions if phase == 'effect']
            assert len(instances) == len(effects) == 2
            for binding in effects:
                assert binding.parent_binding_id in instances
                assert binding.plan_identity == instances[binding.parent_binding_id].plan_identity
                assert tuple(reference.role for reference in binding.providers) == ('selected',)
                assert not binding.deferred_providers
            assert result.output('items') == tuple(binding.binding_id for binding in effects)
