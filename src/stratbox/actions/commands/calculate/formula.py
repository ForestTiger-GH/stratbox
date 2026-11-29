"""command.calculate.formula: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.actions.commands._contracts import C, DATASET, P

DEFINITION = C(
    'command.calculate.formula',
    {'dataset': DATASET},
    {'dataset': P('dataset', DerivedDataset)},
    resource='calculate',
    handler='stratbox.core.commands.calculations:calculate_formula',
    summary='Evaluate an admitted formula with explicit operand semantics.',
    description='Evaluate an admitted formula with explicit operand semantics.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'dataset': 'calculation'},
    action_stage='calculate',
    direct_errors=(
        ErrorRef('calculation.nonfinite'),
        ErrorRef('calculation.numeric_value_required'),
        ErrorRef('codec.cyclic_value'),
        ErrorRef('codec.invalid_limits'),
        ErrorRef('codec.invalid_semantic_type'),
        ErrorRef('codec.invalid_type_schema'),
        ErrorRef('codec.ndarray_dtype_not_admitted'),
        ErrorRef('codec.structure_limit'),
        ErrorRef('dataframe.dtype_unsupported'),
        ErrorRef('dataframe.scalar_unsupported'),
        ErrorRef('dataframe.timezone_unsupported'),
        ErrorRef('dataset.required'),
        ErrorRef('formula.dimension_mismatch'),
        ErrorRef('formula.duplicate_operand'),
        ErrorRef('formula.expression_not_admitted'),
        ErrorRef('formula.incompatible_unit'),
        ErrorRef('formula.no_eligible_group'),
        ErrorRef('formula.operand_missing'),
        ErrorRef('formula.output_dimension_mismatch'),
        ErrorRef('formula.semantic_mismatch'),
        ErrorRef('formula.zero_denominator'),
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
    ),
)
