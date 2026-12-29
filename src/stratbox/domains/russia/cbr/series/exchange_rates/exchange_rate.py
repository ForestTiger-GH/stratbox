"""cbr.exchange_rates.exchange_rate source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

EXCHANGE_RATE_PUBLICATION = Publication(
    'cbr.exchange_rates.exchange_rate', FAMILY_ID, 'Exchange rate indices',
    'rolling', ('xlsx',), 'fixed', 'https://cbr.ru/vfs/statistics/credit_statistics/ex_rate_ind/exchange_rate.xlsx', None,
)

EXCHANGE_RATE_TABLE = StatisticalSettings(
    EXCHANGE_RATE_PUBLICATION.series_id, (
        TableVariant('table_1', 'Ежемесячные', 'statistics', None, 'month', ('source_measure_or_country', 'frequency', 'reference_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Nominal rates, averages, published indices and trade weights retain separate metric identities and reference bases.'),
        TableVariant('table_2', 'Ежеквартальные', 'statistics', None, 'quarter', ('source_measure_or_country', 'frequency', 'reference_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Nominal rates, averages, published indices and trade weights retain separate metric identities and reference bases.'),
        TableVariant('table_3', 'Доли', 'statistics', 'ratio', 'year', ('source_measure_or_country', 'frequency', 'reference_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Nominal rates, averages, published indices and trade weights retain separate metric identities and reference bases.'),
    ),
)

EXCHANGE_RATE = author_source(SeriesSpec(
    id=EXCHANGE_RATE_PUBLICATION.series_id,
    publication=EXCHANGE_RATE_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        EXCHANGE_RATE_PUBLICATION, EXCHANGE_RATE_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('ratio',),
    expected_members=('table_1', 'table_2', 'table_3'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
