"""cbr.corporate_lending.sme_fd_okved2 source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, CorporateMeaning
from stratbox.domains.russia.cbr.common.publications import SORS_INDEX
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, DISTRICT_DEBT_VARIANTS

SME_FD_OKVED2_PUBLICATION = Publication(
    'cbr.corporate_lending.sme_fd_okved2', FAMILY_ID, 'SME loans by federal district and OKVED2 section',
    'dated', ('xlsx',), 'index', SORS_INDEX, '01_12_A_Loans_sme_by_fd_activity_(?P<date>\\d{8})\\.xlsx',
)

SME_FD_OKVED2_TABLE = StatisticalSettings(
    SME_FD_OKVED2_PUBLICATION.series_id, DISTRICT_DEBT_VARIANTS, corporate=CorporateMeaning('01_12_A', 'district', 'geography_activity', 'mixed', 'SME'),
)

SME_FD_OKVED2 = author_source(SeriesSpec(
    id=SME_FD_OKVED2_PUBLICATION.series_id,
    publication=SME_FD_OKVED2_PUBLICATION,
    semantics=Semantics('credit_debt_stock', ('report_date', 'territory', 'activity', 'currency', 'measure'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        SME_FD_OKVED2_PUBLICATION, SME_FD_OKVED2_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings', 'corporate_period', 'corporate_model_period'),
    ),
), SourceProfile(
    measurement='credit_debt_stock',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.'),
    quantities=(),
    expected_members=('table_1',),
    references=('geography', 'okved2'),
    status='partial_scope',
    expected_scope='observed_only',
 ))
