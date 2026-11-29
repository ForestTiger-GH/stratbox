"""operation.dbf.export_csv: authored operation contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from dataclasses import replace
from stratbox.actions.model import Call, CollectCall, InputRef, OutputRef
from stratbox.actions.commands._contracts import P, READABLE
from stratbox.actions.operations._builders import op
from stratbox.actions.commands.artifact.commit import DEFINITION as COMMAND_ARTIFACT_COMMIT
from stratbox.actions.commands.dbf.export_csv import DEFINITION as COMMAND_DBF_EXPORT_CSV

DEFINITION = op(
    'operation.dbf.export_csv',
    {
        'material': READABLE,
        'policy': replace(COMMAND_DBF_EXPORT_CSV.inputs['policy'], required=True),
        'destination': P('destination'),
    },
    (
        Call(
            'export',
            'command.dbf.export_csv',
            {'material': InputRef('material'), 'policy': InputRef('policy')},
        ),
        Call(
            'csv',
            'command.artifact.commit',
            {'material': OutputRef('export', 'csv'), 'destination': InputRef('destination')},
        ),
        Call(
            'evidence',
            'command.artifact.commit',
            {'material': OutputRef('export', 'evidence'), 'destination': InputRef('destination')},
        ),
        CollectCall('receipts', (OutputRef('csv', 'receipt'), OutputRef('evidence', 'receipt'))),
    ),
    {
        'csv_reference': OutputRef('csv', 'reference'),
        'evidence_reference': OutputRef('evidence', 'reference'),
        'physical_assessment': OutputRef('export', 'assessment'),
        'summary': OutputRef('export', 'summary'),
        'receipts': OutputRef('receipts', 'items'),
    },
    effects=('csv', 'evidence'),
    contracts={
        'receipts': P('effect_receipts', tuple),
        'csv_reference': COMMAND_ARTIFACT_COMMIT.outputs['reference'],
        'evidence_reference': COMMAND_ARTIFACT_COMMIT.outputs['reference'],
        'physical_assessment': COMMAND_DBF_EXPORT_CSV.outputs['assessment'],
        'summary': COMMAND_DBF_EXPORT_CSV.outputs['summary'],
    },
    summary='Export and retain CSV and preservation evidence as coherent products.',
    description='Export and retain CSV and preservation evidence as coherent products.',
    parameters=parameter_contracts(()),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    direct_errors=(),
)
