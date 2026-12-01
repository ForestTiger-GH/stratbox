"""Set semantics shared by issue, archive, coordinate and operand coverage."""
from dataclasses import replace

import pytest

from stratbox.shared.data.expectations import (
    AlternativeGroup, ExpectationSet, MemberKey, evaluate_coverage, member_key,
)
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree


def key(value):
    return member_key('coordinate', 'scope', value)


def test_positive_observation_does_not_close_unknown_universe_or_missing_pages():
    expectation = ExpectationSet('scope', 'independent.rule', (key('a'), key('b')), closed=True)
    unknown = evaluate_coverage(expectation, (key('a'),), observation_closed=False)
    assert unknown.status == 'unknown' and unknown.counts.missing == 0 and unknown.counts.not_observed == 1
    assert unknown.not_observed_examples == (key('b'),)
    partial = evaluate_coverage(expectation, (key('a'),), observation_closed=True)
    assert partial.status == 'partial' and partial.counts.missing == 1
    assert evaluate_coverage(replace(expectation, closed=False), expectation.required,
        observation_closed=True).status == 'unknown'
    assert restore_tree(canonical_tree(partial)) == partial


def test_required_optional_and_format_alternatives_have_independent_obligations():
    required, optional = key('main'), key('notes')
    variants = AlternativeGroup('file.format', (key('xlsx'), key('dbf')))
    expectation = ExpectationSet('scope', 'archive.rule', (required,), (optional,), (variants,), True)
    assert evaluate_coverage(expectation, (required, key('dbf')), observation_closed=True).status == 'complete'
    result = evaluate_coverage(expectation, (required,), observation_closed=True)
    assert result.status == 'partial' and result.counts.unsatisfied_groups == 1
    result = evaluate_coverage(expectation, (required, key('xlsx'), key('dbf'), key('extra')), observation_closed=True)
    assert result.counts.required == 1 and result.counts.unexpected == 1 and result.status == 'partial'


def test_duplicate_coordinates_conflict_and_equal_coalescing_is_explicit():
    expectation = ExpectationSet('scope', 'rule', (key('a'),), closed=True)
    result = evaluate_coverage(expectation, (key('a'), key('a')), observation_closed=True)
    assert result.status == 'conflicted' and result.counts.conflicted == 1
    assert evaluate_coverage(expectation, (key('a'), key('a')), observation_closed=True,
        duplicate_policy='coalesce').status == 'complete'


def test_coordinate_encoding_cannot_collide_by_separator_concatenation():
    first = MemberKey('asset', 'scope', (('issue_id', 'a|b'), ('asset_id', 'c')))
    second = MemberKey('asset', 'scope', (('issue_id', 'a'), ('asset_id', 'b|c')))
    assert first.identity != second.identity
    assert first == MemberKey('asset', 'scope', tuple(reversed(first.coordinate)))


def test_empty_complete_requires_both_independent_closures():
    expectation = ExpectationSet('scope', 'explicit.no_work', closed=True)
    assert evaluate_coverage(expectation, (), observation_closed=True).status == 'complete'
    assert evaluate_coverage(expectation, ()).status == 'unknown'
    assert evaluate_coverage(replace(expectation, closed=False), (), observation_closed=True).status == 'unknown'


def test_large_membership_has_exact_counts_and_bounded_examples():
    required = tuple(key(str(index)) for index in range(15000))
    expectation = ExpectationSet('scope', 'large.rule', required, closed=True)
    result = evaluate_coverage(expectation, required[:14000], observation_closed=True, examples_limit=4)
    assert result.counts.missing == 1000 and result.counts.observed == 14000
    assert len(result.missing_examples) == 4 and result.examples_truncated
    with pytest.raises(ValueError, match='member_limit'):
        evaluate_coverage(expectation, (), max_members=100)
    with pytest.raises(ValueError, match='observation_limit'):
        evaluate_coverage(ExpectationSet('scope', 'rule', closed=True), iter(required), max_members=10)


def test_expected_obligations_cannot_overlap_or_cross_scope():
    with pytest.raises(ValueError, match='overlapping_obligations'):
        ExpectationSet('scope', 'rule', (key('a'),), (key('a'),), closed=True)
    with pytest.raises(ValueError, match='scope_mismatch'):
        ExpectationSet('other', 'rule', (key('a'),), closed=True)
