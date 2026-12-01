"""command.calculate.index: authored command contract."""
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.errors import ErrorRef
from stratbox.shared.data.datasets.models import DerivedDataset
from stratbox.actions.commands._contracts import C, DATASET, P

DEFINITION = C(
    'command.calculate.index',
    {'observations': DATASET},
    {'dataset': P('dataset', DerivedDataset)},
    resource='calculate',
    handler='stratbox.core.commands.calculations:calculate_index',
    summary='Calculate an index under the declared numerical basis.',
    description='Calculate an index under the declared numerical basis.',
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
        ErrorRef('calculation.index_required'),
        ErrorRef('calculation.nonfinite'),
        ErrorRef('calculation.numeric_value_required'),
        ErrorRef('dataset.required'),
    ),
)
