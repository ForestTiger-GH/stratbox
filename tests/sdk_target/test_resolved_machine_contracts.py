"""Public metadata separates potential, selected, prepared and observed contracts."""
import json
from dataclasses import replace

import pytest

from stratbox.actions.catalog import ActionCatalog, DomainCatalog
from stratbox.actions.model import (
    AccessRequirement, Applicability, Call, CommandDefinition, CommandSpec, DispatchCall, DomainSpec, GraphBody, MapCall,
    MethodRef, OperationDefinition, OutputRef, ParameterContract, PortContract,
    PublicationSpec, SeriesSpec, SourceBindingPolicy,
)
from stratbox.sdk import LocalProfile, StrategyBox, format_result
from stratbox.sdk.machine import plan_view, project
from stratbox.shared.errors import ContextField, ErrorCategory, ErrorDefinition, ErrorRef, StratboxValueError


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def rejected_recipe(definition, values, parameters, record, catalog):
    raise StratboxValueError('custom.preparation', context={'reason': 'selected_rule'})


def command(**changes):
    values = dict(id='command.test.public', inputs={'value': PortContract('integer', int)},
        outputs={'value': PortContract('integer', int)}, method=MethodRef(__name__ + ':echo'))
    values.update(changes)
    return CommandDefinition(**values)


def client(*definitions, **options):
    return StrategyBox(catalog=ActionCatalog({item.id: item for item in definitions}),
        domains=DomainCatalog({}), build_identity='resolved-public-contracts', **options)


def test_command_access_projection_preserves_requirements_and_pages():
    definition = command(required_providers={'filestore'}, access_requirements=(
        AccessRequirement('filestore', 'scope'), AccessRequirement('filestore', 'read'),
        AccessRequirement('filestore', 'inspect', required=False)))
    operation = OperationDefinition('operation.test.dispatch_access', outputs=definition.outputs,
        body=GraphBody((DispatchCall('choose', 'example.csv', {'file': definition.id},
            input_name='value', output_port='value', selector_kind='acquisition_kind'),),
            {'value': OutputRef('choose')}))
    with client(definition, operation) as box:
        authored = box.describe(definition.id, limit=1)
        assert authored['access_requirements'] == {'entries': [
            {'role': 'filestore', 'operation': 'inspect', 'required': False}],
            'offset': 0, 'total': 3, 'truncated': True, 'next_offset': 1}
        assert authored['detail_page']['counts']['access_requirements'] == 3
        assert 'access_requirements' not in box.describe(operation.id)
        plan = box.prepare(operation.id)
        alternative = box.describe_plan(plan)['tasks']['entries'][0]['alternatives']['entries'][0]
        bound = box.describe_plan(plan, template_identity=alternative['identity'], detail_offset=1, detail_limit=1)
        assert bound['tasks']['entries'][0]['access_requirements'] == box.describe(
            definition.id, offset=1, limit=1)['access_requirements']
        for projection in (box.describe(definition.id, max_bytes=1024),
                           box.describe_plan(plan, template_identity=alternative['identity'], max_bytes=1024)):
            assert len(json.dumps(projection, ensure_ascii=True, separators=(',', ':')).encode()) <= 1024
            assert 'truncated' in repr(projection)
        assert box._session is None


def test_preflight_reports_selected_operations_without_resolving_lazy_roles(monkeypatch):
    from stratbox.core.runtime import activation

    def unexpected_discovery():
        pytest.fail('Operation preflight attempted runtime discovery.')

    monkeypatch.setattr(activation, 'discover_provider_factory', unexpected_discovery)

    class Reader:
        def open_read(self, location):
            pytest.fail('Operation preflight called the file adapter.')

    read = command(required_providers={'filestore'}, access_requirements=(
        AccessRequirement('filestore', 'read'), AccessRequirement('filestore', 'inspect', required=False)))
    enumerate_files = replace(read, id='command.test.enumerate', access_requirements=(
        AccessRequirement('filestore', 'enumerate'),))
    optional_files = replace(enumerate_files, id='command.test.optional_files', required_providers=frozenset(),
        optional_providers={'filestore'})
    mapped = OperationDefinition('operation.test.map_access', outputs={'values': PortContract('result_collection', tuple)},
        body=GraphBody((MapCall('items', enumerate_files.id, (1,), item_input='value', output_port='value',
            max_items=8, window=2),), {'values': OutputRef('items', 'items')}))

    def operations(report):
        return {check.detail: (check.status, check.conditional) for check in report.checks
                if check.phase == 'provider_operation'}

    with client(read) as unopened:
        report = unopened.preflight(read.id, inputs={'value': 1})
        assert operations(report) == {'filestore.inspect': ('deferred', True), 'filestore.read': ('deferred', False)}
        assert report.admissible and unopened._session is None
        session = unopened.session
        deferred = unopened.preflight(read.id, inputs={'value': 1})
        assert operations(deferred) == operations(report)
        assert deferred.admissible and session.provider_read_operations('filestore') is None

    files = Reader()
    with client(read, enumerate_files, optional_files, mapped, providers={'filestore': files}) as box:
        assert box.session.resolve_provider('filestore') is files
        report = box.preflight(read.id, inputs={'value': 1})
        assert report.admissible
        assert operations(report) == {'filestore.inspect': ('deferred', True), 'filestore.read': ('ready', False)}
        report = box.preflight(enumerate_files.id, inputs={'value': 1})
        assert not report.admissible
        assert operations(report) == {'filestore.enumerate': ('blocked', False)}
        check = next(check for check in report.checks if check.phase == 'provider_operation')
        failure = report.diagnostic(check.diagnostic_id)
        assert failure.code == 'provider.capability_missing'
        assert failure.context == {'subject': 'filestore.enumerate', 'phase': 'selection'}
        for report in (box.preflight(optional_files.id, inputs={'value': 1}), box.preflight(mapped.id)):
            assert report.admissible
            assert operations(report) == {'filestore.enumerate': ('deferred', True)}
        limited = box.preflight(read.id, inputs={'value': 1}, max_checks=4)
        assert limited.truncated and limited.truncation_reason == 'checks'
        assert len(limited.checks) == 4


def test_profile_preflight_reads_owned_filestore_operations_without_attaching(tmp_path):
    definition = command(required_providers={'filestore'}, access_requirements=(AccessRequirement('filestore', 'read'),))
    with LocalProfile(tmp_path / 'state', artifact_root=tmp_path / 'files',
            catalog=ActionCatalog({definition.id: definition}), domains=DomainCatalog({})) as profile:
        report = profile.box.preflight(definition.id, inputs={'value': 7})
        check = next(check for check in report.checks if check.phase == 'provider_operation')
        assert report.admissible and check.status == 'ready' and check.detail == 'filestore.read'
        assert profile.box._session is None


@pytest.mark.parametrize('settlement_only', (False, True))
def test_definition_and_prepared_views_preserve_explicit_settlement_capability(settlement_only):
    definition = command(effects={'artifact.write'}, settlement_only=settlement_only)
    with client(definition) as box:
        authored = box.describe(definition.id)
        plan = box.prepare(definition.id, inputs={'value': 7})
        prepared = box.describe_plan(plan)['tasks']['entries'][0]
        assert authored['settlement_only'] is settlement_only
        assert prepared['settlement_only'] is settlement_only
        assert authored['effects']['entries'] == prepared['effects']['entries'] == ['artifact.write']
        assert authored['identity'] != replace(definition, settlement_only=not settlement_only).fingerprint
        assert prepared['execution'] == 'not_observed'
        assert box._session is None


def test_selected_target_view_exposes_specification_rules_without_private_settings():
    definition = command(specification_required=True, method=None)
    error = ErrorDefinition('custom.target', ErrorCategory.SOURCE, 'Target rule failed',
        'The selected source rule rejected the interpretation.', 'custom', {})
    specification = CommandSpec(MethodRef(__name__ + ':echo'), settings={'credential': 'PRIVATE-SETTING'},
        applicability=Applicability(formats={'xlsx'}, source_ids={'custom.series'}),
        parameters={'period': ParameterContract(str, required=True),
            'token': ParameterContract(str, default='PRIVATE-TOKEN', sensitivity='secret')},
        direct_errors=(error.ref,), source_binding=SourceBindingPolicy(identified_inputs={'value'}))
    publication = PublicationSpec('custom.publication', formats={'xlsx'})
    series = SeriesSpec('custom.series', publication, {}, {definition.id: specification})
    domain = DomainSpec('custom', {}, {series.id: series}, errors=(error,))
    with client() as box:
        snapshot = box.overlay(definition, domains=(domain,))
        authored = box.describe(definition.id, snapshot=snapshot)
        selected = box.describe(definition.id, target=series.id, snapshot=snapshot)
        assert 'period' not in authored['parameters']
        assert selected['parameters']['period']['required']
        binding = selected['selected_target']['specializations']['entries'][0]
        assert binding['status'] == 'selected'
        assert binding['direct_errors']['entries'] == [error.code]
        assert binding['inputs']['value']['source']['series_ids'] == ['custom.publication', 'custom.series']
        assert selected['selected_target']['compatibility'] == 'compatible'
        assert 'PRIVATE-' not in repr(selected)
        assert specification.method.locator not in repr(selected)
        assert box.sources.source(series.id, snapshot=snapshot) == series
        assert box.sources.describe(series.id, snapshot=snapshot)['id'] == series.id
        assert box._session is None


def test_composite_resource_view_distinguishes_task_claim_and_dynamic_cardinality():
    definition = command(resources={'cpu': 2, 'memory': 3}, optional_providers={'filestore'},
        access_requirements=(AccessRequirement('filestore', 'read'),))
    operation = OperationDefinition('operation.test.map_public',
        outputs={'values': PortContract('result_collection', tuple)},
        body=GraphBody((MapCall('items', definition.id, (1, 2, 3), item_input='value',
            output_port='value', max_items=8, window=2),), {'values': OutputRef('items', 'items')}))
    with client(definition, operation) as box:
        authored = box.describe(operation.id)
        assert authored['contract']['per_task_resources'] == {'cpu': 2, 'memory': 3}
        assert authored['contract']['total_resource_claim'] is None
        assert authored['contract']['dynamic_bounds']['map_window'] == 2
        plan = box.prepare(operation.id)
        view = box.describe_plan(plan)
        task = view['tasks']['entries'][0]
        assert task['selection'] == 'deferred'
        assert task['dynamic_bounds']['max_items'] == 8
        detail = box.describe_plan(plan, template_identity=task['template_identity'])
        assert detail['root_plan_identity'] == plan.fingerprint
        assert detail['tasks']['entries'][0]['diagnostic_contract']['identity']
        assert detail['scopes']['entries'][0]['diagnostic_contract']['identity']
        assert detail['tasks']['entries'][0]['resources']['cpu'] == 2
        assert detail['tasks']['entries'][0]['access_requirements']['entries'] == [
            {'role': 'filestore', 'operation': 'read', 'required': True}]
        assert detail['trust']['integrity'] == 'verified'
        assert detail['trust']['admission'] == 'pending'
        assert plan_view(plan)['trust']['integrity'] == 'unverified'
        with pytest.raises(ValueError, match='sdk.template_unknown'):
            box.describe_plan(plan, template_identity='foreign-template')


def test_prepared_target_errors_are_discoverable_in_task_and_scope_partitions():
    definition = command(specification_required=True, method=None)
    error = ErrorDefinition('custom.selected_source', ErrorCategory.SOURCE, 'Selected source failed',
        'The immutable source specification rejects this source.', 'custom')
    specification = CommandSpec(MethodRef(__name__ + ':echo'), direct_errors=(error.ref,))
    series = SeriesSpec('custom.series', PublicationSpec('custom.publication'), {}, {definition.id: specification})
    domain = DomainSpec('custom', {}, {series.id: series}, errors=(error,))
    with client() as box:
        selected = box.overlay(definition, domains=(domain,))
        plan = box.prepare(definition.id, inputs={'value': 1}, target=series.id, snapshot=selected)
        view = box.describe_plan(plan)
        for member in (view['tasks']['entries'][0], view['scopes']['entries'][0]):
            assert error.code in member['diagnostic_contract']['direct_errors']['entries']
            assert member['target'] == series.id
        assert view['catalog_identity'] == selected.identity


def test_preparation_failure_uses_selected_custom_catalog_and_remains_renderable():
    error = ErrorDefinition('custom.preparation', ErrorCategory.VALIDATION, 'Selected preparation rule',
        'This selected recipe rejects the request before execution.', 'custom',
        context_schema={'reason': ContextField('reference', required=True)})
    operation = OperationDefinition('operation.test.preparation',
        recipe=MethodRef(__name__ + ':rejected_recipe'), recipe_bounds={'graph_nodes': 4},
        direct_errors=(error.ref,))
    with client() as box:
        overlay = box.overlay(operation, errors=(error,))
        report = box.preflight(operation.id, snapshot=overlay)
        assert report.status == 'blocked'
        occurrence = report.diagnostics[-1]
        assert occurrence.code == error.code
        assert occurrence.safe_message == error.description
        assert occurrence.context == {'reason': 'selected_rule'}
        assert box.describe_diagnostic(report, occurrence.diagnostic_id)['description'] == error.description
        assert 'Selected preparation rule' in format_result(report)
        assert box._session is None


@pytest.mark.parametrize('limit,value,dimension', (
    ('max_checks', 2, 'checks'), ('max_diagnostics', 1, 'diagnostics'), ('max_commands', 1, 'commands'),
))
def test_preflight_capacity_is_explicit_and_cannot_report_incomplete_plan_ready(limit, value, dimension):
    definition = command(required_providers={'missing'})
    operation = OperationDefinition('operation.test.readiness_limits',
        outputs={'value': PortContract('integer', int)},
        body=GraphBody(tuple(Call('part' + str(index), definition.id, {'value': index}) for index in range(4)),
            {'value': OutputRef('part3', 'value')}, required_completions=('part0', 'part1', 'part2', 'part3')))
    with client(definition, operation) as box:
        report = box.preflight(operation.id, resolve_methods=False, **{limit: value})
        assert not report.admissible and report.status == 'blocked'
        assert report.truncated and report.truncation_reason == dimension
        occurrence = report.diagnostics[-1]
        assert occurrence.code == 'readiness.capacity_exhausted'
        assert occurrence.context['dimension'] == dimension
        assert occurrence.context['limit'] == value
        if limit == 'max_checks':
            assert len(report.checks) <= value
        if limit == 'max_diagnostics':
            assert len(report.diagnostics) <= value
        assert box._session is None


def test_nested_details_have_independent_continuations_and_never_expose_inputs():
    definition = command(parameters={f'option_{index}': ParameterContract(str, default='PRIVATE', sensitivity='secret')
        for index in range(6)}, direct_errors=tuple(ErrorRef(code) for code in
            ('http.timeout', 'http.forbidden', 'http.unauthorized')))
    operation = OperationDefinition('operation.test.details', outputs={'value': PortContract('integer', int)},
        body=GraphBody(tuple(Call('part' + str(index), definition.id, {'value': index}) for index in range(3)),
            {'value': OutputRef('part2', 'value')}, required_completions=('part0', 'part1', 'part2')))
    with client(definition, operation) as box:
        plan = box.prepare(operation.id)
        view = box.describe_plan(plan, limit=1, detail_limit=1)
        task = view['tasks']['entries'][0]
        assert len(task['parameters']) == 1 and task['parameter_count'] == 6
        assert task['diagnostic_contract']['direct_errors']['truncated']
        second = box.describe_plan(plan, limit=1, detail_offset=1, detail_limit=1)
        assert tuple(second['tasks']['entries'][0]['parameters']) == ('option_1',)
        assert view['tasks']['next_offset'] == 1
        assert 'PRIVATE' not in repr(view)
        small = box.describe_plan(plan, max_bytes=1024)
        assert len(json.dumps(small, ensure_ascii=True, separators=(',', ':')).encode()) <= 1024
        assert 'truncated' in repr(small)


def test_projection_byte_bound_includes_nested_strings_keys_and_json_escaping():
    value = {'unicode': ['я' * 100 for _ in range(100)], 'tail': 'SECRET-TAIL'}
    bounded = project(value, max_items=10000, max_text=10000, max_bytes=512)
    assert len(json.dumps(bounded, ensure_ascii=True, separators=(',', ':')).encode()) <= 512
    assert 'truncated' in repr(bounded) and 'SECRET-TAIL' not in repr(bounded)
    assert 'truncated' in repr(project({'x' * 10000: 1}, max_bytes=128))


@pytest.mark.parametrize('arguments,dimension', (
    ({'max_bytes': 4096}, 'bytes'), ({'max_text': 8}, 'text'),
))
def test_preflight_text_and_byte_capacity_are_independent(arguments, dimension):
    definition = command()
    operation = OperationDefinition('operation.test.public_budgets',
        outputs={'value': PortContract('integer', int)},
        body=GraphBody(tuple(Call('part' + str(index), definition.id, {'value': index}) for index in range(20)),
            {'value': OutputRef('part19', 'value')}, required_completions=tuple('part' + str(index) for index in range(20))))
    with client(definition, operation) as box:
        report = box.preflight(operation.id, resolve_methods=False, **arguments)
        assert report.status == 'blocked' and report.truncated
        assert report.truncation_reason == dimension
        occurrence = report.diagnostics[-1]
        assert occurrence.context['dimension'] == dimension
        if dimension == 'bytes':
            projected = project(report, max_items=10000)
            assert len(json.dumps(projected, separators=(',', ':')).encode()) <= arguments['max_bytes']


def test_unknown_action_preflight_does_not_disclose_a_locator_as_a_logical_id():
    with client() as box:
        report = box.preflight('https://private.example/api?token=PRIVATE')
        assert report.status == 'blocked'
        assert 'PRIVATE' not in repr(project(report, max_items=1000))
        assert report.action_id.startswith('sha256:')


def test_selected_command_error_pagination_does_not_skip_its_single_binding():
    definition = command(specification_required=True, method=None)
    errors = tuple(ErrorDefinition('custom.page_' + str(index), ErrorCategory.SOURCE,
        'Selected source rule ' + str(index), 'The selected source rule rejected the request.', 'custom')
        for index in range(4))
    specification = CommandSpec(MethodRef(__name__ + ':echo'), direct_errors=tuple(error.ref for error in errors))
    series = SeriesSpec('custom.series', PublicationSpec('custom.publication'), {}, {definition.id: specification})
    domain = DomainSpec('custom', {}, {series.id: series}, errors=errors)
    with client() as box:
        selected = box.overlay(definition, domains=(domain,))
        pages = [box.describe(definition.id, target=series.id, snapshot=selected, offset=index, limit=1)
                 for index in range(4)]
        actual = [page['selected_target']['specializations']['entries'][0]['direct_errors']['entries'][0]
                  for page in pages]
        assert actual == [error.code for error in errors]
        assert pages[0]['detail_page']['counts']['selected_errors'] == 4
