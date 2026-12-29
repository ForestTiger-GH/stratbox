"""cbr.external_debt.debt_maturity source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, EXTERNAL_DEBT_VARIANTS

DEBT_MATURITY_PUBLICATION = Publication(
    'cbr.external_debt.debt_maturity', FAMILY_ID, 'External debt by maturity and instrument',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/credit_statistics/debt/debt_maturity.xlsx', None,
)

DEBT_MATURITY_TABLE = StatisticalSettings(
    DEBT_MATURITY_PUBLICATION.series_id, EXTERNAL_DEBT_VARIANTS,
)

DEBT_MATURITY = author_source(SeriesSpec(
    id=DEBT_MATURITY_PUBLICATION.series_id,
    publication=DEBT_MATURITY_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        DEBT_MATURITY_PUBLICATION, DEBT_MATURITY_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('table_1',),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
