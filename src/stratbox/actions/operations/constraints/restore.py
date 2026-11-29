"""operation.constraints.restore: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, GraphBody, InputRef, OutputRef, RepeatUntil, SemanticPredicate
from stratbox.actions.commands._contracts import P
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.observations.assemble import DEFINITION as COMMAND_OBSERVATIONS_ASSEMBLE
_CLOSURE = GraphBody(
    (
        Call('propagate', 'command.bounds.propagate', {'graph': InputRef('graph'), 'state': InputRef('state')}),
        Call(
            'inherit',
            'command.facts.inherit',
            {'graph': InputRef('graph'), 'state': OutputRef('propagate', 'state')},
        ),
        Call(
            'reconcile',
            'command.facts.reconcile',
            {'state': OutputRef('propagate', 'state'), 'candidates': OutputRef('inherit', 'candidates')},
        ),
    ),
    {'state': OutputRef('reconcile', 'state')},
)
_WAVE = GraphBody(
    (
        RepeatUntil('closure', _CLOSURE, InputRef('state'), inputs={'graph': InputRef('graph')}),
        Call(
            'compile',
            'command.model.compile',
            {'graph': InputRef('graph'), 'state': OutputRef('closure', 'state')},
        ),
        Call('feasible', 'command.model.feasibility', {'problem': OutputRef('compile', 'problem')}),
        Call(
            'optimize',
            'command.bounds.optimize',
            {
                'problem': OutputRef('compile', 'problem'),
                'feasibility': OutputRef('feasible', 'feasibility'),
                'state': OutputRef('closure', 'state'),
            },
        ),
        Call(
            'reconcile',
            'command.facts.reconcile',
            {'state': OutputRef('closure', 'state'), 'optimization': OutputRef('optimize', 'optimization')},
        ),
    ),
    {'state': OutputRef('reconcile', 'state')},
)

DEFINITION = op(
    'operation.constraints.restore',
    {'datasets': P('model_sources')},
    (
        Call('inputs', 'command.model.inputs', {'datasets': InputRef('datasets')}),
        Call('build', 'command.constraints.build', {'bundle': OutputRef('inputs', 'bundle')}),
        RepeatUntil(
            'waves',
            _WAVE,
            OutputRef('build', 'state'),
            stop=SemanticPredicate('optimization_complete', 'equals', True),
            inputs={'graph': OutputRef('build', 'graph')},
        ),
        Call(
            'compile',
            'command.model.compile',
            {'graph': OutputRef('build', 'graph'), 'state': OutputRef('waves', 'state')},
        ),
        Call('feasible', 'command.model.feasibility', {'problem': OutputRef('compile', 'problem')}),
        Call(
            'certify',
            'command.values.certify',
            {'state': OutputRef('waves', 'state'), 'feasibility': OutputRef('feasible', 'feasibility')},
        ),
        Call('assemble', 'command.observations.assemble', {'values': OutputRef('certify', 'values')}),
    ),
    {'dataset': OutputRef('assemble', 'dataset')},
    checks=('feasible', 'certify'),
    contracts={'dataset': COMMAND_OBSERVATIONS_ASSEMBLE.outputs['dataset']},
    summary='Restore and certify numerical values through bounded inference waves.',
    description='Restore and certify numerical values through bounded inference waves.',
    parameters=parameter_contracts(('max_passes',)),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
