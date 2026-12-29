"""Continuing Form 1-YUR; historical source rules are ordinary shared data."""
from stratbox.domains.russia.fns.common.bindings import EXTRACTIONS
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.russia.fns.errors.contracts.alignment import METHODS_LEGAL_ENTITIES_ALIGN
from stratbox.domains.russia.fns.errors.contracts.interpretation import METHODS_LEGAL_ENTITIES_INTERPRET
from stratbox.domains.russia.fns.errors.contracts.tables import METHODS_LEGAL_ENTITIES_SELECT_TABLES
from stratbox.domains.russia.fns.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_PREPARE_REQUEST, METHODS_PUBLICATIONS_SCAN_LEGAL, METHODS_PUBLICATIONS_SELECT_ISSUE
from stratbox.domains.russia.fns.errors.contracts.validation import METHODS_VALIDATION_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, PublicationSpec, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.actions.model.reuse import WorkDependency
from stratbox.shared.errors import ErrorRef
from stratbox.domains.russia.fns.common.publications import LEGAL_PUBLICATION
from stratbox.domains.russia.fns.common.semantics import LEGAL_RULES


PROFILE = SourceProfile("per_table_stock_or_event_count_with_explicit_accumulation_limits", "Reviewed Form 1-YUR Part I sheets with separate stock and event measures.", (
    "The first-day report anchor does not establish a public publication deadline.",
    "Sheet, territory and federal-district membership is limited to the selected historical layout.",
    "Unresolved event accumulation is preserved explicitly; reporting dates alone do not define intervals.",
    "Unreviewed historical layouts and revision ordering remain unknown."), quantities=("stock", "count"), references=("geography",))

PUBLICATION_PROFILE = SourceProfile("publication_identity_only", "Observed publisher assets for this continuing source.", ("Discovery and physical decoding do not establish numerical table coverage.", "The public due window and authoritative revision ordering remain unknown."), status="observed_only")

LEGAL_ENTITIES = author_source(SeriesSpec(
    id="fns.1yur", extractions=EXTRACTIONS[:-1], record_profile_ids=('R1', 'R2'),
    statistical_service='stratbox.domains.russia.fns.common.service',
    publication=author_source(PublicationSpec("fns.1yur", "Form 1-YUR legal entities and registration statistics",
        LEGAL_PUBLICATION.index_url, frozenset({"xls", "xlsx", "zip", "rar"}), "monthly", settings=LEGAL_PUBLICATION), PUBLICATION_PROFILE),
    semantics=ObservationSemantics(("subject", "metric", "period", "perimeter", "legal_kind"),
        "metric_specific_stock_flow_or_unresolved", units="count", settings=LEGAL_RULES),
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.publications.requests:prepare_request"),
            LEGAL_PUBLICATION, Applicability(date_from=LEGAL_PUBLICATION.earliest), direct_errors=METHODS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.publications.discovery:scan_legal"),
            LEGAL_PUBLICATION, Applicability(formats={"html"}), direct_errors=METHODS_PUBLICATIONS_SCAN_LEGAL),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.publications.selection:select_issue"),
            LEGAL_PUBLICATION, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT_ISSUE),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.publications.assessment:assess"),
            LEGAL_PUBLICATION, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
        "command.workbook.decode": CommandSpec(MethodRef(
            "stratbox.domains.russia.fns.methods.tables.legal_entities:decode_part_one",
            work_dependencies=(WorkDependency('workbook_parser', 'revision', 'workbook.physical.v2'),)),
            LEGAL_RULES, Applicability(source_ids={'fns.1yur'}),
            parameters=parameter_contracts(('fields', 'statistical_selection')),
            direct_errors=(ErrorRef('statistics.invalid_selection'),
                           ErrorRef('fns.source.legal_kind_sheets_unexpected'))),
        "command.archive.select": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.tables.legal_entities:select_archive_members"),
            LEGAL_RULES, Applicability(source_ids={'fns.1yur'}), direct_errors=tuple(ErrorRef(code) for code in (
                'archive.selection_invalid', 'fns.source.multiple_part_i_workbooks',
                'fns.source.part_i_workbook_unresolved', 'fns.source.source_only_part_ii_present'))),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.tables.legal_entities:select_tables"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), parameters=parameter_contracts(('as_of', 'fields', 'statistical_selection')), direct_errors=METHODS_LEGAL_ENTITIES_SELECT_TABLES),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.interpretation.legal_entities:interpret"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), parameters=parameter_contracts(('as_of', 'fields', 'statistical_selection')), direct_errors=METHODS_LEGAL_ENTITIES_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.validation.observations:validate"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), direct_errors=METHODS_VALIDATION_VALIDATE),
        "command.records.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.fns.methods.records.validate:validate"), LEGAL_RULES),
        "command.observations.standardise": CommandSpec(
            MethodRef("stratbox.domains.russia.fns.methods.alignment:standardise"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), direct_errors=METHODS_LEGAL_ENTITIES_ALIGN),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.russia.fns.methods.alignment.legal_entities:align"),
            LEGAL_RULES, Applicability(source_ids={"fns.1yur"}), direct_errors=METHODS_LEGAL_ENTITIES_ALIGN),
    },
), PROFILE)
