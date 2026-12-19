"""Scientific calculations with more than one source owner."""
from stratbox.actions.model.domains import Applicability, CalculationSpec, CommandSpec, DomainSpec, TransitionBinding
from stratbox.actions.model.immutable import freeze
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import assemble_domain, author_calculation
from stratbox.shared.data.datasets.comparison import DENSITY_ID, DENSITY_SIGNATURE

_SETTINGS = {
    'semantic_profile': 'scientific',
    'arithmetic_profile': 'formula_decimal',
    'relation_signature': DENSITY_SIGNATURE,
    'output_metric': DENSITY_ID,
    'require_matched_grain': True,
}

DENSITY = author_calculation(
    CalculationSpec(
        DENSITY_ID,
        commands={'command.calculate.ratio': CommandSpec(
            MethodRef('stratbox.core.commands.calculations:calculate_ratio'), _SETTINGS,
            Applicability(source_ids=frozenset({DENSITY_ID})))},
        transition_bindings=tuple(TransitionBinding('operation.comparison.prepare', case,
                                                     'command.comparison.prepare')
                                  for case in ('records', 'universe')),
        input_topology='coupled',
        semantics={'same_period_and_perimeter': True, 'basis': 'january_stock',
                   'preparation': 'operation.comparison.prepare'},
        settings=_SETTINGS,
    ),
    scientific_scope='Stationary offices per 100,000 permanent residents on 1 January '
                     'using a single dated reporting perimeter for each operand pair.',
    limitations=('Mobile facilities are outside the stationary definition.',
                 'The stationary component set changes on 1 April 2022.',
                 'A reported, positive January population and complete office components are required.',
                 'Ratios of overlapping territories cannot be added or averaged.'),
    mode='scientific',
)

CALCULATIONS = freeze({DENSITY.id: DENSITY})


def calculation_scope(records):
    """Assemble rule references for this snapshot without introducing a publisher."""
    return assemble_domain(DomainSpec('neutral', {}, {}, calculations=records))
