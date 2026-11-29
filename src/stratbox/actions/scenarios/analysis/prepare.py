"""scenario.analysis.prepare: authored scenario contract."""
from stratbox.actions.model.alternatives import alternative_ports
from stratbox.actions.operations._manifest import DEFINITIONS as _ALTERNATIVES
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.actions.model import Call, GraphBody, InputRef, MethodRef, OutputRef, ScenarioDefinition
from stratbox.actions.commands._contracts import P

DEFINITION = ScenarioDefinition(
    'scenario.analysis.prepare',
    inputs={**alternative_ports(_ALTERNATIVES, 'inputs'), 'destination': P('destination', required=False)},
    outputs={
        **alternative_ports(_ALTERNATIVES, 'outputs'),
        'product': P('product', required=False),
        'reference': P('artifact', required=False),
    },
    body=GraphBody(
        (Call('validate', 'operation.observations.validate', {'dataset': InputRef('dataset')}),),
        {'dataset': OutputRef('validate', 'dataset')},
    ),
    recipe=MethodRef('stratbox.actions.scenarios.analysis._recipe:analysis'),
    summary='Prepare the declared analysis and its requested retained products.',
    description='Prepare the declared analysis and its requested retained products.',
    parameters=parameter_contracts(('calculation', 'product', 'product_target')),
    possible_calls=frozenset(
        (
            'operation.archive.publish',
            'operation.calculate.change',
            'operation.calculate.flow',
            'operation.calculate.formula',
            'operation.calculate.index',
            'operation.calculate.ratio',
            'operation.calculation.apply_table',
            'operation.constraints.restore',
            'operation.dataset.ingest',
            'operation.dataset.retain',
            'operation.dbf.export_csv',
            'operation.material.acquire',
            'operation.material.acquire_file',
            'operation.material.acquire_http',
            'operation.material.receive',
            'operation.observations.align',
            'operation.observations.history',
            'operation.observations.merge',
            'operation.observations.validate',
            'operation.product.publish',
            'operation.release.publish',
            'operation.series.acquire',
            'operation.series.extract_any',
            'operation.series.extract_archive',
            'operation.series.extract_document',
            'operation.series.extract_structured',
            'operation.series.extract_structured.csv',
            'operation.series.extract_structured.dbf',
            'operation.series.extract_structured.json',
            'operation.series.extract_workbook',
            'operation.source.check',
            'operation.timeseries.adjust',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64},
    direct_errors=(
        ErrorRef('acceptance.assessment_required'),
        ErrorRef('acceptance.collection_element_type_mismatch'),
        ErrorRef('acceptance.coordinate_coverage_missing'),
        ErrorRef('acceptance.coverage_missing'),
        ErrorRef('acceptance.qualification_missing'),
        ErrorRef('acceptance.value_type_mismatch'),
        ErrorRef('analysis.operation_required'),
        ErrorRef('analysis.product_requires_dataset_result'),
        ErrorRef('graph.duplicate_step'),
        ErrorRef('graph.unknown_obligation'),
        ErrorRef('metadata.mutable_dataclass'),
        ErrorRef('metadata.string_keys_required'),
        ErrorRef('port.duplicate_coverage_coordinate'),
        ErrorRef('port.invalid_coverage_coordinate'),
        ErrorRef('port.invalid_outcomes'),
        ErrorRef('port.invalid_type'),
    ),
)
