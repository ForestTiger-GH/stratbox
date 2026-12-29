"""CBR regional publication 02_16_New_loans_scpa_mortgage."""
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings
from stratbox.domains.lifecycle import SourceProfile, author_source
from .._regional_issuance import commands, variants
from ._common import FAMILY_ID

MORTGAGE_SCPA_NEW_LOANS_PUBLICATION = Publication(
    'cbr.household_lending.mortgage_scpa_new_loans', FAMILY_ID, 'Shared-construction mortgage issuance amount by territory',
    'rolling', ('xlsx',), 'fixed',
    'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_16_New_loans_scpa_mortgage.xlsx', None,
)
MORTGAGE_SCPA_NEW_LOANS_TABLE = StatisticalSettings(
    MORTGAGE_SCPA_NEW_LOANS_PUBLICATION.series_id, variants(),
)
MORTGAGE_SCPA_NEW_LOANS = author_source(SeriesSpec(
    id=MORTGAGE_SCPA_NEW_LOANS_PUBLICATION.series_id,
    publication=MORTGAGE_SCPA_NEW_LOANS_PUBLICATION,
    semantics=Semantics('credit_issuance_flow', ('report_date', 'territory', 'currency', 'measure'),
                        'Shared-construction mortgage issuance amount by territory.'),
    commands=commands(MORTGAGE_SCPA_NEW_LOANS_PUBLICATION, MORTGAGE_SCPA_NEW_LOANS_TABLE),
), SourceProfile(
    measurement='credit_issuance_flow',
    scientific_scope='Shared-construction mortgage issuance amount by territory.',
    limitations=('Observation periods do not establish publication dates or revision order.',),
    quantities=('flow',),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
))
