"""Commit a verified table and its descriptor to a generation-checked slot."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P
from stratbox.actions.model import AccessRequirement
from stratbox.shared.data.datasets.statistical import RecordProfile
from stratbox.shared.errors import ErrorRef


DEFINITION = C(
    'command.records.commit',
    {'group': P('record_group', Mapping), 'request': P('space_request', str),
     'profile': P('record_profile', RecordProfile), 'selection': P('record_scope', str),
     'purpose': P('record_purpose', str, required=False)},
    {'group': P('record_group', Mapping), 'references': P('record_references', tuple),
     'receipt': P('record_receipt', Mapping)},
    handler='stratbox.core.commands.records:commit',
    summary='Commit a verified table and its descriptor to a generation-checked slot.',
    description='Commit a verified table and its descriptor to a generation-checked slot.',
    action_stage='retain',
    resource='storage_write', effects=('records.commit',), providers=('record_store',),
    access_requirements=tuple(AccessRequirement('record_store', method, input_name='request')
                              for method in ('describe', 'commit', 'reconcile')),
    direct_errors=(ErrorRef('source.context_conflict'), ErrorRef('statistics.profile_invalid'), ErrorRef('statistics.native_basis_required'),
                   ErrorRef('effect.identity_conflict'), ErrorRef('effect.rejected'), ErrorRef('dataset.unknown'),
                   ErrorRef('provider.undeclared'),),
)
