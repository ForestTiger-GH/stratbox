"""cbr.monetary_statistics.survey_cb source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

SURVEY_CB_PUBLICATION = Publication(
    'cbr.monetary_statistics.survey_cb', FAMILY_ID, 'Central bank survey',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/credit_statistics/survey/survey_cb.xlsx', None,
)

SURVEY_CB_TABLE = StatisticalSettings(
    SURVEY_CB_PUBLICATION.series_id, (
        TableVariant('table_1', 'Агрегированная\\ форма\\ обзора', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
        TableVariant('reported_transactions', 'Операции', 'statistics', 'flow', 'source_interval', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
        TableVariant('reported_growth_mom', 'ММ_%', 'statistics', 'ratio', 'source_interval', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
        TableVariant('reported_growth_yoy', 'ГГ_%', 'statistics', 'ratio', 'source_interval', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
        TableVariant('reported_growth_ytd', 'К\\ началу\\ года_%', 'statistics', 'ratio', 'source_interval', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
    ),
)

SURVEY_CB = author_source(SeriesSpec(
    id=SURVEY_CB_PUBLICATION.series_id,
    publication=SURVEY_CB_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        SURVEY_CB_PUBLICATION, SURVEY_CB_TABLE,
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
