"""cbr.corporate_lending.debt_0105a source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.errors.bindings.statistics import METHODS_TABLES_CORPORATE_LENDING_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_INDUSTRIES_INTERPRET, METHODS_VALIDATION_INDUSTRIES_VALIDATE, METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, CODECS_DECODE, CODECS_ENCODE
from stratbox.domains.russia.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, FamilySettings, SourceRequirement, MappingRules
from stratbox.domains.russia.cbr.common.publications import SORS_INDEX
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

DEBT_0105A_PUBLICATION = Publication(
    'cbr.corporate_lending.debt_0105a', FAMILY_ID, 'Regional corporate debt by activity',
    'dated', ('xlsx',), 'index', SORS_INDEX, '01_05_A_Debt_corp_(?P<date>\\d{8})\\.xlsx',
)

DEBT_0105A_TABLE = FamilySettings(DEBT_0105A_PUBLICATION.series_id, 'industry_debt')

DEBT_0105A = author_source(SeriesSpec(
    id=DEBT_0105A_PUBLICATION.series_id,
    publication=DEBT_0105A_PUBLICATION,
    semantics=Semantics('credit_debt_stock', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.requests:prepare_request"),
            DEBT_0105A_PUBLICATION, Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.discovery:scan"),
            DEBT_0105A_PUBLICATION, Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.selection:select"),
            DEBT_0105A_PUBLICATION, Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.assessment:assess"),
            DEBT_0105A_PUBLICATION, Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.identification:identify"),
            SourceRequirement(DEBT_0105A_PUBLICATION.series_id, DEBT_0105A_PUBLICATION.formats, issue_required=DEBT_0105A_PUBLICATION.issue_model == 'dated', locator=DEBT_0105A_PUBLICATION.locator, filename_pattern=DEBT_0105A_PUBLICATION.filename_pattern, publication_kind=DEBT_0105A_PUBLICATION.kind), Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.validation.industries:validate"),
            SourceRequirement(DEBT_0105A_PUBLICATION.series_id, DEBT_0105A_PUBLICATION.formats, issue_required=DEBT_0105A_PUBLICATION.issue_model == 'dated', locator=DEBT_0105A_PUBLICATION.locator, filename_pattern=DEBT_0105A_PUBLICATION.filename_pattern, publication_kind=DEBT_0105A_PUBLICATION.kind), Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_INDUSTRIES_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.alignment.observations:align"),
            MappingRules(DEBT_0105A_PUBLICATION.series_id), Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.tables.corporate_lending.extraction:extract"),
            DEBT_0105A_TABLE, Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_CORPORATE_LENDING_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.interpretation.industries:interpret"),
            DEBT_0105A_TABLE, Applicability(source_ids=frozenset({DEBT_0105A_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'source_name', 'fields')), direct_errors=METHODS_INTERPRETATION_INDUSTRIES_INTERPRET),
    }),
), SourceProfile(
    measurement='credit_debt_stock',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.'),
    quantities=(),
    expected_members=(),
    references=('geography', 'okved2'),
    status='partial_scope',
    expected_scope='observed_only',
 ))
