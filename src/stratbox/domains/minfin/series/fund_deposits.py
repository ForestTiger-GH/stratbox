"""Explicit static fiscal series declarations; no generated runtime operations."""
from stratbox.domains.minfin._error_contracts import METHODS_DOCUMENTS_ALIGN, METHODS_DOCUMENTS_EXTRACT, METHODS_DOCUMENTS_INTERPRET, METHODS_DOCUMENTS_VALIDATE, METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.minfin.common.access import FEDERAL_INDEX, CONSOLIDATED_INDEX, REGIONAL_INDEX, FUND_INDEX
from stratbox.domains.minfin.common.publications import SourceRules, FEDERAL_ASSETS, CONSOLIDATED_ASSETS, REGIONAL_ASSETS, FUND_ASSETS
from stratbox.domains.minfin.common.semantics import TableRules, DocumentRules, BUDGET_ROWS, FUND_ROWS

FUND_DEPOSITS_PUBLICATION = SourceRules("minfin.nwf.veb_deposits", "minfin.nwf", FUND_INDEX, FUND_ASSETS[3], FUND_ASSETS, "monthly", "stock", "document")
FUND_DEPOSITS_TABLE = DocumentRules("minfin.nwf.veb_deposits")
FUND_DEPOSITS = SeriesSpec(
    id="minfin.nwf.veb_deposits",
    publication=PublicationSpec("minfin.nwf.veb_deposits", "National Wealth Fund: fund_deposits", FUND_INDEX, frozenset({"doc"}), "monthly", settings=FUND_DEPOSITS_PUBLICATION),
    semantics=ObservationSemantics(("metric", "subject", "period", "unit", "perimeter"), "row_specific", units="row_specific", settings=FUND_DEPOSITS_TABLE),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:prepare_request"), FUND_DEPOSITS_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:scan"), FUND_DEPOSITS_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:select"), FUND_DEPOSITS_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:assess"), FUND_DEPOSITS_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.documents:extract"), FUND_DEPOSITS_TABLE, Applicability(source_ids={"minfin.nwf.veb_deposits"}), direct_errors=METHODS_DOCUMENTS_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.documents:interpret"), FUND_DEPOSITS_TABLE, Applicability(source_ids={"minfin.nwf.veb_deposits"}), parameters=parameter_contracts(('fields', 'issue_id', 'required_text')), direct_errors=METHODS_DOCUMENTS_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.documents:validate"), FUND_DEPOSITS_TABLE, Applicability(source_ids={"minfin.nwf.veb_deposits"}), direct_errors=METHODS_DOCUMENTS_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.documents:align"), FUND_DEPOSITS_TABLE, Applicability(source_ids={"minfin.nwf.veb_deposits"}), direct_errors=METHODS_DOCUMENTS_ALIGN),
    },
)
