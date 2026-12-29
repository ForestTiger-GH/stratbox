"""minfin / series / federal budget / monthly."""
from stratbox.domains.russia.minfin.series._budget_commands import budget_commands
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.actions.model.domains import ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.domains.russia.minfin.common.access import FEDERAL_INDEX
from stratbox.domains.russia.minfin.common.publications import SourceRules, FEDERAL_ASSETS
from stratbox.domains.russia.minfin.common.semantics import TableRules
from stratbox.domains.russia.minfin.statistics.layouts import rules


FED_MONTHLY_PUBLICATION = SourceRules("minfin.fedbud.annex3.monthly", "minfin.fedbud", FEDERAL_INDEX, FEDERAL_ASSETS[0], FEDERAL_ASSETS, "monthly", "ytd")


FED_MONTHLY_TABLE = TableRules("minfin.fedbud.annex3.monthly", "minfin.fedbud", "monthly", "ytd", "russian_federal_budget",
    rules("minfin.fedbud", "monthly"))



PROFILE = SourceProfile("row_declared_ytd", "Declared fiscal rows and headers in the reviewed federal budget perimeter.", (
    "Observation frequency does not establish a public issue calendar or due window.",
    "YTD differencing requires a common fiscal year, definition, currency and budget perimeter.",
    "Gaps remain gaps; negative period flow is preserved.",
    "Regional and consolidated scopes can overlap and require a disjoint aggregation rule.",
    "Historical layouts, revision ordering and public due windows require independent evidence."), quantities=("flow",), references=("geography",))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

FED_MONTHLY = author_source(SeriesSpec(
    id="minfin.fedbud.annex3.monthly",
    publication=author_source(PublicationSpec("minfin.fedbud.annex3.monthly", "Federal budget, annex 3: monthly", FEDERAL_INDEX, frozenset({"xlsx"}), "monthly", settings=FED_MONTHLY_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "ytd", "flow", "RUB", FED_MONTHLY_TABLE),
    statistical_service='stratbox.domains.russia.minfin.records',
    record_profile_ids=('minfin.budget',),
    commands=budget_commands("minfin.fedbud.annex3.monthly", FED_MONTHLY_PUBLICATION, FED_MONTHLY_TABLE),
), PROFILE)
