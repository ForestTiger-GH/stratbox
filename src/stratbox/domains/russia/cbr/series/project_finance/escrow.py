"""cbr.project_finance.escrow source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.errors.bindings.project_finance import METHODS_ESCROW_ALIGNMENT, METHODS_ESCROW_COVERAGE_OBSERVE, METHODS_ESCROW_DOCUMENT_DECODE, METHODS_TABLES_PROJECT_FINANCE_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_PROJECT_FINANCE_INTERPRET
from stratbox.domains.russia.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE
from stratbox.domains.russia.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, FamilySettings, SourceRequirement, MappingRules
from stratbox.domains.russia.cbr.common.publications import ESCROW_INDEX
from stratbox.domains.russia.cbr.common.escrow import COVERAGE_GROUPS
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

ESCROW_PUBLICATION = Publication(
    'cbr.project_finance.escrow', FAMILY_ID, 'Housing project finance and escrow',
    'dated', ('xlsx', 'html'), 'escrow_index', ESCROW_INDEX, None,
)

ESCROW_TABLE = FamilySettings(ESCROW_PUBLICATION.series_id, 'escrow')

ESCROW = author_source(SeriesSpec(
    id=ESCROW_PUBLICATION.series_id,
    publication=ESCROW_PUBLICATION,
    semantics=Semantics('stock_or_metric_specific_flow', ('report_date', 'territory', 'indicator'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.coverage.observe": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.tables.project_finance.fulfillment:observe"),
            COVERAGE_GROUPS, Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
            direct_errors=METHODS_ESCROW_COVERAGE_OBSERVE),
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.document.decode": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.project_finance:decode_document"),
            ESCROW_TABLE, Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
            parameters=parameter_contracts(('max_materialized_bytes',)), direct_errors=METHODS_ESCROW_DOCUMENT_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.requests:prepare_request"),
            ESCROW_PUBLICATION, Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.discovery:scan"),
            ESCROW_PUBLICATION, Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.selection:select"),
            ESCROW_PUBLICATION, Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.assessment:assess"),
            ESCROW_PUBLICATION, Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.identification:identify"),
            SourceRequirement(ESCROW_PUBLICATION.series_id, ESCROW_PUBLICATION.formats, issue_required=ESCROW_PUBLICATION.issue_model == 'dated', locator=ESCROW_PUBLICATION.locator, filename_pattern=ESCROW_PUBLICATION.filename_pattern, publication_kind=ESCROW_PUBLICATION.kind), Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.validation.observations:validate"),
            SourceRequirement(ESCROW_PUBLICATION.series_id, ESCROW_PUBLICATION.formats, issue_required=ESCROW_PUBLICATION.issue_model == 'dated', locator=ESCROW_PUBLICATION.locator, filename_pattern=ESCROW_PUBLICATION.filename_pattern, publication_kind=ESCROW_PUBLICATION.kind), Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.alignment.project_finance:align"),
            MappingRules(ESCROW_PUBLICATION.series_id), Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN + METHODS_ESCROW_ALIGNMENT),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.tables.project_finance.extraction:extract"),
            ESCROW_TABLE, Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_PROJECT_FINANCE_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.interpretation.project_finance:interpret"),
            ESCROW_TABLE, Applicability(source_ids=frozenset({ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('as_of', 'issue_id')), direct_errors=METHODS_INTERPRETATION_PROJECT_FINANCE_INTERPRET),
    }),
), SourceProfile(
    measurement='published_as_of_and_publisher_declared_monthly_flow',
    scientific_scope='Reviewed escrow columns and published geographic rows; cumulative start remains unknown where unspecified.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Released escrow accounts and amounts retain an unspecified cumulative start where applicable. Monthly flows are admitted only from explicitly labeled source columns.'),
    quantities=('stock', 'count', 'ratio', 'flow'),
    expected_members=(),
    references=('geography',),
    status='partial_scope',
    expected_scope='observed_only',
 ))
