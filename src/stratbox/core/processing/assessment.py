"""Pure bounded work decisions from explicit goals, evidence and authored routes."""
from collections.abc import Mapping
from dataclasses import fields, replace
from stratbox.shared.data.processing import (ProcessingGoal, ProcessingBasis, ProcessingPolicy,
    ProcessingDecision, ProcessingAssessment, SourceStatePage, SourceObservation,
    retained_reference_identity, utc_instant)
from stratbox.shared.data.processing.contracts import ProcessingRoute
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError


def _typed(value, cls):
    if isinstance(value, cls):
        return value
    if isinstance(value, Mapping) and not set(value) - {field.name for field in fields(cls)}:
        return cls(**value)
    raise StratboxValueError('processing.typed_input_required', context={'subject': cls.__name__})


def _matches(query, key):
    return (query.source_id == key.source_id and (query.issue_id is None or query.issue_id == key.issue_id)
            and (query.asset_id is None or query.asset_id == key.asset_id))


def _material_matches(output, identity, links):
    if identity is None:
        return True
    candidates = set(links.get(output.accepted_value_id, ()))
    material = getattr(output.retained_reference, 'identity', None)
    if not candidates and output.stage in {'raw', 'original', 'retained'} and hasattr(material, 'sha256'):
        candidates.add(material.sha256)
    return getattr(identity, 'sha256', identity) in candidates


def _exact(output, state):
    ref = output.accepted_use_ref
    return (isinstance(ref, AcceptedUseRef) and ref.stream_id == state.checkpoint.stream_id
        and ref.accepted_value_id == output.accepted_value_id and ref.value_identity == output.value_identity
        and output.sequence <= state.checkpoint.applied_through and output.payload_status not in {'retired', 'missing'})


def _suitability(output, scope, policy, instant):
    assessments = [value for value in policy.currentness
        if value.qualification_only and value.accepted_use == output.accepted_use_ref
        and value.scope.contains(scope) and value.evaluated_at <= instant
        and (policy.knowledge_cut is None or value.knowledge_cut == policy.knowledge_cut)]
    if any(value.status in {'invalidated', 'disputed'} for value in assessments):
        return 'conflict'
    if any(value.complete and value.status in {'current', 'historical'} for value in assessments):
        return 'pass'
    return 'unknown'


def _qualification(output, requirement, policy, instant):
    if output.assessment_complete is False and not requirement.allow_partial:
        return 'unknown'
    for needed in requirement.qualifications:
        suitability = _suitability(output, needed.scope, policy, instant)
        if suitability != 'pass':
            return suitability
        claims = [claim for claim in policy.qualifications
            if getattr(getattr(claim, 'subject', None), 'accepted_use', None) == output.accepted_use_ref
            and getattr(claim, 'kind', None) == needed.kind and claim.scope.contains(needed.scope)]
        if any(claim.outcome in {'fail', 'conflicted'} for claim in claims):
            return 'conflict'
        if not any(needed.matches(claim) and claim.outcome in {'pass', 'conditional'}
            and (claim.outcome != 'conditional' or requirement.allow_conditional)
            and claim.proof_ref is not None for claim in claims):
            return 'unknown'
    if requirement.expectation_identity is not None:
        from stratbox.shared.data.qualifications import ScopeRef
        suitability = _suitability(output, ScopeRef('expectation', requirement.expectation_identity), policy, instant)
        if suitability != 'pass':
            return suitability
        coverage = [value for value in policy.coverage
            if getattr(value, 'expectation_identity', None) == requirement.expectation_identity
            and value.phase in {'accepted', 'validated', 'interpreted'}]
        if any(value.status == 'conflicted' for value in coverage):
            return 'conflict'
        bound = any(getattr(claim, 'kind', None) in ({'expected_coverage', 'coverage_evaluated'} if requirement.allow_partial else {'expected_coverage'})
            and getattr(getattr(claim, 'subject', None), 'accepted_use', None) == output.accepted_use_ref
            and claim.outcome == 'pass' and claim.proof_ref is not None
            and claim.scope.kind == 'expectation' and claim.scope.key == requirement.expectation_identity
            for claim in policy.qualifications)
        if not bound or not any(value.status == 'complete' or requirement.allow_partial and value.status == 'partial' for value in coverage):
            return 'unknown'
    return 'pass'


def _currentness(output, requirement, policy, instant, state):
    if requirement.currentness == 'not_required':
        return 'pass'
    requested_policy = 'as_of' if requirement.currentness == 'as_known' else requirement.currentness
    matches = [value for value in policy.currentness if not value.qualification_only and value.accepted_use == output.accepted_use_ref
        and (requirement.scope is None or value.scope.contains(requirement.scope)) and value.evaluated_at <= instant
        and value.policy == requested_policy
        and value.knowledge_cut.stream_id == state.checkpoint.stream_id
        and value.knowledge_cut.sequence <= state.checkpoint.applied_through
        and (policy.knowledge_cut is None or value.knowledge_cut == policy.knowledge_cut)]
    if any(value.status in {'invalidated', 'disputed'} for value in matches):
        return 'conflict'
    acceptable = {'current'} if requirement.currentness == 'latest' else {'current', 'historical'}
    latest_sequence = policy.knowledge_cut.sequence if policy.knowledge_cut is not None else state.checkpoint.observed_tail
    if any(value.status in acceptable and value.complete
        and (requirement.currentness != 'latest'
             or value.knowledge_cut.sequence >= latest_sequence) for value in matches):
        return 'pass'
    return 'stale' if any(value.status in {'stale', 'superseded'} for value in matches) else 'unknown'


def _route_choice(stage, routes, ancestors):
    frontier, visited, choices = [(stage, ())], set(), []
    while frontier:
        wanted, suffix = frontier.pop(0)
        if wanted in visited:
            continue
        visited.add(wanted)
        for route in routes:
            if route.output_stage != wanted:
                continue
            path = (route, *suffix)
            for source in route.input_stages:
                if source == wanted:
                    continue
                if source in ancestors:
                    choices.append((len(path), sum(value.cost for value in path),
                        tuple(value.action_id for value in path), ancestors[source], path))
                elif source not in visited:
                    frontier.append((source, path))
            if not route.input_stages:
                choices.append((len(path) + 100, sum(value.cost for value in path),
                    tuple(value.action_id for value in path), None, path))
    return min(choices, key=lambda value: value[:3]) if choices else None


def assess_processing(goal, candidate, state, basis, policy, *, evaluation_time, observation_cutoff=None, routes=()):
    """Evaluate next work; compilation and acceptance recheck all actual inputs."""
    goal, basis, policy = _typed(goal, ProcessingGoal), _typed(basis, ProcessingBasis), _typed(policy, ProcessingPolicy)
    if not isinstance(state, SourceStatePage):
        raise StratboxValueError('processing.state_snapshot_required')
    routes = tuple(routes)
    if len(routes) > 10000 or any(not isinstance(value, ProcessingRoute) for value in routes):
        raise StratboxValueError('processing.requirement_invalid')
    instant = utc_instant(evaluation_time)
    cutoff = utc_instant(observation_cutoff) if observation_cutoff is not None else instant
    if cutoff > instant:
        raise StratboxValueError('processing.future_observation_cutoff')
    if candidate is not None and not isinstance(candidate, SourceObservation):
        raise StratboxValueError('processing.source_observation_required')
    if candidate is not None and (not _matches(goal.key, candidate.key) or candidate.observed_at > cutoff):
        raise StratboxValueError('processing.observation_scope_conflict')
    if candidate is None:
        observed = [item for item in state.observations if _matches(goal.key, item.key) and item.observed_at <= cutoff]
        candidate = max(observed, key=lambda item: (item.observed_at, item.observation_id)) if observed else None
    available = {}
    for value in policy.availability:
        if value.checked_at > instant:
            raise StratboxValueError('processing.future_availability')
        previous = available.get(value.reference_identity)
        if previous is None or previous.checked_at < value.checked_at:
            available[value.reference_identity] = value

    def availability(output, *, canonical=False):
        if canonical or output.retained_reference is None:
            key = fingerprint(output.accepted_use_ref)
        else:
            key = (output.destination_identity if output.stage == 'delivery'
                else retained_reference_identity(output.retained_reference))
        evidence = available.get(key)
        if evidence is None or policy.max_availability_age_seconds is not None and (
            instant - evidence.checked_at).total_seconds() > policy.max_availability_age_seconds:
            return 'unknown'
        return evidence.status

    accepted_ids = {link.accepted_value_id for link in state.matching_links if link.key is not None and _matches(goal.key, link.key)}
    outputs = sorted((value for value in state.results if value.accepted_value_id in accepted_ids and _exact(value, state)),
                     key=lambda value: value.accepted_value_id)
    decisions = []
    for requirement in goal.requirements:
        selected_key = requirement.source_key or goal.key
        observation = candidate if candidate is not None and _matches(selected_key, candidate.key) else None
        if observation is None:
            observed = [item for item in state.observations if _matches(selected_key, item.key) and item.observed_at <= cutoff]
            observation = max(observed, key=lambda item: (item.observed_at, item.observation_id)) if observed else None
        original_identity = basis.input_identity or (observation.material_identity if observation else None)
        selected_materials = {}
        for link in state.matching_links:
            if link.key is not None and _matches(selected_key, link.key):
                choices = selected_materials.setdefault(link.accepted_value_id, set())
                if link.material_identity is not None:
                    choices.add(link.material_identity.sha256)
        candidates = [value for value in outputs if value.accepted_value_id in selected_materials
            and (requirement.currentness != 'as_known' or value.accepted_at <= instant)]
        wanted_basis = requirement.basis_identity or basis.stages.get(requirement.stage)

        def decision(action, reason, output=None, *, status='needs_work', route=None, path=(), effects=()):
            canonical = bool(output is not None and output.value_payload_ref is not None
                and output.payload_status == 'retained' and output.payload_durability == 'durable'
                and availability(output, canonical=True) == 'available')
            entrance = (output.accepted_use_ref if canonical and route is not None
                else output.retained_reference or output.accepted_use_ref) if output else None
            return ProcessingDecision(selected_key, requirement.stage, action, (reason,), wanted_basis,
                entrance, tuple(effects),
                ('canonical.value' if canonical and route is not None else output.restore_via) if output else None,
                requirement.output_name, status, output.accepted_use_ref if output else None,
                tuple(value for value in (getattr(output, 'manifest_ref', None), getattr(output, 'assessment_ref', None)) if value is not None),
                tuple(value.action_id for value in path), route.action_id if route else None)

        relevant_effects = set(requirement.required_effect_ids) & set(policy.unknown_effect_ids)
        if requirement.stage in {'delivery', 'retained'} or requirement.destination_identity is not None:
            relevant_effects.update(policy.unknown_effect_ids)
        if relevant_effects:
            decisions.append(decision('reconcile', 'required_effect_uncertain', effects=sorted(relevant_effects)))
            continue
        if (not state.complete or not any(_matches(key, selected_key) for key in state.keys)
            or policy.knowledge_cut is not None and (policy.knowledge_cut.stream_id != state.checkpoint.stream_id
                or policy.knowledge_cut.sequence != state.checkpoint.applied_through)):
            reason = state.coverage_reason if not state.complete else 'projection_coverage_insufficient'
            action = 'blocked' if reason in {'history_missing', 'history_retired'} else 'index_catch_up'
            decisions.append(decision(action, reason, status='incomplete'))
            continue
        if len(outputs) > policy.max_candidates:
            decisions.append(decision('blocked', 'candidate_budget_exhausted', status='incomplete'))
            continue
        if policy.max_observation_age_seconds is not None and requirement.currentness != 'pinned' and (
            observation is None or (instant - observation.observed_at).total_seconds() > policy.max_observation_age_seconds):
            decisions.append(decision('observe', 'source_observation_stale'))
            continue
        eligible = [value for value in candidates if value.stage == requirement.stage
            and (requirement.output_name is None or value.output_name == requirement.output_name)
            and wanted_basis is not None and value.basis_identity == wanted_basis
            and (goal.selection_identity is None or value.selection_identity == goal.selection_identity)
            and (requirement.destination_identity is None or value.destination_identity == requirement.destination_identity)
            and _material_matches(value, original_identity, selected_materials)]
        proved, uncertain, deficient, conflicted = [], [], [], []
        if requirement.stage not in policy.force_stages:
            for value in eligible:
                qualification, currentness = _qualification(value, requirement, policy, instant), _currentness(value, requirement, policy, instant, state)
                if qualification == 'conflict' or currentness == 'conflict':
                    conflicted.append(value)
                elif qualification != 'pass' or currentness != 'pass':
                    deficient.append((value, currentness, qualification))
                elif not value.effects_complete or value.stage == 'delivery' and (
                    not value.effect_ids or not set(value.effect_ids) <= set(policy.confirmed_effect_ids)):
                    uncertain.append((value, 'effect'))
                elif (not requirement.persistent and value.value_payload_ref is not None
                      and value.payload_status == 'retained' and value.payload_durability == 'durable'):
                    if availability(value, canonical=True) == 'available':
                        proved.append(value)
                    else:
                        uncertain.append((value, 'availability'))
                elif value.persistent and value.retained_reference is not None:
                    status = availability(value)
                    if status == 'available':
                        proved.append(value)
                    elif status == 'unknown':
                        uncertain.append((value, 'availability'))
            if conflicted or len({value.value_identity for value in proved}) > 1:
                decisions.append(decision('resolve_conflict', 'incompatible_qualified_candidates', status='conflict'))
                continue
            if proved:
                selected = proved[0]
                decisions.append(decision('reuse', 'requested_result_fulfilled', selected, status='fulfilled', effects=selected.effect_ids))
                continue
            if uncertain:
                selected, missing = uncertain[0]
                decisions.append(decision('reconcile' if missing == 'effect' else 'verify',
                    'retained_effect_evidence_requires_resolution' if missing == 'effect' else 'retained_result_availability_unproved',
                    selected, effects=selected.effect_ids))
                continue
            if deficient and any(reason != 'stale' for _, reason, _ in deficient):
                value, currentness, qualification = deficient[0]
                needed = {item.kind for item in requirement.qualifications}
                if requirement.expectation_identity is not None:
                    needed.add('coverage_evaluated' if requirement.allow_partial else 'expected_coverage')
                producers = [route for route in routes if route.output_stage == requirement.stage
                    and needed and needed <= set(route.qualification_kinds)
                    and (not requirement.allowed_actions or route.action_id in requirement.allowed_actions)]
                if qualification == 'unknown' and producers:
                    if (availability(value) != 'available'
                            and availability(value, canonical=True) != 'available'):
                        decisions.append(decision('verify', 'qualification_input_availability_unproved', value))
                    else:
                        route = min(producers, key=lambda item: (item.cost, item.action_id, item.output_port))
                        decisions.append(decision('revalidate', 'required_qualification_missing', value, route=route))
                else:
                    decisions.append(decision('qualify', 'required_qualification_or_currentness_unproved', value, status='blocked'))
                continue
        ancestors, ambiguous_stages = {}, set()
        entrance_requirement = replace(requirement, qualifications=(), expectation_identity=None)
        for value in candidates:
            if (value.stage == requirement.stage or value.stage in policy.force_stages
                or value.basis_identity != basis.stages.get(value.stage)
                or not _material_matches(value, original_identity, selected_materials)
                or not value.effects_complete
                or not (value.persistent and value.retained_reference is not None
                    or value.value_payload_ref is not None and value.payload_status == 'retained'
                        and value.payload_durability == 'durable')):
                continue
            if _currentness(value, entrance_requirement, policy, instant, state) != 'pass':
                continue
            if availability(value) == 'available' or availability(value, canonical=True) == 'available':
                existing = ancestors.get(value.stage)
                if existing is None or existing.value_identity == value.value_identity:
                    ancestors[value.stage] = value
                else:
                    ambiguous_stages.add(value.stage)
        for stage in ambiguous_stages:
            ancestors.pop(stage, None)
        allowed = tuple(value for value in routes if not requirement.allowed_actions or value.action_id in requirement.allowed_actions)
        choice = _route_choice(requirement.stage, allowed, ancestors)
        if choice is None:
            action = 'assess_expectation' if requirement.expectation_identity and not eligible else 'blocked'
            decisions.append(decision(action, 'no_admissible_declared_route', status='blocked'))
            continue
        _, _, _, entrance, path = choice
        route = path[0]
        decisions.append(decision(route.work_kind or route.action_id.rsplit('.', 1)[-1],
            'explicit_reprocessing_policy' if requirement.stage in policy.force_stages else 'processing_basis_or_result_missing',
            entrance, route=route, path=path[1:]))
    return ProcessingAssessment(goal.identity, instant, tuple(decisions), policy.knowledge_cut or state.checkpoint)
