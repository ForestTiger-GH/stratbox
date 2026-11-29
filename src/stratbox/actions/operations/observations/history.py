"""operation.observations.history: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from dataclasses import replace
from stratbox.actions.model import Call, InputRef, MethodRef, OutputRef
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.observations.merge import DEFINITION as COMMAND_OBSERVATIONS_MERGE
from stratbox.actions.commands.observations.resolve_revisions import DEFINITION as COMMAND_OBSERVATIONS_RESOLVE_REVISIONS
from stratbox.actions.commands.observations.select import DEFINITION as COMMAND_OBSERVATIONS_SELECT
from stratbox.actions.commands.observations.validate import DEFINITION as COMMAND_OBSERVATIONS_VALIDATE

DEFINITION = op(
    'operation.observations.history',
    {
        'datasets': COMMAND_OBSERVATIONS_MERGE.inputs['datasets'],
        'policy': COMMAND_OBSERVATIONS_RESOLVE_REVISIONS.inputs['policy'],
        'query': replace(COMMAND_OBSERVATIONS_SELECT.inputs['query'], required=False),
    },
    (
        Call(
            'revisions',
            'command.observations.resolve_revisions',
            {'datasets': InputRef('datasets'), 'policy': InputRef('policy')},
        ),
        Call('merge', 'command.observations.merge', {'datasets': OutputRef('revisions', 'datasets')}),
        Call('validate', 'command.observations.validate', {'dataset': OutputRef('merge', 'dataset')}),
    ),
    {
        'dataset': OutputRef('validate', 'dataset'),
        'assessment': OutputRef('validate', 'assessment'),
        'decisions': OutputRef('revisions', 'decisions'),
    },
    checks=('validate',),
    recipe=MethodRef('stratbox.actions.operations.observations._history:history'),
    contracts={
        'dataset': COMMAND_OBSERVATIONS_VALIDATE.outputs['dataset'],
        'assessment': COMMAND_OBSERVATIONS_VALIDATE.outputs['assessment'],
        'decisions': COMMAND_OBSERVATIONS_RESOLVE_REVISIONS.outputs['decisions'],
    },
    summary='Resolve revisions, select observations and validate the resulting history.',
    description='Resolve revisions, select observations and validate the resulting history.',
    parameters=parameter_contracts(()),
    possible_calls=frozenset(
        (
            'command.observations.merge',
            'command.observations.resolve_revisions',
            'command.observations.select',
            'command.observations.validate',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64},
    direct_errors=(),
)
