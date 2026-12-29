"""cbr.household_lending.mortgage_full source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, MORTGAGE_MEASURE_VARIANTS

MORTGAGE_FULL_PUBLICATION = Publication(
    'cbr.household_lending.mortgage_full', FAMILY_ID, 'Mortgage lending history',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_02_Mortgage.xlsx', None,
)

MORTGAGE_FULL_TABLE = StatisticalSettings(
    MORTGAGE_FULL_PUBLICATION.series_id, MORTGAGE_MEASURE_VARIANTS,
)

MORTGAGE_FULL = author_source(SeriesSpec(
    id=MORTGAGE_FULL_PUBLICATION.series_id,
    publication=MORTGAGE_FULL_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        MORTGAGE_FULL_PUBLICATION, MORTGAGE_FULL_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=(),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
