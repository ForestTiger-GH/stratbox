"""Assess independently selected population, basis and measure obligations."""
from stratbox.actions.model import FulfillmentRule, PortContract
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import CoverageObservation, ExpectationSet
from stratbox.shared.errors import ErrorRef


_ROLES = ('population', 'basis', 'measures')

DEFINITION = C(
    'command.coverage.observe',
    inputs={**{role: P('expectation', ExpectationSet) for role in _ROLES},
            'members': PortContract('members', tuple, element_types=(str,)),
            'datasets': PortContract('datasets', tuple, element_types=(SourceDataset,)),
            'observation_closed': P('closed_observation', bool)},
    outputs={role: P('coverage_observation', CoverageObservation) for role in _ROLES},
    handler='stratbox.core.commands.coverage:observe',
    specialize=True,
    fulfillment=tuple(FulfillmentRule(role, 'accepted', role, role) for role in _ROLES),
    action_stage='inspect',
    direct_errors=(ErrorRef('statistics.unknown_source'),),
    summary='Observe accepted membership against independently declared expectations for a source.',
)
