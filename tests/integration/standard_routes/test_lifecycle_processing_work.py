"""Finite selective work uses the standard compiler and one ordinary executor."""
from datetime import datetime, timezone
from decimal import Decimal
from dataclasses import replace
import pytest
from stratbox.sdk import StrategyBox
from stratbox.shared.data.processing import (ProcessingAssessment, ProcessingDecision,
    ProcessingRequirement, ProcessingGoal, ProcessingBasis, ProcessingPolicy,
    SourceStateKey, StateProjectionCheckpoint, SourceStatePage)
from stratbox.shared.errors import StratboxValueError

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)
KEY = SourceStateKey('test')
CHECKPOINT = StateProjectionCheckpoint('stream', 0)


def test_two_selective_decisions_compile_and_execute_one_finite_graph():
    decisions = tuple(ProcessingDecision(KEY, 'representation', 'retain', ('representation_missing',),
        action_id='command.value.encode') for _ in range(2))
    assessment = ProcessingAssessment('goal', NOW, decisions, CHECKPOINT)
    with StrategyBox() as box:
        plan = box.prepare_processing(assessment, {
            0: {'inputs': {'value': {'amount': Decimal('1.01')}}, 'result_port': 'representation'},
            1: {'inputs': {'value': {'amount': Decimal('2.02')}}, 'result_port': 'representation'},
        })
        assert any(scope.action_id == 'operation.processing.apply' for scope in plan.scopes)
        result = box.run(plan)
        assert result.outcome == 'succeeded', result.diagnostics
        values = result.output('results')
        assert len(values) == 2
        for value, amount in zip(values, (Decimal('1.01'), Decimal('2.02'))):
            decoded = box.invoke('command.value.decode', inputs={'representation': value})
            assert decoded.outcome == 'succeeded', decoded.diagnostics
            assert decoded.output('value') == {'amount': amount}


def test_fulfilled_source_decision_binds_its_exact_body_to_a_consumer():
    from stratbox.actions.model.references import CanonicalValueRef

    with StrategyBox() as box:
        body = {'amount': Decimal('1.01')}
        with box.invoke('command.value.encode', inputs={'value': body}) as encoded:
            assert encoded.outcome == 'succeeded', encoded.diagnostics
            reference = encoded.accepted_use('representation')
            cut = box.evidence.knowledge_cut()
            assessment = ProcessingAssessment('goal', NOW, (
                ProcessingDecision(KEY, 'representation', 'reuse', ('exact source',),
                    entrance=reference, accepted_use=reference, status='fulfilled'),
                ProcessingDecision(KEY, 'original', 'decode', ('explicit interpretation',),
                    action_id='command.value.decode'),
            ), cut)
            plan = box.prepare_processing(assessment, {1: {
                'decision_inputs': {'representation': 0}, 'result_port': 'value',
            }})
            assert plan.tasks[0].inputs['representation'] == CanonicalValueRef(reference)
            with box.run(plan) as result:
                assert result.outcome == 'succeeded', result.diagnostics
                assert result.output('results') == (reference, body)
                accepted = tuple(record for fact in box.session.journal.read(run_id=result.run_id)
                    if fact.kind == 'acceptance.committed' for record in box.session.evidence.acceptance_records(fact))
                decoded, = (record for record in accepted
                    if record.get('producer_action_id') == 'command.value.decode'
                    and not record.get('forwarded'))
                use, = tuple(item for item in decoded['basis_uses'] if item.kind == 'data')
                assert use.accepted_use == reference and use.role == 'representation'


def test_unresolved_processing_does_not_compile_a_mutation():
    decision = ProcessingDecision(KEY, 'delivery', 'reconcile', ('uncertain_effect',), status='blocked')
    assessment = ProcessingAssessment('goal', NOW, (decision,), CHECKPOINT)
    with StrategyBox() as box:
        with pytest.raises(StratboxValueError, match='processing.policy_conflict'):
            box.prepare_processing(assessment, {0: {'inputs': {}}})


def test_source_calendar_and_expectations_are_catalog_only():
    with StrategyBox() as box:
        calendar = box.sources.calendar('cbr.project_finance.escrow')
        expectation = box.sources.expectations('cbr.project_finance.escrow',
            date_from=NOW.date().replace(day=1), date_to=NOW.date(), evaluated_at=NOW)
        assert calendar.identity == expectation.rule_identity
        assert box._session is None
        assert expectation.closed is False


def test_default_pinned_goal_does_not_claim_historical_validity_from_empty_evidence():
    from stratbox.core.processing.assessment import assess_processing
    goal = ProcessingGoal(KEY, (ProcessingRequirement('observations', 'basis'),))
    state = SourceStatePage((KEY,), CHECKPOINT)
    result = assess_processing(goal, None, state, ProcessingBasis(), ProcessingPolicy(), evaluation_time=NOW)
    assert result.no_work is False
    assert result.decisions[0].status == 'blocked'


def test_assessed_mixed_issues_reuse_a_and_fetch_only_missing_b_in_one_plan(tmp_path):
    from stratbox.sdk.profile import LocalProfile
    from stratbox.core.network.contracts import HttpResponse
    from stratbox.shared.data.materials.acquisition import RequestSpec
    from stratbox.shared.data.codecs.identity import fingerprint

    class HTTP:
        calls = 0
        def exchange(self, *args, **kwargs):
            self.calls += 1
            return HttpResponse(200, args[0].url.rsplit('/', 1)[-1].encode(), {}, datetime.now(timezone.utc), 'https://publisher.example')

    http = HTTP()
    requests = {issue: RequestSpec('https://publisher.example/' + issue,
        source_id='mixed', metadata={'issue_id': issue, 'asset_id': 'main'}) for issue in ('A', 'B')}
    with LocalProfile(tmp_path / 'state', artifact_root=tmp_path / 'files', providers={'http': http}) as profile:
        box = profile.box
        first = box.invoke('command.material.fetch', inputs={'request': requests['A']})
        assert first.outcome == 'succeeded', first.diagnostics
        saved = box.invoke('command.artifact.commit', inputs={'material': first.output('material'), 'destination': 'originals'})
        assert saved.outcome == 'succeeded', saved.diagnostics
        box.state.advance()
        state = box.state.read(('mixed',), view='history')
        raw_a = next(value for value in state.results if value.stage == 'raw')
        assert raw_a.persistent
        desired_b = fingerprint(box.processing_basis('command.material.fetch', inputs={'request': requests['B']}))
        goal = ProcessingGoal(SourceStateKey('mixed'), (
            ProcessingRequirement('raw', raw_a.basis_identity, persistent=False, currentness='not_required',
                output_name='material', source_key=SourceStateKey('mixed', 'A', 'main')),
            ProcessingRequirement('raw', desired_b, persistent=False, currentness='not_required',
                output_name='material', source_key=SourceStateKey('mixed', 'B', 'main'),
                allowed_actions=('command.material.fetch',)),
        ))
        assessed = box.assess_processing(goal, state=state, evaluation_time=datetime.now(timezone.utc))
        assert assessed.outcome == 'succeeded', assessed.diagnostics
        assessment = assessed.output('assessment')
        assert [decision.action for decision in assessment.decisions] == ['reuse', 'acquire']
        assert assessment.decisions[0].accepted_use == first.accepted_use('material')
        plan = box.prepare_processing(assessment, {1: {'inputs': {'request': requests['B']}, 'result_port': 'material'}})
        result = box.run(plan)
        assert result.outcome == 'succeeded', result.diagnostics
        assert http.calls == 2
        assert result.output('results')[0] == first.accepted_use('material')
        assert result.output('results')[1].data == b'B'


@pytest.mark.parametrize('format', ('csv', 'json', 'jsonl'))
def test_generic_rendering_is_stable_across_canonical_mapping_replay(format):
    from stratbox.shared.data.products import View
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.codecs.canonical import canonical_tree
    from stratbox.shared.data.codecs.portable import restore_tree
    view = View(SourceDataset('example', ({'z': Decimal('1.01'), 'a': 'first'},)))
    replayed = restore_tree(canonical_tree(view))
    with StrategyBox() as left_box, StrategyBox() as right_box:
        left = left_box.invoke('command.product.render', inputs={'view': view}, parameters={'format': format})
        right = right_box.invoke('command.product.render', inputs={'view': replayed}, parameters={'format': format})
        assert left.outcome == right.outcome == 'succeeded'
        assert left.output('product').data == right.output('product').data
        if format == 'csv':
            assert left.output('product').data.splitlines()[0] == b'a,z'


def test_processing_preflight_knows_session_owned_evidence_provider_without_startup():
    with StrategyBox() as box:
        report = box.preflight('command.processing.assess', inputs={
            'goal': ProcessingGoal(KEY, (ProcessingRequirement('raw', 'basis', currentness='not_required'),)),
            'state': SourceStatePage((KEY,), CHECKPOINT), 'evaluation_time': NOW})
        providers = [check for check in report.checks if check.phase == 'provider']
        assert providers and all(check.status != 'blocked' for check in providers)
        assert box._session is None
