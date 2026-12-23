"""Compile immutable source alternatives into a bounded proof and work graph."""
from __future__ import annotations

from dataclasses import dataclass

from stratbox.sdk.space.planning.goals import ACQUIRE, CONVERT, EXTRACT, PAIR, REFRESH
from stratbox.sdk.space.planning.solver import Answer, Choice, Work, solve


@dataclass(frozen=True)
class RouteChoice:
    operation: str
    variant: str
    answer: Answer
    projected: tuple = ()


def project(refs, goal):
    """Select ordered user members. Technical preservation accompanies each CSV."""
    requested = tuple(ref for ref in refs if ref.role == goal.output
                      and not ref.member.endswith('.preservation.json'))
    if not goal.select:
        return requested
    selected = []
    for name in goal.select:
        matched = tuple(ref for ref in requested
                        if ref.metadata.get('descriptor', {}).get('table', ref.member.split('/')[0]) == name)
        if not matched:
            raise ValueError('space.missing_requested_member')
        selected.extend(matched)
    return tuple(selected)


def _members(resolution, goal):
    refs = resolution.members
    requested = project(refs, goal) if any(r.role == goal.output for r in refs) else ()
    required = set(goal.retain) - {goal.output}
    if not requested or required - {ref.role for ref in refs}:
        return ()
    if goal.output == 'technical':
        required.add('technical')
    return tuple(ref for ref in refs if ref in requested or ref.role in required)


def _catalog(snapshot, operation, target, case):
    variants = snapshot.transitions.find(operation=operation, target=target)
    return tuple(v for v in variants if not case or v.case == case)


def bind(snapshot, goal, task, profile, resolution, policy):
    """Place retained roles beside the final goal and solve a whole method at once."""
    requirement = resolution.requirement
    route = requirement.route
    if task == 'operation.records.open':
        variants = snapshot.transitions.find(operation=task, target=route.target, case='dataset',
                                             asset_id=route.asset_id)
        ref, = resolution.records
        choices = tuple(Choice(v.digest, facts=(('issue', requirement.issue),),
                               pending=('record_content',),
                               work=(Work(ref.key, size=ref.size, decodes=1,
                                          writes=int(bool(resolution.restore))),)) for v in variants)
        answer = solve('goal', {'goal': choices or (Choice(task, rejection='unsupported'),)})
        digest = dict(answer.binding.steps)['goal'] if answer.binding else ''
        return RouteChoice(task, digest, answer, resolution.records)
    technical = route.entry_role == 'technical'
    capture = profile.family == 'capture' and requirement.interpret
    operation = EXTRACT if task == REFRESH else task
    case = {EXTRACT: 'tables' if capture or technical else 'material',
            CONVERT: 'material', PAIR: 'material', ACQUIRE: 'selection'}.get(operation)
    variants = _catalog(snapshot, operation, route.target, case)
    if goal.case:
        variants = tuple(v for v in variants if v.case == goal.case)
    if not variants:
        failed = solve('goal', {'goal': (Choice(operation, rejection='unsupported'),)})
        return RouteChoice(operation, '', failed)
    known = _members(resolution, goal)
    graph = {}
    external = resolution.action in ('fetch', 'revalidate') or bool(resolution.follow_up)
    unavailable = resolution.action if resolution.action in (
        'missing', 'unsupported', 'policy_blocked', 'conflict', 'historical_input_required') else ''
    original = resolution.original
    restoring = {r.key for r in resolution.restore}

    def use(refs):
        names = []
        for ref in refs:
            key = ref.key
            names.append(key)
            restore = key in restoring
            graph[key] = (Choice('restore' if restore else 'verify',
                facts=(('issue', ref.metadata.get('issue', '')),),
                rejection='policy_blocked' if restore and not policy.restore else '',
                work=(Work(key, size=ref.size, writes=int(restore)),)),)
        return tuple(names)

    if original:
        graph['source'] = (Choice('original', use((original,))),)
    else:
        source = 'publisher' if external else 'supplied' if requirement.supplied else 'incoming'
        available = external or requirement.supplied or resolution.candidates
        save = requirement.writes_original
        graph['source'] = (Choice(source,
            rejection=unavailable or ('policy_blocked' if save and 'originals' in policy.forbid
                else '' if available else 'missing'),
            pending=('publisher_identity', 'carrier') if external else ('carrier',),
            work=(Work('receive', requests=int(external), writes=int(save)),)),)
    graph['originals'] = (Choice('accept_parent', ('source',)),)
    if technical:
        pair = resolution.derived
        methods = _catalog(snapshot, CONVERT, route.target, 'material')
        technical_choices = []
        if pair:
            technical_choices.append(Choice('verified_pair', use(pair)))
        for method in methods:
            technical_choices.append(Choice(method.digest, ('source',),
                rejection='policy_blocked' if 'technical' in policy.forbid else '',
                work=(Work('convert', decodes=1, writes=2),), pending=('csv_companion',),
                priority=int(bool(pair))))
        graph['technical'] = tuple(technical_choices)
    direct = []
    if known and policy.execution == 'allow_reuse' and goal.output != 'wiki':
        direct.append(Choice('accepted', use(known)))
    dependencies = ('technical',) if technical else ('source',)
    if task == ACQUIRE:
        dependencies = ('originals',)
    if task == PAIR and requirement.writes_original:
        dependencies = ('originals',)
    if task == REFRESH:
        if resolution.records:
            graph['records'] = (Choice('read_verified', use(resolution.records)),)
        else:
            graph['records'] = tuple(Choice(v.digest, dependencies,
                work=(Work('extract', decodes=1, writes=1),)) for v in variants)
        dependencies = ('records',)
    dependencies = tuple(dict.fromkeys((*dependencies, *(
        position for position in goal.retain if position != goal.output))))
    for variant in variants:
        direct.append(Choice(variant.digest, dependencies, rejection=unavailable,
            priority=2 if known else 0,
            work=(Work('commit', decodes=int(requirement.interpret), writes=(len(goal.select) or 1) if task == PAIR else 1),),
            pending=('selected_tables',) if task == PAIR else ('output_contract',)))
    graph['goal'] = tuple(direct)
    result = solve('goal', graph)
    selected = dict(result.binding.steps).get('goal') if result.binding else None
    if selected == 'accepted':
        return RouteChoice(operation, variants[0].digest, result, known)
    return RouteChoice(operation, selected or '', result)
