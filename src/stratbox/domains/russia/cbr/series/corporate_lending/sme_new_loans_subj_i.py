"""CBR regional publication 01_12_I_New_loans_sme_subj."""
from stratbox.actions.model.domains import SeriesSpec
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, StatisticalSettings
from stratbox.domains.lifecycle import SourceProfile, author_source
from .._regional_issuance import commands, variants
from ._common import FAMILY_ID

SME_NEW_LOANS_SUBJ_I_PUBLICATION = Publication(
    'cbr.corporate_lending.sme_new_loans_subj_i', FAMILY_ID, 'Individual entrepreneur credit issuance within SMEs by territory',
    'rolling', ('xlsx',), 'fixed',
    'https://www.cbr.ru/vfs/statistics/BankSector/Loans_to_corporations/01_12_I_New_loans_sme_subj.xlsx', None,
)
SME_NEW_LOANS_SUBJ_I_TABLE = StatisticalSettings(
    SME_NEW_LOANS_SUBJ_I_PUBLICATION.series_id, variants(r'(?:ИП\s+)?'),
)
SME_NEW_LOANS_SUBJ_I = author_source(SeriesSpec(
    id=SME_NEW_LOANS_SUBJ_I_PUBLICATION.series_id,
    publication=SME_NEW_LOANS_SUBJ_I_PUBLICATION,
    semantics=Semantics('credit_issuance_flow', ('report_date', 'territory', 'currency', 'measure'),
                        'Individual entrepreneur credit issuance within SMEs by territory.'),
    commands=commands(SME_NEW_LOANS_SUBJ_I_PUBLICATION, SME_NEW_LOANS_SUBJ_I_TABLE),
), SourceProfile(
    measurement='credit_issuance_flow',
    scientific_scope='Individual entrepreneur credit issuance within SMEs by territory.',
    limitations=('Observation periods do not establish publication dates or revision order.',),
    quantities=('flow',),
    expected_members=('total', 'rub', 'fx'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
))
