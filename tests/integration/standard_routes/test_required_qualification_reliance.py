"""Direct strict consumers honor scoped revocation independently of planning."""
from datetime import datetime, timezone
from threading import Event, Thread

import pytest

from tests.integration.standard_routes.test_lifecycle_science import TARGET, SCOPE, scientific_domain, source
from stratbox.actions.model import (
    Call, CommandDefinition, Condition, ControlInput, GraphBody, InputRef, MapCall, MethodRef,
    OperationDefinition, OutputRef, PortContract, ReuseContract,
)
from stratbox.sdk import StrategyBox
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.lifecycle import ChangeObservation
from stratbox.shared.data.processing.basis import BasisKey, BasisManifest, BasisUse
from stratbox.shared.data.qualifications import QualificationClaim, QualificationRequirement, QualificationSubject, RuleRef
from stratbox.shared.data.state_evidence import AcceptedUseRef

CALLS = []


def consume_scientific(inputs, settings, context):
    CALLS.append('executed')
    return {'value': len(inputs['dataset'].rows)}


def negative_qualification(journal, claim, outcome):
    key = BasisKey('semantic_rule', claim.rule.rule_id)
    basis = BasisManifest((BasisUse('semantic_rule', key, claim.rule.identity, 'reviewed_rule', claim.scope),))
    proof = journal._backend.objects.put('proof.fixture', {'reason': 'reviewed negative qualification'})
    rule = RuleRef('fixture.negative', 'negative-rule')
    negative = QualificationClaim(claim.kind, QualificationSubject('invalidator', pending_member='data'),
        claim.scope, rule, basis.identity, outcome, proof)
    journal.acceptance.commit_acceptance(commit_id='invalidator', run_id='fixture', records=({
        'accepted_value_id': 'invalidator', 'value_identity': 'invalidator', 'output_name': 'data',
        'producer_action_id': 'command.fixture.invalidate', 'producer_authority': 'validation',
        'basis_manifest': basis, 'basis_complete': True, 'basis_cut': journal.evidence.knowledge_cut(),
        'qualification_claims': (negative,), 'change_receipts': ((key, claim.scope, rule.identity),),
    },))
    evidence = AcceptedUseRef(journal.journal.stream_id, 'invalidator', 'invalidator')
    journal.lifecycle.observe_change(ChangeObservation('negative',
        'qualification_invalidated' if outcome == 'fail' else 'qualification_disputed',
        key, claim.scope, claim.rule.identity, None, evidence, datetime.now(timezone.utc), rule.identity))


def strict_action(*, cached=False):
    return CommandDefinition('command.fixture.strict-consumer',
        inputs={'dataset': PortContract('dataset', SourceDataset,
            qualification_requirements=(QualificationRequirement('valid_observations', SCOPE),))},
        outputs={'value': PortContract('value', int)},
        method=MethodRef(__name__ + ':consume_scientific', work_dependencies=() if cached else None),
        reuse=ReuseContract.deterministic_work(completed=True) if cached else ReuseContract())


def return_value(inputs, settings, context):
    return {'value': inputs['value']}


def row_amount(inputs, settings, context):
    return {'amount': int(inputs['row']['value'])}


def graph_actions(requirement, target):
    scalar = PortContract('value', int)
    leaf = CommandDefinition('command.fixture.graph-reliance', inputs={'value': scalar},
        outputs={'value': scalar}, method=MethodRef(__name__ + ':return_value'))
    gate = Condition(ControlInput(InputRef('dataset'), path='source_id', qualifications=(requirement,)),
        equals=target)
    route = OperationDefinition('operation.fixture.graph-reliance',
        inputs={'dataset': PortContract('dataset', SourceDataset)}, outputs={'value': scalar},
        body=GraphBody((Call('selected', leaf.id, {'value': 19}, condition=gate),),
            {'value': OutputRef('selected')}))
    return leaf, route


def test_graph_reliance_verifies_the_exact_root_before_projecting_and_opening_work(monkeypatch):
    requirement = QualificationRequirement('valid_observations', SCOPE)
    leaf, route = graph_actions(requirement, TARGET)
    with StrategyBox() as box:
        snapshot = box.overlay(leaf, route, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                        snapshot=snapshot) as original:
            assert original.outcome == 'succeeded', original.diagnostic_codes
            reference = original.accepted_use('dataset')
            dataset = original.output('dataset')
        store = box.session.store
        verify = store.evidence.verify_qualification_reliance
        checks = []

        def verify_graph_reliance(obligations, **bounds):
            try:
                cut = verify(obligations, **bounds)
            except Exception:
                checks.append((tuple(obligations), None))
                raise
            checks.append((tuple(obligations), cut))
            return cut

        monkeypatch.setattr(store.evidence, 'verify_qualification_reliance', verify_graph_reliance)

        with box.invoke(route.id, inputs={'dataset': box.evidence.bind(reference)}, snapshot=snapshot,
                        timeout=10) as result:
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assert result.output('value') == 19
            ((obligation,), cut), = checks
            assert obligation[:2] == (reference, requirement)
            fact, = (fact for fact in store.journal.read(run_id=result.run_id)
                if fact.kind == 'graph.control_decided')
            assert fact.data['basis_cut'] is not None and cut.stream_id == store.journal.stream_id

        with box.invoke(route.id, inputs={'dataset': dataset}, snapshot=snapshot, timeout=10) as result:
            assert result.outcome == 'failed', result.diagnostic_codes
            assert 'qualification.authority_required' in result.diagnostic_codes
            assert result.work_accounting.total.counts.producer_handoffs == 0
            assert len(checks) == 1

        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == requirement.kind)
        negative_qualification(store, claim, 'fail')
        with box.invoke(route.id, inputs={'dataset': box.evidence.bind(reference)}, snapshot=snapshot,
                        timeout=10) as result:
            assert result.outcome == 'failed', result.diagnostic_codes
            diagnostics = tuple((item.code, item.location.stage) for item in result.diagnostics)
            assert ('qualification.authority_required', 'admission.graph_control') in diagnostics
            assert result.work_accounting.total.counts.producer_handoffs == 0
            assert len(checks) == 2 and checks[-1][1] is None
            assert not any(fact.kind == 'graph.control_decided' for fact in store.journal.read(run_id=result.run_id))


@pytest.mark.parametrize('authorize_assumption', (True, False))
def test_graph_reliance_enforces_declared_assumptions_for_conditional_qualification(authorize_assumption):
    from tests.integration.standard_routes.test_product_conditional import (
        ASSUMPTION, TARGET as CONDITIONAL_TARGET, SCOPE as CONDITIONAL_SCOPE, conditional_domain,
    )

    requirements = QualificationRequirement('scientific_derivation', CONDITIONAL_SCOPE,
        allowed_outcomes=('conditional',), permitted_assumptions=(ASSUMPTION,) if authorize_assumption else ())
    leaf, route = graph_actions(requirements, CONDITIONAL_TARGET)
    with StrategyBox() as box:
        snapshot = box.overlay(leaf, route, domains=(conditional_domain('conditional', ASSUMPTION),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                        snapshot=snapshot, timeout=10) as validated:
            assert validated.outcome == 'succeeded', validated.diagnostics
            original = validated.accepted_use('dataset')
        with box.invoke('command.calculate.formula', target=CONDITIONAL_TARGET,
                        inputs={'dataset': box.evidence.bind(original)}, snapshot=snapshot, timeout=10) as derived:
            assert derived.outcome == 'succeeded', derived.diagnostics
            reference = derived.accepted_use('dataset')
        with box.invoke(route.id, inputs={'dataset': box.evidence.bind(reference)}, snapshot=snapshot,
                        timeout=10) as result:
            if authorize_assumption:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output('value') == 19
            else:
                assert result.outcome == 'failed' and 'qualification.authority_required' in result.diagnostic_codes
                assert result.work_accounting.total.counts.producer_handoffs == 0


def test_historical_map_passes_the_projected_rows_and_preserves_the_exact_root(monkeypatch):
    scalar = PortContract('amount', int)
    leaf = CommandDefinition('command.fixture.graph-map-row', inputs={'row': PortContract('row')},
        outputs={'amount': scalar}, method=MethodRef(__name__ + ':row_amount'))
    requirement = QualificationRequirement('valid_observations', SCOPE)
    items = ControlInput(InputRef('dataset'), path='rows', qualifications=(requirement,))
    route = OperationDefinition('operation.fixture.graph-map-row',
        inputs={'dataset': PortContract('dataset', SourceDataset)}, outputs={'items': PortContract('items', tuple)},
        body=GraphBody((MapCall('rows', leaf.id, items, item_input='row', output_port='amount', window=1),),
            {'items': OutputRef('rows', 'items')}))
    with StrategyBox() as box:
        snapshot = box.overlay(leaf, route, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                        snapshot=snapshot, timeout=10) as validated:
            assert validated.outcome == 'succeeded', validated.diagnostics
            reference = validated.accepted_use('dataset')
        store = box.session.store
        read = store.evidence.value
        root_reads = []

        def count_body_reads(accepted_use, **bounds):
            if accepted_use == reference:
                root_reads.append(accepted_use)
            return read(accepted_use, **bounds)

        monkeypatch.setattr(store.evidence, 'value', count_body_reads)
        with box.invoke(route.id, inputs={'dataset': box.evidence.bind(reference)}, snapshot=snapshot,
                        timeout=10) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('items') == (100, 110)
            assert root_reads == [reference]
            facts = store.journal.read(run_id=result.run_id)
            receipt, = (fact for fact in facts if fact.kind == 'graph.control_decided')
            assert receipt.data['sources'][0]['accepted_use_ref'] == reference
            assert receipt.data['sources'][0]['path'] == 'rows'
            records = tuple(record for fact in facts if fact.kind == 'acceptance.committed'
                for record in store.evidence.acceptance_records(fact)
                if record.get('producer_action_id') == leaf.id and not record.get('forwarded'))
            assert len(records) == 2
            assert all(record['dependency_uses'] == (reference,) for record in records)
            assert [record['input_bindings'][0]['field_path'] for record in records] == ['rows.0', 'rows.1']


def test_qualified_map_component_binds_the_selected_occurrence_among_equal_results():
    scalar = PortContract('value', int)
    leaf = CommandDefinition('command.fixture.graph-qualified-member', inputs={'value': scalar},
        outputs={'value': scalar}, method=MethodRef(__name__ + ':return_value'))
    requirement = QualificationRequirement('valid_observations', SCOPE)
    selected = ControlInput(OutputRef('members', 'items', '1'), path='source_id', qualifications=(requirement,))
    route = OperationDefinition('operation.fixture.graph-qualified-member', outputs={'value': scalar},
        body=GraphBody((MapCall('members', 'command.observations.validate', (source(), source()),
            item_input='dataset', output_port='dataset', target=TARGET, window=1),
            Call('selected', leaf.id, {'value': 23}, condition=Condition(selected, equals=TARGET))),
            {'value': OutputRef('selected')}))
    with StrategyBox() as box:
        snapshot = box.overlay(leaf, route, domains=(scientific_domain(positive_validator=True),))
        with box.invoke(route.id, snapshot=snapshot, timeout=10) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('value') == 23
            store = box.session.store
            facts = store.journal.read(run_id=result.run_id)
            receipt, = (fact for fact in facts if fact.kind == 'graph.control_decided'
                and fact.data['kind'] == 'condition')
            members = tuple(record['accepted_use_ref'] for fact in facts if fact.kind == 'acceptance.committed'
                for record in store.evidence.acceptance_records(fact)
                if record.get('producer_action_id') == 'command.observations.validate'
                and record.get('output_name') == 'dataset' and not record.get('forwarded'))
            first, second = members
            assert first != second and first.value_identity == second.value_identity
            assert receipt.data['sources'][0]['accepted_use_ref'] == second


def test_graph_reader_releases_an_exact_historical_pin_when_cancellation_wins(monkeypatch):
    leaf, route = graph_actions(QualificationRequirement('valid_observations', SCOPE), TARGET)
    entered, release, cancelled = Event(), Event(), Event()
    with StrategyBox() as box:
        snapshot = box.overlay(leaf, route, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                        snapshot=snapshot, timeout=10) as validated:
            assert validated.outcome == 'succeeded', validated.diagnostics
            reference = validated.accepted_use('dataset')
        store = box.session.store
        initial_pins = dict(store._backend._pins)
        root = box.evidence.accepted(reference)['record_ref']
        verify = store.evidence.verify_qualification_reliance

        def delayed_verify(obligations, **bounds):
            assert any(root in refs for refs in store._backend._pins.values())
            entered.set()
            assert release.wait(10), 'The blocked reader was never released'
            return verify(obligations, **bounds)

        monkeypatch.setattr(store.evidence, 'verify_qualification_reliance', delayed_verify)
        handle = box.submit(route.id, inputs={'dataset': box.evidence.bind(reference)}, snapshot=snapshot,
            timeout=10)

        def cancel():
            assert handle.workload_snapshot().workload.pending == 1
            assert handle.cancel()
            cancelled.set()

        thread = Thread(target=cancel, daemon=True)
        try:
            assert entered.wait(5)
            thread.start()
            assert cancelled.wait(3), 'The canonical reader blocked progress or cancellation'
        finally:
            release.set()
            if thread.ident is not None:
                thread.join(5)
        with handle.result(5) as result:
            assert result.outcome == 'cancelled', result.diagnostic_codes
            assert result.work_accounting.total.counts.producer_handoffs == 0
            kinds = {fact.kind for fact in store.journal.read(run_id=result.run_id)}
            assert not {'graph.control_decided', 'instance.admitted', 'work.started'} & kinds
        assert store._backend._pins == initial_pins
        assert store.usage()['work_reservations'] == 0


@pytest.mark.parametrize('outcome', ('fail', 'conflicted'))
def test_direct_strict_action_rejects_revoked_claim_before_handler(outcome):
    CALLS.clear()
    with StrategyBox() as box:
        snapshot = box.overlay(strict_action(), domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        assert original.outcome == 'succeeded', original.diagnostic_codes
        reference = original.accepted_use('dataset')
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        negative_qualification(box.session.store, claim, outcome)
        result = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert result.outcome == 'failed', result.diagnostic_codes
        assert not CALLS
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert box.evidence.value(reference) == original.output('dataset')


def test_completed_work_cannot_rely_on_a_later_revoked_qualification():
    CALLS.clear()
    with StrategyBox() as box:
        snapshot = box.overlay(strict_action(cached=True), domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        first = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert first.outcome == 'succeeded', first.diagnostic_codes
        assert CALLS == ['executed']
        accepted = box.evidence.accepted(first.accepted_use('value'))
        assert accepted['required_input_qualifications'][0][0] == reference
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        negative_qualification(box.session.store, claim, 'fail')
        second = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert second.outcome == 'failed', second.diagnostic_codes
        assert CALLS == ['executed']
        assert 'qualification.authority_required' in second.diagnostic_codes
        assert not any(second.accepted_uses.values())


def test_strict_consumer_cannot_inherit_qualification_from_equal_replayed_body():
    CALLS.clear()
    command = strict_action()
    with StrategyBox() as box:
        snapshot = box.overlay(command, domains=(scientific_domain(positive_validator=True),))
        with box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()},
                        snapshot=snapshot) as original:
            assert original.outcome == 'succeeded', original.diagnostic_codes
            reference = original.accepted_use('dataset')
        with box.invoke('command.value.encode', inputs={'value': box.evidence.bind(reference)},
                        snapshot=snapshot) as encoded:
            assert encoded.outcome == 'succeeded', encoded.diagnostic_codes
            representation = encoded.accepted_use('representation')
        with box.invoke('command.value.decode', inputs={'representation': box.evidence.bind(representation)},
                        snapshot=snapshot) as decoded:
            assert decoded.outcome == 'succeeded', decoded.diagnostic_codes
            replayed = decoded.accepted_use('value')
        assert replayed != reference and replayed.value_identity == reference.value_identity
        assert not box.evidence.qualifications(replayed).claims

        with box.invoke(command.id, inputs={'dataset': replayed}, snapshot=snapshot) as result:
            assert result.outcome == 'failed', result.diagnostic_codes
            assert any(item.code == 'qualification.authority_required'
                       and item.location.stage == 'admission.input_reliance' for item in result.diagnostics)
            assert not CALLS
            assert result.work_accounting.total.counts.producer_handoffs == 0
        with box.invoke(command.id, inputs={'dataset': reference}, snapshot=snapshot) as result:
            assert result.outcome == 'succeeded', result.diagnostic_codes
            assert CALLS == ['executed']


def test_atomic_commit_rechecks_qualification_after_preparation(monkeypatch):
    CALLS.clear()
    with StrategyBox() as box:
        snapshot = box.overlay(strict_action(), domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        journal = box.session.store
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        commit = journal._backend.commit_acceptance
        raced = []
        def invalidate_before_commit(**kwargs):
            if kwargs.get('command_id') == 'command.fixture.strict-consumer' and not raced:
                raced.append(True)
                assert kwargs['records'][0]['required_input_qualifications'][0][0] == reference
                negative_qualification(journal, claim, 'fail')
            return commit(**kwargs)
        monkeypatch.setattr(journal._backend, 'commit_acceptance', invalidate_before_commit)
        result = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert raced and CALLS == ['executed']
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())
        assert box.evidence.value(reference) == original.output('dataset')
        assert box.evidence.qualifications(reference).claims == (claim,)


def test_standard_scientific_calculation_refuses_revoked_actual_operands():
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        negative_qualification(box.session.store, claim, 'fail')
        result = box.invoke('command.calculate.change', target=TARGET, inputs={'observations': reference}, snapshot=snapshot)
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())


def test_raw_value_encoding_can_inspect_revoked_historical_body():
    from stratbox.actions.model.references import CanonicalValueRef
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        negative_qualification(box.session.store, claim, 'fail')
        result = box.invoke('command.value.encode', inputs={'value': CanonicalValueRef(reference)}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
        assert result.output('value')


def test_scientific_claim_commit_rechecks_inferred_operand_reliance(monkeypatch):
    with StrategyBox() as box:
        snapshot = box.overlay(domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        journal = box.session.store
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        commit = journal._backend.commit_acceptance
        raced = []
        def invalidate_before_commit(**kwargs):
            if kwargs.get('command_id') == 'command.calculate.change' and not raced:
                raced.append(True)
                obligation = kwargs['records'][0]['required_input_qualifications'][0]
                assert obligation[0] == reference and obligation[1].rule == claim.rule
                negative_qualification(journal, claim, 'fail')
            return commit(**kwargs)
        monkeypatch.setattr(journal._backend, 'commit_acceptance', invalidate_before_commit)
        result = box.invoke('command.calculate.change', target=TARGET, inputs={'observations': reference}, snapshot=snapshot)
        assert raced
        assert result.outcome == 'failed', result.diagnostic_codes
        assert 'qualification.authority_required' in result.diagnostic_codes
        assert not any(result.accepted_uses.values())


def test_strict_historical_science_does_not_require_latest_method_identity():
    with StrategyBox() as box:
        snapshot = box.overlay(strict_action(), domains=(scientific_domain(positive_validator=True),))
        original = box.invoke('command.observations.validate', target=TARGET, inputs={'dataset': source()}, snapshot=snapshot)
        reference = original.accepted_use('dataset')
        journal = box.session.store
        claim = next(item for item in box.evidence.qualifications(reference).claims if item.kind == 'valid_observations')
        key = BasisKey('semantic_rule', claim.rule.rule_id)
        changed_basis = BasisManifest((BasisUse('semantic_rule', key, 'new-rule', 'revised_rule', SCOPE),))
        journal.acceptance.commit_acceptance(commit_id='rule-update', run_id='fixture', records=({
            'accepted_value_id': 'rule-update', 'value_identity': 'rule-update', 'output_name': 'data',
            'producer_action_id': 'command.fixture.rule-update', 'producer_authority': 'validation',
            'basis_manifest': changed_basis, 'basis_complete': True, 'basis_cut': journal.evidence.knowledge_cut(),
            'change_receipts': ((key, SCOPE, 'review-rule'),),
        },))
        journal.lifecycle.observe_change(ChangeObservation('rule-update', 'semantic_rule_changed', key,
            SCOPE, claim.rule.identity, 'new-rule', AcceptedUseRef(journal.journal.stream_id, 'rule-update', 'rule-update'),
            datetime.now(timezone.utc), 'review-rule'))
        result = box.invoke('command.fixture.strict-consumer', inputs={'dataset': reference}, snapshot=snapshot)
        assert result.outcome == 'succeeded', result.diagnostic_codes
