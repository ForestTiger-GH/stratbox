"""operation.dataset.retain: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import P, DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.artifact.commit import DEFINITION as COMMAND_ARTIFACT_COMMIT

DEFINITION = op(
    'operation.dataset.retain',
    {'dataset': DATASET, 'destination': P('destination', required=False)},
    (
        Call('encode', 'command.value.encode', {'value': InputRef('dataset')}),
        Call(
            'save',
            'command.artifact.commit',
            {'material': OutputRef('encode', 'representation'), 'destination': InputRef('destination')},
        ),
    ),
    {'reference': OutputRef('save', 'reference')},
    effects=('save',),
    contracts={'reference': COMMAND_ARTIFACT_COMMIT.outputs['reference']},
    summary='Encode and retain a portable typed dataset.',
    description='Encode and retain a portable typed dataset.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
