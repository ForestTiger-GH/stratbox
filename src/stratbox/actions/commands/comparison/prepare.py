"""Prepare matched office and population operands from records or an integrated slice."""
from collections.abc import Mapping
from stratbox.actions.commands._contracts import C, P, DATASET
from stratbox.shared.errors import ErrorRef


DEFINITION = C(
    'command.comparison.prepare',
    {
        'offices': P('offices', (tuple, Mapping), required=False),
        'population': P('population', (tuple, Mapping), required=False),
        'correspondence': P('correspondence', (tuple, Mapping), required=False),
        'scope': P('scope', (Mapping, tuple)),
        'slice': P('universe_slice', (tuple, Mapping), required=False),
    },
    {
        'numerator': DATASET,
        'denominator': DATASET,
        'gaps': P('gaps', tuple),
        'proof': P('proof', Mapping),
    },
    resource='parse',
    handler='stratbox.core.commands.space:prepare_comparison',
    summary='Prepare matched office and population operands from records or an integrated slice.',
    description='Prepare matched office and population operands from records or an integrated slice.',
    action_stage='align',
    direct_errors=(
        ErrorRef('ratio.incompatible_inputs'),
        ErrorRef('ratio.semantic_mismatch'),
        ErrorRef('calculation.applicability_limit'),
    ),
)
