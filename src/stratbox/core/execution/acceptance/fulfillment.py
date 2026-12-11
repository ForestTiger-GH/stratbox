"""Evaluate and admit subject coverage from bound, accepted evidence."""
from stratbox.core.execution.acceptance.index import reference_records
from stratbox.core.execution.graph.expressions import resolve
from stratbox.core.execution.graph.members import referenced_tasks
from stratbox.core.execution.state.transitions import is_active
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import (
    CoverageEvaluation, CoverageObservation, ExpectationSet, FulfillmentRecord, evaluate_coverage,
)
from stratbox.shared.errors import StratboxError


_MAX_WITNESSES = 16


def _admission(rule, coverage):
    if rule.policy == 'report':
        return 'allowed'
    if coverage is None:
        return 'blocked'
    counts = coverage.counts
    if coverage.status == 'complete' and (rule.allow_empty or counts.observed):
        return 'allowed'
    if (rule.policy == 'allow_known_partial' and coverage.status == 'partial'
            and counts.observed and counts.satisfied and counts.missing
            and not (counts.unexpected or counts.conflicted or counts.unsatisfied_groups)):
        return 'allowed'
    return 'blocked'


def assess_fulfillment(run, scope, item, *, values, records, final=False):
    rule, expectation, coverage, refs = item.rule, None, None, ()
    applicability, reason = 'assessed', 'evidence_unavailable'
    decisions = tuple(decision.decision_id for clause in scope.condition[:64]
        if (decision := run.control_result(('condition', clause.site_id))) is not None
        and decision.outcome == 'false')
    witness = scope.outputs[rule.witness_port]
    producers = referenced_tasks(witness) | referenced_tasks(item.expectation)
    pending = any(key in run.tasks and is_active(run.tasks[key].state) for key in producers)
    try:
        candidate = resolve(run, item.expectation)
        if isinstance(candidate, ExpectationSet):
            expectation = candidate
    except (KeyError, StratboxError):
        pass
    if decisions:
        applicability, reason = 'not_applicable', 'condition_false'
    elif pending and not final:
        applicability, reason = 'pending', 'witness_pending'
    elif expectation is not None:
        try:
            observation = resolve(run, witness)
            refs = tuple(dict.fromkeys(record['accepted_use_ref']
                for record in reference_records(records, values, run, witness, observation)
                if 'accepted_use_ref' in record and record.get('output_disposition') != 'reported'))
            if not refs or len(refs) > _MAX_WITNESSES:
                refs = ()
            elif isinstance(observation, CoverageObservation):
                coverage = evaluate_coverage(expectation, observation.members, phase=rule.phase,
                    observation_closed=observation.closed, examples_limit=4)
            elif (isinstance(observation, CoverageEvaluation)
                  and observation.expectation_identity == expectation.identity
                  and observation.basis_identity == expectation.basis_identity
                  and observation.phase == rule.phase
                  and (expectation.closed or observation.status in {'unknown', 'conflicted'})):
                coverage = observation
            if coverage is not None:
                reason = coverage.status
            elif refs:
                reason = 'witness_mismatch'
        except (KeyError, StratboxError):
            if run.cancel_requested or not run.control_allowed(scope_id=scope.scope_id):
                reason = 'not_attempted'
            elif producers:
                reason = 'producer_failed'
    else:
        reason = 'expectation_unavailable'
    admission = _admission(rule, coverage) if applicability == 'assessed' else applicability
    if expectation is None:
        basis_identity = expectation_identity = fingerprint(('fulfillment/unavailable', run.run_id, scope.scope_id, rule.id))
    else:
        basis_identity = expectation.basis_identity
        expectation_identity = coverage.expectation_identity if coverage is not None else expectation.identity
    record = FulfillmentRecord(run.run_id, scope.scope_id, scope.action_id, rule.id, rule.phase,
        basis_identity, expectation_identity,
        rule.policy, applicability, reason, admission, coverage, refs, decision_ids=decisions)
    run.observe_fulfillment(record, expectation)
    return record
