"""Explicit static fiscal series declarations; no generated runtime operations."""
from stratbox.domains.minfin._error_contracts import METHODS_BUDGET_ALIGN, METHODS_BUDGET_EXTRACT, METHODS_BUDGET_INTERPRET, METHODS_BUDGET_VALIDATE, METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.minfin.common.access import FEDERAL_INDEX, CONSOLIDATED_INDEX, REGIONAL_INDEX, FUND_INDEX
from stratbox.domains.minfin.common.publications import SourceRules, FEDERAL_ASSETS, CONSOLIDATED_ASSETS, REGIONAL_ASSETS, FUND_ASSETS
from stratbox.domains.minfin.common.semantics import TableRules, DocumentRules, BUDGET_ROWS, FUND_ROWS

FED_MONTHLY_PUBLICATION = SourceRules("minfin.fedbud.annex3.monthly", "minfin.fedbud", FEDERAL_INDEX, FEDERAL_ASSETS[0], FEDERAL_ASSETS, "monthly", "ytd")
FED_MONTHLY_TABLE = TableRules("minfin.fedbud.annex3.monthly", "minfin.fedbud", "monthly", "ytd", "russian_federal_budget", BUDGET_ROWS)
FED_MONTHLY = SeriesSpec(
    id="minfin.fedbud.annex3.monthly",
    publication=PublicationSpec("minfin.fedbud.annex3.monthly", "Federal budget, annex 3: monthly", FEDERAL_INDEX, frozenset({"xlsx"}), "monthly", settings=FED_MONTHLY_PUBLICATION),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "ytd", "flow", "RUB", FED_MONTHLY_TABLE),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:prepare_request"), FED_MONTHLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:scan"), FED_MONTHLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:select"), FED_MONTHLY_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:assess"), FED_MONTHLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:extract"), FED_MONTHLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.monthly"}), parameters=parameter_contracts(('sheet',)), direct_errors=METHODS_BUDGET_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:interpret"), FED_MONTHLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.monthly"}), parameters=parameter_contracts(('issue_id', 'row_rules')), direct_errors=METHODS_BUDGET_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:validate"), FED_MONTHLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.monthly"}), direct_errors=METHODS_BUDGET_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:align"), FED_MONTHLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.monthly"}), direct_errors=METHODS_BUDGET_ALIGN),
    },
)

FED_QUARTERLY_PUBLICATION = SourceRules("minfin.fedbud.annex3.quarterly", "minfin.fedbud", FEDERAL_INDEX, FEDERAL_ASSETS[1], FEDERAL_ASSETS, "quarterly", "ytd")
FED_QUARTERLY_TABLE = TableRules("minfin.fedbud.annex3.quarterly", "minfin.fedbud", "quarterly", "ytd", "russian_federal_budget", BUDGET_ROWS)
FED_QUARTERLY = SeriesSpec(
    id="minfin.fedbud.annex3.quarterly",
    publication=PublicationSpec("minfin.fedbud.annex3.quarterly", "Federal budget, annex 3: quarterly", FEDERAL_INDEX, frozenset({"xlsx"}), "quarterly", settings=FED_QUARTERLY_PUBLICATION),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "ytd", "flow", "RUB", FED_QUARTERLY_TABLE),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:prepare_request"), FED_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:scan"), FED_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:select"), FED_QUARTERLY_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:assess"), FED_QUARTERLY_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:extract"), FED_QUARTERLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.quarterly"}), parameters=parameter_contracts(('sheet',)), direct_errors=METHODS_BUDGET_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:interpret"), FED_QUARTERLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.quarterly"}), parameters=parameter_contracts(('issue_id', 'row_rules')), direct_errors=METHODS_BUDGET_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:validate"), FED_QUARTERLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.quarterly"}), direct_errors=METHODS_BUDGET_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:align"), FED_QUARTERLY_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.quarterly"}), direct_errors=METHODS_BUDGET_ALIGN),
    },
)

FED_ANNUAL_PUBLICATION = SourceRules("minfin.fedbud.annex3.annual", "minfin.fedbud", FEDERAL_INDEX, FEDERAL_ASSETS[2], FEDERAL_ASSETS, "annual", "annual")
FED_ANNUAL_TABLE = TableRules("minfin.fedbud.annex3.annual", "minfin.fedbud", "annual", "annual", "russian_federal_budget", BUDGET_ROWS)
FED_ANNUAL = SeriesSpec(
    id="minfin.fedbud.annex3.annual",
    publication=PublicationSpec("minfin.fedbud.annex3.annual", "Federal budget, annex 3: annual", FEDERAL_INDEX, frozenset({"xlsx"}), "annual", settings=FED_ANNUAL_PUBLICATION),
    semantics=ObservationSemantics(("metric", "subject", "period", "perimeter"), "annual", "flow", "RUB", FED_ANNUAL_TABLE),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:prepare_request"), FED_ANNUAL_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:scan"), FED_ANNUAL_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:select"), FED_ANNUAL_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:assess"), FED_ANNUAL_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:extract"), FED_ANNUAL_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.annual"}), parameters=parameter_contracts(('sheet',)), direct_errors=METHODS_BUDGET_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:interpret"), FED_ANNUAL_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.annual"}), parameters=parameter_contracts(('issue_id', 'row_rules')), direct_errors=METHODS_BUDGET_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:validate"), FED_ANNUAL_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.annual"}), direct_errors=METHODS_BUDGET_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:align"), FED_ANNUAL_TABLE, Applicability(source_ids={"minfin.fedbud.annex3.annual"}), direct_errors=METHODS_BUDGET_ALIGN),
    },
)

