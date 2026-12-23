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


def _local_at(metadata, cut):
    """The first local receipt bounds a manually supplied workbook's availability."""
    if cut is None:
        return True
    if not any(metadata.get(k) for k in ('known_at', 'observed_at', 'published_at')):
        if not metadata.get('received_at'):
            return False
        metadata = dict(metadata, known_at=metadata['received_at'])
    return _eligible_at(metadata, cut)


def _joint_edition(access, request, goal, demand, route):
    """Pick a source before the requested role, including when that role disappeared."""
    if (not demand.table or demand.edition or goal.inputs.get('sha256')
            or not {'records', 'originals'} <= set(goal.read_from)):
        return None
    prefix = '/'.join((route.prefix, partition(route, demand.issue), route.slot))
    selections = {'full'}
    if demand.periods or demand.regions:
        selections.add(fingerprint((demand.periods, demand.regions)))
    candidates = []
    for position in ('records', 'originals'):
        for ref in reversed(access.inventory(prefix, position)):
            meta = ref.metadata
            issue = meta.get('issue') or ('rolling' if route.partition == 'rolling' else '')
            if (meta.get('target') != goal.target or meta.get('asset_id') != route.asset_id
                    or issue != demand.issue or not _local_at(meta, request.known_at)):
                continue
            if position == 'records':
                descriptor = meta.get('descriptor')
                if not descriptor or meta.get('selection_id') not in selections:
                    continue
                edition = descriptor['edition']
            else:
                if not ref.member.startswith('source.'):
                    continue
                edition = ref.sha256
            candidates.append((ref, edition))
            break
    if not candidates:
        return None
    order = access.delivery_order
    return max(candidates, key=lambda pair: order.get(pair[0].key, 0))[1]


def _local(space, access, request, goal, demand, route, position, pin, joint_edition=None):
    day = demand.issue
    prefix = '/'.join((route.prefix, partition(route, day), route.slot))
    if pin is not None:
        refs = (space.store.inspect_member(pin),)
    else:
        refs = access.inventory(prefix, position)
    reason = 'missing'
    refs = tuple(reversed(refs))
    if demand.table and position == 'records':
        if not demand.edition and pin is None and not joint_edition:
            # A correction can arrive with just one tab. Do not mix it with an older sibling.
            eligible = {'full'}
            if demand.periods or demand.regions:
                eligible.add(fingerprint((demand.periods, demand.regions)))
            latest = next((r.metadata['descriptor']['edition'] for r in refs
                           if r.metadata.get('target') == demand.series
                           and r.metadata.get('asset_id') == route.asset_id
                           and r.metadata.get('issue') == day and r.metadata.get('descriptor')
                           and r.metadata.get('selection_id') in eligible
                           and _local_at(r.metadata, request.known_at)), None)
            refs = tuple(r for r in refs if r.metadata.get('descriptor', {}).get('edition') == latest)
        refs = tuple(sorted(refs, key=lambda ref: ref.metadata.get('descriptor', {}).get('table') != demand.table))
    for ref in refs:
        meta = ref.metadata
        actual = meta.get('issue', meta.get('issue_id'))
        if day == 'rolling' and route.partition == 'rolling' and not actual:
            actual = 'rolling'
        if (ref.role != position or actual != day
                or meta.get('target') != goal.target or meta.get('asset_id') != route.asset_id):
            continue
        try:
            edition = demand.edition or joint_edition
            if edition and (ref.sha256 if position == 'originals'
                            else meta.get('descriptor', {}).get('edition')) != edition:
                continue
            eligible_at = _local_at if demand.table or day == 'rolling' else _eligible_at
            if not eligible_at(meta, request.known_at):
                reason = 'historical_input_required'
                continue
            if position == 'records':
                profile = meta.get('profile_id')
                if profile is None:
                    continue
                if demand.table:
                    desc = meta.get('descriptor', {})
                    if desc.get('table') not in (demand.table, demand.fields[0]):
                        continue
                    if profile not in service(space._catalog, goal.target).profiles(goal.target):
                        continue
                    scopes = {'full'}
                    if demand.periods or demand.regions:
                        scopes.add(fingerprint((demand.periods, demand.regions)))
                    if meta.get('selection_id') not in scopes:
                        continue
                _, coverage = qualify(space, ref, profile, meta['selection_id'], 'source')
                owner = service(space._catalog, goal.target)
                if (hasattr(owner, 'covers_regions') and not owner.covers_regions(
                        goal.target, day, coverage, profile, demand.profile, demand.regions)):
                    reason = 'insufficient_region_scope'
                    continue
                if not demand.table and (not owner.covers(goal.target, day, coverage, demand.profile, members=goal.select or ())
                        or 'records' in goal.retain and profile != demand.profile):
                    reason = 'insufficient_coverage'
                    continue
            else:
                if goal.inputs.get('format') and meta.get('format') != goal.inputs['format']:
                    reason = 'format_mismatch'
                    continue
                _check_pin(space, route, ref, None if day == 'rolling' else day, goal.inputs.get('sha256'))
            if space.store.probe(ref) not in ('ready', 'restorable'):
                return Entrance(position, rejection='unusable')
            return Entrance(position, fingerprint((demand.partition, ref.key, ref.sha256)), ref, ref.size,
                            pending=('verify_bytes',))
        except (ValueError, KeyError, TypeError, StratboxError):
            if demand.table:
                return Entrance(position, rejection='unusable')
            reason = 'unusable'
    return Entrance(position, rejection=reason)


def _observe(space, access, request, goal, demand):
    if not demand.series or demand.problem:
        return ()
    inputs = goal.inputs
    if request.known_at and (demand.table or demand.issue == 'rolling') and (
            'dataset' in inputs or 'material' in inputs):
        return (Entrance('provided', rejection='historical_input_required'),)
    for case in ('material', 'dataset'):
        if case in inputs:
            from stratbox.actions.preparation.goals import Ref
            if isinstance(inputs[case], Ref):
                return (Entrance('linked', demand.partition),)
            return (Entrance(case, demand.partition, pending=('validate_' + case,)),)
    route = space.routes.resolve(goal.target, purpose='originals')
    pin = inputs.get('reference')
    if pin is not None:
        from stratbox.shared.data.space.refs import FileRef
        if not isinstance(pin, FileRef) or pin.space_id != space.space_id:
            return (Entrance('reference', rejection='foreign_pin'),)
    if goal.result == 'readables' and pin is not None and pin.role == 'readables':
        meta = pin.metadata
        if (meta.get('target') != goal.target or meta.get('issue') != demand.issue
                or meta.get('asset_id') != route.asset_id or not _local_at(meta, request.known_at)):
            return (Entrance('readables', rejection='incompatible_evidence'),)
        return (Entrance('readables', demand.partition, reference=pin, size=pin.size,
                         pending=('verify_review',)),)
    force_remote = 'selection' in inputs or 'listing' in inputs
    local = not force_remote and (space.mode != 'refresh' or pin is not None or request.network == 'offline')
    choices = []
    joint = None
    if local and pin is None and not demand.codec:
        try:
            joint = _joint_edition(access, request, goal, demand, route)
        except ValueError as error:
            if str(error).startswith('space.inventory_limit'):
                raise ValueError('goals.budget_exhausted') from error
            raise
    for position in ('records', 'originals'):
        allows = local and position in goal.read_from and (pin is None or pin.role == position)
        if position == 'records' and ('originals' in goal.retain or not demand.fields or 'sha256' in inputs):
            allows = False
        if allows:
            try:
                if demand.codec:
                    from ..acquisition.compact import local as compact_entry
                    local_entry = compact_entry(space, access, request, demand, route, position, pin, _local_at)
                else:
                    local_entry = _local(space, access, request, goal, demand, route, position, pin, joint)
            except (FileNotFoundError, KeyError, ValueError, StratboxError) as error:
                if str(error).startswith('space.inventory_limit'):
                    raise ValueError('goals.budget_exhausted') from error
                local_entry = Entrance(position, rejection='unusable')
            choices.append(local_entry)
        else:
            choices.append(Entrance(position, rejection='policy_blocked'))
    if demand.codec and all(not e.rejection for e in choices):
        # A detached table carries no proof that it is the requested original's edition.
        table, source = (e.reference for e in choices)
        if getattr(table, 'metadata', {}).get('source_sha256') != source.sha256:
            return tuple(Entrance(e.case, rejection='revision_conflict') for e in choices)
    if demand.codec and any(e.rejection in ('unusable', 'revision_conflict') for e in choices):
        return tuple(Entrance(e.case, rejection=e.rejection or 'unresolved_edition') for e in choices)
    online = (not (request.known_at and (demand.table or demand.issue == 'rolling'))
              and pin is None and 'external' in goal.read_from and request.network != 'offline'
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
    # A source occurrence can use multiple retained groups, but every accepted
    # table must come from the same material. A correction invalidates older siblings.
    batches = {}
    for demand in demands:
        if not demand.table:
            continue
        selected = next((e.reference for e in inventory[demand.key]
                         if e.case == 'records' and not e.rejection), None)
        if selected and demand.codec:
            meta = getattr(selected, 'metadata', {})
            if meta.get('source_sha256'):
                batches.setdefault(demand.partition, set()).add(meta['source_sha256'])
        elif selected:
            batches.setdefault(demand.partition, set()).add(selected.metadata['descriptor']['edition'])
    for demand in demands:
        if demand.partition not in batches:
            continue
        editions = batches[demand.partition]
        choices = []
        for entry in inventory[demand.key]:
            if entry.case == 'originals' and entry.reference and entry.reference.sha256 not in editions:
                entry = Entrance('originals', rejection='edition_conflict')
            if entry.case == 'records' and len(editions) > 1:
                entry = Entrance('records', rejection='edition_conflict')
            choices.append(entry)
        inventory[demand.key] = tuple(choices)
    # A missing sibling may force a single common publisher request. A fresh
    # transfer has no digest until acquisition, so never splice it into a local cut.
    for partition_id in {d.partition for d in demands if d.table and not d.edition}:
        keys = [d.key for d in demands if d.partition == partition_id and d.series]
        if len(keys) < 2:
            continue
        def available(key, cases):
            return any(not e.rejection and e.case in cases for e in inventory[key])
        remote = (all(available(k, ('external',)) for k in keys)
                  and any(not available(k, ('records', 'originals')) for k in keys))
        for key in keys:
            inventory[key] = tuple(Entrance(e.case, rejection='edition_conflict')
                                   if (e.case == 'external') != remote and e.case in (
                                       'records', 'originals', 'external') and not e.rejection else e
                                   for e in inventory[key])
    return lower(request, demands, inventory, (plan.binding, plan.digest, space._access_digest()))


def inspect(space, plan):
    graph = bind(space, plan)
    items = []
    for goal, row in zip(plan.arguments['request'].goals, graph.routes):
        case = row.entrance.case if row.entrance else ''
        action = row.rejection or {'records': 'reuse', 'readables': 'reuse', 'originals': 'compute',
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
    if not isinstance(target, str) or not (options.get('issue') or options.get('aligned_date') or options.get('table')):
        return None
    if options.get('output') == 'readables':
        keys = {'material', 'filename', 'format', 'reference', 'publication', 'claim', 'review'}
        if options.keys() - keys - {'issue', 'target', 'output', 'goal_id', 'parameters', 'forbid',
                                     'retain', 'known_at'}:
            raise ValueError('goals.invalid_transcription')
        goal = Goal(options.get('goal_id', 'goal-0'), result='readables', target=target,
                    issue=options.get('issue'), inputs={k: options[k] for k in keys if k in options},
                    parameters=options.get('parameters', {}), retain=bounded(options.get('retain', ()), scalar=True))
        return intent(space, Request((goal,), known_at=options.get('known_at'), network=space.network,
                                     read_from=('readables', 'originals', 'external'),
                                     forbid=bounded(options.get('forbid', ()), scalar=True)))
    if not options.get('table') and options.get('output') not in ('wiki', 'aligned', 'standardised') and not options.get('aligned_date') and not (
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
                         'records_only', 'known_at', 'select', 'aligned_date', 'retain_original', 'regions', 'parameters', 'table', 'edition', 'periods'}:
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
                regions=options.get('regions'), table=options.get('table'), edition=options.get('edition'),
                periods=options.get('periods', ()),
                read_from=('records',) if options.get('records_only') else None)
    return intent(space, Request((goal,), known_at=options.get('known_at'), network=space.network,
                                 forbid=bounded(options.get('forbid', ()), scalar=True)))
