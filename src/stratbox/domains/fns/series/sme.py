"""The one continuing SME statistical table, specialized action by action."""
from stratbox.domains.fns._error_contracts import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN_SME, METHODS_PUBLICATIONS_SELECT_ISSUE, METHODS_SME_ALIGN_OBSERVATIONS, METHODS_SME_INTERPRET_COUNTERS, METHODS_SME_SELECT_RECORDS, METHODS_VALIDATION_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.fns.common.publications import SME_PUBLICATION
from stratbox.domains.fns.common.semantics import SME_RULES

SME = SeriesSpec(
    id="fns.sme",
    publication=PublicationSpec("fns.sme", "Unified SME register statistics",
        SME_PUBLICATION.index_url, frozenset({"json"}), "monthly", settings=SME_PUBLICATION),
    semantics=ObservationSemantics(("subject_namespace", "subject", "metric", "period", "perimeter"),
        "stock_at_published_date", "stock", "count", SME_RULES),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.fns.methods.publications:prepare_request"),
            SME_PUBLICATION, Applicability(date_from=SME_PUBLICATION.earliest), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.fns.methods.publications:scan_sme"),
            SME_PUBLICATION, Applicability(formats={"html"}), direct_errors=METHODS_PUBLICATIONS_SCAN_SME),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.fns.methods.publications:select_issue"),
            SME_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT_ISSUE),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.fns.methods.publications:assess"),
            SME_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.fns.methods.sme:select_records"),
            SME_RULES, Applicability(formats={"json"}, source_ids={"fns.sme"}), direct_errors=METHODS_SME_SELECT_RECORDS),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.fns.methods.sme:interpret_counters"),
            SME_RULES, Applicability(source_ids={"fns.sme"}), parameters=parameter_contracts(('as_of',)), direct_errors=METHODS_SME_INTERPRET_COUNTERS),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.fns.methods.validation:validate"),
            SME_RULES, Applicability(source_ids={"fns.sme"}), direct_errors=METHODS_VALIDATION_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.fns.methods.sme:align_observations"),
            SME_RULES, Applicability(source_ids={"fns.sme"}), direct_errors=METHODS_SME_ALIGN_OBSERVATIONS),
    },
)
