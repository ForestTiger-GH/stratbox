"""cbr.banking_sector_structure.obs_table_20s source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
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
    commands=statistics_commands(
        OBS_TABLE_20S_PUBLICATION, OBS_TABLE_20S_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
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
