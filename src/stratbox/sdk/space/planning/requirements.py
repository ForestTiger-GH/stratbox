"""Normalize logical source requirements without inspecting a workspace."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from stratbox.domains.russia.rosstat.common.population.editions import CHANNELS as POPULATION_CHANNELS
from stratbox.sdk.space.intake.recognition import issue_key
from stratbox.sdk.space.intake.offices import requested_capture
from stratbox.sdk.space.acquisition.sources import OFFICES, publisher_issue
from stratbox.sdk.analytical.history.naming import SOURCE as ESCROW


@dataclass(frozen=True)
class ManagedBinding:
    interpret: bool
    purpose: str | None = None


SERIES_ACTIONS = MappingProxyType({
    'operation.series.acquire': ManagedBinding(False),
    'operation.material.acquire': ManagedBinding(False),
    'operation.material.receive': ManagedBinding(False),
    'operation.dbf.export_csv': ManagedBinding(False, 'dbf-to-csv'),
    'scenario.series.refresh': ManagedBinding(True),
    'operation.series.extract_any': ManagedBinding(True),
    'operation.records.extract_group': ManagedBinding(True),
})
_ACQUIRE = frozenset(name for name, spec in SERIES_ACTIONS.items() if not spec.interpret)
_REFRESH = frozenset(name for name, spec in SERIES_ACTIONS.items() if spec.interpret)


def freeze(value):
    """Own a read-only selection. Caller collections must never change a pending request."""
    if isinstance(value, Mapping):
        return MappingProxyType({key: freeze(item) for key, item in value.items()})
    if isinstance(value, (tuple, list)):
        return tuple(freeze(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return frozenset(freeze(item) for item in value)
    if isinstance(value, (bytearray, memoryview)):
        return bytes(value)
    return value


def thaw(value):
    """Give the adapter its own nested dictionaries, never the prepared selection."""
    if isinstance(value, Mapping):
        return {key: thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return tuple(thaw(item) for item in value)
    return value


@dataclass(frozen=True)
class Requirement:
    task: str
    route: object
    issue: str | None
    interpret: bool
    retain_original: bool
    supplied: bool
    options: Mapping
    required: bool = True

    @property
    def writes_original(self):
        """A survey interpretation can consume a checked body directly."""
        if ((self.route.target == ESCROW or self.route.target in POPULATION_CHANNELS) and self.interpret
                and self.options.get('retain_original') is False):
            return False
        return self.route.entry_role == 'originals' or self.retain_original


def normalize_series(task, options, routes):
    spec = SERIES_ACTIONS[task]
    if options.get('target') == ESCROW and 'retain_original' in options and type(options['retain_original']) is not bool:
        raise TypeError('Expected a boolean retention choice.')
    route = routes.resolve(options['target'], options.get('asset_id'))
    purpose = spec.purpose or options.get('representation')
    if spec.interpret and purpose is None and 'dbf-to-csv' in dict(route.purposes):
        purpose = 'dbf-to-csv'
    selected = route.for_purpose(purpose)
    if task == 'operation.records.extract_group' and route.target not in POPULATION_CHANNELS:
        raise ValueError('population.channel_required')
    if route.target in POPULATION_CHANNELS and (spec.interpret or selected.entry_role == 'records'):
        if task == 'operation.series.extract_any':
            raise ValueError('population.paired_method_required')
        if type(options.setdefault('retain_original', False)) is not bool:
            raise TypeError('Expected a boolean retention choice.')
        selected = route.for_purpose('originals') if spec.interpret else selected
        if any(options.get(key) for key in ('align', 'product', 'parameters', 'view_parameters', 'product_format')):
            raise ValueError("Population refresh accepts native extraction options only.")
    if route.target == OFFICES:
        instant = requested_capture(options)
        if options.get('material') is not None and not instant:
            raise ValueError('A supplied capture requires observed_at or a dated issue.')
        if instant:
            options['issue'] = instant
            if 'observed_at' in options:
                options['observed_at'] = instant
        if spec.interpret and selected.entry_role == 'originals':
            options['retain_original'] = True
            selected = route
    elif 'issue' in options:
        options['issue'] = publisher_issue(route, issue_key(options['issue']))
    if selected.entry_role == 'readables':
        raise ValueError('Transcriptions require an explicit rendition profile.')
    if selected.entry_role == 'technical' and 'dbf-to-csv' not in dict(route.purposes):
        raise ValueError(f'No conversion to technical declared for {route.target}.')
    options['representation'] = selected.entry_role


def requirements_for(task, options, routes):
    """Bind the normalized role once for both the review and the writer."""
    route = routes.resolve(options['target'], options.get('asset_id'), purpose=options['representation'])
    return Requirement(task, route, options.get('issue'), SERIES_ACTIONS[task].interpret,
                       bool(options.get('retain_original')), options.get('material') is not None, options)
