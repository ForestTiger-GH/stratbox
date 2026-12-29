"""cbr.funding.escrow_accounts source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

ESCROW_ACCOUNTS_PUBLICATION = Publication(
    'cbr.funding.escrow_accounts', FAMILY_ID, 'Escrow account balances',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/banksector/borrowings/02_28_Escrow_accounts.xlsx', None,
)

ESCROW_ACCOUNTS_TABLE = StatisticalSettings(
    ESCROW_ACCOUNTS_PUBLICATION.series_id, (
        TableVariant('rub', 'в\\ рублях', 'statistics', 'stock', 'as_of', ('source_geography_or_component', 'denomination_group'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Published client funds and budget balances; denominations are separate from measurement currency. Source geography and perimeter editions remain explicit.'),
    ),
)

ESCROW_ACCOUNTS = author_source(SeriesSpec(
    id=ESCROW_ACCOUNTS_PUBLICATION.series_id,
    publication=ESCROW_ACCOUNTS_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        ESCROW_ACCOUNTS_PUBLICATION, ESCROW_ACCOUNTS_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('rub',),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
