"""cbr.corporate_lending.sme_borrowers_info source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, PUBLISHED_MEASURE_VARIANTS

SME_BORROWERS_INFO_PUBLICATION = Publication(
    'cbr.corporate_lending.sme_borrowers_info', FAMILY_ID, 'SME borrowers and loans',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/banksector/loans_to_corporations/02_02_SME_Borrowers_info.xlsx', None,
)

SME_BORROWERS_INFO_TABLE = StatisticalSettings(
    SME_BORROWERS_INFO_PUBLICATION.series_id, PUBLISHED_MEASURE_VARIANTS,
)

SME_BORROWERS_INFO = author_source(SeriesSpec(
    id=SME_BORROWERS_INFO_PUBLICATION.series_id,
    publication=SME_BORROWERS_INFO_PUBLICATION,
    semantics=Semantics('credit_debt_stock', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        SME_BORROWERS_INFO_PUBLICATION, SME_BORROWERS_INFO_TABLE,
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
