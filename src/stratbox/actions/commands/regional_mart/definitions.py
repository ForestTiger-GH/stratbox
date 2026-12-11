"""Ports for snapshot pinning, matrix assembly and checked workbook rendering."""

from collections.abc import Mapping
from datetime import date

from stratbox.actions.commands._contracts import C, DATASET, P, RETAINED_FILE_ACCESS
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.products.regional_mart.profile import ROLES
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.expectations import ExpectationSet
from stratbox.shared.data.expectations.fulfillment import CoverageObservation
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.errors import ErrorRef

_RUNTIME = 'stratbox.actions.products.regional_mart.runtime:'
_NO_TARGET = SourceBindingPolicy(bind_target=False)
_INPUT = ErrorRef('regional_mart.input_invalid')
_WORKBOOK = ErrorRef('regional_mart.workbook_invalid')
SNAPSHOT = P('regional_input_snapshot', Mapping)
PRODUCT = P('representation', EncodedProduct)

ADMIT = C('command.regional_mart.admit_inputs',
    {'data_root': P('data_root', str), 'snapshot_id': P('snapshot_id', str, required=False)},
    {'snapshot': SNAPSHOT}, handler=_RUNTIME + 'admit_inputs', resource='storage_read',
    providers=('filestore',), access_requirements=RETAINED_FILE_ACCESS,
    source_binding=_NO_TARGET, observes_mutable_state=True, direct_errors=(_INPUT,),
    summary='Pin one completed prepared-input snapshot against its exact declared identity.')

ASSEMBLE = C('command.regional_mart.assemble', {'snapshot': SNAPSHOT,
    'profile_id': P('regional_profile', str), 'geography': P('regional_geography', tuple),
    'date_from': P('date', date), 'date_to': P('date', date),
    'expectation': P('expectation_set', ExpectationSet)},
    {'dataset': DATASET, 'assessment': P('assessment', Assessment),
     'observed_coordinates': P('coverage_observation', CoverageObservation)},
    handler=_RUNTIME + 'assemble_matrix', resources={'cpu': 1, 'storage_read': 1},
    providers=('filestore',), access_requirements=RETAINED_FILE_ACCESS,
    source_binding=_NO_TARGET, observes_mutable_state=True, direct_errors=(_INPUT,),
    summary='Assemble a covered regional matrix from the exact selected inputs.')

RENDER = C('command.regional_mart.render', {'dataset': DATASET, 'role': P('workbook_role', str)},
    {'product': PRODUCT}, handler=_RUNTIME + 'render', resource='render',
    source_binding=_NO_TARGET, direct_errors=(_WORKBOOK,),
    summary='Render one declared projection of the monthly regional matrix.')

VERIFY = C('command.regional_mart.verify', {'dataset': DATASET,
    'allow_partial': P('allow_partial', bool), **{name: PRODUCT for name in ROLES}},
    {name: PRODUCT for name in (*ROLES, 'index')}, handler=_RUNTIME + 'verify', resource='parse',
    source_binding=_NO_TARGET, direct_errors=(_WORKBOOK, ErrorRef('regional_mart.coverage_incomplete')),
    summary='Verify physical workbook bytes and issue the matrix-linked delivery index.')
