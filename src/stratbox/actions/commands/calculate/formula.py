"""command.calculate.formula: authored command contract."""
from stratbox.actions.model import ReuseContract, SourceBindingPolicy, WorkDependency
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.calculations import FORMULA_ARITHMETIC_PROFILE
from stratbox.shared.data.datasets.models import DerivedDataset, SourceDataset
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.actions.commands._contracts import C, DATASET, P

DEFINITION = C(
    'command.calculate.formula',
    {'dataset': P('dataset', (SourceDataset, StatisticalTable))},
    {'dataset': P('dataset', (DerivedDataset, StatisticalTable))},
    resource='calculate',
    handler='stratbox.core.commands.calculations:calculate_formula',
    summary='Evaluate an admitted formula with explicit operand semantics.',
    description='Evaluate an admitted formula with explicit operand semantics.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id', 'member', 'use')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'dataset': 'calculation'},
    action_stage='calculate',
    reuse=ReuseContract.deterministic_work(completed=True),
    work_dependencies=(WorkDependency('formula_arithmetic', 'revision', FORMULA_ARITHMETIC_PROFILE.revision),),
    direct_errors=(
        ErrorRef('calculation.semantic_profile_invalid'),
        ErrorRef('calculation.semantic_mismatch'),
        ErrorRef('calculation.applicability_unproven'),
        ErrorRef('calculation.applicability_limit'),
        ErrorRef('qualification.operand_invalid'),
        ErrorRef('qualification.operand_scale_invalid'),
        ErrorRef('qualification.operand_period_invalid'),
        ErrorRef('qualification.operand_dimensions_invalid'),
        ErrorRef('qualification.operand_assumptions_invalid'),
        ErrorRef('qualification.operand_row_required'),
        ErrorRef('qualification.operands_invalid'),
        ErrorRef('qualification.method_unsupported'),
        ErrorRef('calculation.nonfinite'),
        ErrorRef('calculation.numeric_value_required'),
        ErrorRef('calculation.precision_limit'),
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
