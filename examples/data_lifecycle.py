"""Offline calendar, independent coverage and exact portable accepted evidence.

Run with the installed package: python examples/data_lifecycle.py
The publication calendar is a declaration; this example fetches no source data
and establishes no scientific qualification for an unobserved publication.
"""
from datetime import date, datetime, timezone
import json

from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.identity import exact_fingerprint
from stratbox.shared.data.expectations import ExpectationSet, MemberKey, evaluate_coverage
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.qualifications import ScopeRef


def main():
    evaluated_at = datetime(2026, 12, 1, tzinfo=timezone.utc)
    source_id = 'cbr.reporting_forms.f102'
    with StrategyBox() as box:
        calendar = box.sources.expectations(source_id, date_from=date(2024, 1, 1),
            date_to=date(2025, 12, 1), evaluated_at=evaluated_at, max_items=100)
        assert len(calendar.issues) == 16
        assert all(issue.due_at is None for issue in calendar.issues)

        # A controlled finite request proves the distinction between absent
        # positive observations and a qualified missing-member assertion.
        first = MemberKey('issue', 'example.scope', (('issue_id', '2026-01-01'),))
        second = MemberKey('issue', 'example.scope', (('issue_id', '2026-02-01'),))
        expected = ExpectationSet('example.scope', 'controlled-example-membership',
            required=(first, second), closed=True)
        partial = evaluate_coverage(expected, (first,), phase='accepted',
            observation_closed=True)
        unknown = evaluate_coverage(expected, (first,), phase='accepted',
            observation_closed=False)
        assert partial.status == 'partial' and partial.counts.missing == 1
        assert unknown.status == 'unknown' and unknown.counts.not_observed == 1

        with box.invoke('command.value.encode', inputs={'value': expected}) as encoded:
            assert encoded.outcome == 'succeeded', encoded.diagnostics
            reference = encoded.accepted_use('representation')
            accepted = box.evidence.accepted(reference)
            assert accepted['accepted_use_ref'] == reference
            representation = encoded.outputs['representation']
            with box.invoke('command.value.decode', inputs={'representation': representation}) as restored:
                assert restored.outcome == 'succeeded', restored.diagnostics
                assert exact_fingerprint(restored.outputs['value']) == exact_fingerprint(expected)
            currentness = box.evidence.currentness(CurrentnessRequest(reference,
                ScopeRef('source', source_id), box.evidence.knowledge_cut(), evaluated_at))
            assert currentness.status == 'unknown'

        print(json.dumps({
            'declared_issues': len(calendar.issues),
            'publication_due_window': 'unknown',
            'closed_partial_missing': partial.counts.missing,
            'open_not_observed': unknown.counts.not_observed,
            'portable_identity_preserved': True,
            'accepted_representation_has_scientific_currentness': currentness.status,
        }, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
