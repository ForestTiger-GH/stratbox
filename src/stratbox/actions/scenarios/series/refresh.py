"""scenario.series.refresh: authored scenario contract."""
from stratbox.shared.execution import DEFAULT_PARALLELISM
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from dataclasses import replace
from stratbox.actions.model import Call, GraphBody, InputRef, MethodRef, OutputRef, ScenarioDefinition
from stratbox.actions.commands._contracts import P, DATASET, READABLE, PHYSICAL
from stratbox.actions.operations.processing.dataset.ingest import DEFINITION as INGEST
from stratbox.actions.operations.processing.dataset.retain import DEFINITION as RETAIN
from stratbox.actions.operations.records.extraction.workbook import DEFINITION as OPERATION_SERIES_EXTRACT_WORKBOOK

DEFINITION = ScenarioDefinition(
    'scenario.series.refresh',
    inputs={
        **{
            'material': P('material', required=False),
            'physical': P('physical', required=False),
            'issue': P('issue', required=False),
        },
        'material': replace(READABLE, required=False),
        'physical': replace(PHYSICAL, required=False),
        'dataset': replace(DATASET, required=False),
        **{name: P(name, required=False) for name in (
            'tables',
            'index',
            'listing',
            'location',
            'query',
            'locator',
            'baseline',
            'destination',
            'product_destination',
            'dataset_destination',
        )},
    },
    outputs={
        **OPERATION_SERIES_EXTRACT_WORKBOOK.outputs,
        'reference': P('artifact', required=False),
        'retained_reference': replace(RETAIN.outputs['reference'], required=False),
        'dataset_snapshot_ref': replace(INGEST.outputs['reference'], required=False),
        'product': P('product', required=False),
        'product_reference': P('artifact', required=False),
    },
    body=GraphBody(
        (
            Call(
                'extract',
                'operation.series.extract_workbook',
                {'material': InputRef('material'), 'physical': InputRef('physical'), 'issue': InputRef('issue')},
            ),
        ),
        {'dataset': OutputRef('extract', 'dataset'), 'assessment': OutputRef('extract', 'assessment')},
    ),
    recipe=MethodRef('stratbox.actions.scenarios.series._recipe:refresh'),
    summary='Refresh a selected source through acquisition, qualified observations and requested products.',
    description='Refresh a selected source through acquisition, qualified observations and requested products.',
    parameters=parameter_contracts(('align', 'properties', 'languages', 'use', 'retain', 'ingest', 'product', 'window', 'max_items', 'completion')),
    possible_calls=frozenset(
        (
            'operation.dataset.ingest',
            'operation.dataset.retain',
            'operation.observations.align',
            'operation.observations.merge',
            'operation.observations.validate',
            'operation.product.retain',
            'operation.series.acquire',
            'operation.series.extract_any',
            'operation.source.check',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64, 'map_items': 10000, 'map_window': DEFAULT_PARALLELISM},
    direct_errors=(
        ErrorRef('acceptance.assessment_required'),
        ErrorRef('acceptance.collection_element_type_mismatch'),
        ErrorRef('acceptance.coordinate_coverage_missing'),
        ErrorRef('acceptance.coverage_missing'),
        ErrorRef('acceptance.qualification_missing'),
        ErrorRef('acceptance.value_type_mismatch'),
        ErrorRef('graph.duplicate_step'),
        ErrorRef('graph.invalid_map'),
        ErrorRef('graph.unknown_obligation'),
        ErrorRef('metadata.mutable_dataclass'),
        ErrorRef('metadata.string_keys_required'),
        ErrorRef('port.duplicate_coverage_coordinate'),
        ErrorRef('port.invalid_coverage_coordinate'),
        ErrorRef('port.invalid_outcomes'),
        ErrorRef('port.invalid_type'),
    ),
)
