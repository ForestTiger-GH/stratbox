"""One read-only decision per requested occurrence, shared by preview and execution."""
from __future__ import annotations

from dataclasses import dataclass, replace
from time import monotonic

from stratbox.domains.rosstat.common.population.editions import CHANNELS, LAYOUTS
from stratbox.sdk._requests import logical, request_digest
from stratbox.sdk.space.planning.goals import FAMILY, PAIR, EXTRACT, REFRESH, series_request
from stratbox.sdk.space.planning.inventory import InventoryAccess, _edition
from stratbox.sdk.space.planning.requirements import freeze, thaw, requirements_for
from stratbox.sdk.space.planning.resolution import Resolution, resolve_series
from stratbox.sdk.space.planning.routes import bind, project
from stratbox.shared.data.space.source_profiles import source_profile
from stratbox.shared.errors import StratboxError


@dataclass(frozen=True)
class Unit:
    goal: object
    target: str
    issue: str
    action: str
    reason: str
    task: str = ''
    arguments: object = None
    source: Resolution | None = None
    route: object = None
    work_key: str = ''
    alternatives: tuple = ()
    producer: int | None = None

    @property
    def admissible(self):
        return bool(self.work_key and self.route.answer.binding)

    @property
    def members(self):
        return self.source.members if self.source else ()

    def signature(self):
        candidates = tuple((c.issue, c.incoming.stamp, c.digest) for c in
                           (self.source.candidates if self.source else ()))
        return (self.goal.goal_id, self.target, self.issue, self.action, self.work_key,
                self.reason, self.members, self.alternatives, candidates, self.producer,
                self.source.validation if self.source else None)


@dataclass(frozen=True)
class ResolutionPlan:
    request: str
    witness: str
    units: tuple[Unit, ...]

    @property
    def pending(self):
        return tuple((unit.goal.goal_id, unit.issue, unit.route.answer.binding.pending)
                     for unit in self.units if unit.admissible and unit.route.answer.binding.pending)


def _problem(exc):
    if getattr(exc, 'outcome', None) in ('cancelled', 'unknown'):
        raise exc
    message = str(exc).lower()
    if 'ambiguous' in message or 'conflict' in message or 'changed' in message:
        return 'conflict'
    if 'limit' in message:
        return 'budget_exhausted'
    if isinstance(exc, FileNotFoundError):
        return 'missing'
    return 'unusable'


def _population(space, access, goal, options, issue, policy, selected):
    channels = tuple(channel for channel in CHANNELS if goal.target in (FAMILY, channel)
                     and (not issue or (channel, issue) in LAYOUTS))
    if not channels:
        return Unit(goal, goal.target, issue, 'unsupported', 'population.unsupported_layout')
    if selected is None or options.get('material') is not None or options.get('force'):
        return channels[0], None, ()
    restriction = selected.restriction
    if restriction not in ('', 'missing', 'records_required'):
        action = {'revision_conflict': 'conflict', 'unsupported_layout': 'unsupported',
                  'pin_unavailable': 'missing'}.get(restriction, 'unusable')
        return Unit(goal, selected.target or goal.target, issue, action, restriction,
                    alternatives=selected.alternatives)
    historical = (goal.scope.pinned or goal.scope.known_at is not None
                  or goal.scope.published_by is not None or options.get('revisions'))
    if restriction == 'missing' and historical:
        return Unit(goal, goal.target, issue, 'missing', 'population.no_eligible_delivery')
    if not historical:
        # A local, unregistered bulletin outranks an admitted estimate. A new
        # hash in the same channel cannot silently resolve a revision conflict.
        for channel in channels:
            task, args = series_request(space, goal, options, channel, issue, policy)
            if access.scan(space.routes.resolve(channel).prefix):
                local = resolve_series(task, dict(args, _local=True), access)
                if local.candidates:
                    if selected.target != channel:
                        return channel, local, selected.alternatives
                    from hashlib import sha256
                    incoming = {c.digest or sha256(c.read()).hexdigest() for c in local.candidates}
                    if incoming != {selected.digest}:
                        return Unit(goal, channel, issue, 'conflict', 'population.revision_conflict',
                                    alternatives=selected.alternatives)
            if selected.target == channel:
                break
    if restriction == 'missing':
        return channels[0], None, selected.alternatives
    target = selected.target
    if target not in channels:
        return Unit(goal, target, issue, 'conflict', 'population.channel_mismatch')
    if not historical and (space.mode == 'refresh' or space.reuse == 'validate') and space.network_allowed(target):
        return target, None, selected.alternatives
    task, args = series_request(space, goal, options, target, issue, policy)
    req = requirements_for(task, args, space.routes)
    refs = () if restriction else selected.records_refs
    if policy.execution == 'required' or policy.mode == 'rebuild':
        refs = ()
    parent = selected.original
    if not parent and (not refs or 'originals' in goal.retain):
        return Unit(goal, target, issue, 'missing', 'population.parent_unavailable')
    needed = project(refs, goal) if refs else ()
    if parent and (not refs or 'originals' in goal.retain):
        needed += (parent,)
    probes = tuple((r, space.store.probe(r)) for r in needed)
    if any(state == 'conflict' for _, state in probes):
        return Unit(goal, target, issue, 'conflict', 'population.member_changed')
    if any(state == 'missing' for _, state in probes):
        if not refs or not parent or goal.scope.pinned or space.store.probe(parent) in ('missing', 'conflict'):
            return Unit(goal, target, issue, 'missing', 'population.member_unavailable')
        refs = ()
        probes = ((parent, space.store.probe(parent)),)
    restore = tuple(r for r, state in probes if state == 'restorable')
    action = 'restore' if restore else 'reuse' if refs else 'compute'
    return target, Resolution(req, action, selected.reason, original=parent,
                              derived=refs, restore=restore), selected.alternatives


def _detached_record(access, goal, choice, policy):
    """A retained observation may outlive its technical parent, never replace it."""
    req = choice.requirement
    if (goal.output != 'records' or set(goal.retain) - {'records'} or goal.case or policy.mode == 'rebuild'
            or policy.execution == 'required' or req.route.entry_role != 'readables'
            or choice.action not in ('missing', 'compute') or choice.derived or choice.records
            or req.options.get('force') or req.options.get('policy')):
        return choice
    from stratbox.sdk.space.acquisition.records import record_eligible
    refs = _edition(access.inventory(req.route.prefix, 'records'), req.route, req.issue)
    if len(refs) != 1:
        return choice
    ref, = refs
    if (ref.metadata.get('schema') != 'source-observations.v1'
            or not record_eligible(access.space, ref, req.route.target, req.options.get('parameters') or {})):
        return choice
    # Another occurrence or later delivery invalidates this shortcut even when
    # the body of that delivery has disappeared.
    for role in ('originals', 'readables'):
        rows = _edition(access.inventory(req.route.prefix, role), req.route, req.issue)
        if rows and (rows[0].prefix, rows[0].revision) != (ref.prefix, ref.revision):
            return choice
    from stratbox.shared.data.dbf import DBFPreservationPolicy
    from stratbox.shared.data.codecs.identity import fingerprint
    current = _edition(access.inventory(req.route.prefix, 'readables'), req.route, req.issue)
    parent = next((item for item in current if item.key == ref.parent_path), None)
    if (parent is None or parent.role != 'readables'
            or parent.metadata.get('policy') != fingerprint(DBFPreservationPolicy())
            or not parent.metadata.get('source_sha256')
            or parent.metadata['source_sha256'] != ref.metadata.get('source_sha256')):
        return choice
    state = access.space.store.probe(ref)
    if state == 'missing':
        return choice
    action = 'restore' if state == 'restorable' else 'conflict' if state == 'conflict' else 'reuse'
    return Resolution(req, action, 'Pinned observations with independent source proof.',
                      restore=refs if action == 'restore' else (), records=refs)


def _unit(space, access, goal, options, issue, policy, selection):
    target, resolved, alternatives = goal.target, None, ()
    if (target in CHANNELS or target == FAMILY) and goal.output == 'records':
        decision = _population(space, access, goal, options, issue, policy, selection)
        if isinstance(decision, Unit):
            return decision
        target, resolved, alternatives = decision
    task, args = series_request(space, goal, options, target, issue, policy)
    route = space.routes.resolve(target, args.get('asset_id'), purpose=args['representation'])
    profile = source_profile(route)
    if task in (EXTRACT, REFRESH):
        if not profile.reader or goal.use == 'analytical' and not profile.calculable:
            return Unit(goal, target, issue, 'unsupported', 'space.no_record_method')
        parameters = args.get('parameters') or {}
        if any(not parameters.get(key) for key in profile.requires):
            return Unit(goal, target, issue, 'unsupported', 'space.method_parameters_required')
        if goal.output == 'records' and goal.select and set(goal.select) != {profile.table}:
            return Unit(goal, target, issue, 'unsupported', 'space.unknown_table')
    if goal.use not in ('source', 'analytical', 'presentation'):
        return Unit(goal, target, issue, 'unsupported', 'space.unknown_use')
    if not resolved:
        opts = dict(args, _execute=policy.execution == 'required', _local=profile.local_only)
        resolved = resolve_series(task, opts, access)
    resolved = _detached_record(access, goal, resolved, policy)
    if resolved.action in ('missing', 'conflict', 'historical_input_required', 'policy_blocked', 'unsupported'):
        return Unit(goal, target, issue, resolved.action, resolved.reason, task,
                    source=resolved, alternatives=alternatives)
    if resolved.restore and not policy.restore:
        return Unit(goal, target, issue, 'policy_blocked', 'space.restore_forbidden', task, source=resolved)
    route_choice = bind(space._catalog, goal, task, profile, resolved, policy)
    answer = route_choice.answer
    if not answer.binding:
        return Unit(goal, target, issue, answer.status, 'space.no_admissible_transition',
                    task, source=resolved, route=route_choice, alternatives=alternatives)
    action = resolved.action
    if route_choice.projected:
        action = 'restore' if any(r in resolved.restore for r in route_choice.projected) else 'reuse'
    elif action == 'reuse':
        action = 'compute'
    issue = args.get('issue') or (resolved.candidates[-1].issue if resolved.candidates else
            resolved.members[0].metadata.get('issue', '') if resolved.members else '')
    identity = logical((task, args, route_choice.variant, resolved.members, resolved.validation, goal.use, action,
                        [(c.issue, c.incoming.stamp, c.digest) for c in resolved.candidates],
                        route_choice.projected))
    return Unit(goal, target, issue, action, resolved.reason, task, freeze(args), resolved,
                route_choice, request_digest(identity), alternatives)


def _share(space, units, policy):
    """Combine ordered O, T and R requests only on the same cold occurrence."""
    if policy.execution == 'required':
        return units
    by_delivery = {}
    for index, unit in enumerate(units):
        if (not unit.admissible or unit.action not in ('admit', 'fetch', 'compute')
                or unit.route.projected or unit.goal.operation or unit.goal.case
                or unit.goal.output == 'wiki' or unit.arguments.get('force')
                or unit.source.derived or unit.source.records):
            continue
        args = {k: v for k, v in unit.arguments.items() if k not in ('representation', 'retain_original')}
        identity = request_digest(logical((args, unit.target, unit.issue, unit.goal.use,
             unit.source.members, unit.source.validation, unit.goal.scope.pinned, unit.goal.scope.known_at, unit.goal.scope.published_by,
             [(c.issue, c.incoming.stamp, c.digest) for c in unit.source.candidates])))
        by_delivery.setdefault(identity, []).append(index)
    for indices in by_delivery.values():
        outputs = {units[i].goal.output for i in indices}
        if len(outputs) < 2:
            continue
        highest = 'records' if 'records' in outputs else 'readables'
        head = next(i for i in indices if units[i].goal.output == highest)
        owner = units[head]
        if 'readables' in outputs and owner.arguments.get('representation') != 'readables':
            continue
        if any(units[i].arguments.get('retain_original') is False for i in indices):
            continue
        required = {role for i in indices for role in units[i].goal.retain} | (outputs - {highest})
        args = dict(owner.arguments)
        if 'originals' in required:
            args['retain_original'] = True
        goal = replace(owner.goal, retain=tuple(sorted(required)))
        req = requirements_for(owner.task, args, space.routes)
        source = replace(owner.source, requirement=req)
        route = bind(space._catalog, goal, owner.task, source_profile(req.route), source, policy)
        if not route.answer.binding:
            continue
        key = request_digest([owner.work_key, sorted(required)])
        units[head] = replace(owner, route=route, source=source, arguments=freeze(args))
        for index in indices:
            units[index] = replace(units[index], producer=head, work_key=key)
    return units


def resolve_goals(space, plan, *, access=None, check=None):
    """Evaluate one bounded selection without admitting or restoring anything."""
    access = access or InventoryAccess(space)
    units = []
    deadline = monotonic() + 120
    for goal, options in zip(plan.goals, thaw(plan.arguments)['inputs'], strict=True):
        issues = goal.scope.issues or ('',)
        selections = {}
        if ((goal.target in CHANNELS or goal.target == FAMILY) and goal.output == 'records'
                and goal.scope.issues and options.get('material') is None and not options.get('force')):
            channels = tuple(CHANNELS) if goal.target == FAMILY else (goal.target,)
            choices = space.select_population(issues=issues, channels=channels, known_at=goal.scope.known_at,
                        published_by=goal.scope.published_by, pinned=goal.scope.pinned, preview=True,
                        revisions=options.get('revisions'))
            selections = {item.issue: item for item in choices}
        for issue in issues:
            if check:
                check()
            if monotonic() > deadline:
                unit = Unit(goal, goal.target, issue, 'budget_exhausted', 'space.planning_deadline')
            else:
                try:
                    unit = _unit(space, access, goal, options, issue, plan.policy, selections.get(issue))
                except (ValueError, KeyError, OSError, StratboxError) as exc:
                    unit = Unit(goal, goal.target, issue, _problem(exc), str(exc)[:240])
            units.append(unit)
    units = _share(space, units, plan.policy)
    remote = any(u.source and (u.source.action in {'fetch', 'revalidate'} or u.source.follow_up) for u in units)
    scope = space._access_digest() if remote else None
    witness = request_digest(logical((plan.digest, [unit.signature() for unit in units], scope)))
    return ResolutionPlan(plan.digest, witness, tuple(units))
