"""command.issue.select: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.publications import PublicationListing
from stratbox.shared.data.publications import AssetSelection
from stratbox.actions.commands._contracts import C, P, SelectionReport

DEFINITION = C(
    'command.issue.select',
    {'listing': P('listing', PublicationListing), 'query': P('query', required=False)},
    {
        'selection': P('selection', AssetSelection),
        'report': P('selection_report', SelectionReport, required=False),
    },
    handler='stratbox.core.commands.publications:issue_select',
    summary='Select publication assets and report the coverage of the requested issues.',
    description='Select publication assets and report the coverage of the requested issues.',
    parameters=parameter_contracts(('format', 'issue_id', 'query', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={},
    action_stage='locate',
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
        ErrorRef('publication.ambiguous_asset'),
        ErrorRef('publication.listing_required'),
        ErrorRef('selection.ambiguity_policy_invalid'),
        ErrorRef('selection.calendar_date_required'),
        ErrorRef('selection.candidate_limit'),
        ErrorRef('selection.conflicting_query_alias'),
        ErrorRef('selection.coverage_intent_invalid'),
        ErrorRef('selection.date_axis_invalid'),
        ErrorRef('selection.date_axis_unavailable'),
        ErrorRef('selection.date_range_invalid'),
        ErrorRef('selection.date_range_required'),
        ErrorRef('selection.expected_issues_required'),
        ErrorRef('selection.expected_membership_limit'),
        ErrorRef('selection.incomparable_issue_order'),
        ErrorRef('selection.incompatible_issue_fields'),
        ErrorRef('selection.invalid_date'),
        ErrorRef('selection.invalid_issue_order'),
        ErrorRef('selection.invalid_limit'),
        ErrorRef('selection.invalid_report'),
        ErrorRef('selection.invalid_tokens'),
        ErrorRef('selection.issue_mode_invalid'),
        ErrorRef('selection.order_is_not_date_axis'),
        ErrorRef('selection.report_scope_conflict'),
        ErrorRef('selection.source_scope_conflict'),
        ErrorRef('selection.typed_query_required'),
        ErrorRef('selection.unknown_query_field'),
    ),
)
