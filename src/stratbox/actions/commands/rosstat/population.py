"""Encode two bounded, lossless record members in one domain pass."""
from collections.abc import Mapping

from stratbox.actions.commands._contracts import C, MATERIAL, P
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.data.assessment import Assessment

DEFINITION = C(
    "command.rosstat.population.encode",
    {"material": MATERIAL, "issue": P("issue", required=False)},
    {"regions": P("csv", bytes), "municipalities": P("csv", bytes),
     "metadata": P("metadata", Mapping), "assessment": P("assessment", Assessment)},
    handler="stratbox.domains.rosstat.methods.population.extract:encode",
    specialize=True, resource="parse", optional_providers=("archive_reader",),
    parameters=parameter_contracts(("format", "issue_id", "source_id")),
    source_binding=SourceBindingPolicy(asserted_inputs=("material",)),
    data_stages={}, action_stage="extract",
    summary="Qualify a January release and preserve both population record tables.",
)
