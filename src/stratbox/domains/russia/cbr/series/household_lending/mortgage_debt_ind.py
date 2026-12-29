"""cbr.household_lending.mortgage_debt_ind source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.series._statistics import statistics_commands
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

MORTGAGE_DEBT_IND_PUBLICATION = Publication(
    'cbr.household_lending.mortgage_debt_ind', FAMILY_ID, 'Household loan debt',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_05_Debt_ind.xlsx', None,
)

MORTGAGE_DEBT_IND_TABLE = StatisticalSettings(
    MORTGAGE_DEBT_IND_PUBLICATION.series_id, (
        TableVariant('total', 'итого', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('table_2', 'в\\ т\\.ч\\.\\ просроч\\.', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('rub', 'в\\ рублях', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('table_4', 'в\\ т\\.ч\\.\\ просроч\\.\\ в\\ рублях', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('fx', 'в\\ инвалюте', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('table_6', 'в\\ т\\.ч\\.\\ просроч\\.\\ в\\ инвалюте', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
    ),
)

MORTGAGE_DEBT_IND = author_source(SeriesSpec(
    id=MORTGAGE_DEBT_IND_PUBLICATION.series_id,
    publication=MORTGAGE_DEBT_IND_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=statistics_commands(
        MORTGAGE_DEBT_IND_PUBLICATION, MORTGAGE_DEBT_IND_TABLE,
        interpretation_parameters=('issue_id', 'period_bindings', 'row_bindings'),
    ),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('total', 'table_2', 'rub', 'table_4', 'fx', 'table_6'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
