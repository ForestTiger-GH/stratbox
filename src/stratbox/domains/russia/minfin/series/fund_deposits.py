"""Explicit static fiscal series declarations; no generated runtime operations."""
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.russia.minfin.errors.contracts.alignment import METHODS_DOCUMENTS_ALIGN
from stratbox.domains.russia.minfin.errors.contracts.tables import METHODS_DOCUMENTS_EXTRACT
from stratbox.domains.russia.minfin.errors.contracts.interpretation import METHODS_DOCUMENTS_INTERPRET
from stratbox.domains.russia.minfin.errors.contracts.validation import METHODS_DOCUMENTS_VALIDATE
from stratbox.domains.russia.minfin.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.minfin.common.access import FEDERAL_INDEX, CONSOLIDATED_INDEX, REGIONAL_INDEX, FUND_INDEX
from stratbox.domains.russia.minfin.common.publications import SourceRules, FEDERAL_ASSETS, CONSOLIDATED_ASSETS, REGIONAL_ASSETS, FUND_ASSETS
from stratbox.domains.russia.minfin.common.semantics import TableRules, DocumentRules, BUDGET_ROWS, FUND_ROWS

FUND_DEPOSITS_PUBLICATION = SourceRules("minfin.nwf.veb_deposits", "minfin.nwf", FUND_INDEX, FUND_ASSETS[3], FUND_ASSETS, "monthly", "stock", "document")
FUND_DEPOSITS_TABLE = DocumentRules("minfin.nwf.veb_deposits", scope="veb_deposits")

PROFILE = SourceProfile('per_row_balance_or_contract_dates', "Explicit reviewed fund fields, unit, valuation basis and published perimeter.", (
    "Document preservation remains available when a reviewed numerical cell map is unavailable.",
    "Report dates, capture dates and economic periods are separate.",
    "Relative indicators require their authored relationship and are nonadditive.",
    "Issue cadence, due windows and authoritative revision ordering remain unqualified."), quantities=('stock',))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

FUND_DEPOSITS = author_source(SeriesSpec(
    id="minfin.nwf.veb_deposits",
    publication=author_source(PublicationSpec("minfin.nwf.veb_deposits", "National Wealth Fund: fund_deposits", FUND_INDEX, frozenset({"doc"}), "monthly", settings=FUND_DEPOSITS_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("metric", "subject", "period", "unit", "perimeter"), "row_specific", units="row_specific", settings=FUND_DEPOSITS_TABLE),
    statistical_service='stratbox.domains.russia.minfin.document_records',
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.publications.requests:prepare_request"), FUND_DEPOSITS_PUBLICATION, Applicability(), parameters=parameter_contracts(('role', 'url')), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.publications.discovery:scan"), FUND_DEPOSITS_PUBLICATION, Applicability(), parameters=parameter_contracts(('url',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.publications.selection:select"), FUND_DEPOSITS_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.publications.assessment:assess"), FUND_DEPOSITS_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.tables.documents:extract"), FUND_DEPOSITS_TABLE, Applicability(source_ids={"minfin.nwf.veb_deposits"}), direct_errors=METHODS_DOCUMENTS_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.interpretation.documents:interpret"), FUND_DEPOSITS_TABLE, Applicability(source_ids={"minfin.nwf.veb_deposits"}), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_DOCUMENTS_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.validation.documents:validate"), FUND_DEPOSITS_TABLE, Applicability(source_ids={"minfin.nwf.veb_deposits"}), direct_errors=METHODS_DOCUMENTS_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.russia.minfin.methods.alignment.documents:align"), FUND_DEPOSITS_TABLE, Applicability(source_ids={"minfin.nwf.veb_deposits"}), direct_errors=METHODS_DOCUMENTS_ALIGN),
    },
), PROFILE)
