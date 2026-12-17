"""Accepted membership of the selected CBR escrow history."""
from stratbox.actions.model import FulfillmentRule, PortContract
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.expectations import CoverageObservation, ExpectationSet


GROUPS = ('publications', 'geography', 'workbook_indicators')

DEFINITION = C('command.observations.escrow_coverage',
    inputs={**{name: P('expectation', ExpectationSet) for name in GROUPS},
            'regions': PortContract('regions', tuple, element_types=(str,)),
            'datasets': PortContract('datasets', tuple, element_types=(SourceDataset,)),
            'observation_closed': P('closed_observation', bool)},
    outputs={name: P('coverage_observation', CoverageObservation) for name in GROUPS},
    handler='stratbox.domains.cbr.methods.tables.project_finance.fulfillment:observe',
    fulfillment=tuple(FulfillmentRule(name, 'accepted', name, name) for name in GROUPS),
    action_stage='inspect',
    direct_errors=(ErrorRef('qualification.authority_required'),),
    summary='Assess accepted publications, geographic basis and indicator membership for escrow history.')
