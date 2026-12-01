"""Classify qualified basis observations without inferring temporal certainty."""
from stratbox.shared.data.lifecycle import ChangeObservation
from stratbox.shared.errors import StratboxValueError


def classify_change(*, change_id, subject_key, scope, previous_identity, candidate_identity,
                    evidence, observed_at, rule_identity, kind, effective_at=None, replacement=None):
    if previous_identity is None and kind not in {'source_unavailable', 'qualification_disputed',
            'qualification_invalidated', 'source_membership_changed'}:
        kind = 'initial_observation'
    elif previous_identity == candidate_identity and kind not in {'source_unavailable',
            'qualification_disputed', 'qualification_invalidated', 'source_membership_changed'}:
        kind = 'unchanged'
    return ChangeObservation(change_id,kind,subject_key,scope,previous_identity,candidate_identity,
        evidence,observed_at,rule_identity,effective_at,replacement)
