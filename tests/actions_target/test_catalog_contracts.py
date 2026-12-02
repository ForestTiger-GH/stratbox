"""Whole-catalog admission and monotone contracts before handler execution."""
from dataclasses import replace
import ast
import importlib.util
from pathlib import Path

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot, standard_action_catalog
from stratbox.actions.model import (
    ABSENT, Call, CommandDefinition, GraphBody, InputRef, MethodRef,
    OperationDefinition, OutputRef, ParameterContract, ParameterRef, PortContract, SourceRequirement,
)
from stratbox.actions.model.parameters import merge_parameter_contracts, normalize_parameters
from stratbox.actions.preparation import prepare
from stratbox.actions.preparation.binding import _combine
from stratbox.shared.errors import ErrorRef

NUMBER = PortContract('number', int)


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def command(**changes):
    value = CommandDefinition('command.test.echo', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        method=MethodRef(__name__ + ':echo'))
    return replace(value, **changes)


def snapshot(*definitions):
    return catalog_snapshot(ActionCatalog({item.id: item for item in definitions}), DomainCatalog({}))


def test_standard_manifest_owns_exactly_one_definition_per_action_module():
    catalog = standard_action_catalog()
    root = Path(__file__).resolve().parents[2] / 'src/stratbox/actions'
    owners = []
    for kind in ('commands', 'operations', 'scenarios', 'cascades'):
        for path in (root / kind).rglob('*.py'):
            tree = ast.parse(path.read_text())
            assignments = [node for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == 'DEFINITION' for target in node.targets)]
            assert len(assignments) <= 1, path
            if assignments:
                module = 'stratbox.actions.' + '.'.join(path.relative_to(root).with_suffix('').parts)
                value = __import__(module, fromlist=['DEFINITION']).DEFINITION
                assert catalog.get(value.id) == value
                owners.append(value.id)
    assert len(owners) == len(set(owners)) == len(catalog.definitions)
    assert {'operation.product.retain', 'operation.archive.retain', 'operation.product.build',
            'command.product.bind', 'command.release.withdraw', 'operation.delivery.deliver'} <= set(owners)
    assert {'operation.product.publish', 'operation.archive.publish'}.isdisjoint(owners)
    assert importlib.util.find_spec('stratbox.capabilities') is None


def test_parameters_distinguish_absence_none_false_and_zero():
    contracts = {'optional': ParameterContract(int), 'nullable': ParameterContract(int, nullable=True),
        'enabled': ParameterContract(bool, default=False), 'zero': ParameterContract(int, default=0)}
    assert normalize_parameters(contracts) == {'enabled': False, 'zero': 0}
    assert normalize_parameters(contracts, {'nullable': None})['nullable'] is None
    with pytest.raises(TypeError, match='parameter.type_mismatch'):
        normalize_parameters(contracts, {'optional': None})
    with pytest.raises(TypeError, match='parameter.type_mismatch'):
        normalize_parameters(contracts, {'optional': True})
    with pytest.raises(ValueError, match='parameter.unknown'):
        normalize_parameters(contracts, {'typo': 1})
    assert contracts['optional'].default is ABSENT


def test_parameter_composition_intersects_constraints_and_sensitivity():
    common = ParameterContract((int, float), minimum=0, maximum=10, nullable=True)
    narrow = ParameterContract(int, minimum=2, maximum=8, sensitivity='secret')
    result = merge_parameter_contracts(common, narrow)
    assert result.value_type is int and result.minimum == 2 and result.maximum == 8
    assert not result.nullable and result.sensitivity == 'secret'
    with pytest.raises(ValueError, match='parameter.minimum'):
        result.validate(1)
    with pytest.raises(TypeError, match='parameter.type_mismatch'):
        result.validate(2.5)
    with pytest.raises(ValueError, match='parameter.conflicting_contract'):
        merge_parameter_contracts(ParameterContract(str, choices=('a',)), ParameterContract(str, choices=('b',)))


def test_catalog_rejects_unknown_input_reference_in_unselected_graph():
    leaf = command()
    operation = OperationDefinition('operation.test.invalid', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        body=GraphBody((Call('copy', leaf.id, {'value': InputRef('typo')}),), {'value': OutputRef('copy')}))
    with pytest.raises(ValueError, match='graph.unknown_input'):
        snapshot(leaf, operation)


def test_catalog_rejects_unknown_parameter_reference():
    leaf = command(parameters={'factor': ParameterContract(int)})
    operation = OperationDefinition('operation.test.invalid', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        body=GraphBody((Call('copy', leaf.id, {'value': InputRef('value')}, {'factor': ParameterRef('typo')}),),
            {'value': OutputRef('copy')}))
    with pytest.raises(ValueError, match='graph.unknown_parameter'):
        snapshot(leaf, operation)


def test_explicit_call_parameter_typo_is_not_silently_dropped():
    leaf = command()
    operation = OperationDefinition('operation.test.invalid', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        body=GraphBody((Call('copy', leaf.id, {'value': InputRef('value')}, {'typo': 1}),), {'value': OutputRef('copy')}))
    with pytest.raises(ValueError, match='parameter.unknown'):
        snapshot(leaf, operation)


def hidden_call(definition, values, parameters, record, catalog):
    return replace(definition, body=GraphBody((Call('hidden', 'command.test.echo', {'value': 1}),),
        {'value': OutputRef('hidden')}))


def hidden_port(definition, values, parameters, record, catalog):
    return replace(definition, outputs={**definition.outputs, 'hidden': NUMBER},
        body=GraphBody((), {'value': 1, 'hidden': 2}))


@pytest.mark.parametrize('recipe,code', [('hidden_call', 'recipe.undeclared_call'), ('hidden_port', 'recipe.undeclared_port')])
def test_recipe_cannot_expand_its_declared_envelope(recipe, code):
    leaf = command()
    operation = OperationDefinition('operation.test.recipe', outputs={'value': NUMBER},
        recipe=MethodRef(__name__ + ':' + recipe), recipe_bounds={'graph_nodes': 2})
    with pytest.raises(ValueError, match=code):
        prepare(operation.id, snapshot=snapshot(leaf, operation), build_identity='test')


def test_closure_separates_direct_transitive_and_system_errors():
    leaf = command(direct_errors=(ErrorRef('parameter.maximum'),), effects=frozenset({'artifact.write'}),
        required_providers=frozenset({'store'}), resources={'cpu': 1, 'io': 2})
    operation = OperationDefinition('operation.test.wrapper', inputs={'value': NUMBER}, outputs={'value': NUMBER},
        direct_errors=(ErrorRef('parameter.minimum'),),
        body=GraphBody((Call('copy', leaf.id, {'value': InputRef('value')}),), {'value': OutputRef('copy')}))
    selected = snapshot(leaf, operation)
    contract = selected.contract_for(operation.id)
    assert contract.direct_calls == (leaf.id,) and contract.possible_calls == (leaf.id,)
    assert contract.effects == {'artifact.write'} and contract.required_providers == {'store'}
    assert contract.per_task_resources == {'cpu': 1, 'io': 2}
    assert ErrorRef('parameter.minimum') in contract.diagnostic_contract.direct_errors
    assert ErrorRef('parameter.maximum') in contract.diagnostic_contract.transitive_errors
    assert contract.diagnostic_contract.system_errors
    with pytest.raises(TypeError):
        selected.contracts['new'] = contract


def test_source_binding_preserves_every_existing_restriction():
    original = SourceRequirement(frozenset({'s'}), '2026', family_ids=frozenset({'f'}),
        source_group_ids=frozenset({'g'}), input_role='original', evidence_ref='evidence',
        qualifications=frozenset({'verified'}), allow_additional_sources=False)
    binding = SourceRequirement(frozenset({'s', 'other'}), attribution='asserted', require_evidence=False)
    result = _combine(original, binding)
    assert result == original and original.accepts_declaration(result)
    with pytest.raises(ValueError, match='binding.conflicting_source'):
        _combine(original, replace(binding, family_ids=frozenset({'other'})))
    with pytest.raises(ValueError, match='binding.conflicting_source'):
        _combine(original, replace(binding, qualifications=frozenset({'asserted'})))
    with pytest.raises(ValueError, match='binding.conflicting_evidence'):
        _combine(original, replace(binding, evidence_ref='different'))


def test_source_relation_exceptions_cannot_weaken_an_existing_bound_port():
    original = SourceRequirement(frozenset({'s'}))
    bound = SourceRequirement(frozenset({'s'}), declared_relations=(('feed', 'asset', 's'),))
    assert _combine(original, bound).declared_relations == ()
    assert _combine(None, bound) is bound


def test_unbounded_potential_recipe_cycle_is_rejected():
    operation = OperationDefinition('operation.test.recursive', possible_calls=frozenset({'operation.test.recursive'}),
        recipe=MethodRef(__name__ + ':hidden_port'), recipe_bounds={'graph_nodes': 2})
    with pytest.raises(ValueError, match='recipe.unbounded_recursion'):
        snapshot(operation)


def test_conditional_recipe_ports_are_discoverable_before_preparation():
    catalog = standard_action_catalog()
    assert {'reference', 'product'} <= catalog.get('scenario.analysis.prepare').outputs.keys()
    assert {'delivery_receipt'} <= catalog.get('operation.product.retain').outputs.keys()
    assert {'material', 'listing', 'report'} <= catalog.get('operation.source.check').outputs.keys()
    assert {'reference', 'named_destination'} <= catalog.get('operation.product.retain').inputs.keys()
