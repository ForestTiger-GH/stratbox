"""Compile declarative transitions on the selected snapshot, without execution or I/O."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import lru_cache
from hashlib import sha256
from types import MappingProxyType

from stratbox.actions.catalog.closure import graph_calls
from stratbox.actions.catalog.publication_policy import allows_action
from stratbox.actions.catalog.resolution import target_id
from stratbox.actions.model.domains import TransitionBinding
from stratbox.actions.model.immutable import fingerprint
from stratbox.actions.model.transitions import Function, Position, Transition, validate_ports
from stratbox.shared.data.space.source_profiles import source_profile
from stratbox.shared.errors import StratboxValueError


def _fail(subject):
    raise StratboxValueError('definition.transition_binding', context={'subject': subject})


@dataclass(frozen=True, slots=True)
class Variant:
    operation: str
    function: Function
    transition: Transition
    target: str | None
    binding: TransitionBinding | None
    digest: str
    effects: frozenset[str]
    providers: frozenset[str]
    asset_id: str | None = None
    source_profile: str | None = None
    route: object = field(default=None, repr=False, compare=False)
    record_profiles: tuple[str, ...] = ()

    @property
    def case(self):
        return self.transition.id

    @property
    def status(self):
        return 'applicable' if self.binding is not None else 'defined'


def _facets(item):
    yield 'operation', item.operation
    yield 'function', item.function.value
    yield 'case', item.case
    yield 'target', item.target
    yield 'asset_id', item.asset_id
    yield 'source_profile', item.source_profile
    for profile in item.record_profiles or item.transition.profiles:
        yield 'profile', profile
    for need in item.transition.needs:
        if need.position is not None:
            yield 'input_role', need.position.value
        for position in need.selection_positions:
            yield 'input_role', position.value
        yield 'input_kind', need.kind
        yield 'use', need.use
        for rule in need.evidence:
            yield 'check', rule.rule_id
    for output in item.transition.produces:
        if output.position is not None:
            yield 'output_role', output.position.value
        yield 'output_kind', output.kind
        for use in output.uses:
            yield 'use', use
        for rule in output.checks:
            yield 'check', rule.rule_id
    for rule in item.transition.guards:
        yield 'check', rule.rule_id
    for effect in item.effects:
        yield 'effect', effect
    if item.binding is not None:
        for key in ('method', 'reader', 'writer'):
            value = getattr(item.binding, key)
            if value:
                yield key, value
        for use in item.binding.uses:
            yield 'use', use


@dataclass(frozen=True, slots=True)
class TransitionIndex:
    entries: tuple[Variant, ...]
    digest: str = field(init=False)
    _lookup: Mapping = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        entries = tuple(sorted(self.entries, key=lambda x: (x.operation, x.case, x.target or '',
            x.binding.method if x.binding else '', x.digest)))
        lookup = defaultdict(set)
        for index, item in enumerate(entries):
            for key in _facets(item):
                lookup[key].add(index)
        object.__setattr__(self, 'entries', entries)
        object.__setattr__(self, '_lookup', MappingProxyType(
            {key: frozenset(ids) for key, ids in lookup.items()}))
        object.__setattr__(self, 'digest', sha256(''.join(i.digest for i in entries).encode()).hexdigest())

    def find(self, *, operation=None, case=None, function=None, input_role=None, output_role=None,
             input_kind=None, output_kind=None, target=None, use=None, method=None, reader=None,
             writer=None, effect=None, check=None, availability='defined', date=None, format=None,
             asset_id=None, source_profile=None, profile=None):
        """Intersect variant IDs before projecting results. Inventory statuses require a planner."""
        if availability not in {'defined', 'applicable', 'reachable', 'satisfied'}:
            _fail('availability')
        if availability in {'reachable', 'satisfied'}:
            return ()
        if input_role is not None:
            input_role = Position(input_role).value
        if output_role is not None:
            output_role = Position(output_role).value
        if function is not None:
            function = Function(function).value
        filters = dict(operation=operation, case=case, function=function, input_role=input_role,
            output_role=output_role, input_kind=input_kind, output_kind=output_kind, use=use,
            method=method, reader=reader, writer=writer, check=check, effect=effect,
            source_profile=source_profile, profile=profile)
        pools = [self._lookup.get((key, value), frozenset()) for key, value in filters.items()
                 if value is not None]
        if target is not None:
            identifier = target_id(target)
            if not identifier:
                _fail('target')
            pools.append(self._lookup.get(('target', identifier), frozenset()))
        elif (availability == 'defined' and method is None and reader is None and writer is None
              and asset_id is None and source_profile is None):
            pools.append(self._lookup.get(('target', None), frozenset()))
        candidates = sorted(frozenset.intersection(*sorted(pools, key=len))) if pools else range(len(self.entries))
        results = []
        for index in candidates:
            item = self.entries[index]
            if asset_id is not None and not matches_asset(item, asset_id):
                continue
            binding = item.binding
            if availability == 'applicable' and binding is None:
                continue
            if date and binding and ((binding.date_from and date < binding.date_from)
                                     or (binding.date_until and date > binding.date_until)):
                continue
            formats = binding.formats if binding else item.transition.formats
            if format and formats and format not in formats:
                continue
            results.append(item)
        return tuple(results)


    def assess(self, *, operation, target=None, availability='applicable', **filters):
        """A missing live observation cannot be interpreted as a capability denial."""
        if availability not in {'defined', 'applicable', 'reachable', 'satisfied'}:
            _fail('availability')
        level = 'defined' if availability == 'defined' else 'applicable'
        if not self.find(operation=operation, target=target, availability=level):
            return 'no_capability'
        if not self.find(operation=operation, target=target, availability=level, **filters):
            return 'unsupported_profile'
        return {'reachable': 'unknown_reachability', 'satisfied': 'unmet_evidence'}.get(availability, level)


def matches_asset(item, asset):
    if item.route is None:
        return item.asset_id == asset
    if type(asset) is not str:
        return False
    return (asset in item.route.aliases or
            (item.route.for_asset(asset) is not None if item.route.digits else item.asset_id == asset))


def _records(domains):
    for domain in domains.domains.values():
        for kind, group in (('source', domain.series), ('feed', domain.common.get('publications', {})),
                            ('calculation', domain.calculations), ('product', domain.products)):
            for record in group.values():
                yield kind, record
    for record in domains.neutral_products.values():
        yield 'product', record
    for record in getattr(domains, 'neutral_calculations', {}).values():
        yield 'calculation', record


def _selector(operation, case, kind, commands, calls, profiles, identifier):
    """Match the operation's owner contract against the selected domain profile."""
    selector = case.selector
    if selector is None or kind not in selector.owners:
        return None
    if (selector.target and selector.target != identifier
            or selector.family and not any(p.family == selector.family for p in profiles)
            or selector.needs_reader and not any(p.reader for p in profiles)
            or selector.remote and any(p.local_only for p in profiles)):
        return None
    if selector.specialized:
        if selector.method:
            return selector.method if selector.method in commands else None
        return next(iter(sorted(commands.keys() & calls)), None)
    return selector.method or operation


def _check_case(definition, case, rules):
    direct = graph_calls(definition.body) | definition.possible_calls
    if set(case.required_calls) - direct:
        _fail(definition.id)
    for ref in (*case.guards, *(rule for need in case.needs for rule in need.evidence),
                *(rule for output in case.produces for rule in output.checks)):
        if ref.rule_id not in rules or rules[ref.rule_id].ref != ref:
            _fail(definition.id)
    for output in case.produces:
        if output.position == Position.UNIVERSE and output.kind in {'dataset', 'observations', 'alignment'}:
            _fail(definition.id)


def _check_binding(record, binding, case, calls, profiles, placed):
    if (binding.method != binding.operation and binding.method not in calls
            or binding.require_layout and not placed
            or binding.reader and binding.reader not in {p.reader for p in profiles}
            or binding.formats and case.formats and set(binding.formats) - set(case.formats)):
        _fail(record.id)


def compile_transitions(actions, domains, routes, rules, contracts):
    entries = []
    from stratbox.shared.data.space.statistical_csv import supports_profile
    profiles_by_id = {profile.id: profile for domain in domains.domains.values()
                      for profile in domain.record_profiles if supports_profile(profile)}
    layouts = defaultdict(list)
    for route in (*routes.entries, *routes.numbered):
        layouts[route.target].append(route)
    records = []
    for kind, record in _records(domains):
        publication = getattr(record, 'publication', record)
        commands = {**getattr(publication, 'commands', {}), **record.commands}
        profiles = tuple(source_profile(route) for route in layouts[record.id])
        formats = frozenset(fmt for route in layouts[record.id] for fmt in route.formats)
        explicit = {}
        for binding in record.transition_bindings:
            key = binding.operation, binding.case
            action = actions.definitions.get(binding.operation)
            if (key in explicit or action is None or
                    not any(item.id == binding.case for item in getattr(action, 'transitions', ()))):
                _fail(record.id)
            explicit[key] = binding
        semantic_owner = fingerprint((record.id, profiles, tuple(route.descriptor() for route in layouts[record.id]),
            tuple((key, spec.method, spec.settings, spec.applicability, spec.semantic_rules)
                  for key, spec in sorted(commands.items()))))
        records.append((kind, record, commands, profiles, formats, explicit, semantic_owner))
    binding_digest = lru_cache(maxsize=4096)(fingerprint)
    for definition in actions.list(kind='operation'):
        operation = definition.id
        validate_ports(definition)
        contract = contracts[operation]
        calls = set(contract.possible_calls) | set(contract.direct_calls)
        providers = contract.required_providers | contract.optional_providers
        implementation = fingerprint((definition, tuple((key, getattr(actions.get(key), 'method', None))
                                                        for key in sorted(calls))))
        for case in definition.transitions:
            _check_case(definition, case, rules)
            identity = fingerprint((implementation, case, contract.effects, providers))
            entries.append(Variant(operation, definition.function, case, None, None, identity,
                                   contract.effects, providers))
            for kind, record, commands, profiles, formats, explicit, owner in records:
                if not allows_action(record, operation):
                    continue
                declared = explicit.get((operation, case.id))
                if declared is not None:
                    _check_binding(record, declared, case, calls, profiles,
                                   bool(profiles) or record.id in routes.products)
                elif any(key[0] == operation for key in explicit):
                    continue
                # One physical placement per migrated variant. A collective legacy
                # operation retains its aggregate scope until its cases are migrated.
                by_asset = (case.allowed_effects is not None or declared is not None
                            or case.selector and case.selector.needs_reader)
                placements = layouts[record.id] if by_asset else ()
                for route in placements or (None,):
                    profile = source_profile(route) if route else None
                    local = (profile,) if profile else profiles
                    binding = declared
                    if binding is None:
                        method = _selector(operation, case, kind, commands, calls, local, record.id)
                        if method is None:
                            continue
                        applicability = getattr(commands.get(method), 'applicability', None)
                        route_formats = route.formats if route else formats
                        constraints = [set(items) for items in (
                            case.formats, route_formats, getattr(applicability, 'formats', ())) if items]
                        accepted = set.intersection(*constraints) if constraints else set()
                        if constraints and not accepted:
                            continue
                        binding = TransitionBinding(operation, case.id, method,
                            formats=tuple(accepted) if case.formats or case.id == 'material' else (),
                            reader=profile.reader if profile and case.selector.needs_reader else None,
                            require_parent=case.selector.require_parent,
                            date_from=getattr(applicability, 'date_from', None),
                            date_until=getattr(applicability, 'date_until', None))
                    elif profile and (binding.reader and binding.reader != profile.reader
                            or binding.formats and route.formats and not set(binding.formats) & set(route.formats)):
                        continue
                    asset = route.asset_id if route else None
                    supported = ()
                    if any(need.kind == 'record_profile' for need in case.needs):
                        declared_profiles = getattr(record, 'record_profile_ids', ())
                        supported = tuple(sorted(key for key in declared_profiles if key in profiles_by_id
                                                 and (not case.profiles or key in case.profiles)))
                        if declared_profiles and not supported:
                            continue
                    profile_digest = ''.join(profiles_by_id[key].identity for key in supported)
                    digest = sha256((identity + owner + binding_digest(binding) + (asset or '')
                                     + profile_digest).encode()).hexdigest()
                    entries.append(Variant(operation, definition.function, case, record.id, binding, digest,
                                           contract.effects, providers, asset, profile.family if profile else None,
                                           route, supported))
    return TransitionIndex(tuple(entries))
