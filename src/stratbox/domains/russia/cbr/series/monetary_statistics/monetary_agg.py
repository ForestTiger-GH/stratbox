"""cbr.monetary_statistics.monetary_agg source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

MONETARY_AGG_PUBLICATION = Publication(
    'cbr.monetary_statistics.monetary_agg', FAMILY_ID, 'Monetary aggregates',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/credit_statistics/monetary_agg.xlsx', None,
)

MONETARY_AGG_TABLE = StatisticalSettings(
    MONETARY_AGG_PUBLICATION.series_id, (
        TableVariant('table_1', 'Денежные\\ агрегаты', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
        TableVariant('table_2', 'Денежные\\ агрегаты_Сектора', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.', unit_anchor='A2'),
        TableVariant('reported_growth_yoy', 'Годовые\\ темпы\\ прироста', 'statistics', 'ratio', 'source_interval', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
        TableVariant('reported_growth_ytd', 'Темпы\\ прироста\\ к\\ началу\\ год', 'statistics', 'ratio', 'source_interval', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
        TableVariant('reported_growth_mom', 'Темпы\\ прироста\\ за\\ месяц', 'statistics', 'ratio', 'source_interval', ('source_hierarchy', 'survey_perimeter', 'seasonal_adjustment', 'measure_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Central bank, credit institution and consolidated banking-system perimeters remain separate. Published adjusted growth and transactions differ from computed stock changes.'),
    ),
)

MONETARY_AGG = author_source(SeriesSpec(
    id=MONETARY_AGG_PUBLICATION.series_id,
    publication=MONETARY_AGG_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        MONETARY_AGG_PUBLICATION, MONETARY_AGG_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('ratio', 'stock'),
    expected_members=('table_1', 'table_2', 'reported_growth_yoy', 'reported_growth_ytd', 'reported_growth_mom'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
