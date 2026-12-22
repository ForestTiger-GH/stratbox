"""Encode a validated table under an explicit record profile."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalTable
from stratbox.shared.errors import ErrorRef


DEFINITION = C(
    'command.records.encode',
    {'dataset': P('dataset', StatisticalTable),
     'profile': P('record_profile', RecordProfile), 'selection': P('record_scope', str, required=False),
     'purpose': P('record_purpose', str, required=False)},
    {'group': P('record_group', Mapping), 'descriptor': P('record_descriptor', Mapping)},
    handler='stratbox.core.commands.records:encode',
    summary='Encode a validated table under an explicit record profile.',
    description='Encode a validated table under an explicit record profile.',
    action_stage='prepare',
    direct_errors=(ErrorRef('source.context_conflict'), ErrorRef('statistics.profile_invalid'), ErrorRef('statistics.native_basis_required'),),
)
