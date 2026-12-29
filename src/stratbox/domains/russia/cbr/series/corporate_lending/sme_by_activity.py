"""cbr.corporate_lending.sme_by_activity source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, CorporateMeaning
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, ACTIVITY_ISSUANCE_VARIANTS

SME_BY_ACTIVITY_PUBLICATION = Publication(
    'cbr.corporate_lending.sme_by_activity', FAMILY_ID, 'SME lending by OKVED2 classes',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_10_F_New_loans_sme_by_activity.xlsx', None,
)

SME_BY_ACTIVITY_TABLE = StatisticalSettings(
    SME_BY_ACTIVITY_PUBLICATION.series_id, ACTIVITY_ISSUANCE_VARIANTS, corporate=CorporateMeaning('01_10_F', 'history', 'activity', 'flow', 'SME'),
)

SME_BY_ACTIVITY = author_source(SeriesSpec(
    id=SME_BY_ACTIVITY_PUBLICATION.series_id,
    publication=SME_BY_ACTIVITY_PUBLICATION,
    semantics=Semantics('credit_issuance_flow', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        SME_BY_ACTIVITY_PUBLICATION, SME_BY_ACTIVITY_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings', 'corporate_period', 'corporate_model_period'),
    ),
), SourceProfile(
    measurement='credit_issuance_flow',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('flow',),
    expected_members=('total', 'rub', 'fx'),
    references=('geography', 'okved2'),
    status='partial_scope',
    expected_scope='observed_only',
 ))
