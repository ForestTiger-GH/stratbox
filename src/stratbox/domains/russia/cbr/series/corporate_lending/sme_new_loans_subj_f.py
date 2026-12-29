"""CBR regional publication 01_12_F_New_loans_sme_subj."""
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings
from stratbox.domains.lifecycle import SourceProfile, author_source
from .._regional_issuance import commands, variants
from ._common import FAMILY_ID

SME_NEW_LOANS_SUBJ_F_PUBLICATION = Publication(
    'cbr.corporate_lending.sme_new_loans_subj_f', FAMILY_ID, 'SME credit issuance by territory, including individual entrepreneurs',
    'rolling', ('xlsx',), 'fixed',
    'https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_12_F_New_loans_sme_subj.xlsx', None,
)
SME_NEW_LOANS_SUBJ_F_TABLE = StatisticalSettings(
    SME_NEW_LOANS_SUBJ_F_PUBLICATION.series_id, variants(r'(?:МСП\s+)?'),
)
SME_NEW_LOANS_SUBJ_F = author_source(SeriesSpec(
    id=SME_NEW_LOANS_SUBJ_F_PUBLICATION.series_id,
    publication=SME_NEW_LOANS_SUBJ_F_PUBLICATION,
    semantics=Semantics('credit_issuance_flow', ('report_date', 'territory', 'currency', 'measure'),
                        'SME credit issuance by territory, including individual entrepreneurs.'),
    commands=commands(SME_NEW_LOANS_SUBJ_F_PUBLICATION, SME_NEW_LOANS_SUBJ_F_TABLE),
), SourceProfile(
    measurement='credit_issuance_flow',
    scientific_scope='SME credit issuance by territory, including individual entrepreneurs.',
    limitations=('Observation periods do not establish publication dates or revision order.',),
    quantities=('flow',),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
))
