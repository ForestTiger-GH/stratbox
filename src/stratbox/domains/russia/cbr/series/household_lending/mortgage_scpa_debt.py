"""cbr.household_lending.mortgage_scpa_debt source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, MORTGAGE_DEBT_VARIANTS

MORTGAGE_SCPA_DEBT_PUBLICATION = Publication(
    'cbr.household_lending.mortgage_scpa_debt', FAMILY_ID, 'Mortgage debt under shared construction agreements',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_18_Debt_scpa_mortgage.xlsx', None,
)

MORTGAGE_SCPA_DEBT_TABLE = StatisticalSettings(
    MORTGAGE_SCPA_DEBT_PUBLICATION.series_id, MORTGAGE_DEBT_VARIANTS,
)

MORTGAGE_SCPA_DEBT = author_source(SeriesSpec(
    id=MORTGAGE_SCPA_DEBT_PUBLICATION.series_id,
    publication=MORTGAGE_SCPA_DEBT_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        MORTGAGE_SCPA_DEBT_PUBLICATION, MORTGAGE_SCPA_DEBT_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('total', 'table_2', 'table_3', 'table_4', 'rub', 'table_6', 'table_7', 'table_8', 'fx', 'table_10', 'table_11', 'table_12'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
