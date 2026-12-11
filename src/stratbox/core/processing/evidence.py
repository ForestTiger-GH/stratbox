"""Resolve explicit processing diagnostics against bounded canonical evidence."""
from dataclasses import replace
from collections.abc import Mapping

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.processing import ProcessingGoal, ProcessingPolicy, SourceStateKey, retained_reference_identity
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.errors import StratboxValueError
from stratbox.core.storage.source_state.ports import matches
from stratbox.core.storage.evidence.objects import encode


def resolve_processing_evidence(provider, goal, state, policy, *, evaluation_time, max_bytes=4*1024**2):
    """Replace caller qualification/currentness labels with exact ledger proofs.

    Source-state pages are projections. Each candidate reused from such a page
    must agree with the exact canonical accepted record, including its stage,
    processing basis, source scope, retained location and payload disposition.
    """
    if type(max_bytes) is not int or not 1 <= max_bytes <= 1024**3:
        raise StratboxValueError('processing.canonical_state_mismatch')
    if not isinstance(goal, ProcessingGoal):
        goal = ProcessingGoal(**goal)
    if not isinstance(policy, ProcessingPolicy):
        policy = ProcessingPolicy(**policy)
    cut = provider.knowledge_cut()
    claims, assessments, verified_availability, verified_coverage, remaining = [], [], [], [], max_bytes
    records = {}
    # Reject fabricated accepted references before replacing the projection.
    # The canonical projection is then re-read so a truncated or edited caller
    # page cannot omit competing results or invent effect/retention state.
    for supplied in state.results[:policy.max_candidates]:
        if supplied.accepted_use_ref is not None:
            record = provider.accepted_record(supplied.accepted_use_ref, max_bytes=max(1, remaining))
            remaining -= len(encode(record))
            if remaining <= 0:
                raise StratboxValueError('evidence.page_limit')
            records[supplied.accepted_use_ref] = record
    keys = tuple(dict.fromkeys(requirement.source_key or goal.key for requirement in goal.requirements))
    state = provider.source_state(keys, stream_id=cut.stream_id, minimum_applied_through=cut.sequence,
        limit=policy.max_candidates, max_bytes=remaining, scan_limit=min(100000, policy.max_candidates * 10),
        view='history')
    remaining -= len(encode(state))
    linked_keys = {}
    for link in state.matching_links:
        if link.key is not None:
            linked_keys.setdefault(link.accepted_value_id, []).append(link.key)
    for output_ordinal, output in enumerate(state.results[:policy.max_candidates]):
        ref = output.accepted_use_ref
        if ref is None:
            continue
        relevant = tuple(requirement for requirement in goal.requirements if any(matches(requirement.source_key or goal.key, key)
                for key in linked_keys.get(output.accepted_value_id, ())))
        if not relevant:
            continue
        if remaining <= 0:
            state = replace(state, truncated=True)
            break
        record = records.pop(ref, None)
        if record is None:
            record = provider.accepted_record(ref, max_bytes=remaining)
            remaining -= len(encode(record))
        canonical_stage = record.get('data_stage')
        canonical_reference = record.get('retained_reference') if record.get('persistent') is True else None
        source_keys = tuple(SourceStateKey(use.coordinate.source_id, use.coordinate.issue_id or '', use.coordinate.asset_id)
            for use in record.get('source_uses', ()) if use.coordinate.source_id)
        if not source_keys and record.get('source_id'):
            source_keys = (SourceStateKey(record['source_id'], record.get('issue_id') or '', record.get('asset_id')),)
        if (ref.accepted_value_id != output.accepted_value_id or ref.value_identity != output.value_identity
                or record.get('value_identity') != output.value_identity
                or canonical_stage != output.stage
                or fingerprint(tuple(record.get('processing_basis', ()))) != output.basis_identity
                or canonical_reference is not None and
                   retained_reference_identity(canonical_reference) != retained_reference_identity(output.retained_reference)
                or not any(any(matches(key, actual) for key in keys) for actual in source_keys)
                or output.payload_status != record.get('payload_status', 'session_only')
                or output.output_name != record.get('output_name')):
            raise StratboxValueError('processing.canonical_state_mismatch')
        if remaining <= 0:
            state = replace(state, truncated=True)
            break
        page = provider.qualifications(ref, limit=1000, scan_limit=1000, max_bytes=remaining, cut=cut)
        remaining -= page.bytes_used
        if page.complete:
            if len(claims) + len(page.claims) > 10000:
                state = replace(state, truncated=True)
                break
            claims.extend(page.claims)
            from stratbox.shared.data.expectations import CoverageEvaluation, ExpectationSet
            coverage_claims = tuple(claim for claim in page.claims if claim.kind in {'expected_coverage', 'coverage_evaluated'})
            for ordinal, claim in enumerate(coverage_claims):
                if remaining <= 0:
                    break
                allowance = max(1, remaining // (len(coverage_claims) - ordinal + 1))
                proof = provider.proof(claim.proof_ref, max_bytes=allowance)
                remaining -= allowance
                evaluation = proof.get('evaluation') if isinstance(proof, Mapping) else None
                expectation = proof.get('expectation') if isinstance(proof, Mapping) else None
                if (isinstance(evaluation, CoverageEvaluation) and isinstance(expectation, ExpectationSet)
                        and proof.get('subject_identity') == ref.value_identity
                        and evaluation.expectation_identity == expectation.identity
                        and claim.scope.kind == 'expectation' and claim.scope.key == expectation.identity
                        and evaluation.phase == 'accepted'):
                    verified_coverage.append(evaluation)
        from stratbox.shared.data.qualifications import QualificationRequirement
        requested_qualifications = []
        for requirement in relevant:
            requested_qualifications.extend(requirement.qualifications)
            if requirement.expectation_identity is not None:
                requested_qualifications.append(QualificationRequirement('coverage_evaluated' if requirement.allow_partial else 'expected_coverage',
                    ScopeRef('expectation', requirement.expectation_identity)))
        requested_qualifications = tuple(dict.fromkeys(requested_qualifications))
        for ordinal, needed in enumerate(requested_qualifications):
            if remaining <= 0 or len(assessments) >= 10000:
                break
            allowance = max(1, remaining // (len(requested_qualifications) - ordinal + 2))
            qualification = provider.currentness(CurrentnessRequest(ref, needed.scope, cut, evaluation_time,
                max_bytes=allowance, max_scan=10000, qualification_only=True,
                required_qualifications=(needed,), permitted_assumptions=needed.permitted_assumptions))
            remaining -= qualification.bytes_used
            assessments.append(qualification)
        wanted_currentness = tuple(requirement for requirement in relevant if requirement.currentness != 'not_required')
        for ordinal, requirement in enumerate(wanted_currentness):
            if requirement.currentness == 'not_required' or remaining <= 0 or len(assessments) >= 10000:
                continue
            scope = requirement.scope or ScopeRef('source', (requirement.source_key or goal.key).source_id)
            allowance = max(1, remaining // (len(wanted_currentness) - ordinal))
            assessment = provider.currentness(CurrentnessRequest(ref, scope, cut, evaluation_time,
                policy='as_of' if requirement.currentness == 'as_known' else requirement.currentness,
                max_bytes=allowance, max_scan=10000,
                permitted_assumptions=tuple(sorted({assumption for required in requirement.qualifications
                    for assumption in required.permitted_assumptions})) if requirement.allow_conditional else ()))
            remaining -= getattr(assessment, 'bytes_used', allowance)
            assessments.append(assessment)
        from stratbox.core.processing.availability_evidence import qualified_availability
        availability_reference = output.retained_reference
        if availability_reference is None and output.value_payload_ref is not None:
            availability_reference = ref
        if availability_reference is not None:
            availability, cost = qualified_availability(provider, availability_reference,
                evaluation_time=evaluation_time, max_bytes=max(0, remaining // max(1, min(len(state.results), policy.max_candidates) - output_ordinal)))
            remaining -= cost
            verified_availability.append(availability)
    effect_ids = tuple(dict.fromkeys(effect for output in state.results for effect in output.effect_ids))
    confirmed_effects = provider.confirmed_effects(effect_ids[:1000], scan_limit=1000)
    policy = replace(policy, qualifications=tuple(claims), currentness=tuple(assessments),
        confirmed_effect_ids=tuple(confirmed_effects),
        unknown_effect_ids=tuple(value for value in policy.unknown_effect_ids if value not in set(confirmed_effects)),
        availability=tuple(verified_availability), coverage=tuple(verified_coverage), knowledge_cut=cut)
    return state, policy
