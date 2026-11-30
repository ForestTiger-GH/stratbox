"""Continuing Form 1-YUR; historical source rules are ordinary shared data."""
from stratbox.domains.fns._error_contracts import METHODS_LEGAL_ENTITIES_ALIGN, METHODS_LEGAL_ENTITIES_INTERPRET, METHODS_LEGAL_ENTITIES_SELECT_TABLES, METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN_LEGAL, METHODS_PUBLICATIONS_SELECT_ISSUE, METHODS_VALIDATION_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.fns.common.publications import LEGAL_PUBLICATION
from stratbox.domains.fns.common.semantics import LEGAL_RULES

LEGAL_ENTITIES = SeriesSpec(
    id="fns.1yur",
    publication=PublicationSpec("fns.1yur", "Form 1-YUR legal entities and registration statistics",
        LEGAL_PUBLICATION.index_url, frozenset({"xls", "xlsx", "zip", "rar"}), "monthly", settings=LEGAL_PUBLICATION),
    semantics=ObservationSemantics(("subject", "metric", "period", "perimeter", "legal_kind"),
        "metric_specific_stock_flow_or_unresolved", units="count", settings=LEGAL_RULES),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.fns.methods.publications:prepare_request"),
            LEGAL_PUBLICATION, Applicability(date_from=LEGAL_PUBLICATION.earliest), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.fns.methods.publications:scan_legal"),
            LEGAL_PUBLICATION, Applicability(formats={"html"}), direct_errors=METHODS_PUBLICATIONS_SCAN_LEGAL),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.fns.methods.publications:select_issue"),
            LEGAL_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT_ISSUE),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.fns.methods.publications:assess"),
            LEGAL_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.fns.methods.legal_entities:select_tables"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), parameters=parameter_contracts(('as_of',)), direct_errors=METHODS_LEGAL_ENTITIES_SELECT_TABLES),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.fns.methods.legal_entities:interpret"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), parameters=parameter_contracts(('as_of',)), direct_errors=METHODS_LEGAL_ENTITIES_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.fns.methods.validation:validate"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), direct_errors=METHODS_VALIDATION_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.fns.methods.legal_entities:align"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), direct_errors=METHODS_LEGAL_ENTITIES_ALIGN),
    },
)
