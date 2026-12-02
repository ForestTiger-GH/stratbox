"""Adapt finite product goals to the existing processing decisions and routes.

This module reads exact evidence and selects authored command entrances. It
does not execute, publish, repair or deliver. The ordinary compiler and effect
boundaries recheck every decision when explicit bindings are supplied.
"""
from __future__ import annotations

from stratbox.actions.catalog.product_contracts import resolve_product_requirements
from stratbox.actions.route.processing import processing_routes
from stratbox.core.processing.assessment import _route_choice
from stratbox.core.publication.assembly import product_basis
from stratbox.core.publication.authority import ProductReadBudget, verify_artifact
from stratbox.core.publication.qualification import _member, validate_product_edition
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.expectations import evaluate_coverage
from stratbox.shared.data.processing import ProcessingAssessment, ProcessingDecision, utc_instant
from stratbox.shared.data.product_lifecycle import (
    ProductCandidate, ProductManifest, ProductProcessingGoal, ProductProcessingKey,
)
from stratbox.shared.errors import StratboxError, StratboxValueError


def assess_product_work(provider, snapshot, goal, *, evaluated_at):
    if not isinstance(goal, ProductProcessingGoal):
        raise StratboxValueError('processing.goal_invalid')
    requirements = resolve_product_requirements(snapshot, goal.requirements)
    instant, cut = utc_instant(evaluated_at), provider.knowledge_cut()
    budget = ProductReadBudget(provider, requirements.limits.max_proof_bytes, requirements.limits.max_scan)
    coverage = evaluate_coverage(requirements.expectation, (member.key for member in goal.members),
        phase='accepted', observation_closed=True)
    candidate = ProductCandidate(ProductManifest(requirements.definition, requirements.scope,
        requirements, goal.members, product_basis(requirements, goal.members, build_identity=snapshot.identity), coverage))
    decisions = []

    def decision(key, stage, action, reason, *, reference=None, entrance=None,
                 status='needs_work', action_id=None, path=(), effects=()):
        if len(decisions) >= 100:
            raise StratboxValueError('processing.requirement_invalid')
        decisions.append(ProcessingDecision(key, stage, action, (reason,), requirements.identity,
            reference if entrance is None else entrance, tuple(effects),
            'canonical.value' if reference is not None else None, status=status,
            accepted_use=reference, prerequisites=tuple(path), action_id=action_id))

    aggregate_key = ProductProcessingKey(requirements.slot)
    repair_edition = None
    if 'edition' in goal.stages and goal.edition is not None:
        from .products import _exact_edition
        previous = _exact_edition(provider, goal.edition, budget)
        if (previous.manifest.requirements == requirements
                and previous.manifest.members == goal.members):
            try:
                validate_product_edition(provider, previous, cut=cut,
                    verify_availability=requirements.policy.require_available, budget=budget)
            except StratboxError as error:
                if error.code not in {'product.edition_unqualified', 'product.retention_required',
                        'evidence.page_limit', 'evidence.object_limit', 'evidence.scan_limit'}:
                    raise
                if error.code not in {'evidence.page_limit', 'evidence.object_limit', 'evidence.scan_limit'}:
                    try:
                        validate_product_edition(provider, previous, cut=cut, verify_availability=False, budget=budget)
                    except StratboxError as inner:
                        if inner.code not in {'product.edition_unqualified', 'product.retention_required',
                                'evidence.page_limit', 'evidence.object_limit', 'evidence.scan_limit'}:
                            raise
                    else:
                        repair_edition = goal.edition
            else:
                decision(aggregate_key, 'edition', 'reuse', 'exact_edition_fulfilled',
                         reference=goal.edition, status='fulfilled')
    edition_fulfilled = bool(decisions)
    formation = set(goal.stages) & {'representation', 'retained', 'edition'}
    if formation and not edition_fulfilled:
        wanted = 'retained' if formation & {'retained', 'edition'} else 'representation'
        routes = tuple(route for route in processing_routes(snapshot)
            if route.action_id in {'command.view.prepare', 'command.product.render', 'command.artifact.commit'})
        members = {member.key: member for member in goal.members}
        rules = {rule.key: rule for rule in requirements.member_rules}
        required = set(requirements.expectation.required)
        for key in sorted(required | set(members), key=lambda item: item.identity):
            rule, member = rules.get(key), members.get(key)
            coordinate = ProductProcessingKey(requirements.slot, key,
                rule.representation_profile_id if rule is not None else None)
            if rule is None or member is None:
                decision(coordinate, wanted, 'blocked', 'independent_member_content_required', status='blocked')
                continue
            try:
                _member(candidate, member, rule, budget, cut, policy=requirements.scope.knowledge_policy,
                    assumptions=requirements.policy.permitted_assumptions, context=None, physical=False,
                    verify_representation=False)
            except StratboxError as error:
                if error.code not in {'product.member_unqualified', 'product.retention_required',
                        'evidence.page_limit', 'evidence.object_limit', 'evidence.scan_limit',
                        'evidence.payload_unavailable'}:
                    raise
                decision(coordinate, wanted, 'blocked', error.code,
                    status='incomplete' if error.code.startswith('evidence.') else 'blocked')
                continue
            if rule.representation_profile_id is None:
                decision(coordinate, wanted, 'reuse', 'exact_content_member_fulfilled',
                    reference=member.content, entrance=member, status='fulfilled')
                continue
            profile = next(profile for profile in requirements.profiles
                if profile.profile_id == rule.representation_profile_id)
            represented, missing = False, False
            if member.artifact is not None and member.artifact.profile_identity == profile.identity:
                try:
                    verify_artifact(member.artifact, content=member.content, budget=budget, profile=profile)
                    if wanted == 'retained':
                        observation = provider.available(member.artifact.reference, max_bytes=budget.remaining)
                        budget.charge(size=observation.get('bytes_used', 0))
                        represented = observation.get('status') == 'available'
                        missing = observation.get('status') in {'missing', 'changed'}
                        if not represented and not missing:
                            decision(coordinate, wanted, 'blocked', 'retained_availability_unproved', status='incomplete')
                            continue
                    else:
                        represented = True
                except StratboxError as error:
                    if error.code not in {'product.artifact_binding_invalid', 'product.retention_required'}:
                        raise
            if represented:
                decision(coordinate, wanted, 'reuse', 'exact_profile_and_content_fulfilled',
                    reference=member.representation, entrance=member if wanted == 'retained' else member.representation,
                    status='fulfilled', effects=(member.artifact.retention_effect_id,))
                continue
            if missing:
                decision(coordinate, wanted, 'retain', 'explicit_exact_byte_repair_required',
                    reference=member.representation, action_id='command.artifact.commit',
                    path=() if repair_edition is not None else ('command.product.bind',))
                continue
            record = budget.record(member.content)
            stage = record.get('data_stage')
            choice = _route_choice(wanted, routes, {stage: member.content} if stage else {})
            if choice is None or choice[3] is None:
                decision(coordinate, wanted, 'blocked', 'no_admissible_declared_route', status='blocked')
                continue
            _, _, _, entrance, path = choice
            suffix = tuple(route.action_id for route in path[1:])
            if wanted == 'retained':
                suffix = (*suffix, 'command.product.bind')
            decision(coordinate, wanted, path[0].work_kind, 'representation_profile_requires_formation',
                reference=entrance, action_id=path[0].action_id, path=suffix)
        if 'edition' in goal.stages:
            if any(value.status in {'blocked', 'incomplete', 'conflict'} for value in decisions):
                decision(aggregate_key, 'edition', 'blocked', 'product_member_work_unresolved', status='blocked')
            elif repair_edition is not None:
                decision(aggregate_key, 'edition', 'reuse', 'exact_edition_retained_during_physical_repair',
                    reference=repair_edition, status='fulfilled')
            else:
                decision(aggregate_key, 'edition', 'prepare', 'independent_composition_requires_formation',
                    action_id='command.release.assemble', path=('command.product.qualify', 'command.product.seal'))
    if goal.publication is not None:
        decision(aggregate_key, 'publication', 'release', 'explicit_publication_transition_requested',
            action_id='command.release.' + goal.publication.operation)
    if goal.delivery is not None:
        decision(aggregate_key, 'delivery', 'prepare', 'explicit_delivery_intent_requested',
            action_id='command.delivery.prepare')
        for member in goal.delivery.members:
            decision(ProductProcessingKey(requirements.slot, member.key), 'materialization',
                'materialize', 'explicit_member_destination_requested', action_id='command.delivery.apply')
        decision(aggregate_key, 'delivery', 'materialize', 'independent_delivery_aggregate_requested',
            action_id='command.delivery.aggregate')
    return ProcessingAssessment(goal.identity, instant, tuple(decisions), cut)
