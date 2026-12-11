"""Resolve explicit processing diagnostics against bounded canonical evidence."""
from dataclasses import replace
from collections.abc import Mapping

from stratbox.core.processing.availability_evidence import qualified_availability
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import CoverageEvaluation, ExpectationSet
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.processing import (
    ProcessingBasis, ProcessingGoal, ProcessingPolicy, SourceStateKey, SourceStatePage, retained_reference_identity,
)
from stratbox.shared.data.qualifications import QualificationRequirement, ScopeRef
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.errors import StratboxValueError
from stratbox.core.storage.source_state.errors import SourceStateCapacityExceeded
from stratbox.core.storage.source_state.ports import matches
from stratbox.core.storage.evidence.objects import encode


def resolve_processing_evidence(provider, goal, state, policy, *, evaluation_time, max_bytes=4*1024**2,
                                basis=None, checkpoint=None):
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
    if not isinstance(basis, ProcessingBasis):
        basis = ProcessingBasis(**({} if basis is None else basis))
    cut = provider.knowledge_cut()
    if not isinstance(state, SourceStatePage) or state.checkpoint.stream_id != cut.stream_id:
        raise StratboxValueError('processing.canonical_state_mismatch')
    keys = tuple(dict.fromkeys(requirement.source_key or goal.key for requirement in goal.requirements))
    empty_policy = replace(policy, qualifications=(), currentness=(), confirmed_effect_ids=(),
        availability=(), coverage=(), knowledge_cut=cut)
    if checkpoint is None:
        def checkpoint():
            return None
    try:
        canonical = provider.source_state(keys, cut=cut, limit=policy.max_candidates,
            max_bytes=max_bytes, scan_limit=min(100000, policy.max_candidates * 10), view='history',
            check_cancelled=checkpoint)
        provider.validate_knowledge_cut(cut)
        if not canonical.complete:
            return canonical, empty_policy
        resolved = _resolve_at_cut(provider, goal, canonical, empty_policy, basis,
            evaluation_time=evaluation_time, max_bytes=max_bytes, checkpoint=checkpoint)
        checkpoint()
        provider.validate_knowledge_cut(cut)
        return resolved
    except SourceStateCapacityExceeded as error:
        if error.dimension not in {'read_bytes', 'scan_operations'}:
            raise
    except StratboxValueError as error:
        if error.code not in {'source_state.cursor_expired', 'evidence.cursor_invalid',
                'journal.cursor_expired', 'journal.consumer_already_registered', 'journal.consumer_coverage_gap',
                'evidence.page_limit', 'evidence.object_limit'}:
            raise
    # A moving/deleted horizon or exhausted allowance cannot authorize work.
    # Exclude every caller-supplied result and carry only the attempted cut.
    incomplete = SourceStatePage(keys, state.checkpoint, minimum_applied_through=cut.sequence,
        truncated=True, view='history')
    return incomplete, empty_policy


def _resolve_at_cut(provider, goal, state, policy, basis, *, evaluation_time, max_bytes, checkpoint):
    cut = policy.knowledge_cut
    claims, assessments, verified_availability, verified_coverage, remaining = [], [], [], [], max_bytes
    remaining -= len(encode(state))
    links_by_result = {}
    for link in state.matching_links:
        if link.key is not None:
            links_by_result.setdefault(link.accepted_value_id, []).append(link)
    candidates = []
    for output in state.results:
        links = links_by_result.get(output.accepted_value_id, ())
        if output.accepted_use_ref is not None:
            relevant = tuple(requirement for requirement in goal.requirements
                if _matches_basis(output, requirement, basis) and any(
                    matches(requirement.source_key or goal.key, link.key) for link in links))
            if relevant:
                candidates.append((output, links, relevant))
    for output_ordinal, (output, links, relevant) in enumerate(candidates):
        checkpoint()
        ref = output.accepted_use_ref
        if remaining <= 0:
            state = replace(state, truncated=True)
            break
        record, cost = provider.accepted_record(ref, max_bytes=remaining, cut=cut,
            proof_fields=('source_uses', 'processing_basis'), report_bytes=True)
        remaining -= cost
        _verify_projected_output(output, record, links)
        if remaining <= 0:
            state = replace(state, truncated=True)
            break
        requested_qualifications = _required_qualifications(
            requirement for requirement in relevant if requirement.stage == output.stage)
        if requested_qualifications:
            page = provider.qualifications(ref, limit=1000, scan_limit=1000, max_bytes=remaining, cut=cut)
            remaining -= page.bytes_used
            relevant_claims = tuple(claim for claim in page.claims if any(
                claim.kind == needed.kind and claim.scope.contains(needed.scope)
                for needed in requested_qualifications))
            if not page.complete or len(claims) + len(relevant_claims) > 10000:
                state = replace(state, truncated=True)
                break
            coverage_claims = tuple(claim for claim in relevant_claims
                if claim.kind in {'expected_coverage', 'coverage_evaluated'})
            claims.extend(claim for claim in relevant_claims if claim.kind not in {'expected_coverage', 'coverage_evaluated'})
            for ordinal, claim in enumerate(coverage_claims):
                checkpoint()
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
                    claims.append(claim)
                    verified_coverage.append(evaluation)
        for ordinal, needed in enumerate(requested_qualifications):
            checkpoint()
            if remaining <= 0 or len(assessments) >= 10000:
                break
            allowance = max(1, remaining // (len(requested_qualifications) - ordinal + 2))
            qualification = provider.currentness(CurrentnessRequest(ref, needed.scope, cut, evaluation_time,
                policy='pinned', max_bytes=allowance, max_scan=10000, qualification_only=True,
                required_qualifications=(needed,), permitted_assumptions=needed.permitted_assumptions))
            remaining -= qualification.bytes_used
            assessments.append(qualification)
        wanted_currentness = tuple(requirement for requirement in relevant if requirement.currentness != 'not_required')
        for ordinal, requirement in enumerate(wanted_currentness):
            checkpoint()
            if remaining <= 0 or len(assessments) >= 10000:
                break
            scope = requirement.scope or ScopeRef('source', (requirement.source_key or goal.key).source_id)
            allowance = max(1, remaining // (len(wanted_currentness) - ordinal))
            assessment = provider.currentness(CurrentnessRequest(ref, scope, cut, evaluation_time,
                policy='as_of' if requirement.currentness == 'as_known' else requirement.currentness,
                max_bytes=allowance, max_scan=10000,
                permitted_assumptions=tuple(sorted({assumption for required in requirement.qualifications
                    for assumption in required.permitted_assumptions})) if requirement.allow_conditional else ()))
            if 'canonical_tail_advanced' in assessment.reasons:
                raise StratboxValueError('evidence.cursor_invalid')
            remaining -= getattr(assessment, 'bytes_used', allowance)
            assessments.append(assessment)
        entrances = []
        if output.retained_reference is not None:
            entrances.append(output.retained_reference)
        if output.value_payload_ref is not None and (not entrances or any(
                output.stage != requirement.stage or not requirement.persistent or requirement.qualifications
                for requirement in relevant)):
            entrances.append(ref)
        remaining_outputs = len(candidates) - output_ordinal
        for index, entrance in enumerate(entrances):
            checkpoint()
            allowance = remaining // (remaining_outputs * (len(entrances) - index))
            availability, cost = qualified_availability(provider, entrance,
                evaluation_time=evaluation_time, max_bytes=max(0, allowance))
            remaining -= cost
            verified_availability.append(availability)
    effect_ids = tuple(dict.fromkeys(effect for output, _, _ in candidates for effect in output.effect_ids))
    confirmed_effects = provider.confirmed_effects(effect_ids[:1000], scan_limit=1000)
    policy = replace(policy, qualifications=tuple(claims), currentness=tuple(assessments),
        confirmed_effect_ids=tuple(confirmed_effects),
        unknown_effect_ids=tuple(value for value in policy.unknown_effect_ids if value not in set(confirmed_effects)),
        availability=tuple(verified_availability), coverage=tuple(verified_coverage), knowledge_cut=cut)
    return state, policy


def _verify_projected_output(output, record, links):
    ref = output.accepted_use_ref
    expected = {
        'accepted_value_id': ref.accepted_value_id,
        'value_identity': ref.value_identity,
        'stage': record.get('data_stage'),
        'basis_identity': fingerprint(tuple(record.get('processing_basis', ()))),
        'payload_status': record.get('payload_status', 'session_only'),
        'value_payload_ref': record.get('value_payload_ref'),
        'payload_durability': record.get('payload_durability', 'session_only'),
        'output_name': record.get('output_name'),
    }
    for field, value in expected.items():
        if getattr(output, field) != value:
            raise StratboxValueError('processing.canonical_state_mismatch', context={'subject': field})
    canonical_reference = record.get('retained_reference') if record.get('persistent') is True else None
    if (canonical_reference is not None
            and retained_reference_identity(canonical_reference) != retained_reference_identity(output.retained_reference)):
        raise StratboxValueError('processing.canonical_state_mismatch', context={'subject': 'retained_reference'})
    uses = record.get('source_uses', ())
    if not uses and record.get('source_id'):
        uses = (SourceUse(SourceCoordinate(record['source_id'], issue_id=record.get('issue_id') or None,
            asset_id=record.get('asset_id'))),)
    if any(link.ordinal >= len(uses) or not _matches_use(link, uses[link.ordinal]) for link in links):
        raise StratboxValueError('processing.canonical_state_mismatch', context={'subject': 'source_link'})


def _matches_use(link, use):
    coordinate = use.coordinate
    return (link.source_use_id == fingerprint(use)
        and link.key == SourceStateKey(coordinate.source_id, coordinate.issue_id or '', coordinate.asset_id)
        and link.material_identity == coordinate.material_identity
        and link.input_role == use.input_role and link.qualification == use.qualification
        and link.evidence_ref == use.evidence_ref)


def _matches_basis(output, requirement, basis):
    stage_basis = basis.stages.get(output.stage)
    if output.stage == requirement.stage:
        return (output.basis_identity == (requirement.basis_identity or stage_basis)
            and (requirement.output_name is None or output.output_name == requirement.output_name))
    return output.basis_identity == stage_basis


def _required_qualifications(requirements):
    values = []
    for requirement in requirements:
        values.extend(requirement.qualifications)
        if requirement.expectation_identity is not None:
            values.append(QualificationRequirement(
                'coverage_evaluated' if requirement.allow_partial else 'expected_coverage',
                ScopeRef('expectation', requirement.expectation_identity)))
    return tuple(dict.fromkeys(values))
