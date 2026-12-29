"""cbr.household_finance.households_bm source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

HOUSEHOLDS_BM_PUBLICATION = Publication(
    'cbr.household_finance.households_bm', FAMILY_ID, 'Household financial assets and liabilities: balances',
    'rolling', ('xlsx',), 'fixed', 'https://cbr.ru/vfs/statistics/households/households_bm.xlsx', None,
)

HOUSEHOLDS_BM_TABLE = StatisticalSettings(
    HOUSEHOLDS_BM_PUBLICATION.series_id, (
        TableVariant('methodology', 'Методологический\\ комментарий', 'metadata', None, 'mixed_source_periods', ('source_hierarchy', 'instrument', 'seasonal_adjustment'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Balances and transactions remain separate; seasonal adjustment and methodology sheets are preserved. Published transactions are not differences of balances.'),
        TableVariant('balances', 'Балансы', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'instrument', 'seasonal_adjustment'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Balances and transactions remain separate; seasonal adjustment and methodology sheets are preserved. Published transactions are not differences of balances.'),
        TableVariant('balances_sa', 'Балансы\\ \\(с\\.к\\.\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'instrument', 'seasonal_adjustment'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Balances and transactions remain separate; seasonal adjustment and methodology sheets are preserved. Published transactions are not differences of balances.'),
        TableVariant('seasonal_metadata', 'Метаданные', 'metadata', None, 'mixed_source_periods', ('source_hierarchy', 'instrument', 'seasonal_adjustment'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Balances and transactions remain separate; seasonal adjustment and methodology sheets are preserved. Published transactions are not differences of balances.'),
    ),
)

HOUSEHOLDS_BM = author_source(SeriesSpec(
    id=HOUSEHOLDS_BM_PUBLICATION.series_id,
    publication=HOUSEHOLDS_BM_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        HOUSEHOLDS_BM_PUBLICATION, HOUSEHOLDS_BM_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('methodology', 'balances', 'balances_sa', 'seasonal_metadata'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
