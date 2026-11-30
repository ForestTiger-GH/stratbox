"""Reusable semantic work observes only the qualification carried by its key."""
from dataclasses import replace
from types import MappingProxyType

import pytest

from plan_helpers import authored_plan
from stratbox.actions.catalog.diagnostics import diagnostic_contract
from stratbox.actions.model import LogicalOutputPolicy, MethodRef, PortContract, ReuseContract
from stratbox.actions.plan.models import BoundCommand, CommandTask, PreparedPlan, ValueRef
from stratbox.core.execution.acceptance.index import AcceptedSnapshot
from stratbox.core.execution.service import ExecutionService
from stratbox.core.runtime.capabilities import CapabilityRequirement, ProviderBinding
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import make_validation_certificate
from stratbox.shared.errors.catalog import standard_error_catalog


def record(identifier):
    return MappingProxyType({'id': identifier, 'origin': ('run', 'scope', identifier, 'value'),
        'value_identity': fingerprint(7), 'produced_by': 'command.fixture.producer',
        'authority': 'none', 'basis': ('sealed-input-basis',),
        'source_uses': (), 'source_use_ids': (), 'trusted_source_uses': (), 'trusted_source_use_ids': (),
        'certificate_ids': (), 'validation_certificates': (), 'trusted_validation_certificates': (),
        'certificate_dependencies': (), 'components': MappingProxyType({}),
        'fact': MappingProxyType({'assessment': Assessment(qualifications=frozenset({'fixture'}))})})


def snapshot(*records):
    return AcceptedSnapshot(MappingProxyType({'value': records}),
        MappingProxyType({'value': frozenset({fingerprint(7)})}), frozenset({'value'}))


def test_work_basis_preserves_single_vs_multiple_selected_use_ambiguity():
    first, second = record('first'), record('second')
    one, another, multiple = snapshot(first), snapshot(second), snapshot(first, second)
    assert one.single('value', fingerprint(7)) is first
    assert multiple.single('value', fingerprint(7)) is None
    assert one.work_basis() == another.work_basis()
    assert one.work_basis() != multiple.work_basis()


def produce(inputs, settings, context):
    return {'value': 7, 'assessment': Assessment(qualifications=frozenset({'fixture'}))}


def observe_view(inputs, settings, context):
    accepted = context.accepted_input('value')
    return {'value': {'keys': tuple(sorted(accepted)), 'producer': accepted['produced_by'],
        'authority': accepted['authority'], 'basis': accepted['basis']}}


@pytest.mark.parametrize('mode', ('shared', 'nonshared', 'effectful'))
def test_real_command_context_exposes_keyed_view_only_for_reusable_work(mode):
    producer = BoundCommand('command.fixture.producer', MethodRef(__name__ + ':produce'), {}, {},
        {'value': PortContract('integer', int), 'assessment': PortContract('assessment', Assessment)},
        reuse=ReuseContract(shareable=False))
    consumer = BoundCommand('command.fixture.observe_view', MethodRef(__name__ + ':observe_view'), {},
        {'value': PortContract('integer', int)}, {'value': PortContract('view')},
        reuse=ReuseContract(shareable=mode != 'nonshared'),
        effects=frozenset({'fixture.write'}) if mode == 'effectful' else frozenset())
    tasks = (CommandTask('producer', producer, {}),
        CommandTask('consumer', consumer, {'value': ValueRef('producer')}, deps=('producer',)))
    plan = authored_plan(PreparedPlan('qualification.views', tasks, (),
        {'value': ValueRef('consumer')}, 'qualification.views', 'test'))
    with ExecutionService() as service, service.run(plan) as result:
        assert result.outcome == 'succeeded', result.diagnostic_codes
        observed = result.output('value')
        keys = set(observed['keys'])
        assert observed['producer'] == producer.id and observed['authority'] == 'none'
        assert observed['basis']
        if mode == 'shared':
            assert keys == {'value_identity', 'produced_by', 'authority', 'basis', 'source_uses',
                'source_use_ids', 'trusted_source_uses', 'trusted_source_use_ids', 'certificate_ids',
                'trusted_validation_certificates', 'validation_certificates', 'certificate_dependencies'}
        else:
            assert {'id', 'origin', 'fact', 'components'} <= keys


def verify_source(inputs, settings, context):
    return {'value': context.verify_source_use(inputs['use'])}


@pytest.mark.parametrize('readiness,expected', (
    ('ready', True), ('degraded', True), ('unavailable', False), ('not_configured', False),
))
def test_ambient_proof_binding_uses_only_a_ready_selected_provider(readiness, expected):
    class State:
        def __init__(self):
            self.calls = []
        def has_source_use(self, identity):
            self.calls.append(identity)
            return True
    state = State()
    binding = ProviderBinding('fixture.source-state', CapabilityRequirement('source_state'),
        readiness, state, scope_id='fixture.proofs')
    use = SourceUse(SourceCoordinate('fixture.source'), qualification='verified')
    command = BoundCommand('command.fixture.verify_bound_source', MethodRef(__name__ + ':verify_source'), {},
        {'use': PortContract('source_use', SourceUse)}, {'value': PortContract('flag', bool)})
    plan = authored_plan(PreparedPlan('qualification.bound-proof',
        (CommandTask('verify', command, {'use': use}),), (), {'value': ValueRef('verify')},
        'qualification.bound-proof', 'test'))
    with ExecutionService(providers={'source_state': binding}) as service, service.run(plan) as result:
        assert result.outcome == 'succeeded', result.diagnostic_codes
        assert result.output('value') is expected
    assert state.calls == ([fingerprint(use)] if expected else [])


def preserve_dataset(inputs, settings, context):
    return {'value': inputs['dataset']}


@pytest.mark.parametrize('readiness,expected', (
    ('ready', True), ('degraded', True), ('unavailable', False), ('not_configured', False),
))
def test_acceptance_uses_the_same_available_bound_certificate_provider(readiness, expected):
    class State:
        def __init__(self):
            self.calls = []
        def has_validation_certificate(self, identity):
            self.calls.append(identity)
            return True
    state = State()
    binding = ProviderBinding('fixture.source-state', CapabilityRequirement('source_state'),
        readiness, state, scope_id='fixture.proofs')
    dataset = SourceDataset('fixture', ())
    certificate = make_validation_certificate(dataset, rule_id='fixture.rule',
        method_identity='fixture.validator', build_identity='fixture.build')
    dataset = replace(dataset, validation_certificates=(certificate,))
    command = BoundCommand('command.fixture.inherited_certificate',
        MethodRef(__name__ + ':preserve_dataset'), {}, {'dataset': PortContract('dataset', SourceDataset)},
        {'value': PortContract('dataset', SourceDataset)},
        logical_output=LogicalOutputPolicy(authority='validation'))
    command = replace(command,
        diagnostic_contract=diagnostic_contract(command, standard_error_catalog(), direct_errors=()))
    plan = authored_plan(PreparedPlan('qualification.bound-certificate',
        (CommandTask('validate', command, {'dataset': dataset}),), (), {'value': ValueRef('validate')},
        'qualification.bound-certificate', 'test'))
    with ExecutionService(providers={'source_state': binding}) as service, service.run(plan) as result:
        assert result.outcome == ('succeeded' if expected else 'failed'), result.diagnostic_codes
        if expected:
            assert result.output('value').validation_certificates == (certificate,)
        else:
            assert 'validation.certificate_authority_or_binding_required' in result.diagnostic_codes
        assert 'diagnostic.contract_violation' not in result.diagnostic_codes
    assert bool(state.calls) is expected
    assert all(identity == fingerprint(certificate) for identity in state.calls)
