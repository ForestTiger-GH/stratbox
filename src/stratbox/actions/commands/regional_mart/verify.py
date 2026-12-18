"""Authored command.regional_mart.verify contract."""

from stratbox.actions.commands._contracts import C, DATASET, P
from stratbox.actions.commands.regional_mart._contracts import NO_TARGET, PRODUCT, RUNTIME, WORKBOOK_ERROR
from stratbox.actions.products.regional_mart.contracts import ROLES
from stratbox.shared.errors import ErrorRef

DEFINITION = C('command.regional_mart.verify', {'dataset': DATASET,
    'allow_partial': P('allow_partial', bool), **{name: PRODUCT for name in ROLES}},
    {name: PRODUCT for name in (*ROLES, 'index')}, handler=RUNTIME + 'verify', resource='parse',
    source_binding=NO_TARGET, direct_errors=(WORKBOOK_ERROR, ErrorRef('regional_mart.coverage_incomplete')),
    action_stage='validate',
    summary='Verify physical workbook bytes and issue the matrix-linked delivery index.')
