"""minfin / series / regional budgets / monthly."""
from stratbox.domains.russia.minfin.series._budget_commands import budget_commands
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.actions.model.domains import ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.domains.russia.minfin.common.access import REGIONAL_INDEX
from stratbox.domains.russia.minfin.common.publications import SourceRules, REGIONAL_ASSETS
from stratbox.domains.russia.minfin.common.semantics import TableRules
from stratbox.domains.russia.minfin.statistics.layouts import rules


SUB_MONTHLY_PUBLICATION = SourceRules("minfin.subbud.monthly", "minfin.subbud", REGIONAL_INDEX, REGIONAL_ASSETS[0], REGIONAL_ASSETS, "monthly", "ytd")


SUB_MONTHLY_TABLE = TableRules("minfin.subbud.monthly", "minfin.subbud", "monthly", "ytd", "russian_regional_budgets",
    rules("minfin.subbud", "monthly"))



PROFILE = SourceProfile("row_declared_ytd", "Declared fiscal rows and headers in the reviewed regional budget perimeter.", (
    "Observation frequency does not establish a public issue calendar or due window.",
    "YTD differencing requires a common fiscal year, definition, currency and budget perimeter.",
    "Gaps remain gaps; negative period flow is preserved.",
    "Regional and consolidated scopes can overlap and require a disjoint aggregation rule.",
    "Historical layouts, revision ordering and public due windows require independent evidence."), quantities=("flow",), references=("geography",))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

SUB_MONTHLY = author_source(SeriesSpec(
    id="minfin.subbud.monthly",
    publication=author_source(PublicationSpec("minfin.subbud.monthly", "Regional budgets: monthly", REGIONAL_INDEX, frozenset({"xlsx"}), "monthly", settings=SUB_MONTHLY_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "ytd", "flow", "RUB", SUB_MONTHLY_TABLE),
    statistical_service='stratbox.domains.russia.minfin.records',
    record_profile_ids=('minfin.budget',),
    commands=budget_commands("minfin.subbud.monthly", SUB_MONTHLY_PUBLICATION, SUB_MONTHLY_TABLE),
), PROFILE)
