"""Large history validation preserves proofs without quadratic eligibility sets."""
import builtins
from dataclasses import replace

import pytest

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.coverage import SelectedScopeCoverage
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import RevisionPolicy, resolve_revisions
from stratbox.shared.data.history import ledger as ledger_module
from stratbox.shared.data.history import membership as membership_module
from stratbox.shared.data.history import policy as policy_module


def _dataset(count):
    return SourceDataset('fixture.history', tuple({'subject': str(index),
        'metric': 'balance', 'period': '2026-01', 'value': index} for index in range(count)),
        {'unit': 'count'}, issue_id='2026-01', assessment=Assessment('complete'))


def history(count):
    return resolve_revisions((_dataset(count),), RevisionPolicy())[0].history_membership


@pytest.mark.parametrize('count', (8, 128))
def test_constructor_builds_one_full_eligibility_set_and_keeps_exact_proofs(monkeypatch, count):
    original = history(count)
    eligible, traversals = original.eligible_candidates, []
    def counted(values=()):
        if values is eligible:
            traversals.append(len(values))
        return builtins.set(values)
    monkeypatch.setattr(membership_module, 'set', counted, raising=False)
    rebuilt = replace(original)
    assert traversals == [count]
    assert rebuilt == original and fingerprint(rebuilt) == fingerprint(original)
    assert rebuilt.revisions == original.revisions
    assert restore_tree(canonical_tree(rebuilt)) == original


def test_reused_eligibility_index_still_refuses_selected_ineligible_candidate():
    original = history(8)
    with pytest.raises(ValueError, match='history.selected_candidate_ineligible'):
        replace(original, eligible_candidates=original.eligible_candidates[1:])


@pytest.mark.parametrize('count', (8, 128))
def test_policy_is_fingerprinted_once_and_expected_membership_scanned_once(monkeypatch, count):
    policy = RevisionPolicy(expected_issues=('2026-01', *(f'expected-{index}' for index in range(24))))
    identity = policy.identity
    policy_hashes, expectation_scans = [], []
    original = membership_module.HistoryMembership.missing_expectations.fget

    def counted_fingerprint(value):
        if value is policy:
            policy_hashes.append(value)
        return fingerprint(value)

    def counted_expectations(membership):
        expectation_scans.append(membership.policy_identity)
        return original(membership)

    monkeypatch.setattr(policy_module, 'fingerprint', counted_fingerprint)
    monkeypatch.setattr(membership_module.HistoryMembership, 'missing_expectations', property(counted_expectations))
    result, decisions = resolve_revisions((_dataset(count),), policy)
    assert policy_hashes == [policy] and expectation_scans == [identity]
    assert len(decisions) == count and {decision.policy_identity for decision in decisions} == {identity}
    assert result.history_membership.policy_identity == identity
    assert not result.assessment.complete and len(result.rows) == count


def test_selected_membership_builds_one_coordinate_index(monkeypatch):
    membership = history(128)
    observed = membership.active_scope
    scope = SelectedScopeCoverage('parent', 'selector', (*observed, 'absent'), observed,
                                  ('absent',), Assessment('complete'))
    traversals = []

    def counted_set(values=()):
        if values == observed:
            traversals.append(len(values))
        return builtins.set(values)

    monkeypatch.setattr(ledger_module, 'set', counted_set, raising=False)
    assessment = ledger_module._assess_history(replace(membership, selection_coverage=scope),
                                                qualification='fixture')
    assert traversals == [len(observed)]
    assert assessment.coverage == scope
