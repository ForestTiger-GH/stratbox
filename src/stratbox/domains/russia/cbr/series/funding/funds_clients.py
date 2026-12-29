"""cbr.funding.funds_clients source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, FUNDING_STOCK_VARIANTS

FUNDS_CLIENTS_PUBLICATION = Publication(
    'cbr.funding.funds_clients', FAMILY_ID, 'Client funds',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Borrowings/02_02_Funds_clients.xlsx', None,
)

FUNDS_CLIENTS_TABLE = StatisticalSettings(
    FUNDS_CLIENTS_PUBLICATION.series_id, FUNDING_STOCK_VARIANTS,
)

FUNDS_CLIENTS = author_source(SeriesSpec(
    id=FUNDS_CLIENTS_PUBLICATION.series_id,
    publication=FUNDS_CLIENTS_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        FUNDS_CLIENTS_PUBLICATION, FUNDS_CLIENTS_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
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
