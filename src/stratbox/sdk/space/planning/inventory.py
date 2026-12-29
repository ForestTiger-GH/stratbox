"""One local read view per assessment. Candidate bytes never enter the plan."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256

from stratbox.domains.russia.rosstat.common.population.editions import CHANNELS as POPULATION_CHANNELS
from stratbox.sdk.space.intake.offices import select_capture
from stratbox.sdk.space.acquisition.sources import OFFICES


@dataclass(frozen=True)
class Candidate:
    issue: str
    incoming: object
    digest: str | None

    def read(self):
        data = self.incoming.bytes()
        if self.digest and sha256(data).hexdigest() != self.digest:
            raise ValueError('intake.pending')
        return data


@dataclass(frozen=True)
class InventoryView:
    candidates: tuple = ()
    original: object = None
    derived: tuple = ()
    states: tuple = ()
    newer_derived: bool = False
    matches_candidate: bool = False
    validation: tuple | None = None


class InventoryAccess:
    """Short-lived collection and role reads. Discard before a write or a new assessment."""

    def __init__(self, space):
        self.space = space
        self.scans = {}
        self.inventories = {}
        self.delivery_order = {}

    def scan(self, prefix):
        if self.space.mode == 'rebuild':
            return ()
        if prefix not in self.scans:
            self.scans[prefix] = self.space._scan_collection(prefix)
        return self.scans[prefix]

    def inventory(self, prefix, role):
        if (prefix, role) not in self.inventories:
            files = self.space.store.list(role, prefix)
            if len(files) > 100000:
                raise ValueError('space.inventory_limit')
            order = self.space.store.delivery_order(files)
            self.delivery_order.update(order)
            self.inventories[prefix, role] = tuple(sorted(
                files, key=lambda ref: (order.get(ref.key, 0), ref.revision, ref.build)))
        return self.inventories[prefix, role]


def _edition(refs, route, issue):
    """Select by publisher issue, then confirmed delivery. A revision number alone is not a clock."""
    items = [ref for ref in refs if ref.prefix.endswith('/' + route.slot)
             and (issue is None or ref.metadata['issue'] == issue)]
    if not items:
        return ()
    if route.partition in {'day', 'month', 'year', 'quarter', 'capture'}:
        head = max(reversed(items), key=lambda ref: ref.metadata['issue'])
    else:
        head = items[-1]
    return tuple(ref for ref in items if (ref.prefix, ref.revision, ref.build) ==
                 (head.prefix, head.revision, head.build))


def inspect_inputs(requirement, access):
    """Inspect one source without repairing, publishing or reading remote bodies."""
    if requirement.supplied:
        return InventoryView()
    space = access.space
    route, issue = requirement.route, requirement.issue
    role, target = route.entry_role, route.target
    raw = access.scan(route.prefix)
    originals = access.inventory(route.prefix, 'originals')
    candidates = ()
    if target == OFFICES:
        selected = select_capture(raw, issue)
        if selected:
            candidates = (Candidate(*selected),)
    elif raw and route.partition != 'capture':
        same_slot = tuple(ref for ref in originals if ref.prefix.endswith('/' + route.slot))
        candidates = tuple(Candidate(*item) for item in space._candidates(
            target, issue=issue, asset_id=route.asset_id, inspected=raw, originals=same_slot, locators=True))
    if candidates:
        if (role == 'originals' or requirement.retain_original or requirement.options.get('force')
                or space.mode == 'refresh' or role == 'records' and any(
                    requirement.options.get(k) is not None for k in ('captured_on', 'official_as_of'))):
            return InventoryView(candidates=candidates)
        issue = candidates[-1].issue
    chosen = _edition(originals, route, issue)
    original = next((ref for ref in chosen if ref.member.startswith('source.')), None)
    derived = ()
    if role == 'technical' or role == 'records' and target == OFFICES:
        rows = access.inventory(route.prefix, role)
        if role == 'records':
            rows = tuple(r for r in rows if r.metadata.get('schema') == 'cbr.bank-offices.wide.v1'
                         and r.member.startswith('offices/'))
        derived = _edition(rows, route, issue)
    if (target in POPULATION_CHANNELS and requirement.interpret and space.mode != 'rebuild'
            and not requirement.options.get('force') and not requirement.options.get('_execute')):
        from stratbox.sdk.space.acquisition.population import eligible_pair
        records = access.inventory(route.prefix, 'records')
        pair = _edition(records, route, issue or (original.metadata['issue'] if original else None))
        requested = set(requirement.options.get('_population_roles', ()))
        if (eligible_pair(pair) and requested <= {r.member.partition('/')[0] for r in pair}
                and (not original or original.sha256 == pair[0].metadata.get('source_sha256'))):
            derived = pair
    newer = False
    if original and derived:
        head = derived[0]
        order = space.store.delivery_order((original, head))
        def rank(ref):
            return ref.metadata['issue'], order.get(ref.key, 0), ref.revision, ref.build
        newer = rank(original) < rank(head)
    if candidates:
        if not derived:
            return InventoryView(candidates=candidates)
        candidate = candidates[-1]
        digest = candidate.digest or sha256(candidate.read()).hexdigest()
        policy = requirement.options.get('policy')
        if (derived[0].metadata.get('source_sha256') != digest
                or original and not newer and original.sha256 != digest
                or policy and policy.overrides and derived[0].metadata.get('filename') != candidate.incoming.path.name):
            return InventoryView(candidates=candidates)
        original = None
    refs = ((original,) if original else ()) + derived
    states = {ref.key: space.store.probe(ref) for ref in refs}
    if derived and role == 'technical' and all(
            states[ref.key] not in {'missing', 'conflict'} for ref in derived):
        from stratbox.sdk.space.acquisition.dbf import verify_edition
        if not original or newer or original.sha256 == derived[0].metadata.get('source_sha256'):
            derived = verify_edition(space, derived, requirement.options.get('policy'), dry_run=True, states=states)
    if derived and role == 'technical' and requirement.interpret:
        from stratbox.sdk.space.acquisition.dbf import analytical_fit
        if not any(states[r.key] in {'missing', 'conflict'} for r in derived) and not analytical_fit(space, derived):
            derived = ()
    if candidates and (not derived or 'missing' in states.values()):
        return InventoryView(candidates=candidates)
    validation = None
    if (original and states[original.key] in {'ready', 'restorable'} and space.reuse == 'validate'
            and space.mode == 'update' and not candidates and space.network_allowed(target)):
        from stratbox.sdk.space.acquisition.retention import validation_pin
        validation = validation_pin(space, original)
    return InventoryView((), original, derived, tuple(states.items()), newer, bool(candidates), validation)
