"""Selected diagnostic closure and authored graph duties survive preparation."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
from stratbox.actions.model import (
    AcceptanceContract, Call, CascadeDefinition, CommandDefinition, DispatchCall,
    GraphBody, InputRef, MapCall, MethodRef, OperationDefinition, OutputRef,
    ParameterContract, ParameterRef, PortContract, ScenarioDefinition,
    RepeatUntil, CollectCall, SemanticPredicate,
)
from stratbox.actions.model.domains import CommandSpec, DomainSpec, PublicationSpec, SeriesSpec, ObservationSemantics
from stratbox.actions.plan import CommandTask
from stratbox.actions.preparation.verification import validate_catalog_binding
from stratbox.actions.plan.seal import seal_plan, verify_plan
from stratbox.actions.preparation import prepare
from stratbox.shared.errors import ErrorCategory, ErrorDefinition, ErrorRef, standard_error_catalog

NUMBER = PortContract('integer', int)
TEXT = PortContract('text', str)
ERRORS = standard_error_catalog().with_definitions(tuple(
    ErrorDefinition('fixture.' + name, ErrorCategory.VALIDATION, name.title(),
        'The selected fixture contract reported ' + name + '.', __name__)
    for name in ('own', 'child', 'unused', 'alpha', 'beta')))


def echo(inputs, settings, context):
    return {'value': inputs.get('value', 0)}


def leaf(name='echo', **changes):
    return replace(CommandDefinition('command.fixture.' + name,
        inputs={'value': NUMBER}, outputs={'value': NUMBER}, method=MethodRef(__name__ + ':echo')), **changes)


def snapshot(*definitions, domains=None):
    return catalog_snapshot(ActionCatalog({item.id: item for item in definitions}),
        DomainCatalog({}) if domains is None else domains, ERRORS)


def own_codes(contract):
    return {ref.code for ref in (*contract.direct_errors, *contract.system_errors)}


def test_simple_command_admits_only_its_execution_mechanisms():
    command = leaf()
    selected = snapshot(command)
    contract = selected.contract_for(command.id).diagnostic_contract
    codes = own_codes(contract)
    assert {'internal.error', 'journal.record_limit', 'completion.invalid_outcome'} <= codes
    assert not {'source.evidence_required', 'http.forbidden', 'dataframe.dtype_unsupported',
        'codec.ndarray_dtype_not_admitted', 'effect.authority_changed', 'provider.missing'} & codes
    assert {'evidence.accepted_use_missing', 'evidence.payload_unavailable'} <= codes
    assert len(contract.system_errors) < 70


def test_selected_cut_drops_unused_transitive_errors_and_preserves_own_errors():
    first = leaf('first', direct_errors=(ErrorRef('fixture.child'),))
    unused = leaf('unused', direct_errors=(ErrorRef('fixture.unused'),))
    operation = OperationDefinition('operation.fixture.choose', inputs={'value': NUMBER},
        outputs={'first': NUMBER, 'unused': NUMBER}, direct_errors=(ErrorRef('fixture.own'),),
        body=GraphBody((Call('first', first.id, {'value': InputRef('value')}),
            Call('unused', unused.id, {'value': InputRef('value')})),
            {'first': OutputRef('first'), 'unused': OutputRef('unused')}))
    selected = snapshot(first, unused, operation)
    potential = selected.contract_for(operation.id).diagnostic_contract
    plan = prepare(operation.id, inputs={'value': 1}, outputs=('first',), snapshot=selected, build_identity='test')
    actual = plan.scopes[-1].diagnostic_contract
    assert {ErrorRef('fixture.child'), ErrorRef('fixture.unused')} <= set(potential.transitive_errors)
    assert ErrorRef('fixture.child') in actual.transitive_errors
    assert ErrorRef('fixture.unused') not in actual.transitive_errors
    assert actual.direct_errors == (ErrorRef('fixture.own'),)
    assert 'fixture.child' not in own_codes(actual)
    validate_catalog_binding(plan, selected)


def test_all_four_kinds_have_sealed_resolved_scope_contracts():
    command = leaf(direct_errors=(ErrorRef('fixture.child'),))
    definitions = [command]
    for kind, cls in (('operation', OperationDefinition), ('scenario', ScenarioDefinition), ('cascade', CascadeDefinition)):
        child = definitions[-1]
        definitions.append(cls(kind + '.fixture.wrap', inputs={'value': NUMBER}, outputs={'value': NUMBER},
            direct_errors=(ErrorRef('fixture.own'),),
            body=GraphBody((Call('child', child.id, {'value': InputRef('value')}),), {'value': OutputRef('child')})))
    selected = snapshot(*definitions)
    plan = prepare(definitions[-1].id, inputs={'value': 1}, snapshot=selected, build_identity='test')
    assert {scope.kind for scope in plan.scopes} == {'command', 'operation', 'scenario', 'cascade'}
    for scope in plan.scopes:
        assert scope.diagnostic_contract.system_errors
        assert ErrorRef('fixture.child') in (*scope.diagnostic_contract.direct_errors,
            *scope.diagnostic_contract.transitive_errors)
    validate_catalog_binding(plan, selected)


def test_domain_specification_is_visible_only_in_selected_task_and_parent_contracts():
    command = leaf(specification_required=True, method=None)
    records = {name: SeriesSpec(name, PublicationSpec(name), ObservationSemantics(),
        {command.id: CommandSpec(MethodRef(__name__ + ':echo'), direct_errors=(ErrorRef('fixture.' + name),))})
        for name in ('alpha', 'beta')}
    domains = DomainCatalog({'fixture': DomainSpec('fixture', {}, records)})
    operation = OperationDefinition('operation.fixture.map', outputs={'values': PortContract('result_collection', tuple)},
        body=GraphBody((MapCall('map', command.id, (1, 2), item_input='value', output_port='value', target='alpha'),),
            {'values': OutputRef('map', 'items')}))
    selected = snapshot(command, operation, domains=domains)
    plan = prepare(operation.id, snapshot=selected, build_identity='test')
    parent = plan.scopes[-1].diagnostic_contract
    template = plan.tasks[0].template
    assert ErrorRef('fixture.alpha') in parent.transitive_errors
    assert ErrorRef('fixture.beta') not in parent.transitive_errors
    assert template.scopes[0].diagnostic_contract == template.tasks[0].command.diagnostic_contract
    assert parent.dynamic_actions == (command.id,)
    validate_catalog_binding(plan, selected)


def test_repeat_template_revalidates_against_its_parent_declaration():
    command = leaf()
    operation = OperationDefinition('operation.fixture.repeat', inputs={'state': NUMBER}, outputs={'value': NUMBER},
        body=GraphBody((RepeatUntil('loop', GraphBody((Call('next', command.id,
            {'value': InputRef('state')}),), {'state': OutputRef('next')}),
            InputRef('state'), max_passes=2),), {'value': OutputRef('loop', 'state')}))
    selected = snapshot(command, operation)
    plan = prepare(operation.id, inputs={'state': 1}, snapshot=selected, build_identity='test')
    validate_catalog_binding(plan, selected)
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(plan.tasks[0].template, selected)


@pytest.mark.parametrize('partition', ['direct_errors', 'transitive_errors', 'system_errors'])
def test_scope_partition_changes_the_seal_and_resealed_changes_fail_catalog_binding(partition):
    command = leaf()
    selected = snapshot(command)
    plan = prepare(command.id, inputs={'value': 1}, snapshot=selected, build_identity='test')
    scope = plan.scopes[0]
    mutated = replace(scope, diagnostic_contract=replace(scope.diagnostic_contract,
        **{partition: (*getattr(scope.diagnostic_contract, partition), ErrorRef('fixture.unused'))}))
    draft = replace(plan, scopes=(mutated,))
    with pytest.raises(ValueError, match='plan.identity_mismatch'):
        verify_plan(draft)
    forged = seal_plan(draft)
    assert forged.fingerprint != plan.fingerprint
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


@pytest.mark.parametrize('field', ['required_tasks', 'required_checks', 'required_effects'])
def test_resealed_scope_cannot_remove_required_work(field):
    command = leaf(effects=frozenset({'artifact.write'}))
    operation = OperationDefinition('operation.fixture.required', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        body=GraphBody((Call('check', command.id, {'value': InputRef('value')}),), {'value': OutputRef('check')},
            required_checks=('check',), required_effects=('check',)))
    selected = snapshot(command, operation)
    plan = prepare(operation.id, inputs={'value': 1}, snapshot=selected, build_identity='test')
    forged_scope = replace(plan.scopes[-1], **{field: ()})
    forged = seal_plan(replace(plan, scopes=(*plan.scopes[:-1], forged_scope)))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


def test_unselected_incompatible_static_connection_is_rejected_at_assembly():
    source = leaf()
    consumer = leaf('text', inputs={'value': TEXT})
    operation = OperationDefinition('operation.fixture.invalid', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        body=GraphBody((Call('good', source.id, {'value': InputRef('value')}),
            Call('unused', consumer.id, {'value': OutputRef('good')})), {'value': OutputRef('good')}))
    with pytest.raises(TypeError, match='graph.port_mismatch'):
        snapshot(source, consumer, operation)


def test_resealed_plan_cannot_delete_a_check_while_reusing_a_sibling_contract():
    command = leaf()
    operation = OperationDefinition('operation.fixture.audit', outputs={'value': NUMBER},
        body=GraphBody((Call('result', command.id, {'value': 1}), Call('check', command.id, {'value': 2})),
            {'value': OutputRef('result')}, required_checks=('check',)))
    selected = snapshot(command, operation)
    plan = prepare(operation.id, snapshot=selected, build_identity='test')
    root = replace(plan.scopes[-1], required_tasks=('root/result',), required_checks=())
    forged = seal_plan(replace(plan, tasks=(plan.tasks[0],), scopes=(plan.scopes[0], root)))
    # The same handler's error set remains unchanged, so the duty check must
    # reject the removed work independently from diagnostic closure equality.
    assert root.diagnostic_contract == plan.scopes[-1].diagnostic_contract
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


def test_resealed_parent_cannot_remove_a_required_child_scope():
    command = leaf()
    operation = OperationDefinition('operation.fixture.child', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        body=GraphBody((Call('work', command.id, {'value': InputRef('value')}),), {'value': OutputRef('work')}))
    scenario = ScenarioDefinition('scenario.fixture.parent', outputs={'value': NUMBER},
        body=GraphBody((Call('child', operation.id, {'value': 1}),), {'value': OutputRef('child')},
            required_completions=('child',)))
    selected = snapshot(command, operation, scenario)
    plan = prepare(scenario.id, snapshot=selected, build_identity='test')
    root = replace(plan.scopes[-1], required_scopes=())
    forged = seal_plan(replace(plan, scopes=(*plan.scopes[:-1], root)))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


def test_unselected_dispatch_parameter_typo_is_rejected_at_assembly():
    command = leaf()
    operation = OperationDefinition('operation.fixture.invalid', outputs={'value': NUMBER},
        body=GraphBody((DispatchCall('choose', 'a.csv', {'file': command.id, 'http': command.id},
            input_name='value', output_port='value', selector_kind='acquisition_kind',
            alternative_parameters={'http': {'timout': 1}}),),
            {'value': OutputRef('choose')}))
    with pytest.raises(ValueError, match='parameter.unknown'):
        snapshot(command, operation)


def remove_required_input(definition, *_):
    return replace(definition, inputs={}, body=GraphBody((), {'value': 1}))


def remove_obligations(definition, *_):
    return replace(definition, body=GraphBody(definition.body.steps, definition.body.outputs))


def test_recipe_cannot_remove_a_required_input():
    operation = OperationDefinition('operation.fixture.recipe', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        recipe=MethodRef(__name__ + ':remove_required_input'), body=GraphBody((), {'value': InputRef('value')}))
    with pytest.raises(ValueError, match='recipe.contract_conflict'):
        prepare(operation.id, inputs={'value': 1}, snapshot=snapshot(operation), build_identity='test')


@pytest.mark.parametrize('field', ['required_checks', 'required_effects', 'required_completions'])
def test_recipe_cannot_erase_an_authored_obligation(field):
    command = leaf()
    operation = OperationDefinition('operation.fixture.recipe', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        recipe=MethodRef(__name__ + ':remove_obligations'),
        body=GraphBody((Call('work', command.id, {'value': InputRef('value')}),),
            {'value': OutputRef('work')}, **{field: ('work',)}))
    with pytest.raises(ValueError, match='recipe.contract_conflict'):
        prepare(operation.id, inputs={'value': 1}, snapshot=snapshot(command, operation), build_identity='test')


def choose_branch(definition, values, parameters, record, catalog):
    branch = parameters['branch']
    return replace(definition, body=GraphBody((Call('chosen', 'command.fixture.' + branch, {'value': InputRef('value')}),),
        {'value': OutputRef('chosen')}))


def test_mutually_exclusive_parameter_defaults_and_requirements_remain_branch_local():
    first = leaf('alpha', parameters={'choice': ParameterContract(str, default='left', choices=('left',))})
    second = leaf('beta', parameters={'choice': ParameterContract(str, required=True, choices=('right',))})
    operation = OperationDefinition('operation.fixture.branch', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        parameters={'branch': ParameterContract(str, choices=('alpha', 'beta'), default='alpha')},
        possible_calls=frozenset({first.id, second.id}), recipe=MethodRef(__name__ + ':choose_branch'))
    selected = snapshot(first, second, operation)
    parameter = selected.parameters_for(operation.id)['choice']
    assert not parameter.required and parameter.role == 'conditional'
    left = prepare(operation.id, inputs={'value': 1}, snapshot=selected, build_identity='test')
    assert left.tasks[0].command.parameters['choice'] == 'left'
    with pytest.raises(ValueError, match='parameter.required'):
        prepare(operation.id, inputs={'value': 1}, parameters={'branch': 'beta'}, snapshot=selected, build_identity='test')
    right = prepare(operation.id, inputs={'value': 1}, parameters={'branch': 'beta', 'choice': 'right'},
        snapshot=selected, build_identity='test')
    assert right.tasks[0].command.parameters['choice'] == 'right'
    with pytest.raises(ValueError, match='parameter.choice'):
        prepare(operation.id, inputs={'value': 1}, parameters={'branch': 'beta', 'choice': 'left'},
            snapshot=selected, build_identity='test')


@pytest.mark.parametrize('changes', [
    {'max_items': 200}, {'window': 100}, {'item_output': 'other'}, {'items': (3, 4)},
])
def test_resealed_map_cannot_widen_or_rewire_its_authored_control(changes):
    command = leaf(outputs={'value': NUMBER, 'other': NUMBER})
    operation = OperationDefinition('operation.fixture.map_bounds',
        outputs={'values': PortContract('result_collection', tuple)},
        body=GraphBody((MapCall('map', command.id, (1, 2), item_input='value', output_port='value',
            max_items=2, window=1),), {'values': OutputRef('map', 'items')}))
    selected = snapshot(command, operation)
    plan = prepare(operation.id, snapshot=selected, build_identity='test')
    validate_catalog_binding(plan, selected)
    forged = seal_plan(replace(plan, tasks=(replace(plan.tasks[0], **changes),)))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


@pytest.mark.parametrize('part', ['input', 'parameter'])
def test_resealed_map_template_preserves_its_placeholder_and_explicit_parameter(part):
    command = leaf(parameters={'factor': ParameterContract(int)})
    operation = OperationDefinition('operation.fixture.map_bindings',
        outputs={'values': PortContract('result_collection', tuple)},
        body=GraphBody((MapCall('map', command.id, (1, 2), item_input='value', output_port='value',
            parameters={'factor': 2}, max_items=2, window=1),), {'values': OutputRef('map', 'items')}))
    selected = snapshot(command, operation)
    plan = prepare(operation.id, snapshot=selected, build_identity='test')
    task = plan.tasks[0]
    child = task.template.tasks[0]
    child = replace(child, inputs={'value': 7}) if part == 'input' else replace(child,
        command=replace(child.command, parameters={'factor': 3}))
    forged = seal_plan(replace(plan, tasks=(replace(task,
        template=replace(task.template, tasks=(child,))),)))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


@pytest.mark.parametrize('changes', [
    {'max_passes': 200}, {'stop': SemanticPredicate('converged', 'equals', False)}, {'initial': 7},
])
def test_resealed_repeat_preserves_its_limit_stop_and_initial_state(changes):
    command = leaf()
    operation = OperationDefinition('operation.fixture.repeat_bounds', outputs={'value': NUMBER},
        body=GraphBody((RepeatUntil('loop', GraphBody((Call('next', command.id,
            {'value': InputRef('state')}),), {'state': OutputRef('next')}),
            1, max_passes=2),), {'value': OutputRef('loop', 'state')}))
    selected = snapshot(command, operation)
    plan = prepare(operation.id, snapshot=selected, build_identity='test')
    forged = seal_plan(replace(plan, tasks=(replace(plan.tasks[0], **changes),)))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


@pytest.mark.parametrize('changes', [{'min_items': 0}, {'optional_items': frozenset({0})},
    {'completion': 'diagnostic'}])
def test_resealed_collection_preserves_its_acceptance_cardinality(changes):
    operation = OperationDefinition('operation.fixture.collect_bounds',
        outputs={'values': PortContract('result_collection', tuple)},
        body=GraphBody((CollectCall('collect', (1, 2), min_items=2),),
            {'values': OutputRef('collect', 'items')}))
    selected = snapshot(operation)
    plan = prepare(operation.id, snapshot=selected, build_identity='test')
    forged = seal_plan(replace(plan, tasks=(replace(plan.tasks[0], **changes),)))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


@pytest.mark.parametrize('part', ['parameter', 'port', 'selector'])
def test_resealed_dispatch_preserves_its_branch_and_parameter_contract(part):
    command = leaf(outputs={'value': NUMBER, 'other': NUMBER},
        parameters={'factor': ParameterContract(int)})
    operation = OperationDefinition('operation.fixture.dispatch_bindings', outputs={'value': NUMBER},
        body=GraphBody((DispatchCall('choose', 'a.csv', {'file': command.id},
            input_name='value', output_port='value', selector_kind='acquisition_kind',
            alternative_parameters={'file': {'factor': 2}}),), {'value': OutputRef('choose')}))
    selected = snapshot(command, operation)
    plan = prepare(operation.id, snapshot=selected, build_identity='test')
    validate_catalog_binding(plan, selected)
    task = plan.tasks[0]
    if part == 'parameter':
        template = task.alternatives['file']
        child = template.tasks[0]
        template = replace(template, tasks=(replace(child,
            command=replace(child.command, parameters={'factor': 3})),))
        task = replace(task, alternatives={'file': template})
    elif part == 'port':
        # Preserve the published port and alter how selection is interpreted;
        # both choices pass the generic structural schema.
        task = replace(task, input_name='other')
        template = task.alternatives['file']
        child = template.tasks[0]
        from stratbox.actions.plan import TemplateInput
        template = replace(template, tasks=(replace(child, inputs={'value': TemplateInput('other')}),))
        task = replace(task, alternatives={'file': template})
    else:
        task = replace(task, selector='b.csv')
    forged = seal_plan(replace(plan, tasks=(task,)))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)


def unchanged_recipe(definition, *_):
    return definition


def test_recipe_map_envelope_and_legitimate_parameter_reduction_survive_binding():
    command = leaf()
    operation = OperationDefinition('operation.fixture.recipe_bounds',
        outputs={'values': PortContract('result_collection', tuple)},
        recipe=MethodRef(__name__ + ':unchanged_recipe'),
        body=GraphBody((MapCall('map', command.id, (1,), item_input='value', output_port='value',
            max_items=2, window=2),), {'values': OutputRef('map', 'items')}))
    selected = snapshot(command, operation)
    plan = prepare(operation.id, parameters={'max_items': 1, 'window': 1},
        snapshot=selected, build_identity='test')
    assert plan.tasks[0].max_items == plan.tasks[0].window == 1
    validate_catalog_binding(plan, selected)
    forged = seal_plan(replace(plan, tasks=(replace(plan.tasks[0], max_items=3),)))
    with pytest.raises(ValueError, match='plan.catalog_mismatch'):
        validate_catalog_binding(forged, selected)
