"""Authored command.regional_mart.render contract."""

from stratbox.actions.commands._contracts import C, DATASET, P
from stratbox.actions.commands.regional_mart._contracts import NO_TARGET, PRODUCT, RUNTIME, WORKBOOK_ERROR

DEFINITION = C('command.regional_mart.render', {'dataset': DATASET, 'role': P('workbook_role', str)},
    {'product': PRODUCT}, handler=RUNTIME + 'render', resource='render',
    source_binding=NO_TARGET, direct_errors=(WORKBOOK_ERROR,),
    action_stage='render',
    summary='Render one declared projection of the monthly regional matrix.')
