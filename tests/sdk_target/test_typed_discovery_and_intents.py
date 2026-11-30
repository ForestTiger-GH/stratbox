"""Machine consumers use bounded public schemas and the same sealed goal path."""
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (
    Call, CommandDefinition, GraphBody, MethodRef, OperationDefinition,
    OutputRef, ParameterContract, PortContract,
)
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.execution.service import ExecutionService
from stratbox.sdk import StrategyBox
from stratbox.sdk.machine import invoke, project
from stratbox.shared.errors import ErrorRef


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def command(**changes):
    return CommandDefinition('command.test.machine',
        inputs={'value': PortContract('integer', int, alternatives={'whole_number'})},
        outputs={'value': PortContract('integer', int)},
        method=MethodRef(__name__ + ':echo'), **changes)


def client(*definitions):
    return StrategyBox(catalog=ActionCatalog({item.id: item for item in definitions}),
        domains=DomainCatalog({}), build_identity='machine-contract-test')


def test_action_description_is_complete_without_handlers_or_sensitive_options():
    definition = command(parameters={
        'size': ParameterContract(int, default=2, minimum=1, maximum=10),
        'credential': ParameterContract(str, default='PRIVATE-OPTION',
            choices=('PRIVATE-OPTION', 'OTHER-PRIVATE-OPTION'), sensitivity='secret'),
    }, direct_errors=(ErrorRef('parameter.type_mismatch'),))
    with client(definition) as box:
        view = box.describe(definition.id)
        assert view['inputs']['value']['value_types'] == ['integer']
        assert view['inputs']['value']['alternatives'] == ['whole_number']
        assert view['parameters']['size']['default'] == 2
        assert view['parameters']['size']['minimum'] == 1
        assert view['parameters']['credential']['has_default']
        assert view['parameters']['credential']['has_choices']
        assert 'default' not in view['parameters']['credential']
        assert 'choices' not in view['parameters']['credential']
        assert view['direct_errors']['entries'] == ['parameter.type_mismatch']
        assert 'PRIVATE-OPTION' not in repr(view) and definition.method.locator not in repr(view)
        assert 'method_reference' not in repr(view)


def test_compact_contract_identity_preserves_paged_diagnostic_descriptions():
    definition = command(direct_errors=(ErrorRef('http.forbidden'), ErrorRef('http.timeout')))
    operation = OperationDefinition('operation.test.diagnostic_description',
        outputs={'value': PortContract('integer', int)}, direct_errors=(ErrorRef('graph.cycle'),),
        body=GraphBody((Call('one', definition.id, {'value': 1}),), {'value': OutputRef('one', 'value')}))
    with client(definition, operation) as box:
        contract = box.snapshot.contract_for(operation.id).diagnostic_contract
        assert contract.fingerprint
        first, second = (box.describe(operation.id, offset=offset, limit=1) for offset in (0, 1))
        assert first['direct_errors']['entries'] == ['graph.cycle']
        transitive = tuple(ref.code for ref in contract.transitive_errors)
        assert {'http.forbidden', 'http.timeout'} <= set(transitive)
        assert first['contract']['transitive_errors']['entries'] == [transitive[0]]
        assert second['contract']['transitive_errors']['entries'] == [transitive[1]]
        assert first['contract']['transitive_errors']['total'] == len(transitive)
        for offset, page in enumerate((first, second)):
            system = page['contract']['system_errors']
            assert system['entries'] == [contract.system_errors[offset].code]
            assert system['total'] == len(contract.system_errors)
            assert system['truncated'] and system['next_offset'] == offset + 1
        assert box._session is None


def test_plan_details_and_error_metadata_offer_explicit_pages():
    definition = command()
    operation = OperationDefinition('operation.test.machine',
        outputs={'value': PortContract('integer', int)},
        body=GraphBody(tuple(Call('item' + str(index), definition.id, {'value': index})
            for index in range(3)), {'value': OutputRef('item2', 'value')},
            required_completions=('item0', 'item1', 'item2')))
    with client(definition, operation) as box:
        plan = box.prepare(operation.id)
        first = box.describe_plan(plan, limit=1)
        assert first['intent_id'] and first['catalog_identity']
        assert first['tasks']['total'] == 3 and first['tasks']['truncated']
        assert first['tasks']['next_offset'] == 1
        last = box.describe_plan(plan, offset=2, limit=1)
        assert last['tasks']['entries'][0]['task_id'] == 'root/item2'
        assert last['tasks']['next_offset'] is None and not last['tasks']['truncated']
        errors = box.discover_errors(query='parameter.', limit=1)
        assert errors.total > 1 and errors.next_offset == 1
        assert 'parameter.' in ' '.join(errors.entries[0][key]
            for key in ('code', 'title', 'description')).casefold()
        assert box.describe_error(errors.entries[0]['code']) == errors.entries[0]


def test_machine_invocation_and_preflight_preserve_typed_diagnostic_occurrences():
    definition = command(parameters={'size': ParameterContract(int, default=1)})
    with client(definition) as box:
        report = box.preflight(definition.id, inputs={'value': 7}, parameters={'size': 'PRIVATE-VALUE'})
        assert report.status == 'blocked' and box._session is None
        check = report.checks[0]
        occurrence = report.diagnostic(check.diagnostic_id)
        assert occurrence.code == 'parameter.type_mismatch'
        assert occurrence.location.stage == 'preparation'
        assert occurrence.location.action_id == definition.id
        assert 'PRIVATE-VALUE' not in repr(project(report, max_items=1000))
        with invoke(box, {'action_id': definition.id, 'inputs': {'value': 7}}) as result:
            assert result.outcome == 'succeeded' and result.output() == 7
            admitted = next(fact for fact in box.session.journal.read(run_id=result.run_id)
                if fact.kind == 'run.admitted')
            assert admitted.data['intent_id'] and admitted.data['binding_id']


def test_foreign_catalog_plan_is_rejected_before_session_creation_and_runtime_admission():
    definition = command()
    foreign = replace(definition, summary='A distinct immutable declaration.')
    with client(definition) as source, client(foreign) as recipient:
        plan = source.prepare(definition.id, inputs={'value': 7})
        with pytest.raises(ValueError, match='plan.catalog_mismatch'):
            recipient.run(plan)
        assert recipient._session is None
        report = recipient.preflight(plan)
        assert report.status == 'blocked' and report.diagnostics[-1].code == 'plan.catalog_mismatch'
        with ExecutionService(build_identity=source.build_identity,
                catalog_identity=recipient.snapshot.identity) as service:
            with pytest.raises(ExecutionFailure, match='plan.catalog_mismatch'):
                service.submit(plan)
            assert not service._coordinator._runs and not service.journal.read()


def test_inline_overlay_plan_remains_admitted_after_base_session_has_started():
    definition = command()
    inline = replace(definition, id='command.test.inline')
    with client(definition) as box:
        with box.invoke(definition.id, inputs={'value': 1}) as first:
            assert first.output() == 1
        plan = box.prepare(inline, inputs={'value': 2})
        assert plan.catalog_identity != box.snapshot.identity
        with box.run(plan) as second:
            assert second.output() == 2


def test_generic_projection_reports_large_text_truncation_explicitly():
    assert project('x' * 100, max_text=8) == {'text': 'xxxxxxxx', 'truncated': 'text', 'length': 100}


@pytest.mark.parametrize('arguments', (
    {'inputs': []}, {'parameters': []}, {'inputs': {'': 7}}, {'parameters': {'': 7}},
    {'constraints': False}, {'constraints': {'unknown': True}}, {'target': {}}, {'target': ''},
))
def test_invalid_falsy_request_shapes_never_become_omitted_arguments(arguments):
    definition = command()
    with client(definition) as box:
        with pytest.raises((TypeError, ValueError)):
            box.intent(definition.id, **arguments)
        assert box._session is None


def test_action_details_have_a_real_continuation_for_parameters_and_error_refs():
    codes = ('parameter.type_mismatch', 'parameter.choice', 'parameter.minimum')
    definition = command(parameters={f'option{index}': ParameterContract(int, default=index)
        for index in range(3)}, direct_errors=tuple(ErrorRef(code) for code in codes))
    with client(definition) as box:
        first = box.describe(definition.id, limit=1)
        second = box.describe(definition.id, offset=first['detail_page']['next_offset'], limit=1)
        third = box.describe(definition.id, offset=2, limit=1)
        assert tuple(first['parameters']) == ('option0',)
        assert tuple(second['parameters']) == ('option1',)
        assert tuple(third['parameters']) == ('option2',)
        assert first['detail_page']['counts']['parameters'] == 3
        assert tuple(code for page in (first, second, third) for code in page['direct_errors']['entries']) == tuple(sorted(codes))
