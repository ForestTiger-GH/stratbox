"""Independent expectations consumed by existing publication and row selections."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import ExpectationSet, MemberKey
from stratbox.shared.data.publications import PublicationAsset, PublicationListing, PublicationObservation
from stratbox.shared.data.selection import (
    IssueQuery, ObservationQuery, observation_member_key, select_observations, select_publication_assets,
)

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def asset(issue):
    return PublicationAsset('source', issue, 'main', 'https://example.invalid/' + issue, 'xlsx')


def expected(*issues):
    return ExpectationSet('source', 'independent.public.calendar', tuple(
        MemberKey('issue', 'source', (('issue_id', issue),)) for issue in issues), closed=True)


def test_latest_expected_missing_is_different_from_latest_observed_available():
    listing = PublicationListing('domain', (asset('2026-10-01'),), Assessment('complete'))
    observed, _ = select_publication_assets(listing, IssueQuery(mode='latest'))
    assert observed.entries[0].issue_id == '2026-10-01'
    result, report = select_publication_assets(listing, IssueQuery(mode='latest_expected',
        expectation=expected('2026-10-01', '2026-11-01')))
    assert not result.entries and not result.assessment.complete
    assert report.missing == ('2026-11-01',) and report.not_observed == report.missing


def test_complete_assessment_never_closes_public_inventory_without_observation_proof():
    listing = PublicationListing('domain', (asset('2026-11-01'),), Assessment('complete'))
    query = IssueQuery(mode='calendar', expectation=expected('2026-11-01'),
        coverage_intent='complete_inventory', source_ids=('source',), evaluated_at=NOW)
    selection, report = select_publication_assets(listing, query)
    assert not report.membership_closed and selection.assessment.status == 'unknown'
    proof = PublicationObservation('observed.public.scope', ('source',), NOW, 'exact.index.proof',
        True, valid_until=NOW + timedelta(hours=1))
    selection, report = select_publication_assets(replace(listing, observation=proof), query)
    assert report.membership_closed and selection.assessment.complete
    stale, report = select_publication_assets(replace(listing, observation=proof),
        replace(query, evaluated_at=NOW + timedelta(hours=2)))
    assert not stale.assessment.complete and not report.membership_closed


def test_network_failure_cannot_establish_missing_public_issue():
    observation = PublicationObservation('access.scope', ('source',), NOW, 'transport.proof',
        access_state='access_failed', valid_until=NOW + timedelta(hours=1))
    listing = PublicationListing('domain', (), observation=observation)
    selection, report = select_publication_assets(listing, IssueQuery(mode='calendar',
        expectation=expected('2026-11-01'), evaluated_at=NOW, coverage_intent='complete_inventory'))
    assert selection.assessment.status == 'unknown'
    assert report.coverage.counts.missing == 0 and report.coverage.counts.not_observed == 1
    with pytest.raises(ValueError, match='observation_scope_invalid'):
        replace(observation, closed=True)


def test_independent_observation_grain_detects_missing_coordinates_exactly():
    first = {'subject': 'A', 'metric': 'debt', 'period': date(2026, 1, 1), 'value': 1}
    second = {**first, 'subject': 'B'}
    grain = ('subject', 'metric', 'period')
    expectation = ExpectationSet('source.scope', 'reviewed.subject.census',
        tuple(observation_member_key(row, 'source.scope', grain) for row in (first, second)), closed=True)
    dataset = SourceDataset('source', (first,), assessment=Assessment('complete'))
    result = select_observations(dataset, ObservationQuery(expectation=expectation, expectation_grain=grain))
    assert result.assessment.status == 'partial'
    assert result.assessment.coverage.counts.missing == 1
    assert result.assessment.coverage.expectation_identity == expectation.identity
    assert result.assessment.coverage.missing_examples == (observation_member_key(second, 'source.scope', grain),)
    # A perfect local projection cannot grant scientific validity to its parent.
    unknown = replace(dataset, assessment=Assessment())
    exact = replace(expectation, required=expectation.required[:1])
    result = select_observations(unknown, ObservationQuery(expectation=exact, expectation_grain=grain))
    assert result.assessment.coverage.status == 'complete' and result.assessment.status == 'unknown'


def test_observation_expectation_preserves_exact_scalar_type_and_explicit_grain():
    grain = ('subject',)
    assert observation_member_key({'subject': 1}, 'scope', grain) != observation_member_key({'subject': '1'}, 'scope', grain)
    with pytest.raises(ValueError, match='observation_expectation_required'):
        ObservationQuery(expectation=ExpectationSet('scope', 'rule', closed=True))
