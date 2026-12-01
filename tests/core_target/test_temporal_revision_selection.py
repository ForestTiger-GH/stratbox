"""Historical vintage selection preserves distinct publication and known cuts."""
from dataclasses import replace
from datetime import date, datetime, timezone

import pytest

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import (
    PublicationRevision, RevisionChronology, RevisionPolicy, RevisionRule, bind_publication_revision, resolve_revisions,
)
from stratbox.shared.data.lifecycle import KnowledgeCut
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def revision(value, name, order, known_sequence, *, published=date(2026, 1, 10), observed=NOW):
    dataset = SourceDataset('source', ({'period': '2026-01', 'metric': 'stock', 'value': value},),
        issue_id='2026-01-01', assessment=Assessment('complete'))
    chronology = RevisionChronology('publisher.revision.rule', 'exact.revision.proof.' + name,
        published, observed, KnowledgeCut('stream', known_sequence, 0), order)
    return bind_publication_revision(dataset, PublicationRevision('source', dataset.issue_id, name,
        occurrence_id=name, chronology=chronology))


def test_late_acquisition_of_old_revision_does_not_make_it_latest():
    old = revision(1, 'old', 1, 20, observed=datetime(2026, 11, 1, tzinfo=timezone.utc))
    new = revision(2, 'new', 2, 10, observed=datetime(2026, 10, 1, tzinfo=timezone.utc))
    result, decisions = resolve_revisions((new, old), RevisionPolicy(mode='latest_qualified'))
    assert result.rows[0]['value'] == 2 and decisions[0].rule == 'latest'
    assert len(result.history_membership.candidates) == 2
    assert restore_tree(canonical_tree(result)) == result


def test_equal_values_do_not_erase_the_latest_qualified_revision_choice():
    old, new = revision(1, 'old', 1, 5), revision(1, 'new', 2, 15)
    result, decisions = resolve_revisions((old, new), RevisionPolicy(mode='latest_qualified'))
    assert len(decisions[0].selected_candidates) == 1 and len(decisions[0].alternative_candidates) == 1
    member_ids = {item.member_id for item in result.history_membership.candidates
        if item.identity in decisions[0].selected_candidates}
    assert {item.revision.revision_id for item in result.history_membership.members if item.identity in member_ids} == {'new'}


def test_known_cut_uses_canonical_sequence_and_requires_retained_history():
    old, new = revision(1, 'old', 1, 5), revision(2, 'new', 2, 15)
    policy = RevisionPolicy(mode='as_known_at', knowledge_cut=KnowledgeCut('stream', 10, 0), knowledge_history_closed=True)
    result, _ = resolve_revisions((old, new), policy)
    assert result.rows[0]['value'] == 1
    with pytest.raises(ValueError, match='knowledge_cut_mismatch'):
        resolve_revisions((old, new), replace(policy, knowledge_cut=KnowledgeCut('other', 10, 0)))
    with pytest.raises(ValueError, match='knowledge_history_incomplete'):
        replace(policy, knowledge_history_closed=False)
    with pytest.raises(ValueError, match='knowledge_history_incomplete'):
        replace(policy, knowledge_cut=KnowledgeCut('stream', 10, 0, retained_floor=1))


def test_date_only_publication_cannot_establish_intraday_vintage():
    old, new = revision(1, 'old', 1, 5, published=date(2026, 1, 10)), revision(2, 'new', 2, 15, published=date(2026, 2, 10))
    result, _ = resolve_revisions((old, new), RevisionPolicy(mode='as_published_at', publication_cutoff=date(2026, 1, 31)))
    assert result.rows[0]['value'] == 1
    with pytest.raises(ValueError, match='publication_precision_insufficient'):
        resolve_revisions((old, new), RevisionPolicy(mode='as_published_at',
            publication_cutoff=datetime(2026, 1, 10, 12, tzinfo=timezone.utc)))


def test_pinned_occurrence_and_unknown_revision_order_remain_explicit():
    old, new = revision(1, 'old', 1, 5), revision(2, 'new', 2, 15)
    old_id = old.history_membership.members[0].revision.identity
    result, _ = resolve_revisions((old, new), RevisionPolicy(mode='pinned_exact', pinned_revisions=(old_id,)))
    assert result.rows[0]['value'] == 1
    unqualified = SourceDataset('source', ({'period': '2026-01', 'value': 1},), issue_id='issue')
    with pytest.raises(ValueError, match='revision_chronology_required'):
        resolve_revisions((unqualified,), RevisionPolicy(mode='latest_qualified'))


def test_whole_issue_revision_cannot_fill_new_edition_gaps_with_old_values():
    rule = RevisionRule('whole.issue.rule', 'source', scope='issue', ordering='explicit',
                        status='qualified', evidence_ref='publisher.edition.manifest')
    def edition(name, order, metrics):
        value = SourceDataset('source', tuple({'period': '2026-01', 'metric': metric, 'value': order}
            for metric in metrics), issue_id='issue', assessment=Assessment('complete'))
        chronology = RevisionChronology(rule.identity, 'manifest.' + name, known_at=KnowledgeCut('stream', order, 0), order=order)
        return bind_publication_revision(value, PublicationRevision('source', 'issue', name, chronology=chronology))
    old, new = edition('old', 1, ('A', 'B')), edition('new', 2, ('A',))
    result, _ = resolve_revisions((old, new), RevisionPolicy(mode='latest_qualified', rule=rule))
    assert tuple(row['metric'] for row in result.rows) == ('A',)
    assert result.history_membership.missing_coordinates and not result.assessment.complete
    # Asset-scoped selection has a separate, explicitly chosen meaning.
    result, _ = resolve_revisions((old, new), RevisionPolicy(mode='latest_qualified'))
    assert {row['metric'] for row in result.rows} == {'A', 'B'}
