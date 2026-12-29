"""cbr.corporate_lending.structure_by_benchmark_interest_rate_type source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, PUBLISHED_MEASURE_VARIANTS

STRUCTURE_BY_BENCHMARK_INTEREST_RATE_TYPE_PUBLICATION = Publication(
    'cbr.corporate_lending.structure_by_benchmark_interest_rate_type', FAMILY_ID, 'Corporate debt by benchmark interest rate type',
    'rolling', ('xlsx',), 'fixed', 'https://cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/02_03_Debt_structure_by_benchmark_interest_rate_type.xlsx', None,
)

STRUCTURE_BY_BENCHMARK_INTEREST_RATE_TYPE_TABLE = StatisticalSettings(
    STRUCTURE_BY_BENCHMARK_INTEREST_RATE_TYPE_PUBLICATION.series_id, PUBLISHED_MEASURE_VARIANTS,
)

STRUCTURE_BY_BENCHMARK_INTEREST_RATE_TYPE = author_source(SeriesSpec(
    id=STRUCTURE_BY_BENCHMARK_INTEREST_RATE_TYPE_PUBLICATION.series_id,
    publication=STRUCTURE_BY_BENCHMARK_INTEREST_RATE_TYPE_PUBLICATION,
    semantics=Semantics('credit_debt_stock', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        STRUCTURE_BY_BENCHMARK_INTEREST_RATE_TYPE_PUBLICATION, STRUCTURE_BY_BENCHMARK_INTEREST_RATE_TYPE_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='credit_debt_stock',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=(),
    expected_members=('table_1',),
    references=('geography', 'okved2'),
    status='partial_scope',
    expected_scope='observed_only',
 ))
