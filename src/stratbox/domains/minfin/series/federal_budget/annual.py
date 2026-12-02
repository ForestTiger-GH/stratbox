"""minfin / series / federal budget / annual."""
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


FED_ANNUAL_PUBLICATION = SourceRules("minfin.fedbud.annex3.annual", "minfin.fedbud", FEDERAL_INDEX, FEDERAL_ASSETS[2], FEDERAL_ASSETS, "annual", "annual")


FED_ANNUAL_TABLE = TableRules("minfin.fedbud.annex3.annual", "minfin.fedbud", "annual", "annual", "russian_federal_budget", BUDGET_ROWS)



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
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.requests:prepare_request"), FED_ANNUAL_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.discovery:scan"), FED_ANNUAL_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.selection:select"), FED_ANNUAL_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications.assessment:assess"), FED_ANNUAL_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.tables.budget:extract"), FED_ANNUAL_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.annual"}), parameters=parameter_contracts(('sheet',)), direct_errors=METHODS_BUDGET_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.interpretation.budget:interpret"), FED_ANNUAL_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.annual"}), parameters=parameter_contracts(('issue_id', 'row_rules')), direct_errors=METHODS_BUDGET_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.validation.budget:validate"), FED_ANNUAL_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.annual"}), direct_errors=METHODS_BUDGET_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.alignment.budget:align"), FED_ANNUAL_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.annual"}), direct_errors=METHODS_BUDGET_ALIGN),
    },
), PROFILE)
