"""The second projection checks the exact records identity produced by the first."""
from stratbox.actions.model import Call, CascadeDefinition, GraphBody, InputRef, OutputRef
from stratbox.actions.scenarios.macro_mart.build import DEFINITION as MACRO
from stratbox.actions.scenarios.regional_mart.build import DEFINITION as REGIONAL

DEFINITION = CascadeDefinition('cascade.marts.build',
    inputs=MACRO.inputs,
    outputs={'macro': MACRO.outputs['macro'], 'regional': REGIONAL.outputs['regional']},
    body=GraphBody((
        Call('macro', MACRO.id, {'records': InputRef('records')}),
        Call('regional', REGIONAL.id, {'records': InputRef('records'), 'proof': OutputRef('macro', 'proof')}),
    ), {'macro': OutputRef('macro', 'macro'), 'regional': OutputRef('regional', 'regional')},
        required_completions=('macro', 'regional')),
    summary='Build national and regional workbooks from one sealed records selection.')
