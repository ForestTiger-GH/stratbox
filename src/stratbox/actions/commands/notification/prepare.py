"""command.notification.prepare: authored command contract."""
from stratbox.actions.model import EvidenceRequirement, SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.commands._contracts import C, JournalPage, P

DEFINITION = C(
    'command.notification.prepare',
    {
        'facts': P('journal_facts', (tuple, JournalPage), required=False),
        'page': P('journal_page', JournalPage, required=False),
    },
    {'intents': P('notification_intents', tuple)},
    effects=('notification.state',),
    providers=('notification_state',),
    evidence_requirements=(
        EvidenceRequirement('journal_source', ('facts', 'page')),
        EvidenceRequirement('journal_member', ('facts', 'page')),
    ),
    handler='stratbox.core.commands.notifications:notification_prepare',
    summary='Derive notification intents from an acknowledged journal interval.',
    description='Derive notification intents from an acknowledged journal interval.',
    parameters=parameter_contracts(
        ('after_sequence', 'after_intent', 'format', 'issue_id', 'limit', 'route', 'selector', 'source_id', 'subscription_id'),
    ),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='notify',
    direct_errors=(
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.invalid_semantic_type'),
        ErrorRef('codec.invalid_type_schema'),
        ErrorRef('codec.ndarray_dtype_not_admitted'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('dataframe.dtype_unsupported'),
        ErrorRef('dataframe.scalar_unsupported'),
        ErrorRef('dataframe.timezone_unsupported'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
        ErrorRef('notification.duplicate_or_reordered_fact'),
        ErrorRef('notification.invalid_fact'),
        ErrorRef('notification.invalid_selector'),
        ErrorRef('notification.mixed_or_unknown_fact_stream'),
        ErrorRef('notification.member_resolver_required'),
        ErrorRef('notification.member_limit'),
        ErrorRef('notification.journal_stream_changed'),
        ErrorRef('notification.cursor_expired'),
        ErrorRef('notification.one_consumption_input_required'),
        ErrorRef('notification.page_filter_not_bound'),
        ErrorRef('notification.page_limit'),
        ErrorRef('notification.sequence_gap'),
        ErrorRef('notification.state_rejected'),
        ErrorRef('notification.state_unknown'),
    ),
)
