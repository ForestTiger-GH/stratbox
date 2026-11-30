"""Explicit static fiscal series declarations; no generated runtime operations."""
from stratbox.domains.minfin._error_contracts import METHODS_BUDGET_ALIGN, METHODS_BUDGET_EXTRACT, METHODS_BUDGET_INTERPRET, METHODS_BUDGET_VALIDATE, METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.minfin.common.access import FEDERAL_INDEX, CONSOLIDATED_INDEX, REGIONAL_INDEX, FUND_INDEX
from stratbox.domains.minfin.common.publications import SourceRules, FEDERAL_ASSETS, CONSOLIDATED_ASSETS, REGIONAL_ASSETS, FUND_ASSETS
from stratbox.domains.minfin.common.semantics import TableRules, DocumentRules, BUDGET_ROWS, FUND_ROWS

FUND_MOVEMENT_PUBLICATION = SourceRules("minfin.nwf.flows", "minfin.nwf", FUND_INDEX, FUND_ASSETS[0], FUND_ASSETS, "monthly", "stock", "table")
FUND_MOVEMENT_TABLE = TableRules("minfin.nwf.flows", "minfin.nwf", "monthly", "stock", "russian_national_wealth_fund", FUND_ROWS)
FUND_MOVEMENT = SeriesSpec(
    id="minfin.nwf.flows",
    publication=PublicationSpec("minfin.nwf.flows", "National Wealth Fund: fund_movement", FUND_INDEX, frozenset({"xlsx"}), "monthly", settings=FUND_MOVEMENT_PUBLICATION),
    semantics=ObservationSemantics(("metric", "subject", "period", "unit", "perimeter"), "row_specific", units="row_specific", settings=FUND_MOVEMENT_TABLE),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:prepare_request"), FUND_MOVEMENT_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:scan"), FUND_MOVEMENT_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:select"), FUND_MOVEMENT_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:assess"), FUND_MOVEMENT_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:extract"), FUND_MOVEMENT_TABLE, Applicability(source_ids={"minfin.nwf.flows"}), parameters=parameter_contracts(('sheet',)), direct_errors=METHODS_BUDGET_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:interpret"), FUND_MOVEMENT_TABLE, Applicability(source_ids={"minfin.nwf.flows"}), parameters=parameter_contracts(('issue_id', 'row_rules')), direct_errors=METHODS_BUDGET_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:validate"), FUND_MOVEMENT_TABLE, Applicability(source_ids={"minfin.nwf.flows"}), direct_errors=METHODS_BUDGET_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.budget:align"), FUND_MOVEMENT_TABLE, Applicability(source_ids={"minfin.nwf.flows"}), direct_errors=METHODS_BUDGET_ALIGN),
    },
)
