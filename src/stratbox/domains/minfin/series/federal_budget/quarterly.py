"""minfin / series / federal budget / quarterly."""
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.minfin.errors.contracts.alignment import METHODS_BUDGET_ALIGN
from stratbox.domains.minfin.errors.contracts.tables import METHODS_BUDGET_EXTRACT
from stratbox.domains.minfin.errors.contracts.interpretation import METHODS_BUDGET_INTERPRET
from stratbox.domains.minfin.errors.contracts.validation import METHODS_BUDGET_VALIDATE
from stratbox.domains.minfin.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.minfin.common.access import FEDERAL_INDEX
from stratbox.domains.minfin.common.publications import SourceRules, FEDERAL_ASSETS
from stratbox.domains.minfin.common.semantics import TableRules, BUDGET_ROWS


FED_QUARTERLY_PUBLICATION = SourceRules("minfin.fedbud.annex3.quarterly", "minfin.fedbud", FEDERAL_INDEX, FEDERAL_ASSETS[1], FEDERAL_ASSETS, "quarterly", "ytd")


FED_QUARTERLY_TABLE = TableRules("minfin.fedbud.annex3.quarterly", "minfin.fedbud", "quarterly", "ytd", "russian_federal_budget", BUDGET_ROWS)



PROFILE = SourceProfile("row_declared_ytd", "Declared fiscal rows and headers in the reviewed federal budget perimeter.", (
    "Observation frequency does not establish a public issue calendar or due window.",
    "YTD differencing requires a common fiscal year, definition, currency and budget perimeter.",
    "Gaps remain gaps; negative period flow is preserved.",
    "Regional and consolidated scopes can overlap and require a disjoint aggregation rule.",
    "Historical layouts, revision ordering and public due windows require independent evidence."), quantities=("flow",), references=("geography",))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

FED_QUARTERLY = author_source(SeriesSpec(
    id="minfin.fedbud.annex3.quarterly",
    publication=author_source(PublicationSpec("minfin.fedbud.annex3.quarterly", "Federal budget, annex 3: quarterly", FEDERAL_INDEX, frozenset({"xlsx"}), "quarterly", settings=FED_QUARTERLY_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "ytd", "flow", "RUB", FED_QUARTERLY_TABLE),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.requests:prepare_request"), FED_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.discovery:scan"), FED_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.selection:select"), FED_QUARTERLY_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.assessment:assess"), FED_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.tables.budget:extract"), FED_QUARTERLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.quarterly"}), parameters=parameter_contracts(('sheet',)), direct_errors=METHODS_BUDGET_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.interpretation.budget:interpret"), FED_QUARTERLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.quarterly"}), parameters=parameter_contracts(('issue_id', 'row_rules')), direct_errors=METHODS_BUDGET_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.validation.budget:validate"), FED_QUARTERLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.quarterly"}), direct_errors=METHODS_BUDGET_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.alignment.budget:align"), FED_QUARTERLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.quarterly"}), direct_errors=METHODS_BUDGET_ALIGN),
    },
), PROFILE)
