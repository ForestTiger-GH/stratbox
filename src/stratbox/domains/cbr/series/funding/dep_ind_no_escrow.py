"""cbr.funding.dep_ind_no_escrow source definition and explicit competence scope."""
from stratbox.domains.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE, METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_STATISTICS_INTERPRET
from stratbox.domains.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, SourceRequirement, MappingRules
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, FUNDING_STOCK_VARIANTS

DEP_IND_NO_ESCROW_PUBLICATION = Publication(
    'cbr.funding.dep_ind_no_escrow', FAMILY_ID, 'Household deposits excluding escrow',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/banksector/borrowings/02_27_Dep_ind_excluding_escrow.xlsx', None,
)

DEP_IND_NO_ESCROW_TABLE = StatisticalSettings(
    DEP_IND_NO_ESCROW_PUBLICATION.series_id, FUNDING_STOCK_VARIANTS,
)

DEP_IND_NO_ESCROW = author_source(SeriesSpec(
    id=DEP_IND_NO_ESCROW_PUBLICATION.series_id,
    publication=DEP_IND_NO_ESCROW_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.requests:prepare_request"),
            DEP_IND_NO_ESCROW_PUBLICATION, Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.discovery:scan"),
            DEP_IND_NO_ESCROW_PUBLICATION, Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.selection:select"),
            DEP_IND_NO_ESCROW_PUBLICATION, Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.assessment:assess"),
            DEP_IND_NO_ESCROW_PUBLICATION, Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.materials.identification:identify"),
            SourceRequirement(DEP_IND_NO_ESCROW_PUBLICATION.series_id, DEP_IND_NO_ESCROW_PUBLICATION.formats, issue_required=DEP_IND_NO_ESCROW_PUBLICATION.issue_model == 'dated', locator=DEP_IND_NO_ESCROW_PUBLICATION.locator, filename_pattern=DEP_IND_NO_ESCROW_PUBLICATION.filename_pattern, publication_kind=DEP_IND_NO_ESCROW_PUBLICATION.kind), Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.validation.observations:validate"),
            SourceRequirement(DEP_IND_NO_ESCROW_PUBLICATION.series_id, DEP_IND_NO_ESCROW_PUBLICATION.formats, issue_required=DEP_IND_NO_ESCROW_PUBLICATION.issue_model == 'dated', locator=DEP_IND_NO_ESCROW_PUBLICATION.locator, filename_pattern=DEP_IND_NO_ESCROW_PUBLICATION.filename_pattern, publication_kind=DEP_IND_NO_ESCROW_PUBLICATION.kind), Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.alignment.observations:align"),
            MappingRules(DEP_IND_NO_ESCROW_PUBLICATION.series_id), Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.tables.statistics.extraction:extract"),
            DEP_IND_NO_ESCROW_TABLE, Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.interpretation.statistics:interpret"),
            DEP_IND_NO_ESCROW_TABLE, Applicability(source_ids=frozenset({DEP_IND_NO_ESCROW_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period_bindings', 'row_bindings')), direct_errors=METHODS_INTERPRETATION_STATISTICS_INTERPRET),
    }),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
