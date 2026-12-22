"""Managed inventory adapter. Bind pure named intent without admitting bodies or writers."""
from __future__ import annotations

from datetime import datetime
from types import MappingProxyType

from stratbox.actions.preparation.goals import Request
from stratbox.actions.preparation.lowering import lower
from stratbox.actions.preparation.selection import close, service
from stratbox.actions.preparation.sharing import Entrance
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxError

from ..acquisition.groups import qualify
from ..acquisition.sources import _check_pin
from ..contracts import SpacePlan
from ..intake.recognition import partition
from .goals import plan_digest
from .inventory import InventoryAccess
from .review import Decision, SpaceReview

TASK = 'statistical.goals'


def intent(space, request):
    from stratbox.actions.preparation.goals import references
    parents = {g.key: g for g in request.goals}
    for goal in request.goals:
        for ref in references(goal.inputs):
            source = parents[ref.goal]
            if source.action and ref.port not in space._catalog.actions.get(source.action).outputs:
                raise ValueError('goals.unknown_port')
    goals = tuple(close(space._catalog, request, g) for g in request.goals)
    arguments = MappingProxyType({'request': request, 'demands': goals})
    return SpacePlan(space._binding, TASK, arguments, plan_digest(TASK, arguments, (), None),
                     catalog_identity=space._catalog.identity, placement_identity=space.routes.digest)


def _eligible_at(metadata, cut):
    if cut is None:
        return True
    for name in ('known_at', 'observed_at', 'published_at', 'published_on'):
        if metadata.get(name):
            instant = datetime.fromisoformat(str(metadata[name]).replace('Z', '+00:00'))
            if instant.tzinfo is None:
                if instant.date() > cut.date():
                    return False
            elif instant > cut:
                return False
    return True


def _local(space, access, request, goal, demand, route, position, pin):
    day = demand.issue
    prefix = '/'.join((route.prefix, partition(route, day), route.slot))
    if pin is not None:
        refs = (space.store.inspect_member(pin),)
    else:
        refs = access.inventory(prefix, position)
    reason = 'missing'
    for ref in reversed(refs):
        meta = ref.metadata
        if (ref.role != position or meta.get('issue', meta.get('issue_id')) != day
                or meta.get('target') != goal.target or meta.get('asset_id') != route.asset_id):
            continue
        try:
            if not _eligible_at(meta, request.known_at):
                reason = 'historical_input_required'
                continue
            if position == 'records':
                profile = meta.get('profile_id')
                if profile is None:
                    continue
                _, coverage = qualify(space, ref, profile, meta['selection_id'], 'source')
                owner = service(space._catalog, goal.target)
                if (hasattr(owner, 'covers_regions') and not owner.covers_regions(
                        goal.target, day, coverage, profile, demand.profile, demand.regions)):
                    reason = 'insufficient_region_scope'
                    continue
                if (not owner.covers(goal.target, day, coverage, demand.profile, members=goal.select or ())
                        or 'records' in goal.retain and profile != demand.profile):
                    reason = 'insufficient_coverage'
                    continue
            else:
                if goal.inputs.get('format') and meta.get('format') != goal.inputs['format']:
                    reason = 'format_mismatch'
                    continue
                _check_pin(space, route, ref, day, goal.inputs.get('sha256'))
            if space.store.probe(ref) not in ('ready', 'restorable'):
                return Entrance(position, rejection='unusable')
            return Entrance(position, fingerprint((demand.partition, ref.key, ref.sha256)), ref, ref.size,
                            pending=('verify_bytes',))
        except (ValueError, KeyError, TypeError, StratboxError):
            reason = 'unusable'
    return Entrance(position, rejection=reason)


def _observe(space, access, request, goal, demand):
    if not demand.series or demand.problem:
        return ()
    inputs = goal.inputs
    for case in ('material', 'dataset'):
        if case in inputs:
            return (Entrance(case, demand.partition, pending=('validate_' + case,)),)
    route = space.routes.resolve(goal.target, purpose='originals')
    pin = inputs.get('reference')
    if pin is not None:
        from stratbox.shared.data.space.refs import FileRef
        if not isinstance(pin, FileRef) or pin.space_id != space.space_id:
            return (Entrance('reference', rejection='foreign_pin'),)
    force_remote = 'selection' in inputs or 'listing' in inputs
    local = not force_remote and (space.mode != 'refresh' or pin is not None or request.network == 'offline')
    choices = []
    for position in ('records', 'originals'):
        allows = local and position in goal.read_from and (pin is None or pin.role == position)
        if position == 'records' and ('originals' in goal.retain or not demand.fields or 'sha256' in inputs):
            allows = False
        if allows:
            try:
                local_entry = _local(space, access, request, goal, demand, route, position, pin)
            except (FileNotFoundError, KeyError, ValueError, StratboxError) as error:
                if str(error).startswith('space.inventory_limit'):
                    raise ValueError('goals.budget_exhausted') from error
                local_entry = Entrance(position, rejection='unusable')
            choices.append(local_entry)
        else:
            choices.append(Entrance(position, rejection='policy_blocked'))
    online = (pin is None and 'external' in goal.read_from and request.network != 'offline'
              and (request.network == 'registered' or goal.target.startswith('cbr.'))
              and space.network_allowed(goal.target))
    pending = ('verify_asset',) if 'selection' in inputs else ('select_issue', 'verify_asset')
    choices.append(Entrance('external', demand.partition, rejection='' if online else 'policy_blocked',
                            pending=pending))
    return tuple(choices)


def bind(space, plan):
    request = plan.arguments['request']
    if not isinstance(request, Request) or intent(space, request).digest != plan.digest:
        raise ValueError('space.binding_changed')
    demands, access = plan.arguments['demands'], InventoryAccess(space)
    inventory = {g.key: _observe(space, access, request, g, d)
                 for g, d in zip(request.goals, demands)}
    return lower(request, demands, inventory, (plan.binding, plan.digest, space._access_digest()))


def inspect(space, plan):
    graph = bind(space, plan)
    items = []
    for goal, row in zip(plan.arguments['request'].goals, graph.routes):
        case = row.entrance.case if row.entrance else ''
        action = row.rejection or {'records': 'reuse', 'originals': 'compute',
                                    'external': 'fetch'}.get(case, 'compute')
        items.append(Decision(goal.target or '', row.demand.issue, action, goal.result or 'value',
                              goal.key, row.rejection, len(row.demand.fields), goal.key,
                              goal.action or '', case))
    return SpaceReview(plan, tuple(items), not any(r.rejection for r in graph.routes), (graph,),
                       access_digest=space._access_digest())


def from_build(space, options):
    """Adapt dated registered source builds requiring transient positions or typed products."""
    from stratbox.actions.preparation.goals import Goal
    from stratbox.actions.preparation.selection import product_for
    from .goals import bounded
    target = options.get('target')
    if not isinstance(target, str) or not (options.get('issue') or options.get('aligned_date')):
        return None
    if options.get('output') not in ('wiki', 'aligned', 'standardised') and not options.get('aligned_date') and not (
            options.get('profile') and 'record_scope' not in options):
        return None
    try:
        record = space._catalog.domains.get(target, kind='series')
    except (StratboxError, ValueError):
        return None
    if not getattr(record, 'statistical_service', None):
        return None
    if options.keys() - {'target', 'issue', 'output', 'goal_id', 'product', 'profile', 'retain', 'forbid',
                         'format', 'filename', 'material', 'scope', 'view_parameters', 'product_format',
                         'records_only', 'known_at', 'select', 'aligned_date', 'retain_original', 'regions', 'parameters'}:
        return None
    result = options.get('output', 'records')
    if result == 'wiki' and options.get('product', True) not in (True, product_for(space._catalog, target)):
        raise ValueError('space.inapplicable_goal')
    retained = bounded(options.get('retain', ()), scalar=True)
    if options.get('retain_original'):
        retained += ('originals',)
    if result in ('wiki', 'records', 'originals'):
        retained = tuple(dict.fromkeys((*retained, result)))
    arguments = {key: options[key] for key in ('material', 'format', 'filename') if key in options}
    params = dict(options.get('parameters') or {})
    params.update(options.get('view_parameters') or {})
    if options.get('product_format'):
        params['format'] = options['product_format']
    if options.get('records_only') and arguments:
        raise ValueError('space.inapplicable_record_entrance')
    goal = Goal(options.get('goal_id', 'goal-0'), result=result, target=target, issue=options.get('issue'),
                aligned_date=options.get('aligned_date'), profile=options.get('profile'), scope=options.get('scope'),
                inputs=arguments, parameters=params, select=options.get('select'), retain=retained,
                regions=options.get('regions'),
                read_from=('records',) if options.get('records_only') else None)
    return intent(space, Request((goal,), known_at=options.get('known_at'), network=space.network,
                                 forbid=bounded(options.get('forbid', ()), scalar=True)))
