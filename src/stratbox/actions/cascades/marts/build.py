"""Share one resolved regional ledger with the national projection."""
from stratbox.actions.model import Call, CascadeDefinition, GraphBody, InputRef, OutputRef
from stratbox.actions.scenarios.macro_mart.build import DEFINITION as MACRO
from stratbox.actions.scenarios.regional_mart.build import DEFINITION as REGIONAL

DEFINITION = CascadeDefinition('cascade.marts.build',
    inputs={'records': MACRO.inputs['records']},
    outputs={'macro': MACRO.outputs['macro'], 'regional': REGIONAL.outputs['regional']},
    body=GraphBody((
        Call('regional', REGIONAL.id, {'records': InputRef('records')}),
        Call('macro', MACRO.id, {
            'records': InputRef('records'),
            'regional_snapshot': OutputRef('regional', 'regional', 'snapshot'),
            'regional_audit': OutputRef('regional', 'regional', 'audit'),
            'regional_evidence': OutputRef('regional', 'regional', 'evidence'),
        }),
    ), {'macro': OutputRef('macro', 'macro'), 'regional': OutputRef('regional', 'regional')},
        required_completions=('regional', 'macro')),
    summary='Build national and regional workbooks from one sealed records selection.')
