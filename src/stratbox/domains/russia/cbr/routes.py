"""CBR physical slots and explicit shared reporting-form ownership."""
from stratbox.shared.data.space.source_profiles import SourceProfile
from stratbox.shared.data.space.routes import AssetBinding, SourceCollection
from stratbox.domains.russia.cbr.series.reporting_forms.publications import PUBLICATIONS_SETTINGS


_FORM_PURPOSES = (('dbf-to-csv', 'technical'),)
_FORMS = tuple(
    AssetBinding(PUBLICATIONS_SETTINGS.series_id, asset, asset, 'day',
                 uses=(series,), purposes=_FORM_PURPOSES,
                 profile=SourceProfile('forms', table='form-observations',
                                       requires=('period', 'unit', 'scale') if series.endswith(('134', '803')) else (),
                                       calculable=not series.endswith(('134', '803'))))
    for asset, series in PUBLICATIONS_SETTINGS.memberships
)
# The publication feed also supplies forms without a numerical interpretation.
_OTHER_FORMS = AssetBinding(PUBLICATIONS_SETTINGS.series_id, 'form-0409', 'form-0409', 'day',
                            purposes=_FORM_PURPOSES, digits=3)

COLLECTIONS = (
    SourceCollection('russia/authorities/cbr/reporting-forms', (*_FORMS, _OTHER_FORMS),
                     profile=SourceProfile('forms', table='form-observations')),
    SourceCollection('russia/authorities/cbr/banking-sector-structure', (
        AssetBinding('cbr.banking_sector_structure.obs_table_20s', 'main', 'obs-table-20s', 'rolling'),
    ), profile=SourceProfile('banking_sector_structure')),
    SourceCollection('russia/authorities/cbr/corporate-lending', (
        AssetBinding('cbr.corporate_lending.corp_debt_a', 'main', 'corp-debt-a', 'rolling'),
        AssetBinding('cbr.corporate_lending.corp_debt_c', 'main', 'corp-debt-c', 'rolling'),
        AssetBinding('cbr.corporate_lending.corp_debt_subj', 'main', 'corp-debt-subj', 'rolling'),
        AssetBinding('cbr.corporate_lending.corp_new_loans_a', 'main', 'corp-new-loans-a', 'rolling'),
        AssetBinding('cbr.corporate_lending.corp_new_loans_c', 'main', 'corp-new-loans-c', 'rolling'),
        AssetBinding('cbr.corporate_lending.corp_new_loans_subj', 'main', 'corp-new-loans-subj', 'rolling'),
        AssetBinding('cbr.corporate_lending.debt_0105a', 'main', 'debt-0105a', 'day'),
        AssetBinding('cbr.corporate_lending.fd_okved2', 'main', 'fd-okved2', 'day'),
        AssetBinding('cbr.corporate_lending.issuance_0104a', 'main', 'issuance-0104a', 'day'),
        AssetBinding('cbr.corporate_lending.sme_borrowers_info', 'main', 'sme-borrowers-info', 'rolling'),
        AssetBinding('cbr.corporate_lending.sme_by_activity', 'main', 'sme-by-activity', 'rolling'),
        AssetBinding('cbr.corporate_lending.sme_debt', 'main', 'sme-debt', 'rolling'),
        AssetBinding('cbr.corporate_lending.sme_debt_activity', 'main', 'sme-debt-activity', 'rolling'),
        AssetBinding('cbr.corporate_lending.sme_debt_subj_f', 'main', 'sme-debt-subj-f', 'rolling'),
        AssetBinding('cbr.corporate_lending.sme_debt_subj_i', 'main', 'sme-debt-subj-i', 'rolling'),
        AssetBinding('cbr.corporate_lending.sme_fd_okved2', 'main', 'sme-fd-okved2', 'day'),
        AssetBinding('cbr.corporate_lending.sme_ie_debt_activity', 'main', 'sme-ie-debt-activity', 'rolling'),
        AssetBinding('cbr.corporate_lending.sme_new_loans_subj_f', 'main', 'sme-new-loans-subj-f', 'rolling'),
        AssetBinding('cbr.corporate_lending.sme_new_loans_subj_i', 'main', 'sme-new-loans-subj-i', 'rolling'),
        AssetBinding('cbr.corporate_lending.structure_by_benchmark_interest_rate_type', 'main', 'structure-by-benchmark-interest-rate-type', 'rolling'),
    ), profile=SourceProfile('corporate_lending')),
    SourceCollection('russia/authorities/cbr/exchange-rates', (
        AssetBinding('cbr.exchange_rates.exchange_rate', 'main', 'exchange-rate', 'rolling'),
    ), profile=SourceProfile('exchange_rates')),
    SourceCollection('russia/authorities/cbr/external-debt', (
        AssetBinding('cbr.external_debt.debt_cur-mat_new', 'main', 'debt-cur-mat-new', 'rolling'),
        AssetBinding('cbr.external_debt.debt_maturity', 'main', 'debt-maturity', 'rolling'),
        AssetBinding('cbr.external_debt.debt_new', 'main', 'debt-new', 'rolling'),
    ), profile=SourceProfile('external_debt')),
    SourceCollection('russia/authorities/cbr/funding', (
        AssetBinding('cbr.funding.budget_all', 'main', 'budget-all', 'rolling'),
        AssetBinding('cbr.funding.dep_corp', 'main', 'dep-corp', 'rolling'),
        AssetBinding('cbr.funding.dep_entrepreneur', 'main', 'dep-entrepreneur', 'rolling'),
        AssetBinding('cbr.funding.dep_ind', 'main', 'dep-ind', 'rolling'),
        AssetBinding('cbr.funding.dep_ind_no_escrow', 'main', 'dep-ind-no-escrow', 'rolling'),
        AssetBinding('cbr.funding.escrow_accounts', 'main', 'escrow-accounts', 'rolling'),
        AssetBinding('cbr.funding.funds_all', 'main', 'funds-all', 'rolling'),
        AssetBinding('cbr.funding.funds_clients', 'main', 'funds-clients', 'rolling'),
        AssetBinding('cbr.funding.funds_org', 'main', 'funds-org', 'rolling'),
    ), profile=SourceProfile('funding')),
    SourceCollection('russia/authorities/cbr/household-finance', (
        AssetBinding('cbr.household_finance.households_bm', 'main', 'households-bm', 'rolling'),
        AssetBinding('cbr.household_finance.households_om', 'main', 'households-om', 'rolling'),
    ), profile=SourceProfile('household_finance')),
    SourceCollection('russia/authorities/cbr/household-lending', (
        AssetBinding('cbr.household_lending.mortgage_debt', 'main', 'mortgage-debt', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_debt_ind', 'main', 'mortgage-debt-ind', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_full', 'main', 'mortgage-full', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_ihc', 'main', 'mortgage-ihc', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_new_loans', 'main', 'mortgage-new-loans', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_quantity', 'main', 'mortgage-quantity', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_scpa_debt', 'main', 'mortgage-scpa-debt', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_scpa_full', 'main', 'mortgage-scpa-full', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_scpa_new_loans', 'main', 'mortgage-scpa-new-loans', 'rolling'),
        AssetBinding('cbr.household_lending.mortgage_scpa_quantity', 'main', 'mortgage-scpa-quantity', 'rolling'),
        AssetBinding('cbr.household_lending.new_loans_ind', 'main', 'new-loans-ind', 'rolling'),
    ), profile=SourceProfile('household_lending')),
    SourceCollection('russia/authorities/cbr/monetary-statistics', (
        AssetBinding('cbr.monetary_statistics.annex_survey_dc', 'main', 'annex-survey-dc', 'rolling'),
        AssetBinding('cbr.monetary_statistics.balance_odc', 'main', 'balance-odc', 'rolling'),
        AssetBinding('cbr.monetary_statistics.monetary_agg', 'main', 'monetary-agg', 'rolling'),
        AssetBinding('cbr.monetary_statistics.survey_cb', 'main', 'survey-cb', 'rolling'),
        AssetBinding('cbr.monetary_statistics.survey_dc_new', 'main', 'survey-dc-new', 'rolling'),
        AssetBinding('cbr.monetary_statistics.survey_odc', 'main', 'survey-odc', 'rolling'),
    ), profile=SourceProfile('monetary_statistics')),
    SourceCollection('russia/authorities/cbr/project-finance', (
        AssetBinding('cbr.project_finance.escrow', 'main', 'escrow', 'day'),
    ), profile=SourceProfile('escrow')),
    SourceCollection('russia/authorities/cbr/securities', (
        AssetBinding('cbr.securities.debt_securities', 'main', 'debt-securities', 'rolling'),
    ), profile=SourceProfile('securities')),
    SourceCollection('russia/authorities/cbr/service-network', (
        AssetBinding('cbr.service_network.bank_offices', 'main', 'bank-offices', 'capture', entry_role='records',
                     profile=SourceProfile('capture', 'cbr.bank-offices.wide.v1', 'offices', temporal='live_only')),
        AssetBinding('cbr.service_network.territorial_offices', 'main', 'territorial-offices', 'day',
                     profile=SourceProfile('territorial')),
    ), profile=SourceProfile('service_network')),
)
