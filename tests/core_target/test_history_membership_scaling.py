"""Large history validation preserves proofs without quadratic eligibility sets."""
import builtins
from dataclasses import replace

import pytest

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import RevisionPolicy, resolve_revisions
from stratbox.shared.data.history import membership as membership_module


def history(count):
    dataset = SourceDataset('fixture.history', tuple({'subject': str(index),
        'metric': 'balance', 'period': '2026-01', 'value': index} for index in range(count)),
        {'unit': 'count'}, issue_id='2026-01', assessment=Assessment('complete'))
    return resolve_revisions((dataset,), RevisionPolicy())[0].history_membership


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
