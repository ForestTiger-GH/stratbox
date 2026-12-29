"""cbr.corporate_lending.corp_debt_c source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, CorporateMeaning
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, DEBT_BY_CATEGORY_VARIANTS

CORP_DEBT_C_PUBLICATION = Publication(
    'cbr.corporate_lending.corp_debt_c', FAMILY_ID, 'Corporate debt by OKVED2 classes',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_02_C_Debt_corp_by_activity.xlsx', None,
)

CORP_DEBT_C_TABLE = StatisticalSettings(
    CORP_DEBT_C_PUBLICATION.series_id, DEBT_BY_CATEGORY_VARIANTS, corporate=CorporateMeaning('01_02_C', 'history', 'activity', 'stock', 'CORPORATE_TOTAL'),
)

CORP_DEBT_C = author_source(SeriesSpec(
    id=CORP_DEBT_C_PUBLICATION.series_id,
    publication=CORP_DEBT_C_PUBLICATION,
    semantics=Semantics('credit_debt_stock', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        CORP_DEBT_C_PUBLICATION, CORP_DEBT_C_TABLE,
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
