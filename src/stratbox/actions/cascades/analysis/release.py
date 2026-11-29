"""cascade.analysis.release: authored cascade contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.model import Call, CascadeDefinition, GraphBody, InputRef, MapCall, MethodRef, OutputRef
from stratbox.actions.commands._contracts import P

DEFINITION = CascadeDefinition(
    'cascade.analysis.release',
    inputs={
        **{
            'members': P('members', tuple),
            'member_destination': P('destination', required=False),
            'expected_token': P('state_token', required=False),
        },
        'release_members': P('accepted_members', tuple, required=False),
        'member_destination': P('destination', required=False),
        'expected_token': P('state_token', required=False),
    },
    outputs={
        'results': P('result_collection', tuple),
        'outcomes': P('unit_outcomes', tuple),
        'manifest': P('release_manifest'),
        'receipt': P('publication_receipt'),
    },
    body=GraphBody(
        (
            MapCall(
                'prepare',
                'scenario.analysis.prepare',
                InputRef('members'),
                item_input='dataset',
                inputs={'destination': InputRef('member_destination')},
                parameters={'product': True},
                output_port='reference',
            ),
            Call(
                'publish',
                'scenario.release.publish',
                {'members': OutputRef('prepare', 'items'), 'expected_token': InputRef('expected_token')},
            ),
        ),
        {
            'results': OutputRef('prepare', 'items'),
            'outcomes': OutputRef('prepare', 'outcomes'),
            'manifest': OutputRef('publish', 'manifest'),
            'receipt': OutputRef('publish', 'receipt'),
        },
        required_completions=('publish',),
    ),
    recipe=MethodRef('stratbox.actions.cascades._composition:analysis_release'),
    summary='Prepare analysis members and publish their complete accepted release.',
    description='Prepare analysis members and publish their complete accepted release.',
    parameters=parameter_contracts(
        ('allow_empty', 'analysis_target', 'result_port', 'window', 'max_items', 'completion'),
    ),
    possible_calls=frozenset(('scenario.analysis.prepare', 'scenario.release.publish', 'scenario.series.refresh')),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 10002, 'map_items': 10000, 'map_window': 4},
    direct_errors=(
        ErrorRef('acceptance.assessment_required'),
        ErrorRef('acceptance.collection_element_type_mismatch'),
        ErrorRef('acceptance.coordinate_coverage_missing'),
        ErrorRef('acceptance.coverage_missing'),
        ErrorRef('acceptance.qualification_missing'),
        ErrorRef('acceptance.value_type_mismatch'),
        ErrorRef('cascade.members_required'),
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
