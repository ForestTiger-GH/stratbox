"""The one continuing SME statistical table, specialized action by action."""
from stratbox.domains.russia.fns.common.bindings import EXTRACTIONS
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.russia.fns.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN_SME, METHODS_PUBLICATIONS_SELECT_ISSUE
from stratbox.domains.russia.fns.errors.contracts.alignment import METHODS_SME_ALIGN_OBSERVATIONS
from stratbox.domains.russia.fns.errors.contracts.interpretation import METHODS_SME_INTERPRET_COUNTERS
from stratbox.domains.russia.fns.errors.contracts.tables import METHODS_SME_SELECT_RECORDS
from stratbox.domains.russia.fns.errors.contracts.validation import METHODS_VALIDATION_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.fns.common.publications import SME_PUBLICATION
from stratbox.domains.russia.fns.common.semantics import SME_RULES


PROFILE = SourceProfile("published_register_snapshot_date", "Reviewed SME register summary by published territory and legal category.", (
    "API observation time is separate from the register snapshot date.",
    "A missing month remains unknown; carry-forward and fabricated zero are unsupported.",
    "Current geography and entity classifications do not prove historical population.",
    "Public due windows and authoritative revision ordering remain unqualified."),
    quantities=("stock",), references=("geography",), expected_members=("legal_entities", "individual_entrepreneurs"))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

SME = author_source(SeriesSpec(
    id="fns.sme", extractions=EXTRACTIONS[-1:], record_profile_ids=('R3', 'R4', 'R5', 'RD'),
    statistical_service='stratbox.domains.russia.fns.common.service',
    publication=author_source(PublicationSpec("fns.sme", "Unified SME register statistics",
        SME_PUBLICATION.index_url, frozenset({"json"}), "monthly", settings=SME_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("subject_namespace", "subject", "metric", "period", "perimeter"),
        "stock_at_published_date", "stock", "count", SME_RULES),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.publications.requests:prepare_request"),
            SME_PUBLICATION, Applicability(date_from=SME_PUBLICATION.earliest), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.publications.discovery:scan_sme"),
            SME_PUBLICATION, Applicability(formats={"html"}), direct_errors=METHODS_PUBLICATIONS_SCAN_SME),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.publications.selection:select_issue"),
            SME_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT_ISSUE),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.publications.assessment:assess"),
            SME_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.tables.sme:select_records"),
            SME_RULES, Applicability(formats={"json"}, source_ids={"fns.sme"}), parameters=parameter_contracts(('as_of', 'fields', 'statistical_selection')), direct_errors=METHODS_SME_SELECT_RECORDS),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.interpretation.sme:interpret_counters"),
            SME_RULES, Applicability(source_ids={"fns.sme"}), parameters=parameter_contracts(('as_of', 'fields', 'statistical_selection')), direct_errors=METHODS_SME_INTERPRET_COUNTERS),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.validation.observations:validate"),
            SME_RULES, Applicability(source_ids={"fns.sme"}), direct_errors=METHODS_VALIDATION_VALIDATE),
        "command.records.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.fns.methods.records.validate:validate"), SME_RULES),
        "command.observations.standardise": CommandSpec(
            MethodRef("stratbox.domains.russia.fns.methods.alignment:standardise"),
            SME_RULES, Applicability(source_ids={"fns.sme"}), direct_errors=METHODS_SME_ALIGN_OBSERVATIONS),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.alignment.sme:align_observations"),
            SME_RULES, Applicability(source_ids={"fns.sme"}), direct_errors=METHODS_SME_ALIGN_OBSERVATIONS),
    },
), PROFILE)
