"""Restore and qualify the statistical basis of a complete verified member."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalTable
from stratbox.shared.errors import ErrorRef

from stratbox.shared.data.assessment import Assessment

DEFINITION = C(
    'command.records.reconstruct',
    {'rows': P('rows', tuple), 'evidence': P('evidence', Mapping),
     'profile': P('record_profile', RecordProfile), 'selection': P('record_scope', str),
     'purpose': P('record_purpose', str, required=False)},
    {'dataset': P('dataset', StatisticalTable), 'assessment': P('assessment', Assessment),
     'losses': P('record_losses', tuple)},
    handler='stratbox.core.commands.records:restore',
    summary='Restore and qualify the statistical basis of a complete verified member.',
    description='Restore and qualify the statistical basis of a complete verified member.',
    action_stage='extract',
    direct_errors=(ErrorRef('source.context_conflict'), ErrorRef('statistics.profile_invalid'), ErrorRef('statistics.native_basis_required'),),
)
