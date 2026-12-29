"""CBR regional publication 02_11_New_loans_mortgage."""
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings
from stratbox.domains.lifecycle import SourceProfile, author_source
from .._regional_issuance import commands, variants
from ._common import FAMILY_ID

MORTGAGE_NEW_LOANS_PUBLICATION = Publication(
    'cbr.household_lending.mortgage_new_loans', FAMILY_ID, 'Mortgage issuance amount by territory',
    'rolling', ('xlsx',), 'fixed',
    'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_11_New_loans_mortgage.xlsx', None,
)
MORTGAGE_NEW_LOANS_TABLE = StatisticalSettings(
    MORTGAGE_NEW_LOANS_PUBLICATION.series_id, variants(),
)
MORTGAGE_NEW_LOANS = author_source(SeriesSpec(
    id=MORTGAGE_NEW_LOANS_PUBLICATION.series_id,
    publication=MORTGAGE_NEW_LOANS_PUBLICATION,
    semantics=Semantics('credit_issuance_flow', ('report_date', 'territory', 'currency', 'measure'),
                        'Mortgage issuance amount by territory.'),
    commands=commands(MORTGAGE_NEW_LOANS_PUBLICATION, MORTGAGE_NEW_LOANS_TABLE),
), SourceProfile(
    measurement='credit_issuance_flow',
    scientific_scope='Mortgage issuance amount by territory.',
    limitations=('Observation periods do not establish publication dates or revision order.',),
    quantities=('flow',),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
))
