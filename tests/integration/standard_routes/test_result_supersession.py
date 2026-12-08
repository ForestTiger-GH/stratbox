"""Exact scientific result successors use the ordinary SDK and canonical action."""
from dataclasses import replace
from datetime import datetime, timezone, date
from decimal import Decimal

import pytest

from stratbox.actions.model import (
    CalculationSpec, CommandDefinition, CommandSpec, DomainSpec, MethodRef, PortContract, ReuseContract,
)
from stratbox.actions.model.binding import LogicalOutputPolicy
from stratbox.actions.model.parameters import ParameterContract
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.source_state import SQLiteSourceState
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset, DerivedDataset
from stratbox.shared.data.history import make_validation_certificate
from stratbox.shared.data.lifecycle import ChangeObservation, ChangeQuery, CurrentnessRequest
from stratbox.shared.data.processing.basis import BasisKey
from stratbox.shared.data.qualifications import RuleDefinition, RuleRef, ScopeRef
from stratbox.shared.errors import StratboxValueError

SOURCE = 'fixture.result.synthetic'
ACTION = 'command.fixture.scientific-result'
OTHER_ACTION = 'command.fixture.other-result'
SCOPE = ScopeRef('source', SOURCE)
GENERATOR = __name__ + ':generate_scientific_result'
METHODS = {
    'change': 'stratbox.core.commands.calculations:calculate_change',
    'ratio': 'stratbox.core.commands.calculations:calculate_ratio',
}


def generate_scientific_result(inputs, settings, context):
    """Validate controlled numeric observations, with no publisher claim."""
    amount = inputs['amount']
    assert amount.is_finite() and 0 <= amount <= 10000
    if inputs.get('operand') is not None:
        amount += inputs['operand'].rows[0]['value'] / Decimal(100)
    changes = dict(inputs.get('changes', {}))
    periods = changes.pop('periods', ('2026-01-01', '2026-02-01'))
    issue = changes.pop('issue_id', '2026-02')
    common = {'metric': 'balance', 'measure_kind': 'stock', 'quantity_kind': 'stock',
        'unit': 'RUB', 'scale': Decimal(1), 'period_kind': 'as_of', 'frequency': 'monthly',
        'basis': 'reported', 'value_basis': 'reported', 'subject_namespace': 'fixture.bank',
        'subject': '100', 'dimensions': {}, 'perimeter': 'individual',
        'definition_identity': 'fixture.balance.v1', 'methodology_identity': 'fixture.measurement.v1',
        'reference_identity': 'fixture.bank100.v1', 'value_status': 'reported', **changes}
    assert common['unit'] in {'RUB', 'USD'} and common['scale'] > 0
    assert common['measure_kind'] == common['quantity_kind'] == 'stock'
    assert all(common[name] for name in ('metric', 'perimeter', 'definition_identity',
        'methodology_identity', 'subject_namespace', 'subject'))
    for period in periods:
        date.fromisoformat(period)
    rows = tuple({**common, 'period': period, 'value': value}
        for period, value in zip(periods, (amount, amount * Decimal('1.10'))))
    assessment = Assessment('unknown' if inputs.get('unknown') else 'complete',
        qualifications={'scientific', 'validated'})
    value = SourceDataset(SOURCE, rows, issue_id=issue, assessment=assessment)
    if inputs.get('certify', True) and not inputs.get('unknown'):
        certificate = make_validation_certificate(value, rule_id='fixture.result.numeric-schema',
            method_identity=context.method_identity, build_identity=context.build_identity)
        value = replace(value, validation_certificates=(certificate,))
    return {inputs.get('output_port', 'dataset'): value}


def _action(identifier=ACTION):
    return CommandDefinition(identifier,
        inputs={'amount': PortContract('decimal', Decimal),
            'changes': PortContract('changes', dict, required=False),
            'operand': PortContract('dataset', SourceDataset, required=False),
            'query': PortContract('query', object, required=False),
            'output_port': PortContract('output_port', str, required=False),
            'certify': PortContract('certify', bool, required=False),
            'unknown': PortContract('unknown', bool, required=False)},
        outputs={name: PortContract('dataset', SourceDataset, required=False) for name in ('dataset', 'other')},
        parameters={'method_mode': ParameterContract(str, default='v1', choices=('v1', 'v2')),
            'source_id': ParameterContract(str)},
        method=MethodRef(GENERATOR), logical_output=LogicalOutputPolicy(authority='validation'),
        qualification_producers=frozenset({'valid_observations'}),
        data_stages={'dataset': 'observations', 'other': 'observations'},
        reuse=ReuseContract(shareable=False, completed=False))


def _domain(version='v1'):
    validation = RuleDefinition(RuleRef('fixture.result.numeric-schema', version),
        'valid_observations', SCOPE, (GENERATOR,), ('value.canonical', 'value.manifest'))
    rules = {validation.ref.rule_id: validation}
    commands = {identifier: CommandSpec(MethodRef(GENERATOR), {}, semantic_rules=(validation.ref,),
        parameters={'method_mode': ParameterContract(str, default='v1', choices=('v1', 'v2')),
            'source_id': ParameterContract(str)})
        for identifier in (ACTION, OTHER_ACTION)}
    for name, method in METHODS.items():
        selected = []
        for kind in ('scientific_derivation', 'calculation_applicability'):
            rule = RuleDefinition(RuleRef('fixture.result.' + name + '.' + kind, 'v1'),
                kind, SCOPE, (method,), ('value.canonical', 'value.manifest'))
            rules[rule.ref.rule_id] = rule
            selected.append(rule.ref)
        commands['command.calculate.' + name] = CommandSpec(MethodRef(method),
            {'semantic_profile': 'scientific'}, semantic_rules=tuple(selected))
    return DomainSpec('fixture.result', {}, {}, calculations={SOURCE: CalculationSpec(SOURCE, commands)}, rules=rules)


def _snapshot(box, version='v1'):
    return box.overlay(_action(), _action(OTHER_ACTION), domains=(_domain(version),))


def _produce(box, snapshot, amount, *, derived=False, identifier=ACTION, parameters=None, **inputs):
    result = box.invoke(identifier, target=SOURCE, snapshot=snapshot,
        inputs={'amount': Decimal(amount), **inputs}, parameters=parameters)
    assert result.outcome == 'succeeded', result.diagnostic_codes
    reference = result.accepted_use(inputs.get('output_port', 'dataset'))
    if derived:
        result = box.invoke('command.calculate.change', target=SOURCE, snapshot=snapshot,
            inputs={'observations': box.evidence.bind(reference)})
        assert result.outcome == 'succeeded', result.diagnostic_codes
        reference = result.accepted_use('dataset')
        assert isinstance(result.output('dataset'), DerivedDataset)
    return result, reference


def _dependent(box, snapshot, reference):
    result = box.invoke('command.calculate.ratio', target=SOURCE, snapshot=snapshot,
        inputs={'numerator': box.evidence.bind(reference), 'denominator': box.evidence.bind(reference)})
    assert result.outcome == 'succeeded', result.diagnostic_codes
    return result, result.accepted_use('dataset')


def _current(box, reference, policy='latest', **budget):
    return box.evidence.currentness(CurrentnessRequest(reference, SCOPE,
        box.evidence.knowledge_cut(), datetime.now(timezone.utc), policy=policy, **budget))


def _commit(box, old, new):
    before = box.evidence.knowledge_cut()
    change = box.evidence.result_supersession(old, new)
    assert box.evidence.result_supersession(old, new) == change
    assert box.evidence.knowledge_cut() == before
    assert change.kind == 'result_superseded' and change.subject_key == BasisKey('data', old.accepted_value_id)
    assert change.previous_evidence == old and change.evidence == change.replacement == new
    result = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
    assert result.outcome == 'succeeded', result.diagnostic_codes
    assert result.output('change').change == change
    assert result.output('receipt').status == 'confirmed'
    page = box.evidence.changes(ChangeQuery(change.subject_key, max_bytes=4*1024**2))
    assert page.complete and any(record.change == change for record in page.records)
    return change, result


@pytest.mark.parametrize('derived', (False, True))
def test_actual_scientific_successor_supersedes_only_the_exact_result(derived):
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        old_result, old = _produce(box, snapshot, 100, derived=derived)
        new_result, new = _produce(box, snapshot, 150, derived=derived)
        dependent_result, dependent = _dependent(box, snapshot, old)
        assert _current(box, old).status == _current(box, new).status == 'current'
        old_body = old_result.output('dataset')
        change, committed = _commit(box, old, new)
        old_state, dependent_state = _current(box, old), _current(box, dependent)
        assert old_state.status == 'superseded' and old_state.successor == new
        assert _current(box, new).status == 'current'
        assert dependent_state.status == 'stale' and dependent_state.successor is None
        assert _current(box, old, 'pinned').status == _current(box, dependent, 'pinned').status == 'historical'
        assert box.evidence.value(old) == old_body
        assert box.evidence.value(new) == new_result.output('dataset')
        retry = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert retry.outcome == 'succeeded' and retry.output('change') == committed.output('change')
        assert dependent_result.output('dataset').rows


def test_equal_bodies_keep_distinct_exact_occurrence_authority():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, new = _produce(box, snapshot, 100)
        assert old != new and old.value_identity == new.value_identity
        _commit(box, old, new)
        assert _current(box, old).status == 'superseded' and _current(box, new).status == 'current'


@pytest.mark.parametrize('changes', (
    {'metric': 'other_balance'}, {'unit': 'USD'}, {'scale': Decimal(1000)},
    {'periods': ('2026-02-01', '2026-03-01')}, {'perimeter': 'consolidated'},
    {'definition_identity': 'fixture.balance.v2'}, {'methodology_identity': 'fixture.measurement.v2'},
    {'reference_identity': 'fixture.bank100.v2'}, {'subject': '200'}, {'dimensions': {'region': '01'}},
    {'issue_id': '2026-03'}, {'reference_identity': None},
))
def test_known_scientific_scope_differences_do_not_establish_a_successor(changes):
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, candidate = _produce(box, snapshot, 150, changes=changes)
        assert box.evidence.qualifications(candidate).claims
        with pytest.raises(StratboxValueError, match='evidence.authority_query_invalid'):
            box.evidence.result_supersession(old, candidate)
        assert _current(box, old).status == 'current'


@pytest.mark.parametrize('variant', ('producer', 'port', 'parameters', 'selection'))
def test_same_numbers_do_not_hide_producer_output_or_intent_changes(variant):
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        options = {'identifier': OTHER_ACTION} if variant == 'producer' else (
            {'output_port': 'other'} if variant == 'port' else (
                {'parameters': {'method_mode': 'v2'}} if variant == 'parameters' else {'query': {'region': '01'}}))
        _, new = _produce(box, snapshot, 150, **options)
        with pytest.raises(StratboxValueError, match='evidence.authority_query_invalid'):
            box.evidence.result_supersession(old, new)


@pytest.mark.parametrize('unknown', (False, True))
def test_science_flags_without_exact_qualified_proof_never_establish_a_successor(unknown):
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        candidate_result, candidate = _produce(box, snapshot, 150, certify=False, unknown=unknown)
        assert not box.evidence.qualifications(candidate).claims
        with pytest.raises(StratboxValueError, match='evidence.authority_query_invalid'):
            box.evidence.result_supersession(old, candidate)
        with pytest.raises(StratboxValueError):
            box.evidence.result_supersession(old, candidate_result.output('dataset'))


def test_foreign_and_self_occurrences_are_refused():
    with StrategyBox() as box, StrategyBox() as foreign:
        _, old = _produce(box, _snapshot(box), 100)
        _, elsewhere = _produce(foreign, _snapshot(foreign), 150)
        for candidate in (old, elsewhere):
            with pytest.raises(StratboxValueError):
                box.evidence.result_supersession(old, candidate)


def test_a_new_result_cannot_depend_on_the_result_it_would_replace():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, candidate = _produce(box, snapshot, 150, operand=box.evidence.bind(old))
        assert old in box.evidence.accepted(candidate)['dependency_uses']
        with pytest.raises(StratboxValueError, match='evidence.authority_query_invalid'):
            box.evidence.result_supersession(old, candidate)


def test_successor_chains_are_bounded_and_cannot_cycle():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        refs = [_produce(box, snapshot, amount)[1] for amount in (100, 150, 200)]
        first_change, _ = _commit(box, refs[0], refs[1])
        _commit(box, refs[1], refs[2])
        states = [_current(box, ref) for ref in refs]
        assert [state.status for state in states] == ['superseded', 'superseded', 'current']
        assert [state.successor for state in states] == [refs[2], refs[2], None]
        limited = _current(box, refs[0], max_scan=1)
        assert limited.status == 'unknown' and not limited.complete
        with pytest.raises(StratboxValueError, match='evidence.authority_query_invalid'):
            box.evidence.result_supersession(refs[2], refs[0])
        cycle = replace(first_change, change_id='fixture.result.cycle',
            subject_key=BasisKey('data', refs[2].accepted_value_id), previous_evidence=refs[2],
            previous_identity=refs[2].value_identity, candidate_identity=refs[0].value_identity,
            evidence=refs[0], replacement=refs[0])
        refused = box.invoke('command.lifecycle.observe_change', inputs={'change': cycle})
        assert refused.outcome in {'failed', 'unknown'} and 'evidence.authority_query_invalid' in refused.diagnostic_codes
        assert not box.evidence.changes(ChangeQuery(cycle.subject_key)).records


def test_competent_successor_forks_are_disputed_without_an_acceptance_order_winner():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        refs = [_produce(box, snapshot, amount)[1] for amount in (100, 150, 200)]
        _, dependent = _dependent(box, snapshot, refs[0])
        _commit(box, refs[0], refs[1])
        _commit(box, refs[0], refs[2])
        states = [_current(box, ref) for ref in refs]
        assert {state.status for state in states} == {'disputed'}
        assert all(state.successor is None for state in states)
        assert _current(box, dependent).status == 'stale'
        assert {_current(box, ref, 'pinned').status for ref in refs} == {'historical'}


def test_later_accepted_stale_result_can_choose_an_earlier_current_successor():
    with StrategyBox() as box:
        first, second = _snapshot(box, 'v1'), _snapshot(box, 'v2')
        _, seed = _produce(box, first, 90)
        _, new = _produce(box, second, 150)
        old_rule = next(use for use in box.evidence.accepted(seed)['basis_uses'] if use.kind == 'semantic_rule')
        new_record = box.evidence.accepted(new)
        new_rule = next(use for use in new_record['basis_uses'] if use.kind == 'semantic_rule')
        receipt = next(item for item in new_record['change_receipts'] if item[:2] == (
            new_rule.subject_key, new_rule.relevant_scope))
        revision = ChangeObservation('fixture.result.rule-revision', 'semantic_rule_changed', new_rule.subject_key,
            SCOPE, old_rule.exact_identity, new_rule.exact_identity, new, datetime.now(timezone.utc), receipt[2])
        revised = box.invoke('command.lifecycle.observe_change', inputs={'change': revision})
        assert revised.outcome == 'succeeded', revised.diagnostic_codes
        _, old = _produce(box, first, 100)
        sequences = {record['accepted_use_ref']: fact.sequence for fact in box.session.journal.read()
            if fact.kind == 'acceptance.committed' for record in box.session.evidence.acceptance_records(fact)}
        assert sequences[old] > sequences[new]
        assert _current(box, old).status == 'stale' and _current(box, new).status == 'current'
        _commit(box, old, new)
        assert _current(box, old).status == 'superseded' and _current(box, new).status == 'current'


def _revoke(box, reference):
    from tests.integration.standard_routes.test_required_qualification_reliance import negative_qualification
    claim = next(claim for claim in box.evidence.qualifications(reference).claims if claim.kind == 'valid_observations')
    negative_qualification(box.session.store, claim, 'fail')


def test_revoked_candidate_cannot_become_a_scientific_successor():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, candidate = _produce(box, snapshot, 150)
        _revoke(box, candidate)
        with pytest.raises(StratboxValueError, match='evidence.authority_query_invalid'):
            box.evidence.result_supersession(old, candidate)
        assert not box.evidence.changes(ChangeQuery(BasisKey('data', old.accepted_value_id))).records


def test_public_commit_rechecks_candidate_qualification_after_builder_read(monkeypatch):
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, candidate = _produce(box, snapshot, 150)
        change = box.evidence.result_supersession(old, candidate)
        observe = box.session.store._backend.observe_change
        raced = []
        def revoke_before_commit(submitted, **kwargs):
            if submitted.kind == 'result_superseded' and not raced:
                raced.append(True)
                _revoke(box, candidate)
            return observe(submitted, **kwargs)
        monkeypatch.setattr(box.session.store._backend, 'observe_change', revoke_before_commit)
        result = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert raced and result.outcome in {'failed', 'unknown'}, result.diagnostic_codes
        assert 'evidence.authority_query_invalid' in result.diagnostic_codes
        assert not box.evidence.changes(ChangeQuery(change.subject_key)).records


def test_lost_acknowledgement_recovers_exact_successor_without_a_second_mutation(monkeypatch):
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, new = _produce(box, snapshot, 150)
        change = box.evidence.result_supersession(old, new)
        observe, calls = box.session.store._backend.observe_change, []
        def lose_committed_reply(submitted, **kwargs):
            calls.append(submitted)
            record = observe(submitted, **kwargs)
            if len(calls) == 1:
                raise OSError('result relation committed; acknowledgement lost')
            return record
        monkeypatch.setattr(box.session.store._backend, 'observe_change', lose_committed_reply)
        first = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert first.outcome == 'unknown', first.diagnostic_codes
        prior, = first.effects.values()
        second = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert second.outcome == 'succeeded', second.diagnostic_codes
        assert second.output('receipt').effect_id == prior.effect_id and second.output('receipt').status == 'confirmed'
        assert second.output('change').change.replacement == new and len(calls) == 1
        page = box.evidence.changes(ChangeQuery(change.subject_key))
        assert page.complete and len(page.records) == 1


def test_supersession_retains_both_scientific_proofs_after_retirement_pruning_and_reopen(tmp_path):
    directory, state_file = tmp_path / 'journal', tmp_path / 'state.sqlite'
    with StateEvidenceStore.open(directory) as journal, SQLiteSourceState(state_file) as state, StrategyBox(
            store=journal, providers={'source_state': state}) as box:
        snapshot = _snapshot(box)
        old_result, old = _produce(box, snapshot, 100)
        new_result, new = _produce(box, snapshot, 150)
        old_body, new_body = old_result.output('dataset'), new_result.output('dataset')
        old_payload = box.evidence.summary(old).value_payload_ref
        new_payload = box.evidence.summary(new).value_payload_ref
        change, committed = _commit(box, old, new)
        for result in (old_result, new_result, committed):
            result.close()
        box.state.advance(max_pages=32)
        assert journal.retire_accepted((old,)) == 1
        assert _current(box, old).status == 'superseded'
        assert _current(box, old, 'pinned').status == 'unknown'
        box.state.advance(max_pages=32)
        tail = journal.evidence.knowledge_cut().sequence
        journal.journal.archive(tail)
        journal.journal.prune(tail)
        journal.collect_objects(limit=10000, max_scan=100000)
        assert box.evidence.proof(old_payload) == old_body
        assert box.evidence.proof(new_payload) == new_body
        journal.validate_integrity()
    with StateEvidenceStore.open(directory) as journal, SQLiteSourceState(state_file) as state, StrategyBox(
            store=journal, providers={'source_state': state}) as box:
        assert _current(box, old).status == 'superseded' and _current(box, new).status == 'current'
        page = box.evidence.changes(ChangeQuery(change.subject_key))
        assert page.complete and len(page.records) == 1 and page.records[0].change.replacement == new
        assert box.evidence.proof(old_payload) == old_body and box.evidence.proof(new_payload) == new_body
        journal.validate_integrity()


def test_a_superseded_scientific_operand_cannot_supply_a_fresh_successor():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, first = _produce(box, snapshot, 100)
        _, current = _produce(box, snapshot, 150)
        _commit(box, first, current)
        _, candidate = _produce(box, snapshot, 200, operand=box.evidence.bind(first))
        assert _current(box, candidate).status == 'stale'
        with pytest.raises(StratboxValueError, match='evidence.authority_query_invalid'):
            box.evidence.result_supersession(current, candidate)


def test_incomplete_successor_proof_budget_never_grants_the_relation():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, new = _produce(box, snapshot, 150)
        cut = box.evidence.knowledge_cut()
        with pytest.raises(StratboxValueError):
            box.evidence.result_supersession(old, new, max_scan=1, max_bytes=1)
        assert box.evidence.knowledge_cut() == cut
        assert not box.evidence.changes(ChangeQuery(BasisKey('data', old.accepted_value_id))).records


@pytest.mark.parametrize('scope', (
    ScopeRef('source', 'fixture.unrelated'), ScopeRef('source', SOURCE, ('unproved-member',)),
))
def test_result_relation_does_not_grant_a_successor_outside_its_proved_scope(scope):
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, new = _produce(box, snapshot, 150)
        _commit(box, old, new)
        assessment = box.evidence.currentness(CurrentnessRequest(old, scope,
            box.evidence.knowledge_cut(), datetime.now(timezone.utc)))
        assert assessment.status == 'unknown' and not assessment.complete and assessment.successor is None


def test_retired_terminal_result_cannot_remain_an_authoritative_successor():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        old_result, old = _produce(box, snapshot, 100)
        new_result, new = _produce(box, snapshot, 150)
        _, committed = _commit(box, old, new)
        for result in (old_result, new_result, committed):
            result.close()
        box.state.advance(max_pages=32)
        assert box.session.store.retire_accepted((new,)) == 1
        assessment = _current(box, old)
        assert assessment.status == 'unknown' and assessment.successor is None
        assert _current(box, old, 'pinned').status == 'historical'


def test_revoked_terminal_result_does_not_revoke_valid_pinned_old_science_or_keep_a_successor():
    with StrategyBox() as box:
        _, old = _produce(box, _snapshot(box, 'v1'), 100)
        _, new = _produce(box, _snapshot(box, 'v2'), 150)
        _commit(box, old, new)
        _revoke(box, new)
        assert _current(box, new).status == 'invalidated'
        assessment = _current(box, old)
        assert assessment.status in {'unknown', 'invalidated', 'disputed'} and assessment.successor is None
        assert _current(box, old, 'pinned').status == 'historical'


def test_duplicate_exact_relation_edges_do_not_create_a_competing_successor():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        _, old = _produce(box, snapshot, 100)
        _, new = _produce(box, snapshot, 150)
        change, _ = _commit(box, old, new)
        duplicate = replace(change, change_id='fixture.result.duplicate-edge')
        result = box.invoke('command.lifecycle.observe_change', inputs={'change': duplicate})
        assert result.outcome == 'succeeded', result.diagnostic_codes
        assessment = _current(box, old)
        assert assessment.status == 'superseded' and assessment.successor == new
        assert _current(box, new).status == 'current'
        assert len(box.evidence.changes(ChangeQuery(change.subject_key)).records) == 2


def test_independent_results_can_share_one_qualified_terminal_successor_without_a_fork():
    with StrategyBox() as box:
        snapshot = _snapshot(box)
        refs = [_produce(box, snapshot, amount)[1] for amount in (100, 150, 200)]
        _commit(box, refs[0], refs[2])
        _commit(box, refs[1], refs[2])
        for old in refs[:2]:
            assessment = _current(box, old)
            assert assessment.status == 'superseded' and assessment.successor == refs[2]
        assert _current(box, refs[2]).status == 'current'


def test_fresh_successor_resolves_a_known_stale_branch_and_allows_explicit_convergence():
    with StrategyBox() as box:
        first, second = _snapshot(box, 'v1'), _snapshot(box, 'v2')
        _, old = _produce(box, first, 100)
        _, stale_branch = _produce(box, first, 150)
        _commit(box, old, stale_branch)
        _, fresh = _produce(box, second, 200)
        old_rule = next(use for use in box.evidence.accepted(old)['basis_uses'] if use.kind == 'semantic_rule')
        record = box.evidence.accepted(fresh)
        new_rule = next(use for use in record['basis_uses'] if use.kind == 'semantic_rule')
        receipt = next(item for item in record['change_receipts'] if item[:2] == (
            new_rule.subject_key, new_rule.relevant_scope))
        change = ChangeObservation('fixture.result.fresh-rule', 'semantic_rule_changed', new_rule.subject_key,
            SCOPE, old_rule.exact_identity, new_rule.exact_identity, fresh, datetime.now(timezone.utc), receipt[2])
        advanced = box.invoke('command.lifecycle.observe_change', inputs={'change': change})
        assert advanced.outcome == 'succeeded', advanced.diagnostic_codes
        assert _current(box, stale_branch).status == 'stale' and _current(box, fresh).status == 'current'
        _commit(box, old, fresh)
        selected = _current(box, old)
        assert selected.status == 'superseded' and selected.successor == fresh
        assert _current(box, fresh).status == 'current'
        assert _current(box, stale_branch).status == 'stale'
        _commit(box, stale_branch, fresh)
        for reference in (old, stale_branch):
            assessment = _current(box, reference)
            assert assessment.status == 'superseded' and assessment.successor == fresh
        assert _current(box, fresh).status == 'current'


@pytest.mark.parametrize('with_successor', (False, True))
def test_currentness_codec_roundtrips_present_and_absent_exact_successors(with_successor):
    from stratbox.shared.data.codecs.canonical import canonical_tree
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.codecs.portable import restore_tree
    from stratbox.shared.data.lifecycle import CurrentnessAssessment, KnowledgeCut
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    old = AcceptedUseRef('fixture.codec', 'old', fingerprint('old'))
    new = AcceptedUseRef('fixture.codec', 'new', fingerprint('new'))
    value = CurrentnessAssessment(old, 'superseded' if with_successor else 'historical',
        KnowledgeCut(old.stream_id, 2, 0), datetime.now(timezone.utc), SCOPE,
        'latest' if with_successor else 'pinned', complete=True, successor=new if with_successor else None)
    restored = restore_tree(canonical_tree(value))
    assert restored == value and restored.successor == (new if with_successor else None)
    assert canonical_tree(restored) == canonical_tree(value)
