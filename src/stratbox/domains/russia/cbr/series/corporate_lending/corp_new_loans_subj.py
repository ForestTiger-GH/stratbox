"""CBR regional publication 01_04_D_New_loans_subj."""
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings
from stratbox.domains.lifecycle import SourceProfile, author_source
from .._regional_issuance import commands, variants
from ._common import FAMILY_ID

CORP_NEW_LOANS_SUBJ_PUBLICATION = Publication(
    'cbr.corporate_lending.corp_new_loans_subj', FAMILY_ID, 'Corporate and individual entrepreneur credit issuance by territory',
    'rolling', ('xlsx',), 'fixed',
    'https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_04_D_New_loans_subj.xlsx', None,
)
CORP_NEW_LOANS_SUBJ_TABLE = StatisticalSettings(
    CORP_NEW_LOANS_SUBJ_PUBLICATION.series_id, variants(),
)
CORP_NEW_LOANS_SUBJ = author_source(SeriesSpec(
    id=CORP_NEW_LOANS_SUBJ_PUBLICATION.series_id,
    publication=CORP_NEW_LOANS_SUBJ_PUBLICATION,
    semantics=Semantics('credit_issuance_flow', ('report_date', 'territory', 'currency', 'measure'),
                        'Corporate and individual entrepreneur credit issuance by territory.'),
    commands=commands(CORP_NEW_LOANS_SUBJ_PUBLICATION, CORP_NEW_LOANS_SUBJ_TABLE),
), SourceProfile(
    measurement='credit_issuance_flow',
    scientific_scope='Corporate and individual entrepreneur credit issuance by territory.',
    limitations=('Observation periods do not establish publication dates or revision order.',),
    quantities=('flow',),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
))
