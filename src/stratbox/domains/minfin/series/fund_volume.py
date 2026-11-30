"""Explicit static fiscal series declarations; no generated runtime operations."""
from stratbox.domains.minfin._error_contracts import METHODS_DOCUMENTS_ALIGN, METHODS_DOCUMENTS_EXTRACT, METHODS_DOCUMENTS_INTERPRET, METHODS_DOCUMENTS_VALIDATE, METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.minfin.common.access import FEDERAL_INDEX, CONSOLIDATED_INDEX, REGIONAL_INDEX, FUND_INDEX
from stratbox.domains.minfin.common.publications import SourceRules, FEDERAL_ASSETS, CONSOLIDATED_ASSETS, REGIONAL_ASSETS, FUND_ASSETS
from stratbox.domains.minfin.common.semantics import TableRules, DocumentRules, BUDGET_ROWS, FUND_ROWS

FUND_VOLUME_PUBLICATION = SourceRules("minfin.nwf.volume", "minfin.nwf", FUND_INDEX, FUND_ASSETS[1], FUND_ASSETS, "monthly", "stock", "document")
FUND_VOLUME_TABLE = DocumentRules("minfin.nwf.volume")
FUND_VOLUME = SeriesSpec(
    id="minfin.nwf.volume",
    publication=PublicationSpec("minfin.nwf.volume", "National Wealth Fund: fund_volume", FUND_INDEX, frozenset({"docx"}), "monthly", settings=FUND_VOLUME_PUBLICATION),
    semantics=ObservationSemantics(("metric", "subject", "period", "unit", "perimeter"), "row_specific", units="row_specific", settings=FUND_VOLUME_TABLE),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:prepare_request"), FUND_VOLUME_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:scan"), FUND_VOLUME_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:select"), FUND_VOLUME_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.minfin.methods.publications:assess"), FUND_VOLUME_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.minfin.methods.documents:extract"), FUND_VOLUME_TABLE, Applicability(source_ids={"minfin.nwf.volume"}), direct_errors=METHODS_DOCUMENTS_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.minfin.methods.documents:interpret"), FUND_VOLUME_TABLE, Applicability(source_ids={"minfin.nwf.volume"}), parameters=parameter_contracts(('fields', 'issue_id', 'required_text')), direct_errors=METHODS_DOCUMENTS_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.minfin.methods.documents:validate"), FUND_VOLUME_TABLE, Applicability(source_ids={"minfin.nwf.volume"}), direct_errors=METHODS_DOCUMENTS_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.minfin.methods.documents:align"), FUND_VOLUME_TABLE, Applicability(source_ids={"minfin.nwf.volume"}), direct_errors=METHODS_DOCUMENTS_ALIGN),
    },
)
