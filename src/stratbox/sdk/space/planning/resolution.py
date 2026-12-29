"""Pure source choices. Execution gets the same answer as a review of the same inventory."""
from __future__ import annotations

from dataclasses import dataclass, replace

from stratbox.domains.russia.rosstat.common.population.editions import CHANNELS as POPULATION_CHANNELS
from stratbox.sdk.space.planning.inventory import InventoryAccess, inspect_inputs, _edition
from stratbox.sdk.space.planning.requirements import requirements_for
from stratbox.sdk.space.acquisition.sources import OFFICES, as_text


@dataclass(frozen=True)
class Policy:
    online: bool
    refresh: bool
    validate: bool

    @classmethod
    def for_source(cls, space, target, *, force=False, local=False):
        online = not local and space.network_allowed(target)
        return cls(online, online and (force or space.mode == 'refresh'),
                   online and getattr(space, 'reuse', 'missing') == 'validate')

    def needs_remote(self, available):
        return self.online and (self.refresh or self.validate or not available)


def availability(states, *, compute, policy, manual=False, closed=True):
    """Apply the same precedence to a series, history day, regional input or form."""
    if 'conflict' in states:
        return 'conflict'
    if manual:
        return 'admit'
    ready = bool(states) and 'missing' not in states
    if policy.needs_remote(ready):
        return 'revalidate' if ready and not policy.refresh else 'fetch'
    if not ready:
        return 'missing' if closed else 'need_index'
    if 'restorable' in states:
        return 'restore'
    return 'compute' if compute else 'reuse'


@dataclass(frozen=True)
class Resolution:
    requirement: object
    action: str
    reason: str
    candidates: tuple = ()
    original: object = None
    derived: tuple = ()
    restore: tuple = ()
    follow_up: str | None = None
    records: tuple = ()
    # A validation candidate grants no reuse and cannot satisfy an output.
    validation: tuple | None = None

    @property
    def members(self):
        return self.records + self.derived + ((self.original,) if self.original is not None else ())


def resolve(requirement, view, policy):
    route = requirement.route
    if requirement.supplied:
        return Resolution(requirement, 'admit', 'Supplied material.')
    # A live-only page cannot deliver a capture at a caller-selected instant.
    historical = route.partition == 'capture' and requirement.issue is not None
    if historical:
        policy = Policy(False, False, False)
    if view.candidates:
        # Ordinary original delivery may be followed by an explicit publisher check.
        check = route.entry_role == 'originals' and policy.needs_remote(True)
        return Resolution(requirement, 'admit', 'Local delivery.', view.candidates,
                          follow_up=('fetch' if policy.refresh else 'revalidate') if check else None)

    original, derived = view.original, view.derived
    if original and derived:
        head = derived[0]
        if ((original.prefix, original.revision) != (head.prefix, head.revision)
                or original.sha256 != head.metadata.get('source_sha256')):
            if view.newer_derived:
                original = None
            else:
                derived = ()
    states = dict(view.states)
    selected = ((original,) if original else ()) + derived
    if any(states[ref.key] == 'conflict' for ref in selected):
        return Resolution(requirement, 'conflict', 'Data-space member changed.', original=original,
                          derived=derived)
    if original and states[original.key] == 'missing':
        original = None
    if any(states[ref.key] == 'missing' for ref in derived) or requirement.retain_original and not original:
        derived = ()
    selected = ((original,) if original else ()) + derived
    ready = bool(derived) or route.entry_role == 'originals'
    # A query for the latest dated release cannot establish currency from a local date alone.
    if view.matches_candidate:
        policy = Policy(False, False, False)
    latest = policy.online and requirement.issue is None and route.partition != 'rolling'
    validation = (view.validation if original and policy.online and policy.validate
                  and not policy.refresh else None)
    if latest:
        return Resolution(requirement, 'fetch', 'Publisher must identify the latest release.',
                          validation=validation)
    action = availability(tuple(states[ref.key] for ref in selected),
                          compute=(requirement.interpret and not (derived and route.target in POPULATION_CHANNELS)) or not ready, policy=policy)
    if historical and action == 'missing':
        return Resolution(requirement, 'historical_input_required',
                          'An exact capture requires the dated delivery or a verified local occurrence.')
    if action in {'fetch', 'revalidate', 'missing'}:
        return Resolution(requirement, action, 'Publisher check.' if policy.online else 'No usable local input.',
                          validation=validation if action == 'revalidate' else None)
    if derived and route.target == OFFICES:
        for field in ('captured_on', 'official_as_of'):
            value = requirement.options.get(field)
            if value is not None and derived[0].metadata.get(field) != as_text(value):
                raise ValueError('Requested dates contradict the accepted capture.')
    return Resolution(requirement, action, 'Selected confirmed delivery.', original=original, derived=derived,
                      restore=tuple(ref for ref in selected if states[ref.key] == 'restorable'))


def resolve_series(task, options, access: InventoryAccess):
    req = requirements_for(task, options, access.space.routes)
    policy = Policy.for_source(access.space, req.route.target, force=options.get('force', False))
    if options.get('_local') or options.get('_records_only'):
        policy = Policy(False, False, False)
    if options.get('force') and req.supplied:
        return Resolution(req, 'policy_blocked', 'A supplied material cannot prove a fresh publisher observation.')
    if options.get('force') and not policy.online and not req.supplied:
        return Resolution(req, 'policy_blocked', 'A fresh observation is outside the network policy.')
    if options.get('force') and req.route.partition == 'capture' and req.issue is not None and not req.supplied:
        return Resolution(req, 'policy_blocked', 'A live capture cannot replace a historical instant.')
    if options.get('_records_first'):
        retained = direct_records(req, access, policy)
        if retained is not None:
            return retained
        if options.get('_records_only'):
            return Resolution(req, 'missing', 'records.no_qualified_occurrence')
    view = inspect_inputs(req, access)
    if options.get('_execute') and task == 'operation.dbf.export_csv':
        view = replace(view, derived=())
    choice = resolve(req, view, policy)
    if options.get('_execute') and task == 'operation.series.acquire' and choice.action != 'conflict':
        if not policy.online or req.supplied or view.candidates or req.route.partition == 'capture':
            return Resolution(req, 'policy_blocked', 'Explicit acquisition requires a publisher selection.')
        return Resolution(req, 'fetch', 'Execute the requested publisher acquisition.',
                          validation=choice.validation)
    return _reuse_records(choice, access)


def profile_records(space, goal, args, policy):
    """Resolve an exact R request without constructing an acquisition requirement."""
    from stratbox.sdk.space.acquisition.groups import qualify
    from stratbox.sdk.space.planning.requirements import Requirement

    route = space.routes.resolve(goal.target, goal.scope.asset_id)
    req = Requirement('operation.records.open', route, args['issue'], True, False, False, args)
    ref = space.resolve(goal.target, 'records', req.issue, asset_id=route.asset_id,
                        profile=args['profile'], selection=args['record_scope'],
                        table=goal.select[0] if goal.select else None)
    _, coverage = qualify(space, ref, args['profile'], args['record_scope'], goal.use)
    if policy.coverage == 'complete' and not coverage.complete:
        return Resolution(req, 'missing', 'records.incomplete_scope')
    state = space.store.probe(ref)
    if state not in ('ready', 'restorable'):
        return Resolution(req, 'missing' if state == 'missing' else 'conflict', 'records.' + state)
    return Resolution(req, 'restore' if state == 'restorable' else 'reuse',
                      'Qualified statistical record. Content verification required at open.',
                      records=(ref,), restore=(ref,) if state == 'restorable' else ())


def direct_records(req, access, policy):
    """Select an exact retained result independently of a readable or original body."""
    if (not req.interpret or not req.issue or req.supplied or req.retain_original
            or req.route.target in POPULATION_CHANNELS or req.route.target == OFFICES
            or req.options.get('_execute') or req.options.get('force') or req.options.get('policy')
            or access.space.mode == 'rebuild' or policy.needs_remote(True)):
        return None
    from stratbox.sdk.space.acquisition.records import record_eligible
    route = req.route
    refs = _edition(access.inventory(route.prefix, 'records'), route, req.issue)
    if len(refs) != 1 or not record_eligible(access.space, refs[0], route.target,
                                              req.options.get('parameters') or {}):
        return None
    ref = refs[0]
    # Explicit records-only requests stay within R. Automatic reuse still respects
    # a more recent registered occurrence and a waiting manual delivery.
    if not req.options.get('_records_only'):
        if access.scan(route.prefix):
            return None
        for role in ('originals', 'technical'):
            newer = _edition(access.inventory(route.prefix, role), route, req.issue)
            if newer and (newer[0].prefix, newer[0].revision) != (ref.prefix, ref.revision):
                return None
    state = access.space.store.probe(ref)
    if state == 'missing':
        return None
    if state == 'conflict':
        return Resolution(req, 'conflict', 'Record member changed.', records=refs)
    return Resolution(req, 'restore' if state == 'restorable' else 'reuse',
                      'Independent source record with a verified method and scope.',
                      records=refs, restore=refs if state == 'restorable' else ())


def _reuse_records(choice, access):
    """Reuse a source dataset only on its exact currently selected delivery."""
    req = choice.requirement
    target = req.route.target
    if (choice.action not in {'compute', 'restore', 'reuse'} or not req.interpret
            or target == OFFICES or target in POPULATION_CHANNELS or req.options.get('_execute')
            or access.space.mode == 'rebuild' or not choice.members):
        return choice
    from stratbox.sdk.space.acquisition.records import record_eligible
    parents = choice.derived or (choice.original,)
    head = parents[0]
    rows = _edition(access.inventory(req.route.prefix, 'records'), req.route, head.metadata['issue'])
    if len(rows) != 1:
        return choice
    ref, = rows
    if (ref.parent_path not in {parent.key for parent in parents}
            or ref.metadata.get('source_sha256') != head.metadata.get('source_sha256', head.sha256)
            or ref.metadata.get('schema') != 'source-observations.v1'
            or not record_eligible(access.space, ref, target, req.options.get('parameters') or {})):
        return choice
    state = access.space.store.probe(ref)
    if state == 'conflict':
        return replace(choice, action='conflict', reason='Record member changed.', records=rows)
    if state == 'missing':
        return choice
    restores = choice.restore + ((ref,) if state == 'restorable' else ())
    action = 'restore' if restores else 'compute' if req.options.get('product') else 'reuse'
    return replace(choice, action=action, records=rows, restore=restores,
                   reason='Verified source observations and interpretation basis.')
