"""cbr.funding.dep_entrepreneur source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, FUNDING_STOCK_VARIANTS

DEP_ENTREPRENEUR_PUBLICATION = Publication(
    'cbr.funding.dep_entrepreneur', FAMILY_ID, 'Individual entrepreneur funds',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Borrowings/02_07_Dep_enterpreneur.xlsx', None,
)

DEP_ENTREPRENEUR_TABLE = StatisticalSettings(
    DEP_ENTREPRENEUR_PUBLICATION.series_id, FUNDING_STOCK_VARIANTS,
)

DEP_ENTREPRENEUR = author_source(SeriesSpec(
    id=DEP_ENTREPRENEUR_PUBLICATION.series_id,
    publication=DEP_ENTREPRENEUR_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        DEP_ENTREPRENEUR_PUBLICATION, DEP_ENTREPRENEUR_TABLE,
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
