"""One coherent immutable selection of the action, domain and error catalogs."""
from stratbox.shared.errors import StratboxValueError
from dataclasses import dataclass, field, replace
from collections.abc import Mapping
from functools import lru_cache

from stratbox.shared.errors import ErrorCatalog, standard_error_catalog
from stratbox.actions.model.immutable import fingerprint, freeze, WeaklyReferencable
from stratbox.actions.model.parameters import ABSENT, ParameterContract, merge_parameter_contracts
from stratbox.actions.catalog.resolution import target_record, resolve_specialization
from stratbox.actions.catalog.definitions import ActionCatalog, standard_action_catalog
from stratbox.actions.catalog.domains import DomainCatalog, load_domains
from stratbox.actions.catalog.closure import derive_contracts
from stratbox.actions.catalog.routes import compile_routes
from stratbox.actions.catalog.statistics import CatalogProjection, compile_statistics
from stratbox.actions.catalog.transitions import TransitionIndex, compile_transitions
from stratbox.shared.data.space.routes import RouteIndex
from stratbox.actions.catalog.validation import validate_catalog, validate_domains


def _merge_parameters(result, parameters, *, owner):
    for name, contract in parameters.items():
        result[name] = merge_parameter_contracts(result[name], contract) if name in result else contract


def _conditional_parameter(left, right):
    """Union a discovery envelope; each selected child retains its own schema."""
    types = tuple(dict.fromkeys(
        (*(left.value_type if isinstance(left.value_type, tuple) else (left.value_type,)),
         *(right.value_type if isinstance(right.value_type, tuple) else (right.value_type,)))))
    choices = tuple(dict.fromkeys((*left.choices, *right.choices))) if left.choices and right.choices else ()
    rank = {'public': 0, 'sensitive': 1, 'secret': 2}
    return replace(left, value_type=types[0] if len(types) == 1 else types,
        required=False, default=ABSENT, nullable=left.nullable or right.nullable,
        choices=choices, minimum=min(left.minimum, right.minimum) if left.minimum is not None and right.minimum is not None else None,
        maximum=max(left.maximum, right.maximum) if left.maximum is not None and right.maximum is not None else None,
        sensitivity=max((left.sensitivity, right.sensitivity), key=rank.get), role='conditional')


@dataclass(frozen=True, slots=True)
class CatalogSnapshot(WeaklyReferencable):
    actions: ActionCatalog
    domains: DomainCatalog
    errors: ErrorCatalog
    identity: str = field(init=False)
    contracts: Mapping = field(init=False, repr=False, compare=False)
    deferred_constraints: Mapping = field(init=False, repr=False, compare=False)
    rules: Mapping = field(init=False, repr=False, compare=False)
    transitions: TransitionIndex = field(init=False, repr=False, compare=False)
    routes: RouteIndex = field(init=False, repr=False, compare=False)
    statistics: CatalogProjection = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        object.__setattr__(self, 'deferred_constraints', freeze(validate_catalog(self.actions, self.errors, self.domains)))
        validate_domains(self.actions, self.domains, self.errors)
        object.__setattr__(self, 'routes', compile_routes(self.domains))
        object.__setattr__(self, 'statistics', compile_statistics(self.domains))
        rules = {}
        for domain in self.domains.calculation_scopes():
            for key, rule in domain.rules.items():
                if key in rules and rules[key] != rule:
                    raise StratboxValueError('qualification.rule_unresolved')
                rules[key] = rule
        object.__setattr__(self, 'rules', freeze(rules))
        object.__setattr__(self, 'contracts', derive_contracts(self.actions, self.errors))
        object.__setattr__(self, 'transitions', compile_transitions(
            self.actions, self.domains, self.routes, self.rules, self.contracts))
        identity = fingerprint({'actions': self.actions.definitions, 'domains': self.domains.domains,
            'transitions': self.transitions.digest, 'statistics': self.statistics.digest,
            'neutral_calculations': self.domains.neutral_calculations,
            'neutral_products': self.domains.neutral_products,
            'errors': self.errors.definitions, 'routes': self.routes.digest})
        object.__setattr__(self, 'identity', identity)

    @property
    def fingerprint(self):
        return self.identity

    def contract_for(self, identifier):
        return self.contracts[identifier]

    def parameters_for(self, identifier, target=None):
        record = target_record(self.domains, target)
        result, conditional = {}, {}
        for action_id in (identifier, *self.contracts[identifier].possible_calls):
            definition = self.actions.get(action_id)
            selected = dict(definition.parameters)
            specification, _ = resolve_specialization(definition, record)
            if specification is not None:
                _merge_parameters(selected, specification.parameters, owner=action_id)
            if action_id == identifier:
                result.update(selected)
            else:
                for name, contract in selected.items():
                    # Optional branches neither inject a default into siblings
                    # nor make their required parameters globally mandatory.
                    contract = replace(contract, required=False, default=ABSENT, role='conditional')
                    conditional[name] = (_conditional_parameter(conditional[name], contract)
                        if name in conditional else contract)
        for name, contract in conditional.items():
            result.setdefault(name, contract)
        from stratbox.actions.model.parameter_profiles import parameter_contracts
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
