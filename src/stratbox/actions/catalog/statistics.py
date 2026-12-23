"""Compile domain statistical declarations into one immutable, dated lookup."""
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from types import MappingProxyType

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import identifiers
from stratbox.shared.data.harmonisation.proof import reference_map
from stratbox.shared.data.harmonisation.selection import StatisticalSelection
from stratbox.shared.errors import StratboxValueError


def _span(item):
    start, end = item.effective_span
    return start or date.min, end or date.max


def _compatible(left, right):
    return all(key not in right or right[key] == value for key, value in left.items())


def _insert(index, key, value):
    if key in index:
        raise StratboxValueError('statistics.duplicate_id')
    index[key] = value


def _index(values):
    return MappingProxyType({key: tuple(items) for key, items in sorted(values.items())})


def _ordered(graph):
    """Property dependencies are local to one release scope."""
    result = []
    remaining = dict(graph)
    while remaining:
        ready = sorted(key for key, edges in remaining.items() if not set(edges).intersection(remaining))
        if not ready:
            raise StratboxValueError('statistics.cycle')
        for key in ready:
            del remaining[key]
            result.append(key)
    return tuple(result)


def _active(rules, day):
    enabled = {}
    for rule in rules:
        start, end = _span(rule)
        if start <= day <= end:
            _insert(enabled, rule.property_id, rule)
    if any(set(rule.prerequisites) - enabled.keys() for rule in enabled.values()):
        raise StratboxValueError('statistics.unknown_rule')
    return enabled


def _check_rules(rules):
    # A graph changes only on a start or on the day after an inclusive end.
    boundaries = set()
    for rule in rules:
        start, end = _span(rule)
        boundaries.add(start)
        if end != date.max:
            boundaries.add(end + timedelta(days=1))
    for day in sorted(boundaries):
        active = _active(rules, day)
        _ordered({key: rule.prerequisites for key, rule in active.items()})


@dataclass(frozen=True, slots=True)
class CatalogProjection:
    """Lookup indexes are derived from the declarations in a single snapshot."""
    indicators: Mapping
    members: Mapping
    by_owner: Mapping
    by_language: Mapping
    by_dimension: Mapping
    by_source_role: Mapping
    by_indicator: Mapping
    extractions: Mapping
    record_profiles: Mapping
    rules: Mapping
    by_scope: Mapping
    digest: str

    def search(self, text='', *, language=None, owner=None, dimension=None, series=None, as_of=None):
        """Return all matching meanings. A synonym is never a unique identifier."""
        if (type(text) is not str or language not in (None, 'ru', 'en')
                or as_of is not None and type(as_of) is not date):
            raise StratboxValueError('statistics.invalid_selection')
        hit = set(self.indicators)
        if text or language:
            term = text.strip().casefold()
            hit.intersection_update(key for (lang, label), keys in self.by_language.items()
                                    if (not language or lang == language) and term in label for key in keys)
        if owner is not None:
            hit.intersection_update(self.by_owner.get(owner, ()))
        if dimension is not None:
            hit.intersection_update(self.by_dimension.get(dimension, ()))
        if series is not None or as_of is not None:
            hit = {key for key in hit if any((series is None or value.series == series)
                   and (as_of is None or value.applies(as_of)) for value in self.by_indicator.get(key, ()))}
        return tuple(self.indicators[key] for key in sorted(hit))

    def resolve(self, series, asset, schema, layout, native_role, *, day, qualifiers=None):
        """Map one physical source role. Missing evidence remains unresolved."""
        if type(day) is not date:
            raise StratboxValueError('statistics.invalid_span')
        supplied = reference_map({} if qualifiers is None else qualifiers)
        address = series, asset, schema, layout, native_role
        matches = tuple(binding for binding in self.by_source_role.get(address, ())
                        if binding.applies(day) and binding.qualifiers.items() <= supplied.items())
        if len(matches) > 1:
            raise StratboxValueError('statistics.ambiguous_binding')
        return matches[0] if matches else None

    def bindings_for(self, selection, *, series=None):
        """Reverse lookup only. Demand does not assess or convert a source value."""
        if type(selection) is not StatisticalSelection:
            raise StratboxValueError('statistics.invalid_selection')
        if set(selection.indicators) - self.indicators.keys():
            raise StratboxValueError('statistics.unknown_indicator')
        if set(selection.dimensions) - self.by_dimension.keys():
            raise StratboxValueError('statistics.unknown_dimension')
        matches = []
        for key in selection.indicators or tuple(sorted(self.indicators)):
            definition = self.indicators[key]
            if selection.use not in definition.allowed_uses:
                continue
            for binding in self.by_indicator.get(key, ()):
                if ((series is None or binding.series == series)
                        and (not selection.roles or binding.native_role in selection.roles)
                        and (selection.as_of is None or binding.applies(selection.as_of))
                        and set(selection.dimensions) <= set(binding.dimension_values) | set(binding.dynamic_dimensions)
                        and _compatible(selection.dimensions, binding.dimension_values)):
                    matches.append(binding)
        return tuple(matches)

    def dependencies(self, scope, properties, *, day):
        """Only requested properties and their prerequisite closure consume references."""
        if type(day) is not date:
            raise StratboxValueError('statistics.invalid_span')
        active = _active(self.by_scope.get(scope, ()), day)
        needed = {}
        pending = list(identifiers(properties, required=True))
        while pending:
            key = pending.pop()
            if key not in active:
                raise StratboxValueError('statistics.unknown_rule')
            if key not in needed:
                needed[key] = active[key].prerequisites
                pending.extend(needed[key])
        return tuple(active[key] for key in _ordered(needed))

    def references_for(self, scope, properties, *, day):
        values = {}
        for rule in self.dependencies(scope, properties, day=day):
            for name, digest in rule.references.items():
                if values.setdefault(name, digest) != digest:
                    raise StratboxValueError('statistics.invalid_reference')
        return reference_map(values)


def compile_statistics(domains):
    """Resolve cross-domain references after collecting all definition owners."""
    indicators, members, profiles, rules, extractions = {}, {}, {}, {}, {}
    owners, labels, dimensions = defaultdict(list), defaultdict(set), defaultdict(list)
    by_address, sources, by_scope = defaultdict(list), defaultdict(list), defaultdict(list)
    values = tuple(domain for _, domain in sorted(domains.domains.items()))
    for domain in values:
        for item in domain.indicators:
            if item.owner != domain.id:
                raise StratboxValueError('statistics.invalid_indicator')
            _insert(indicators, item.id, item)
            owners[domain.id].append(item.id)
            for dimension in item.allowed_dimensions:
                dimensions[dimension].append(item.id)
            for lang, title in item.titles.items():
                for label in (title, item.short_titles[lang], *item.aliases.get(lang, ())):
                    labels[lang, label.casefold()].add(item.id)
        for profile in domain.record_profiles:
            _insert(profiles, profile.id, profile)
        for rule in domain.property_rules:
            if rule.scope not in domain.series and rule.scope not in domain.calculations:
                raise StratboxValueError('statistics.unknown_source')
            _insert(rules, rule.id, rule)
            by_scope[rule.scope].append(rule)
        for series in domain.series.values():
            if set(series.record_profile_ids) - {profile.id for profile in domain.record_profiles}:
                raise StratboxValueError('statistics.profile_invalid')
            for spec in series.extractions:
                _insert(extractions, (series.id, spec.part), spec)
    successors = {key: (item.successor,) for key, item in indicators.items() if item.successor}
    if any(target[0] not in indicators for target in successors.values()):
        raise StratboxValueError('statistics.unknown_indicator')
    _ordered(successors)
    for entries in by_scope.values():
        _check_rules(entries)
    for domain in values:
        for member in domain.members:
            concept = indicators.get(member.indicator_id)
            if concept is None or concept.owner != domain.id:
                raise StratboxValueError('statistics.unknown_indicator')
            if not set(member.dimension_values) <= set(concept.allowed_dimensions):
                raise StratboxValueError('statistics.unknown_dimension')
            if member.calculation and member.calculation not in domain.calculations:
                raise StratboxValueError('statistics.unknown_source')
            _insert(members, member.key, member)
            for lang, title in member.titles.items():
                for label in (title, member.short_titles[lang]):
                    labels[lang, label.casefold()].add(member.indicator_id)
        for binding in domain.field_bindings:
            if binding.series not in domain.series:
                raise StratboxValueError('statistics.unknown_source')
            concept = indicators.get(binding.indicator_id)
            if (concept is None or concept.definition_id != binding.definition_id
                    or concept.owner != domain.id and not binding.correspondence.strip()):
                raise StratboxValueError('statistics.unknown_indicator')
            axes = set(binding.dimension_values) | set(binding.dynamic_dimensions)
            if not set(concept.required_dimensions) <= axes <= set(concept.allowed_dimensions):
                raise StratboxValueError('statistics.unknown_dimension')
            if ((binding.quantity_rule in ('native', 'exact_scale') and concept.unit != binding.native_unit)
                    or binding.quantity_rule == 'native' and concept.scale != binding.native_scale):
                raise StratboxValueError('statistics.invalid_quantity')
            plans = domain.series[binding.series].extractions
            if plans and not any(binding.native_role in part.column_roles.values()
                                 and binding.qualifiers.get('table_id', part.part) == part.part
                                 for part in plans):
                raise StratboxValueError('statistics.invalid_selection')
            begin, end = _span(binding)
            for other in by_address[binding.address]:
                lower, upper = _span(other)
                if lower <= end and begin <= upper and _compatible(binding.qualifiers, other.qualifiers):
                    raise StratboxValueError('statistics.ambiguous_binding')
            by_address[binding.address].append(binding)
            sources[concept.id].append(binding)
    for bindings in by_address.values():
        bindings.sort(key=lambda binding: (_span(binding), tuple(binding.qualifiers.items())))
    assignments = tuple((domain.id, tuple(profile.id for profile in domain.record_profiles),
                         tuple((series.id, series.record_profile_ids) for series in domain.series.values()))
                        for domain in values)
    digest = fingerprint((indicators, tuple(members.values()), tuple(sorted(extractions.items())), assignments,
                          profiles, rules, tuple(b for key in sorted(by_address) for b in by_address[key])))
    return CatalogProjection(MappingProxyType(indicators), MappingProxyType(members), _index(owners),
        _index({key: sorted(items) for key, items in labels.items()}), _index(dimensions),
        _index(by_address), _index(sources), MappingProxyType(extractions), MappingProxyType(profiles),
        MappingProxyType(rules), _index(by_scope), digest)
