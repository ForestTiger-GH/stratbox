"""minfin / series / consolidated budget / annual."""
from stratbox.domains.russia.minfin.series._budget_commands import budget_commands
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.actions.model.domains import ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.domains.russia.minfin.common.access import CONSOLIDATED_INDEX
from stratbox.domains.russia.minfin.common.publications import SourceRules, CONSOLIDATED_ASSETS
from stratbox.domains.russia.minfin.common.semantics import TableRules
from stratbox.domains.russia.minfin.statistics.layouts import rules


CON_ANNUAL_PUBLICATION = SourceRules("minfin.conbud.annual", "minfin.conbud", CONSOLIDATED_INDEX, CONSOLIDATED_ASSETS[2], CONSOLIDATED_ASSETS, "annual", "annual")


CON_ANNUAL_TABLE = TableRules("minfin.conbud.annual", "minfin.conbud", "annual", "annual", "russian_consolidated_budget",
    rules("minfin.conbud", "annual"))



PROFILE = SourceProfile("row_declared_annual", "Declared fiscal rows and headers in the reviewed consolidated budget perimeter.", (
    "Observation frequency does not establish a public issue calendar or due window.",
    "YTD differencing requires a common fiscal year, definition, currency and budget perimeter.",
    "Gaps remain gaps; negative period flow is preserved.",
    "Regional and consolidated scopes can overlap and require a disjoint aggregation rule.",
    "Historical layouts, revision ordering and public due windows require independent evidence."), quantities=("flow",), references=("geography",))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

CON_ANNUAL = author_source(SeriesSpec(
    id="minfin.conbud.annual",
    publication=author_source(PublicationSpec("minfin.conbud.annual", "Consolidated budget: annual", CONSOLIDATED_INDEX, frozenset({"xlsx"}), "annual", settings=CON_ANNUAL_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "annual", "flow", "RUB", CON_ANNUAL_TABLE),
    statistical_service='stratbox.domains.russia.minfin.records',
    record_profile_ids=('minfin.budget',),
    commands=budget_commands("minfin.conbud.annual", CON_ANNUAL_PUBLICATION, CON_ANNUAL_TABLE),
), PROFILE)
