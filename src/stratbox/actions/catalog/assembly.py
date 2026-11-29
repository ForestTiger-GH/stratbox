"""One coherent immutable selection of the action, domain and error catalogs."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass, field, replace
from collections.abc import Mapping
from functools import lru_cache

from stratbox.shared.errors import ErrorCatalog, standard_error_catalog
from ..model.immutable import fingerprint, freeze
from ..model.parameters import ParameterContract, merge_parameter_contracts
from ..preparation.resolution import target_record, resolve_specialization
from .definitions import ActionCatalog, standard_action_catalog
from .domains import DomainCatalog, load_domains
from .closure import derive_contracts
from .validation import validate_catalog, validate_domains


def _merge_parameters(result, parameters, *, owner):
    for name, contract in parameters.items():
        result[name] = merge_parameter_contracts(result[name], contract) if name in result else contract


@dataclass(frozen=True, slots=True)
class CatalogSnapshot:
    actions: ActionCatalog
    domains: DomainCatalog
    errors: ErrorCatalog
    identity: str = field(init=False)
    contracts: Mapping = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        validate_catalog(self.actions, self.errors)
        validate_domains(self.actions, self.domains, self.errors)
        object.__setattr__(self, 'contracts', derive_contracts(self.actions, self.errors))
        identity = fingerprint({'actions': self.actions.definitions, 'domains': self.domains.domains,
            'errors': self.errors.definitions})
        object.__setattr__(self, 'identity', identity)

    @property
    def fingerprint(self):
        return self.identity

    def contract_for(self, identifier):
        return self.contracts[identifier]

    def parameters_for(self, identifier, target=None):
        record = target_record(self.domains, target)
        result = {}
        for action_id in (identifier, *self.contracts[identifier].possible_calls):
            definition = self.actions.get(action_id)
            selected = definition.parameters if action_id == identifier else {
                name: replace(value, required=False) for name, value in definition.parameters.items()}
            _merge_parameters(result, selected, owner=action_id)
            specification, _ = resolve_specialization(definition, record)
            if specification is not None:
                _merge_parameters(result, specification.parameters, owner=action_id)
        from ..model.parameter_profiles import parameter_contracts
        bounds = self.contracts[identifier].dynamic_bounds
        controls = []
        if 'map_items' in bounds:
            controls.extend(('window', 'max_items', 'completion'))
        if 'repeat_passes' in bounds:
            controls.append('max_passes')
        for name, contract in parameter_contracts(controls).items():
            result.setdefault(name, contract)
        return freeze(result)


def _assemble(actions, domains, errors):
    for domain in domains.domains.values():
        errors = errors.with_definitions(domain.errors)
    return CatalogSnapshot(actions, domains, errors)


@lru_cache(maxsize=1)
def _standard_snapshot():
    return _assemble(standard_action_catalog(), load_domains(), standard_error_catalog())


def catalog_snapshot(actions=None, domains=None, errors=None):
    actions = standard_action_catalog() if actions is None else actions
    domains = load_domains() if domains is None else domains
    errors = standard_error_catalog() if errors is None else errors
    if actions is standard_action_catalog() and domains is load_domains() and errors is standard_error_catalog():
        return _standard_snapshot()
    return _assemble(actions, domains, errors)
