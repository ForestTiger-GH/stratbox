"""Extract a declared statistical role group with one domain pass."""
from collections.abc import Mapping

from stratbox.actions.commands._contracts import C, READABLE, P, RETAINED_FILE_ACCESS
from stratbox.actions.model import SourceBindingPolicy
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.shared.data.assessment import Assessment

DEFINITION = C(
    "command.records.extract_group",
    {"material": READABLE, "issue": P("issue", required=False)},
    {"tables": P("record_tables", Mapping),
     "metadata": P("metadata", Mapping), "assessment": P("assessment", Assessment)},
    handler="stratbox.domains.russia.rosstat.methods.population.extract:encode",
    specialize=True, resource="parse", optional_providers=("archive_reader", "filestore"),
    access_requirements=RETAINED_FILE_ACCESS,
    parameters=parameter_contracts(("format", "issue_id", "source_id")),
    source_binding=SourceBindingPolicy(asserted_inputs=("material",)),
    data_stages={}, action_stage="extract",
    summary="Extract selected native tables and assess their coverage.",
)
