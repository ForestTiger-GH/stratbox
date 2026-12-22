"""operation.series.extract_structured: authored operation contract."""
from stratbox.actions.model import OutputRef
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from dataclasses import replace
from stratbox.actions.model import MethodRef, OperationDefinition, PortContract
from stratbox.actions.commands._contracts import P, ASSESSMENT, DATASET, READABLE, PHYSICAL

from stratbox.actions.operations._builders import operation

DEFINITION = operation(
    'operation.series.extract_structured',
    inputs={
        'material': replace(READABLE, required=False),
        'physical': PortContract('physical', PHYSICAL.value_type, required=False),
        'tables': P('tables', required=False),
        'issue': P('issue', required=False),
    },
    outputs={'dataset': DATASET, 'assessment': ASSESSMENT},
    recipe=MethodRef('stratbox.actions.operations.records.extraction._extraction:structured'),
    summary='Select a declared structured format and interpret its tables.',
    description='Select a declared structured format and interpret its tables.',
    parameters=parameter_contracts(('fields', 'statistical_selection', 'format', 'representation')),
    possible_calls=frozenset(
        (
            'command.csv.decode',
            'command.dbf.decode',
            'command.json.decode',
            'command.observations.validate',
            'command.table.extract',
            'command.table.interpret',
        ),
    ),
    source_binding=SourceBindingPolicy(
        asserted_inputs=('material', 'physical', 'tables'),
        identified_inputs=('dataset', 'view'),
        specialization_inputs=('dataset', 'view'),
    ),
    recipe_bounds={'graph_nodes': 64},
    entrances={'physical': OutputRef('decode', 'physical'), 'tables': OutputRef('select', 'tables')},
    direct_errors=(
        ErrorRef('acceptance.assessment_required'),
        ErrorRef('acceptance.collection_element_type_mismatch'),
        ErrorRef('acceptance.coordinate_coverage_missing'),
        ErrorRef('acceptance.coverage_missing'),
        ErrorRef('acceptance.qualification_missing'),
        ErrorRef('acceptance.value_type_mismatch'),
        ErrorRef('definition.output_contract_required'),
        ErrorRef('port.duplicate_coverage_coordinate'),
        ErrorRef('port.invalid_coverage_coordinate'),
        ErrorRef('port.invalid_outcomes'),
        ErrorRef('port.invalid_type'),
        ErrorRef('recipe.structured_format_required'),
    ),
)
