"""cbr.service_network.bank_offices source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.errors.bindings.service_network import METHODS_MATERIALS_TERRITORIAL_DOCUMENT_DECODE_DOCUMENT, METHODS_TABLES_SERVICE_NETWORK_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_SERVICE_NETWORK_INTERPRET
from stratbox.domains.russia.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE
from stratbox.domains.russia.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, FamilySettings, SourceRequirement, MappingRules
from stratbox.domains.russia.cbr.common.publications import OFFICES_PAGE
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

BANK_OFFICES_PUBLICATION = Publication(
    'cbr.service_network.bank_offices', FAMILY_ID, 'Credit institution offices by bank and territory',
    'capture', ('html',), 'page', OFFICES_PAGE, None,
)

BANK_OFFICES_TABLE = FamilySettings(BANK_OFFICES_PUBLICATION.series_id, 'bank_offices')

BANK_OFFICES = author_source(SeriesSpec(
    id=BANK_OFFICES_PUBLICATION.series_id,
    publication=BANK_OFFICES_PUBLICATION,
    semantics=Semantics('qualified_official_date_or_capture', ('capture_date', 'territory', 'office_type'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.document.decode": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.territorial_document:decode_document"),
            BANK_OFFICES_TABLE, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_materialized_bytes',)), direct_errors=METHODS_MATERIALS_TERRITORIAL_DOCUMENT_DECODE_DOCUMENT),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.requests:prepare_request"),
            BANK_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.discovery:scan"),
            BANK_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.selection:select"),
            BANK_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.assessment:assess"),
            BANK_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.identification:identify"),
            SourceRequirement(BANK_OFFICES_PUBLICATION.series_id, BANK_OFFICES_PUBLICATION.formats, issue_required=BANK_OFFICES_PUBLICATION.issue_model == 'dated', locator=BANK_OFFICES_PUBLICATION.locator, filename_pattern=BANK_OFFICES_PUBLICATION.filename_pattern, publication_kind=BANK_OFFICES_PUBLICATION.kind), Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.validation.observations:validate"),
            SourceRequirement(BANK_OFFICES_PUBLICATION.series_id, BANK_OFFICES_PUBLICATION.formats, issue_required=BANK_OFFICES_PUBLICATION.issue_model == 'dated', locator=BANK_OFFICES_PUBLICATION.locator, filename_pattern=BANK_OFFICES_PUBLICATION.filename_pattern, publication_kind=BANK_OFFICES_PUBLICATION.kind), Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.alignment.observations:align"),
            MappingRules(BANK_OFFICES_PUBLICATION.series_id), Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.tables.service_network.extraction:extract"),
            BANK_OFFICES_TABLE, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('as_of', 'issue_id', 'last_row', 'national_row', 'sheet')), direct_errors=METHODS_TABLES_SERVICE_NETWORK_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.interpretation.service_network:interpret"),
            BANK_OFFICES_TABLE, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('as_of', 'captured_on', 'issue_id', 'official_as_of')), direct_errors=METHODS_INTERPRETATION_SERVICE_NETWORK_INTERPRET),
    }),
), SourceProfile(
    measurement='qualified_official_date_or_capture',
    scientific_scope='Reviewed published office categories and rows for the observed capture.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.'),
    quantities=('count',),
    expected_members=(),
    references=('geography', 'banks'),
    status='partial_scope',
    expected_scope='observed_only',
 ))
