"""CBR regional publication 02_04_New_loans_ind."""
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings
from stratbox.domains.lifecycle import SourceProfile, author_source
from .._regional_issuance import commands, variants
from ._common import FAMILY_ID

NEW_LOANS_IND_PUBLICATION = Publication(
    'cbr.household_lending.new_loans_ind', FAMILY_ID, 'Resident household credit issuance by territory',
    'rolling', ('xlsx',), 'fixed',
    'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_04_New_loans_ind.xlsx', None,
)
NEW_LOANS_IND_TABLE = StatisticalSettings(
    NEW_LOANS_IND_PUBLICATION.series_id, variants(),
)
NEW_LOANS_IND = author_source(SeriesSpec(
    id=NEW_LOANS_IND_PUBLICATION.series_id,
    publication=NEW_LOANS_IND_PUBLICATION,
    semantics=Semantics('credit_issuance_flow', ('report_date', 'territory', 'currency', 'measure'),
                        'Resident household credit issuance by territory.'),
    commands=commands(NEW_LOANS_IND_PUBLICATION, NEW_LOANS_IND_TABLE),
), SourceProfile(
    measurement='credit_issuance_flow',
    scientific_scope='Resident household credit issuance by territory.',
    limitations=('Observation periods do not establish publication dates or revision order.',),
    quantities=('flow',),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
))
