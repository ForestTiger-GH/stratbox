"""cbr.banking_sector_structure.obs_table_20s source definition and explicit competence scope."""
from stratbox.domains.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE, METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_STATISTICS_INTERPRET
from stratbox.domains.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, SourceRequirement, MappingRules
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

OBS_TABLE_20S_PUBLICATION = Publication(
    'cbr.banking_sector_structure.obs_table_20s', FAMILY_ID, 'Banking sector balance sheet and loan maturity structure',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/Content/Document/File/115862/obs_tabl20%D1%81.xlsx', None,
)

OBS_TABLE_20S_TABLE = StatisticalSettings(
    OBS_TABLE_20S_PUBLICATION.series_id, (
        TableVariant('table_1', 'Активы\\ \\-\\ всего', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_2', 'Активы\\ \\-\\ рубли', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_3', 'Активы\\ \\-\\ валюта', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_4', 'Активы\\ \\-\\ в\\ ин\\.\\ валюте\\ \\$', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_5', 'Пассивы\\ \\-\\ всего', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_6', 'Пассивы\\ \\-\\ рубли', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_7', 'Пассивы\\ \\-\\ валюта', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_8', 'Пассивы\\ \\-\\ в\\ ин\\.\\ валюте\\ \\$', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_9', 'Корпоративные\\ кредиты\\ по\\ срокам', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
        TableVariant('table_10', 'Кредиты\\ физ\\.лицам\\ по\\ срокам', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'balance_side', 'valuation_currency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published balance-sheet hierarchy, valuation currency and loan maturity components are preserved without implicit summation.'),
    ),
)

OBS_TABLE_20S = author_source(SeriesSpec(
    id=OBS_TABLE_20S_PUBLICATION.series_id,
    publication=OBS_TABLE_20S_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.requests:prepare_request"),
            OBS_TABLE_20S_PUBLICATION, Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.discovery:scan"),
            OBS_TABLE_20S_PUBLICATION, Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.selection:select"),
            OBS_TABLE_20S_PUBLICATION, Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.assessment:assess"),
            OBS_TABLE_20S_PUBLICATION, Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.materials.identification:identify"),
            SourceRequirement(OBS_TABLE_20S_PUBLICATION.series_id, OBS_TABLE_20S_PUBLICATION.formats, issue_required=OBS_TABLE_20S_PUBLICATION.issue_model == 'dated', locator=OBS_TABLE_20S_PUBLICATION.locator, filename_pattern=OBS_TABLE_20S_PUBLICATION.filename_pattern, publication_kind=OBS_TABLE_20S_PUBLICATION.kind), Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.validation.observations:validate"),
            SourceRequirement(OBS_TABLE_20S_PUBLICATION.series_id, OBS_TABLE_20S_PUBLICATION.formats, issue_required=OBS_TABLE_20S_PUBLICATION.issue_model == 'dated', locator=OBS_TABLE_20S_PUBLICATION.locator, filename_pattern=OBS_TABLE_20S_PUBLICATION.filename_pattern, publication_kind=OBS_TABLE_20S_PUBLICATION.kind), Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.alignment.observations:align"),
            MappingRules(OBS_TABLE_20S_PUBLICATION.series_id), Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.tables.statistics.extraction:extract"),
            OBS_TABLE_20S_TABLE, Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.interpretation.statistics:interpret"),
            OBS_TABLE_20S_TABLE, Applicability(source_ids=frozenset({OBS_TABLE_20S_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period_bindings', 'row_bindings')), direct_errors=METHODS_INTERPRETATION_STATISTICS_INTERPRET),
    }),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('table_1', 'table_2', 'table_3', 'table_4', 'table_5', 'table_6', 'table_7', 'table_8', 'table_9', 'table_10'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
