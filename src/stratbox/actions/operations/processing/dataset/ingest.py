"""operation.dataset.ingest: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model import Call, InputRef, OutputRef
from stratbox.actions.commands._contracts import P, DATASET
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.dataset.ingest import DEFINITION as COMMAND_DATASET_INGEST

DEFINITION = op(
    'operation.dataset.ingest',
    {'dataset': DATASET, 'destination': P('destination', required=False)},
    (
        Call(
            'write',
            'command.dataset.ingest',
            {'dataset': InputRef('dataset'), 'destination': InputRef('destination')},
        ),
    ),
    {'reference': OutputRef('write', 'reference')},
    effects=('write',),
    contracts={'reference': COMMAND_DATASET_INGEST.outputs['reference']},
    summary='Persist a qualified dataset through an admitted writer.',
    description='Persist a qualified dataset through an admitted writer.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
