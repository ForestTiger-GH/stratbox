"""cbr.corporate_lending.sme_debt_subj_i source definition and explicit competence scope."""
from stratbox.domains.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE, METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_STATISTICS_INTERPRET
from stratbox.domains.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, CorporateMeaning, SourceRequirement, MappingRules
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

SME_DEBT_SUBJ_I_PUBLICATION = Publication(
    'cbr.corporate_lending.sme_debt_subj_i', FAMILY_ID, 'SME individual entrepreneur debt by region',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_13_I_Debt_sme_subj.xlsx', None,
)

SME_DEBT_SUBJ_I_TABLE = StatisticalSettings(
    SME_DEBT_SUBJ_I_PUBLICATION.series_id, (
        TableVariant('table_1', 'ИП\\ итого', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_2', 'ИП\\ в\\ т\\.ч\\.\\ просроч\\.\\ итого', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_3', 'ИП\\ в\\ рублях', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_4', 'ИП\\ в\\ т\\.ч\\ просроч\\.\\ в\\ рублях', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_5', 'ИП\\ в\\ инвалюте', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
        TableVariant('table_6', 'ИП\\ в\\ т\\.ч\\.\\ просроч\\.\\ в\\ инвалюте', 'statistics', 'stock', 'as_of', ('source_activity_or_geography', 'denomination_group', 'borrower_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Corporate, SME and individual-entrepreneur perimeters and published activity classifications remain distinct. Source cells retain every period before model selection.'),
    ), corporate=CorporateMeaning('01_13_I', 'history', 'geography', 'stock', 'SME_IE'),
)

SME_DEBT_SUBJ_I = author_source(SeriesSpec(
    id=SME_DEBT_SUBJ_I_PUBLICATION.series_id,
    publication=SME_DEBT_SUBJ_I_PUBLICATION,
    semantics=Semantics('credit_debt_stock', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.requests:prepare_request"),
            SME_DEBT_SUBJ_I_PUBLICATION, Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.discovery:scan"),
            SME_DEBT_SUBJ_I_PUBLICATION, Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.selection:select"),
            SME_DEBT_SUBJ_I_PUBLICATION, Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.assessment:assess"),
            SME_DEBT_SUBJ_I_PUBLICATION, Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.materials.identification:identify"),
            SourceRequirement(SME_DEBT_SUBJ_I_PUBLICATION.series_id, SME_DEBT_SUBJ_I_PUBLICATION.formats, issue_required=SME_DEBT_SUBJ_I_PUBLICATION.issue_model == 'dated', locator=SME_DEBT_SUBJ_I_PUBLICATION.locator, filename_pattern=SME_DEBT_SUBJ_I_PUBLICATION.filename_pattern, publication_kind=SME_DEBT_SUBJ_I_PUBLICATION.kind), Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.validation.observations:validate"),
            SourceRequirement(SME_DEBT_SUBJ_I_PUBLICATION.series_id, SME_DEBT_SUBJ_I_PUBLICATION.formats, issue_required=SME_DEBT_SUBJ_I_PUBLICATION.issue_model == 'dated', locator=SME_DEBT_SUBJ_I_PUBLICATION.locator, filename_pattern=SME_DEBT_SUBJ_I_PUBLICATION.filename_pattern, publication_kind=SME_DEBT_SUBJ_I_PUBLICATION.kind), Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.alignment.observations:align"),
            MappingRules(SME_DEBT_SUBJ_I_PUBLICATION.series_id), Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.tables.statistics.extraction:extract"),
            SME_DEBT_SUBJ_I_TABLE, Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.interpretation.statistics:interpret"),
            SME_DEBT_SUBJ_I_TABLE, Applicability(source_ids=frozenset({SME_DEBT_SUBJ_I_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period_bindings', 'row_bindings', 'corporate_period', 'corporate_model_period')), direct_errors=METHODS_INTERPRETATION_STATISTICS_INTERPRET),
    }),
), SourceProfile(
    measurement='credit_debt_stock',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('table_1', 'table_2', 'table_3', 'table_4', 'table_5', 'table_6'),
    references=('geography', 'okved2'),
    status='partial_scope',
    expected_scope='observed_only',
 ))
