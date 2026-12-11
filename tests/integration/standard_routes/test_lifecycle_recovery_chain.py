"""Replay a qualified input, control decision, coverage and delivery together."""
from stratbox.actions.model import (
    Call, CommandDefinition, Condition, ControlInput, FulfillmentRule, GraphBody,
    InputRef, MethodRef, OperationDefinition, OutputRef, PortContract,
)
from stratbox.core.recovery import restore_recovery_package
from stratbox.core.recovery.verification import validate_recovery_package
from stratbox.sdk import LocalProfile
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import CoverageObservation, ExpectationSet, member_key
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.qualifications import QualificationRequirement
from tests.integration.standard_routes.test_lifecycle_science import SCOPE, TARGET, scientific_domain, source


def report(inputs, settings, context):
    row = inputs['dataset'].rows[-1]
    data = str(row['value']).encode('ascii')
    return {'material': Material(data), 'witness': inputs['observed']}


def _route(requirement):
    inputs = {
        'dataset': PortContract('dataset', SourceDataset, qualification_requirements=(requirement,)),
        'expected': PortContract('expectation', ExpectationSet),
        'observed': PortContract('observation', CoverageObservation),
    }
    command = CommandDefinition('command.fixture.recovery-report',
        inputs=inputs, outputs={'material': PortContract('material', Material),
            'witness': PortContract('observation', CoverageObservation)},
        method=MethodRef(__name__ + ':report'),
        fulfillment=(FulfillmentRule('selection', 'accepted', 'expected', 'witness',
            'require_complete', ('material',)),))
    operation = OperationDefinition('operation.fixture.recovery-report', inputs=inputs,
        outputs={'receipt': PortContract('receipt')},
        body=GraphBody((
            Call('report', command.id, {name: InputRef(name) for name in inputs},
                condition=Condition(ControlInput(InputRef('dataset'), path='source_id',
                    qualifications=(requirement,)), equals=TARGET)),
            Call('deliver', 'command.artifact.materialize',
                {'material': OutputRef('report', 'material'), 'destination': 'verified/report.txt'}),
        ), {'receipt': OutputRef('deliver', 'receipt')}))
    return command, operation


def test_recovery_replays_exact_qualified_use_fulfillment_and_delivery(tmp_path):
    package, files = tmp_path / 'package', tmp_path / 'files'
    requirement = QualificationRequirement('valid_observations', SCOPE)
    command, operation = _route(requirement)
    member = member_key('issue', 'report', '2026-02-01')
    expectation = ExpectationSet('report', 'fixture revision', (member,), closed=True)
    with LocalProfile(tmp_path / 'original', artifact_root=files) as profile:
        box = profile.box
        snapshot = box.overlay(command, operation, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                snapshot=snapshot) as validated:
            assert validated.outcome == 'succeeded', validated.diagnostics
            dataset_ref = validated.accepted_use('dataset')
        original_claims = box.evidence.qualifications(dataset_ref).claims
        assert any(requirement.matches(claim) for claim in original_claims)
        packaged = profile.export_recovery(package)
        assert validate_recovery_package(package) == packaged
        with box.invoke(operation.id, inputs={'dataset': box.evidence.bind(dataset_ref),
                'expected': expectation, 'observed': CoverageObservation((member,), True)},
                snapshot=snapshot) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            run_id = result.run_id
            receipt = result.output('receipt')
            receipt_ref = result.accepted_use('receipt')
            assessment = result.fulfillment()
        fulfillment, = assessment.records
        assert fulfillment.status == 'complete'
        control, = (fact for fact in profile.journal.read(run_id=run_id)
            if fact.kind == 'graph.control_decided')
        assert control.data['outcome'] == 'true'
        assert control.data['sources'][0]['accepted_use_ref'] == dataset_ref
        accepted = tuple(record for fact in profile.journal.read(run_id=run_id)
            if fact.kind == 'acceptance.committed' for record in box.session.evidence.acceptance_records(fact))
        material, = (record for record in accepted
            if record.get('producer_action_id') == command.id and record['output_name'] == 'material')
        exact_use, = tuple(use for use in material['basis_uses'] if use.kind == 'data')
        assert exact_use.accepted_use == dataset_ref and exact_use.role == 'dataset'
        expected_tail = profile.journal.checkpoint().tail
        assert control.sequence > packaged['owners']['journal']['checkpoint']['tail']
        physical = profile.providers['filestore']
        original_hash = physical.inspect_file('verified/report.txt').identity

    restored = restore_recovery_package(package, tmp_path / 'restored', providers={'filestore': physical})
    store, state = restored['store'], restored['providers']['source_state']
    try:
        stream_id = dataset_ref.stream_id
        assert store.journal.checkpoint().tail == state.checkpoint(stream_id).applied_through == expected_tail
        assert store.evidence.qualifications(dataset_ref).claims == original_claims
        assert store.evidence.accepted_record(material['accepted_use_ref'])['basis_uses'] == material['basis_uses']
        reconstructed = store.evidence.fulfillment(run_id)
        assert reconstructed.records == assessment.records
        assert reconstructed.publication_refs == assessment.publication_refs
        receipt_record = store.evidence.accepted_record(receipt_ref)
        assert receipt_record['accepted_use_ref'] == receipt_ref
        assert receipt.effect_id in receipt_record['effect_ids']
        assert restored['providers']['effect_state'].get(receipt.effect_id) == receipt
        assert physical.inspect_file('verified/report.txt').identity == original_hash
        assert control in store.journal.read(run_id=run_id)
    finally:
        state.close()
        store.close()
