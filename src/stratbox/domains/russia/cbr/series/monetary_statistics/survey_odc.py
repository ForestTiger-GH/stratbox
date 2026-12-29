"""cbr.monetary_statistics.survey_odc source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID, DEPOSITORY_SURVEY_VARIANTS

SURVEY_ODC_PUBLICATION = Publication(
    'cbr.monetary_statistics.survey_odc', FAMILY_ID, 'Credit institution survey',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/credit_statistics/survey/survey_odc.xlsx', None,
)

SURVEY_ODC_TABLE = StatisticalSettings(
    SURVEY_ODC_PUBLICATION.series_id, DEPOSITORY_SURVEY_VARIANTS,
)

SURVEY_ODC = author_source(SeriesSpec(
    id=SURVEY_ODC_PUBLICATION.series_id,
    publication=SURVEY_ODC_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        SURVEY_ODC_PUBLICATION, SURVEY_ODC_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('flow', 'ratio', 'stock'),
    expected_members=('table_1', 'reported_transactions', 'reported_growth_mom', 'reported_growth_yoy', 'reported_growth_ytd'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
