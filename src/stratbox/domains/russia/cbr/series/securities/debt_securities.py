"""cbr.securities.debt_securities source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

DEBT_SECURITIES_PUBLICATION = Publication(
    'cbr.securities.debt_securities', FAMILY_ID, 'Domestic debt securities issued: nominal and market value',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/debt_securities/66-debt_securities.xlsx', None,
)

DEBT_SECURITIES_TABLE = StatisticalSettings(
    DEBT_SECURITIES_PUBLICATION.series_id, (
        TableVariant('table_1', 'Квартал\\ \\(номинальная\\ стоимость\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'valuation_basis', 'frequency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Debt securities issued on the domestic market, separate nominal and market valuations and monthly/quarterly tables.'),
        TableVariant('table_2', 'Месяц\\ \\(номинальная\\ стоимость\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'valuation_basis', 'frequency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Debt securities issued on the domestic market, separate nominal and market valuations and monthly/quarterly tables.'),
        TableVariant('table_3', 'Квартал\\ \\(рыночная\\ стоимость\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'valuation_basis', 'frequency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Debt securities issued on the domestic market, separate nominal and market valuations and monthly/quarterly tables.'),
        TableVariant('table_4', 'Месяц\\ \\(рыночная\\ стоимость\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'valuation_basis', 'frequency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Debt securities issued on the domestic market, separate nominal and market valuations and monthly/quarterly tables.'),
    ),
)

DEBT_SECURITIES = author_source(SeriesSpec(
    id=DEBT_SECURITIES_PUBLICATION.series_id,
    publication=DEBT_SECURITIES_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        DEBT_SECURITIES_PUBLICATION, DEBT_SECURITIES_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('table_1', 'table_2', 'table_3', 'table_4'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
