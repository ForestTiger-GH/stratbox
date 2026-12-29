"""Growth rates from reviewed percent indices with explicit comparison bases."""
from stratbox.domains.lifecycle import author_calculation
from stratbox.actions.model.domains import Applicability, CalculationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.shared.errors import ErrorRef

INDEX_GROWTH = author_calculation(CalculationSpec(
        id="rosstat.index_growth",
        commands={"command.calculate.index": CommandSpec(
            MethodRef("stratbox.domains.russia.rosstat.calculations.methods.index_growth:percent_index_growth"),
            {"mode": "growth", "base": 100, "semantic_profile": "scientific"}, Applicability(),
            direct_errors=(ErrorRef("rosstat.index_unit_invalid"),))},
        inputs={"observations": "Published percent indices with explicit comparison bases"},
        semantics={"unit": "percent", "measure_kind": "index"},
    ), scientific_scope='Growth rate obtained from a published percent index with an explicit native comparison base.', limitations=('Monthly, year-on-year and YTD comparison bases remain distinct.', 'The transformation does not create chain indices or a common base across methodological breaks.'), mode='scientific')
