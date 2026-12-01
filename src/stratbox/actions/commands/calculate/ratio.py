"""command.calculate.ratio: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.actions.commands._contracts import C, DATASET, P

DEFINITION = C(
    'command.calculate.ratio',
    {'numerator': DATASET, 'denominator': DATASET},
    {'dataset': P('dataset', DerivedDataset)},
    resource='calculate',
    handler='stratbox.core.commands.calculations:calculate_ratio',
    summary='Calculate ratios with compatible dimensions, measures and denominators.',
    description='Calculate ratios with compatible dimensions, measures and denominators.',
    parameters=parameter_contracts(('format', 'issue_id', 'source_id')),
    source_binding=SourceBindingPolicy(specialization_inputs=('dataset', 'view')),
    data_stages={'dataset': 'calculation'},
    action_stage='calculate',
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
        ErrorRef('identity.cyclic_value'),
        ErrorRef('identity.decimal_nan'),
        ErrorRef('identity.opaque_value'),
        ErrorRef('identity.structure_limit'),
        ErrorRef('ratio.ambiguous_denominator'),
        ErrorRef('ratio.incompatible_inputs'),
        ErrorRef('ratio.measure_kind_mismatch'),
        ErrorRef('ratio.semantic_mismatch'),
    ),
)
