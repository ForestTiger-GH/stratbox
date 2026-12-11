"""Authored command.regional_mart.assemble contract."""

from datetime import date

from stratbox.actions.commands._contracts import C, DATASET, P, RETAINED_FILE_ACCESS
from stratbox.actions.commands.regional_mart._contracts import INPUT_ERROR, NO_TARGET, RUNTIME, SNAPSHOT
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.expectations import ExpectationSet
from stratbox.shared.data.expectations.fulfillment import CoverageObservation

DEFINITION = C('command.regional_mart.assemble', {'snapshot': SNAPSHOT,
    'profile_id': P('regional_profile', str), 'geography': P('regional_geography', tuple),
    'date_from': P('date', date), 'date_to': P('date', date),
    'expectation': P('expectation_set', ExpectationSet)},
    {'dataset': DATASET, 'assessment': P('assessment', Assessment),
     'observed_coordinates': P('coverage_observation', CoverageObservation)},
    handler=RUNTIME + 'assemble_matrix', resources={'cpu': 1, 'storage_read': 1},
    providers=('filestore',), access_requirements=RETAINED_FILE_ACCESS,
    source_binding=NO_TARGET, observes_mutable_state=True, direct_errors=(INPUT_ERROR,),
    action_stage='calculate',
    summary='Assemble a covered regional matrix from the exact selected inputs.')
