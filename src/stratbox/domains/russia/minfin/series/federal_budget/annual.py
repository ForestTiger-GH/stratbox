"""minfin / series / federal budget / annual."""
from stratbox.domains.russia.minfin.series._budget_commands import budget_commands
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.actions.model.domains import ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.domains.russia.minfin.common.access import FEDERAL_INDEX
from stratbox.domains.russia.minfin.common.publications import SourceRules, FEDERAL_ASSETS
from stratbox.domains.russia.minfin.common.semantics import TableRules
from stratbox.domains.russia.minfin.statistics.layouts import rules


FED_ANNUAL_PUBLICATION = SourceRules("minfin.fedbud.annex3.annual", "minfin.fedbud", FEDERAL_INDEX, FEDERAL_ASSETS[2], FEDERAL_ASSETS, "annual", "annual")


FED_ANNUAL_TABLE = TableRules("minfin.fedbud.annex3.annual", "minfin.fedbud", "annual", "annual", "russian_federal_budget",
    rules("minfin.fedbud", "annual"))



PROFILE = SourceProfile("row_declared_annual", "Declared fiscal rows and headers in the reviewed federal budget perimeter.", (
    "Observation frequency does not establish a public issue calendar or due window.",
    "YTD differencing requires a common fiscal year, definition, currency and budget perimeter.",
    "Gaps remain gaps; negative period flow is preserved.",
    "Regional and consolidated scopes can overlap and require a disjoint aggregation rule.",
    "Historical layouts, revision ordering and public due windows require independent evidence."), quantities=("flow",), references=("geography",))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

FED_ANNUAL = author_source(SeriesSpec(
    id="minfin.fedbud.annex3.annual",
    publication=author_source(PublicationSpec("minfin.fedbud.annex3.annual", "Federal budget, annex 3: annual", FEDERAL_INDEX, frozenset({"xlsx"}), "annual", settings=FED_ANNUAL_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "annual", "flow", "RUB", FED_ANNUAL_TABLE),
    statistical_service='stratbox.domains.russia.minfin.records',
    record_profile_ids=('minfin.budget',),
    commands=budget_commands("minfin.fedbud.annex3.annual", FED_ANNUAL_PUBLICATION, FED_ANNUAL_TABLE),
), PROFILE)
