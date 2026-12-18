"""cascade.sources.refresh: authored cascade contract."""
from stratbox.shared.execution import DEFAULT_PARALLELISM
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.model import CascadeDefinition, GraphBody, InputRef, MapCall, MethodRef, OutputRef
from stratbox.actions.commands._contracts import P

DEFINITION = CascadeDefinition(
    'cascade.sources.refresh',
    inputs={
        **{'members': P('members', tuple)},
        'release_members': P('accepted_members', tuple, required=False),
        'member_destination': P('destination', required=False),
        'expected_token': P('state_token', required=False),
    },
    outputs={'results': P('result_collection', tuple), 'outcomes': P('unit_outcomes', tuple)},
    body=GraphBody(
        (
            MapCall(
                'refresh',
                'scenario.series.refresh',
                InputRef('members'),
                item_input='material',
                output_port='dataset',
            ),
        ),
        {'results': OutputRef('refresh', 'items'), 'outcomes': OutputRef('refresh', 'outcomes')},
    ),
    recipe=MethodRef('stratbox.actions.cascades._composition:sources_refresh'),
    summary='Refresh a bounded collection of independently qualified source scenarios.',
    description='Refresh a bounded collection of independently qualified source scenarios.',
    parameters=parameter_contracts(('allow_empty', 'result_port', 'window', 'max_items', 'completion')),
    possible_calls=frozenset(('scenario.analysis.prepare', 'scenario.release.publish', 'scenario.series.refresh')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 10002, 'map_items': 10000, 'map_window': DEFAULT_PARALLELISM},
    direct_errors=(
        ErrorRef('acceptance.assessment_required'),
        ErrorRef('acceptance.collection_element_type_mismatch'),
        ErrorRef('acceptance.coordinate_coverage_missing'),
        ErrorRef('acceptance.coverage_missing'),
        ErrorRef('acceptance.qualification_missing'),
        ErrorRef('acceptance.value_type_mismatch'),
        ErrorRef('cascade.member_invalid'),
        ErrorRef('cascade.member_output_invalid'),
        ErrorRef('cascade.member_policy_unsupported'),
        ErrorRef('cascade.members_required'),
        ErrorRef('cascade.mixed_members'),
        ErrorRef('cascade.scenario_required'),
        ErrorRef('graph.duplicate_step'),
        ErrorRef('graph.invalid_collection_completion'),
        ErrorRef('graph.invalid_collection_minimum'),
        ErrorRef('graph.invalid_optional_member'),
        ErrorRef('graph.unknown_obligation'),
        ErrorRef('metadata.mutable_dataclass'),
        ErrorRef('metadata.string_keys_required'),
        ErrorRef('port.duplicate_coverage_coordinate'),
        ErrorRef('port.invalid_coverage_coordinate'),
        ErrorRef('port.invalid_outcomes'),
        ErrorRef('port.invalid_type'),
        ErrorRef('recipe.member_limit'),
    ),
)
