"""minfin / series / regional budgets / quarterly."""
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.minfin.errors.contracts.alignment import METHODS_BUDGET_ALIGN
from stratbox.domains.minfin.errors.contracts.tables import METHODS_BUDGET_EXTRACT
from stratbox.domains.minfin.errors.contracts.interpretation import METHODS_BUDGET_INTERPRET
from stratbox.domains.minfin.errors.contracts.validation import METHODS_BUDGET_VALIDATE
from stratbox.domains.minfin.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.minfin.common.access import REGIONAL_INDEX
from stratbox.domains.minfin.common.publications import SourceRules, REGIONAL_ASSETS
from stratbox.domains.minfin.common.semantics import TableRules, BUDGET_ROWS


SUB_QUARTERLY_PUBLICATION = SourceRules("minfin.subbud.quarterly", "minfin.subbud", REGIONAL_INDEX, REGIONAL_ASSETS[1], REGIONAL_ASSETS, "quarterly", "ytd")


SUB_QUARTERLY_TABLE = TableRules("minfin.subbud.quarterly", "minfin.subbud", "quarterly", "ytd", "russian_regional_budgets", BUDGET_ROWS)



PROFILE = SourceProfile("row_declared_ytd", "Declared fiscal rows and headers in the reviewed regional budget perimeter.", (
    "Observation frequency does not establish a public issue calendar or due window.",
    "YTD differencing requires a common fiscal year, definition, currency and budget perimeter.",
    "Gaps remain gaps; negative period flow is preserved.",
    "Regional and consolidated scopes can overlap and require a disjoint aggregation rule.",
    "Historical layouts, revision ordering and public due windows require independent evidence."), quantities=("flow",), references=("geography",))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

SUB_QUARTERLY = author_source(SeriesSpec(
    id="minfin.subbud.quarterly",
    publication=author_source(PublicationSpec("minfin.subbud.quarterly", "Regional budgets: quarterly", REGIONAL_INDEX, frozenset({"xlsx"}), "quarterly", settings=SUB_QUARTERLY_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "ytd", "flow", "RUB", SUB_QUARTERLY_TABLE),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.requests:prepare_request"), SUB_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.discovery:scan"), SUB_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.selection:select"), SUB_QUARTERLY_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.assessment:assess"), SUB_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.tables.budget:extract"), SUB_QUARTERLY_TABLE, Applicability(source_ids={"minfin.subbud.quarterly"}), parameters=parameter_contracts(('sheet',)), direct_errors=METHODS_BUDGET_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.interpretation.budget:interpret"), SUB_QUARTERLY_TABLE, Applicability(source_ids={"minfin.subbud.quarterly"}), parameters=parameter_contracts(('issue_id', 'row_rules')), direct_errors=METHODS_BUDGET_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.validation.budget:validate"), SUB_QUARTERLY_TABLE, Applicability(source_ids={"minfin.subbud.quarterly"}), direct_errors=METHODS_BUDGET_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.alignment.budget:align"), SUB_QUARTERLY_TABLE, Applicability(source_ids={"minfin.subbud.quarterly"}), direct_errors=METHODS_BUDGET_ALIGN),
    },
), PROFILE)
