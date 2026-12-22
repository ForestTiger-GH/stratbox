"""Validate a StatisticalTable independently of a legacy SourceDataset."""
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalTable
from stratbox.shared.errors import ErrorRef


DEFINITION = C(
    'command.records.validate',
    {'dataset': P('dataset', (StatisticalTable, SourceDataset)),
     'profile': P('record_profile', RecordProfile, required=False)},
    {'dataset': P('dataset', StatisticalTable), 'assessment': P('assessment', Assessment)},
    handler='stratbox.core.commands.records:validate',
    summary='Verify native and derived statistical table evidence.',
    description='Check row status, unique grain, actual scope, operand links and property receipts.',
    action_stage='validate',
    direct_errors=(ErrorRef('statistics.coverage_conflict'), ErrorRef('statistics.profile_invalid'), ErrorRef('source.context_conflict')),
)
