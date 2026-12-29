"""Fixed domain manifest and direct record lookup without contribution assembly."""
from stratbox.shared.errors import ErrorRef, StratboxValueError
from dataclasses import dataclass, field
from collections.abc import Mapping
from importlib import import_module
from functools import lru_cache
from types import MappingProxyType
from stratbox.actions.model import DomainSpec, PublicationSpec, freeze
from stratbox.actions.model.domains import CalculationSpec, ProductSpec
from stratbox.actions.catalog.publication_policy import validate_feed
from stratbox.actions.catalog.neutral import CALCULATIONS, calculation_scope
from stratbox.actions.products.regional_mart.pilot.definition import REGIONAL_MART
from stratbox.actions.products.office_density import DENSITY_TABLE

# This manifest is the only source of publisher placement. Selection order
# also determines the default catalog order. IDs stay independent of packages.
DOMAIN_GROUPS = freeze({
    'cbr': 'russia',
    'fns': 'russia',
    'minfin': 'russia',
    'frank_rg': 'russia',
    'rosstat': 'russia',
    'domrf': 'russia',
    'jpmorgan': 'world',
    'mineconomy': 'russia',
    'moex': 'russia',
})
DOMAINS = freeze({
    name: f'stratbox.domains.{group}.{name}.domain:DOMAIN'
    for name, group in DOMAIN_GROUPS.items()
})


@dataclass(frozen=True)
class DomainCatalog:
    domains: Mapping[str, DomainSpec]
    neutral_products: Mapping[str, ProductSpec] = field(default_factory=dict)

    neutral_calculations: Mapping[str, CalculationSpec] = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, 'neutral_calculations', freeze(self.neutral_calculations))
        object.__setattr__(self, 'domains', freeze(self.domains))
        object.__setattr__(self, 'neutral_products', freeze(self.neutral_products))
        self._validate()

    @classmethod
    def _from_standard_definitions(cls, domains, neutral_products, neutral_calculations=()):
        """Collect definitions already frozen by the standard domain owners."""
        catalog = object.__new__(cls)
        object.__setattr__(catalog, 'domains', MappingProxyType(dict(domains)))
        object.__setattr__(catalog, 'neutral_products', MappingProxyType(dict(neutral_products)))
        object.__setattr__(catalog, 'neutral_calculations', MappingProxyType(dict(neutral_calculations)))
        catalog._validate()
        return catalog

    def _validate(self):
        if any(not isinstance(v, DomainSpec) or key != v.id for key, v in self.domains.items()):
            raise StratboxValueError('catalog.domain_identity')
        if any(not isinstance(v, ProductSpec) or key != v.id for key, v in self.neutral_products.items()):
            raise StratboxValueError('catalog.domain_identity')
        seen = set(self.neutral_products)
        for key, record in self.neutral_calculations.items():
            if not isinstance(record, CalculationSpec) or key != record.id:
                raise StratboxValueError('catalog.domain_identity')
            if key in seen:
                raise StratboxValueError('catalog.duplicate_target', context={'subject': key})
            seen.add(key)
        for domain in self.domains.values():
            publications = domain.common.get('publications', {})
            if (not isinstance(publications, Mapping) or any(not isinstance(value, PublicationSpec) or key != value.id
                    for key, value in publications.items())):
                raise StratboxValueError('catalog.feed_identity')
            if not (publications or domain.series or domain.calculations or domain.products
                    or domain.payload_codecs or domain.rules or domain.errors or domain.record_profiles):
                raise StratboxValueError('catalog.domain_identity')
            for feed in publications.values():
                validate_feed(feed)
            for series in domain.series.values():
                owner = series.publication
                feed_id = getattr(owner, 'feed_id', None) or getattr(owner, 'id', None)
                if (getattr(owner, 'purpose', 'data') != 'data'
                        or feed_id in publications and publications[feed_id].purpose != 'data'):
                    raise StratboxValueError('catalog.feed_identity')
            for group in (domain.series, domain.calculations, domain.products, publications):
                for key in group:
                    if key in seen: raise StratboxValueError('catalog.duplicate_target', context={"subject": key})
                    seen.add(key)

    def list(self, *, group: str | None = None) -> tuple[str, ...]:
        """List active domain IDs in catalog order, optionally by publisher group.

        Additional domains without a registered group appear only in the full list.
        """
        if group is None:
            return tuple(self.domains)
        if type(group) is not str or group not in DOMAIN_GROUPS.values():
            raise StratboxValueError('catalog.unknown_domain_group')
        return tuple(name for name in self.domains if DOMAIN_GROUPS.get(name) == group)

    def get(self, identifier, *, kind=None):
        matches = []
        if kind in {None, 'calculation'} and identifier in self.neutral_calculations:
            matches.append(self.neutral_calculations[identifier])
        if kind in {None, 'product'} and identifier in self.neutral_products:
            matches.append(self.neutral_products[identifier])
        for domain in self.domains.values():
            groups={'series':domain.series, 'calculation':domain.calculations, 'product':domain.products}
            for name, group in groups.items():
                if kind is not None and kind != name: continue
                if identifier in group: matches.append(group[identifier])
            publications = domain.common.get('publications', {})
            if isinstance(publications, Mapping) and identifier in publications and kind in {None, 'feed'}:
                matches.append(publications[identifier])
        if len(matches) != 1:
            raise StratboxValueError(ErrorRef('catalog.target_unknown') if not matches
                else ErrorRef('catalog.target_ambiguous'),context={'subject':identifier})
        return matches[0]

    def calculation_scopes(self):
        yield from self.domains.values()
        if self.neutral_calculations:
            yield calculation_scope(self.neutral_calculations)

    def products(self, domain_id=None):
        if domain_id is None:
            yield from self.neutral_products.values()
        for name, domain in self.domains.items():
            if domain_id is None or domain_id == name:
                yield from domain.products.values()


def load_domains(ids=None):
    return _load_domains(tuple(DOMAINS) if ids is None else tuple(ids))


@lru_cache(maxsize=32)
def _load_domains(selected):
    values = {}
    for name in selected:
        if name not in DOMAINS: raise StratboxValueError('catalog.unknown_domain', context={"subject": name})
        module, attr = DOMAINS[name].split(':')
        values[name] = getattr(import_module(module), attr)
    neutral = CALCULATIONS if {'cbr', 'rosstat'} <= values.keys() else {}
    products = {REGIONAL_MART.id: REGIONAL_MART}
    if neutral:
        products[DENSITY_TABLE.id] = DENSITY_TABLE
    return DomainCatalog._from_standard_definitions(values, products, neutral)
