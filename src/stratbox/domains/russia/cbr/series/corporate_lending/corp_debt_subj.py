"""cbr.corporate_lending.corp_debt_subj source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, CorporateMeaning
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, DEBT_BY_CATEGORY_VARIANTS

CORP_DEBT_SUBJ_PUBLICATION = Publication(
    'cbr.corporate_lending.corp_debt_subj', FAMILY_ID, 'Corporate debt by region over time',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_05_D_Debt_subj.xlsx', None,
)

CORP_DEBT_SUBJ_TABLE = StatisticalSettings(
    CORP_DEBT_SUBJ_PUBLICATION.series_id, DEBT_BY_CATEGORY_VARIANTS, corporate=CorporateMeaning('01_05_D', 'history', 'geography', 'stock', 'CORPORATE_TOTAL'),
)

CORP_DEBT_SUBJ = author_source(SeriesSpec(
    id=CORP_DEBT_SUBJ_PUBLICATION.series_id,
    publication=CORP_DEBT_SUBJ_PUBLICATION,
    semantics=Semantics('credit_debt_stock', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        CORP_DEBT_SUBJ_PUBLICATION, CORP_DEBT_SUBJ_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings', 'corporate_period', 'corporate_model_period'),
    ),
), SourceProfile(
    measurement='credit_debt_stock',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('total', 'table_2', 'rub', 'table_4', 'fx', 'table_6'),
    references=('geography', 'okved2'),
    status='partial_scope',
    expected_scope='observed_only',
 ))
