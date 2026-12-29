"""Reviewed P19.V release perimeter. No production imports or dynamic discovery here."""
from types import MappingProxyType

BASELINE = '08ef5ea0204a83dac906f9fe030098fee1b99d76'
BEFORE = MappingProxyType(dict(command=105, operation=60, scenario=7, cascade=2))
EXCLUDED = MappingProxyType({
    'series': frozenset({'rosstat.short_term_indicators', 'rosstat.socioeconomic_regions.industrial_production'}),
    'feed': frozenset({'rosstat.short_term_indicators.publications', 'rosstat.socioeconomic_regions',
                       'rosstat.socioeconomic_russia'}),
    'calculation': frozenset({'rosstat.index_growth'}),
    'product': frozenset({'rosstat.kep2.monthly'}),
    'scenario': frozenset({'scenario.kep2.render'}),
    'cascade': frozenset(),
})
PUBLICATION_FEEDS = MappingProxyType({
    'domrf.analytics_archive': 'observation_only',
    'mineconomy.socioeconomic_forecasts': 'observation_only',
    'jpmorgan.global_research': 'observation_only',
    'moex.trading_results': 'readable_release',
})
DENSITY = 'regional.stationary_offices_per_100k'
OBS20 = 'cbr.banking_sector_structure.obs_table_20s'
ESCROW = 'cbr.project_finance.escrow'
BANK = 'cbr.service_network.bank_offices'
TERRITORIAL = 'cbr.service_network.territorial_offices'
BULLETIN = 'rosstat.population_municipalities'
OPERATIONAL = 'rosstat.population_operational'

# Reviewed in the C01–C20, H01–H11, F01–F09 role directory.
BOOKS = MappingProxyType({
    'cbr.corporate_lending.corp_debt_subj': ('C01', 'D6'),
    'cbr.corporate_lending.corp_new_loans_subj': ('C02', 'I3'),
    'cbr.corporate_lending.sme_debt_subj_f': ('C03', 'D6'),
    'cbr.corporate_lending.sme_new_loans_subj_f': ('C04', 'I3'),
    'cbr.corporate_lending.sme_debt_subj_i': ('C05', 'D6'),
    'cbr.corporate_lending.sme_new_loans_subj_i': ('C06', 'I3'),
    'cbr.corporate_lending.debt_0105a': ('C07', 'D6'),
    'cbr.corporate_lending.issuance_0104a': ('C08', 'I3'),
    'cbr.corporate_lending.corp_debt_a': ('C09', 'D6'),
    'cbr.corporate_lending.corp_new_loans_a': ('C10', 'I3'),
    'cbr.corporate_lending.corp_debt_c': ('C11', 'D6'),
    'cbr.corporate_lending.corp_new_loans_c': ('C12', 'I3'),
    'cbr.corporate_lending.sme_debt': ('C13', 'D6'),
    'cbr.corporate_lending.sme_debt_activity': ('C14', 'D6'),
    'cbr.corporate_lending.sme_ie_debt_activity': ('C15', 'D6'),
    'cbr.corporate_lending.sme_by_activity': ('C16', 'I3'),
    'cbr.corporate_lending.fd_okved2': ('C17', 'district'),
    'cbr.corporate_lending.sme_fd_okved2': ('C18', 'district'),
    'cbr.corporate_lending.sme_borrowers_info': ('C19', 'P1'),
    'cbr.corporate_lending.structure_by_benchmark_interest_rate_type': ('C20', 'P1'),
    'cbr.household_lending.mortgage_debt_ind': ('H01', 'D6'),
    'cbr.household_lending.new_loans_ind': ('H02', 'I3'),
    'cbr.household_lending.mortgage_debt': ('H03', 'MR12'),
    'cbr.household_lending.mortgage_scpa_debt': ('H04', 'MR12'),
    'cbr.household_lending.mortgage_new_loans': ('H05', 'I3'),
    'cbr.household_lending.mortgage_scpa_new_loans': ('H06', 'I3'),
    'cbr.household_lending.mortgage_quantity': ('H07', 'Q3'),
    'cbr.household_lending.mortgage_scpa_quantity': ('H08', 'Q3'),
    'cbr.household_lending.mortgage_full': ('H09', 'M3'),
    'cbr.household_lending.mortgage_scpa_full': ('H10', 'M3'),
    'cbr.household_lending.mortgage_ihc': ('H11', 'M3'),
    'cbr.funding.funds_clients': ('F01', 'B3'),
    'cbr.funding.funds_org': ('F02', 'B3'),
    'cbr.funding.dep_corp': ('F03', 'B3'),
    'cbr.funding.dep_entrepreneur': ('F04', 'B3'),
    'cbr.funding.dep_ind': ('F05', 'B3'),
    'cbr.funding.dep_ind_no_escrow': ('F06', 'B3'),
    'cbr.funding.escrow_accounts': ('F07', 'B1'),
    'cbr.funding.funds_all': ('F08', 'B3'),
    'cbr.funding.budget_all': ('F09', 'B3'),
})
# Public roles, including the vintage template. Supporting sheets are never result roles.
_SURVEY = 'positions transactions growth.mom growth.yoy growth.ytd'
VARIANTS = MappingProxyType({
    'cbr.monetary_statistics.annex_survey_dc': 'annex annex.sa',
    'cbr.monetary_statistics.balance_odc': 'balances loans deposits.m2x deposits.other',
    'cbr.monetary_statistics.monetary_agg': 'aggregates sectors growth.mom growth.yoy growth.ytd',
    'cbr.monetary_statistics.survey_cb': _SURVEY,
    'cbr.monetary_statistics.survey_dc_new': _SURVEY,
    'cbr.monetary_statistics.survey_odc': _SURVEY,
    'cbr.exchange_rates.exchange_rate': 'monthly quarterly shares',
    'cbr.household_finance.households_bm': 'balances balances.sa',
    'cbr.household_finance.households_om': 'transactions transactions.sa',
    'cbr.external_debt.debt_cur-mat_new': 'vintage',
    'cbr.external_debt.debt_maturity': 'vintage',
    'cbr.external_debt.debt_new': 'vintage',
    'cbr.securities.debt_securities': 'nominal.quarterly nominal.monthly market.quarterly market.monthly',
})
SUPPORT = MappingProxyType({
    'cbr.monetary_statistics.annex_survey_dc': ('seasonal_metadata',),
    'cbr.household_finance.households_bm': ('methodology', 'seasonal_metadata'),
    'cbr.household_finance.households_om': ('methodology', 'seasonal_metadata'),
})
DELIVERED = MappingProxyType({
    'frg.express.issuance': 'issuance',
    'frg.express.issuance_cards': 'cards_issued',
    'frg.express.issuance_weekly': 'weekly_issuance',
    'frg.express.passives': 'liabilities',
    'frg.express.portfolios': 'loan_book',
    'frg.rbm.portfolios_q': 'rbm_loan_book',
    'frg.rbm.volumes_cards_q': 'rbm_cards_issued',
    'frg.rbm.volumes_q': 'rbm_issuance',
    'frg.regional.issuance': 'regional_issuance',
    'frg.regional.issuance_cards': 'regional_cards_issued',
    'frg.regional.issuance_mortgage': 'regional_mortgage_issuance',
    'frg.regional.portfolios': 'regional_loan_book',
    'frg.regional.portfolios_mortgage': 'regional_mortgage_book',
    'frg.special.mortgage_refinancing': 'mortgage_refinancing',
})
DOCUMENTS = frozenset({'minfin.nwf.volume', 'minfin.nwf.preferred_shares', 'minfin.nwf.veb_deposits'})
FORMS = frozenset('cbr.reporting_forms.f' + code for code in ('101', '102', '123', '134', '135', '802', '803', '805'))
QUOTAS = MappingProxyType(dict(R01=2, R02=13, R03=14, R04=8, R05=2, R06=40, R07=1, R08=14, R09=2))


def review_group(series):
    if series in (BULLETIN, OPERATIONAL):
        return 'R01'
    if series.startswith('minfin.'):
        return 'R02'
    if series in DELIVERED:
        return 'R03'
    if series in FORMS:
        return 'R04'
    if series in (BANK, TERRITORIAL):
        return 'R05'
    if series in BOOKS:
        return 'R06'
    if series == ESCROW:
        return 'R07'
    if series in VARIANTS or series == OBS20:
        return 'R08'
    if series in ('fns.1yur', 'fns.sme'):
        return 'R09'
    raise AssertionError('Unreviewed source ' + series)


def book_roles(pattern):
    if pattern == 'P1':
        return {'measures'}
    if pattern == 'B1':
        return {'balance.rub'}
    if pattern == 'district':
        return {'district.' + item + '.total' for item in ('debt', 'overdue', 'issued')}
    stems = dict(D6='debt overdue', I3='issued', Q3='issued_count', B3='balance',
                 MR12='debt overdue acquired including_rights', M3='measures')
    return {measure + '.' + axis for measure in stems[pattern].split()
            for axis in ('total', 'rub', 'source_fx')}


def expected_roles(series):
    if series in BOOKS:
        return book_roles(BOOKS[series][1])
    if series in VARIANTS:
        return set(VARIANTS[series].split())
    if series in DELIVERED:
        return {DELIVERED[series]}
    if series in FORMS:
        return {'form-observations'}
    if series in DOCUMENTS:
        return {series.rsplit('.', 1)[1]}
    if series.startswith('minfin.'):
        return {'fund' if series == 'minfin.nwf.flows' else 'budget'}
    return {BANK: {'offices'}, TERRITORIAL: {'observations'}, ESCROW: {'observations'},
            OBS20: set(), BULLETIN: {'regions', 'municipalities', 'averages', 'localities'},
            OPERATIONAL: {'regions', 'municipalities', 'localities'},
            'fns.1yur': {'R1', 'R2'}, 'fns.sme': {'R3', 'R4', 'R5'}}[series]
