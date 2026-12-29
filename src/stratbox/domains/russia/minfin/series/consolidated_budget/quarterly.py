"""minfin / series / consolidated budget / quarterly."""
from stratbox.domains.russia.minfin.series._budget_commands import budget_commands
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.actions.model.domains import ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.domains.russia.minfin.common.access import CONSOLIDATED_INDEX
from stratbox.domains.russia.minfin.common.publications import SourceRules, CONSOLIDATED_ASSETS
from stratbox.domains.russia.minfin.common.semantics import TableRules
from stratbox.domains.russia.minfin.statistics.layouts import rules


CON_QUARTERLY_PUBLICATION = SourceRules("minfin.conbud.quarterly", "minfin.conbud", CONSOLIDATED_INDEX, CONSOLIDATED_ASSETS[1], CONSOLIDATED_ASSETS, "quarterly", "ytd")


CON_QUARTERLY_TABLE = TableRules("minfin.conbud.quarterly", "minfin.conbud", "quarterly", "ytd", "russian_consolidated_budget",
    rules("minfin.conbud", "quarterly"))



PROFILE = SourceProfile("row_declared_ytd", "Declared fiscal rows and headers in the reviewed consolidated budget perimeter.", (
    "Observation frequency does not establish a public issue calendar or due window.",
    "YTD differencing requires a common fiscal year, definition, currency and budget perimeter.",
    "Gaps remain gaps; negative period flow is preserved.",
    "Regional and consolidated scopes can overlap and require a disjoint aggregation rule.",
    "Historical layouts, revision ordering and public due windows require independent evidence."), quantities=("flow",), references=("geography",))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

CON_QUARTERLY = author_source(SeriesSpec(
    id="minfin.conbud.quarterly",
    publication=author_source(PublicationSpec("minfin.conbud.quarterly", "Consolidated budget: quarterly", CONSOLIDATED_INDEX, frozenset({"xlsx"}), "quarterly", settings=CON_QUARTERLY_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "ytd", "flow", "RUB", CON_QUARTERLY_TABLE),
    statistical_service='stratbox.domains.russia.minfin.records',
    record_profile_ids=('minfin.budget',),
    commands=budget_commands("minfin.conbud.quarterly", CON_QUARTERLY_PUBLICATION, CON_QUARTERLY_TABLE),
), PROFILE)
