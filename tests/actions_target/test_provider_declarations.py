"""Required and conditional provider dependencies have separate admission phases."""
import pytest

from stratbox.actions.catalog import ActionCatalog, standard_action_catalog
from stratbox.actions.model import AccessRequirement, CommandDefinition, PortContract, MethodRef, ParameterContract
from stratbox.actions.plan.models import BoundCommand
from stratbox.actions.preparation import prepare
from stratbox.core.execution.service import ExecutionService

CALLS=[]


def dependency(inputs,settings,context):
    CALLS.append('entered')
    if context.parameters.get('use',False): context.provider('fixture_backend')
    return {'value':3}


def command(*,required=(),optional=(),use=False):
    return CommandDefinition('command.test.dependency',outputs={'value':PortContract('integer',int)},
        method=MethodRef(__name__+':dependency'),parameters={'use':ParameterContract(type(use), default=use)},
        required_providers=frozenset(required),optional_providers=frozenset(optional))


def run(definition,providers=None):
    with ExecutionService(providers=providers) as service:
        return service.run(prepare(definition.id,catalog=ActionCatalog({definition.id:definition})),timeout=3)


def test_undeclared_provider_is_rejected_even_when_host_supplies_it():
    CALLS.clear()
    result=run(command(use=True),{'fixture_backend':object()})
    assert result.outcome=='failed'
    assert any('undeclared' in item for item in result.diagnostic_codes)


def test_optional_provider_is_looked_up_only_when_method_requests_it():
    CALLS.clear()
    assert run(command(optional=('fixture_backend',))).outcome=='succeeded'
    missing=run(command(optional=('fixture_backend',),use=True))
    assert missing.outcome=='failed' and any('missing' in item for item in missing.diagnostic_codes)
    assert run(command(optional=('fixture_backend',),use=True),{'fixture_backend':object()}).outcome=='succeeded'


def test_required_provider_missing_prevents_handler_admission():
    CALLS.clear()
    from stratbox.shared.errors.failures import ExecutionFailure
    with pytest.raises(ExecutionFailure, match='provider.missing'):
        run(command(required=('fixture_backend',)))
    assert not CALLS


@pytest.mark.parametrize('definition', (CommandDefinition, BoundCommand))
def test_operation_declarations_are_detached_and_canonical(definition):
    source = [AccessRequirement('filestore', 'scope'),
              AccessRequirement('filestore', 'read', required=False)]
    arguments = ({'settings': None, 'inputs': {}, 'outputs': {}}
                 if definition is BoundCommand else {})
    record = definition('command.test.dependency', method=MethodRef(__name__ + ':dependency'),
                        optional_providers={'filestore'}, access_requirements=source, **arguments)
    source.reverse()
    assert record.access_requirements == tuple(source)
    source.clear()
    assert len(record.access_requirements) == 2


@pytest.mark.parametrize('role,operation,required,subject', (
    ('other', 'read', True, 'other'),
    ('filestore', 'walk', True, 'walk'),
    ('filestore', 'read', 1, 'read'),
    ('filestore', None, True, 'operation'),
))
def test_invalid_operation_descriptor_is_rejected(role, operation, required, subject):
    with pytest.raises(ValueError, match='definition.invalid_access_requirements') as failure:
        AccessRequirement(role, operation, required=required)
    assert failure.value.context['subject'] == subject


@pytest.mark.parametrize('definition', (CommandDefinition, BoundCommand))
def test_role_and_operation_pair_are_checked_on_both_models(definition):
    read = AccessRequirement('filestore', 'read')
    arguments = ({'settings': None, 'inputs': {}, 'outputs': {}}
                 if definition is BoundCommand else {})
    method = MethodRef(__name__ + ':dependency')
    with pytest.raises(ValueError, match='definition.invalid_access_requirements'):
        definition('command.test.dependency', method=method, access_requirements=(read,), **arguments)
    with pytest.raises(ValueError, match='definition.invalid_access_requirements'):
        definition('command.test.dependency', method=method, optional_providers={'filestore'},
                   access_requirements=(read, AccessRequirement('filestore', 'read', required=False)), **arguments)
    declared_role = definition('command.test.dependency', method=method,
                               required_providers={'filestore'}, **arguments)
    assert declared_role.access_requirements == ()


def test_standard_filestore_roles_have_their_exact_operation_contracts():
    catalog = standard_action_catalog()
    required_role = {
        'material.read': ('read scope', 'inspect'),
        'material.list': ('enumerate', 'stat'),
        'material.receive': ('read scope', ''),
        'material.maintenance_apply': ('scope inspect', 'read stat validate_destination observe_transition'),
        'artifact.commit': ('read scope', ''),
        'artifact.materialize': ('read scope', 'validate_destination inspect observe_transition'),
        'artifact.reconcile': ('scope', 'read stat observe_transition'),
        'release.materialize_manifest': ('read scope', 'validate_destination inspect observe_transition'),
        'delivery.prepare': ('', 'scope validate_destination validate_layout'),
        'delivery.apply': ('', 'read scope validate_destination validate_layout inspect observe_transition'),
        'delivery.reconcile': ('', 'read scope observe_transition'),
        'delivery.aggregate': ('', 'read scope validate_destination validate_layout'),
        'regional_mart.admit_inputs': ('read scope', ''),
        'regional_mart.assemble': ('read scope', ''),
    }
    optional_role = {
        'material.inspect', 'material.fetch', 'archive.inspect', 'archive.pack', 'archive.unpack',
        'csv.decode', 'dbf.decode', 'dbf.export_csv', 'document.convert', 'document.decode',
        'json.decode', 'value.decode', 'workbook.decode', 'rosstat.population.encode',
    }
    commands = {entry.id.removeprefix('command.'): entry for entry in catalog.list(kind='command')}
    assert {name for name, entry in commands.items() if 'filestore' in entry.required_providers} == required_role.keys()
    assert {name for name, entry in commands.items() if 'filestore' in entry.optional_providers} == optional_role
    for name in optional_role:
        bound_input = 'retained' if name == 'material.fetch' else None
        assert tuple(item for item in commands[name].access_requirements if item.role == 'filestore') == (
            AccessRequirement('filestore', 'read', input_name=bound_input),
            AccessRequirement('filestore', 'scope', input_name=bound_input))
    for name, (required, optional) in required_role.items():
        declarations = tuple(item for item in commands[name].access_requirements if item.role == 'filestore')
        assert {item.operation for item in declarations if item.required} == set(required.split())
        assert {item.operation for item in declarations if not item.required} == set(optional.split())
    assert commands['product.bind'].required_providers == frozenset({'products'})
