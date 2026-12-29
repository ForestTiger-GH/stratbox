"""CBR regional publication 02_10_Quantity_mortgage."""
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings
from stratbox.domains.lifecycle import SourceProfile, author_source
from .._regional_issuance import commands, variants
from ._common import FAMILY_ID

MORTGAGE_QUANTITY_PUBLICATION = Publication(
    'cbr.household_lending.mortgage_quantity', FAMILY_ID, 'Number of new mortgages by territory',
    'rolling', ('xlsx',), 'fixed',
    'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_10_Quantity_mortgage.xlsx', None,
)
MORTGAGE_QUANTITY_TABLE = StatisticalSettings(
    MORTGAGE_QUANTITY_PUBLICATION.series_id, variants(),
)
MORTGAGE_QUANTITY = author_source(SeriesSpec(
    id=MORTGAGE_QUANTITY_PUBLICATION.series_id,
    publication=MORTGAGE_QUANTITY_PUBLICATION,
    semantics=Semantics('credit_issuance_flow', ('report_date', 'territory', 'currency', 'measure'),
                        'Number of new mortgages by territory.'),
    commands=commands(MORTGAGE_QUANTITY_PUBLICATION, MORTGAGE_QUANTITY_TABLE),
), SourceProfile(
    measurement='credit_issuance_flow',
    scientific_scope='Number of new mortgages by territory.',
    limitations=('Observation periods do not establish publication dates or revision order.',),
    quantities=('flow',),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
))
