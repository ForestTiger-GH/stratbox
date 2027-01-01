# Current source identifiers by publisher and subject

**Use the full identifier, including the prefix.** For example, a regional mortgage count and a regional mortgage amount belong to different sources. The title alone can also conceal a difference in population.

This index covers the 98 series and 11 separately listed feeds of the standard Stratbox `26.1229.1437` catalogue at `9340d34e`. The descriptions help choose a source. Check the actual period, unit, population, edition and available operations in the [source lookup guide](07-Current-publisher-sources.md) before relying on any value.

## Contents

1. Bank of Russia corporate and SME credit.
2. Household lending, project finance and funding.
3. Banking statistics, forms, markets and offices.
4. Tax registers and Ministry of Finance tables.
5. Rosstat publications and statistical series.
6. Supplied Frank RG reports.
7. Date monitoring and readable releases.

## 1. Corporate and SME credit

The Bank of Russia domain is `cbr`. Choose the activity classification and geographical level first. A territory total can already include individual entrepreneurs. Adding the corresponding subgroup would count them again.

| Source identifier | Kind | What to look for |
| --- | --- | --- |
| `cbr.corporate_lending.corp_debt_a` | series | Corporate debt by published activity category |
| `cbr.corporate_lending.corp_debt_c` | series | Corporate debt by OKVED2 class |
| `cbr.corporate_lending.corp_debt_subj` | series | Regional corporate debt over time |
| `cbr.corporate_lending.corp_new_loans_a` | series | Corporate lending by published activity category |
| `cbr.corporate_lending.corp_new_loans_c` | series | Corporate lending by OKVED2 class |
| `cbr.corporate_lending.corp_new_loans_subj` | series | Corporate and individual entrepreneur credit issuance by territory |
| `cbr.corporate_lending.debt_0105a` | series | Corporate debt by region and activity |
| `cbr.corporate_lending.fd_okved2` | series | Corporate loans by federal district and OKVED2 section |
| `cbr.corporate_lending.issuance_0104a` | series | Monthly corporate lending by region and activity |
| `cbr.corporate_lending.sme_borrowers_info` | series | SME borrowers and loans |
| `cbr.corporate_lending.sme_by_activity` | series | SME lending by OKVED2 class |
| `cbr.corporate_lending.sme_debt` | series | SME loan debt |
| `cbr.corporate_lending.sme_debt_activity` | series | SME debt by OKVED2 class |
| `cbr.corporate_lending.sme_debt_subj_f` | series | Regional SME debt |
| `cbr.corporate_lending.sme_debt_subj_i` | series | Regional debt of individual entrepreneurs within SMEs |
| `cbr.corporate_lending.sme_fd_okved2` | series | SME loans by federal district and OKVED2 section |
| `cbr.corporate_lending.sme_ie_debt_activity` | series | SME individual entrepreneur debt by OKVED2 class |
| `cbr.corporate_lending.sme_new_loans_subj_f` | series | SME issuance by territory including individual entrepreneurs |
| `cbr.corporate_lending.sme_new_loans_subj_i` | series | Individual entrepreneur issuance within SMEs by territory |
| `cbr.corporate_lending.structure_by_benchmark_interest_rate_type` | series | Corporate debt by benchmark interest rate type |

For a credit portfolio by activity, distinguish [the reconstructed regional balance](../08-Recipient-verification/02-Current-SORS-records.md) from [a balance conditional on a correspondence](../08-Recipient-verification/05-Current-SORS-crosswalks.md).

## 2. Household credit, project finance and funding

In the two issuance pairs below, the suffix `quantity` identifies a count. Keep the amount and count apart. Check the underlying table for `mortgage_debt_ind`, whose declared subject is household loan debt.

| Source identifier | Kind | What to look for |
| --- | --- | --- |
| `cbr.household_lending.mortgage_debt` | series | Mortgage debt |
| `cbr.household_lending.mortgage_debt_ind` | series | Household loan debt |
| `cbr.household_lending.mortgage_full` | series | Mortgage lending history |
| `cbr.household_lending.mortgage_ihc` | series | Mortgages for individual housing construction |
| `cbr.household_lending.mortgage_new_loans` | series | New mortgage amount by territory |
| `cbr.household_lending.mortgage_quantity` | series | New mortgage count by territory |
| `cbr.household_lending.mortgage_scpa_debt` | series | Mortgage debt under shared construction agreements |
| `cbr.household_lending.mortgage_scpa_full` | series | Mortgage history under shared construction agreements |
| `cbr.household_lending.mortgage_scpa_new_loans` | series | New shared-construction mortgage amount by territory |
| `cbr.household_lending.mortgage_scpa_quantity` | series | New shared-construction mortgage count by territory |
| `cbr.household_lending.new_loans_ind` | series | Resident household credit issuance by territory |
| `cbr.project_finance.escrow` | series | Housing project finance and escrow survey |
| `cbr.funding.budget_all` | series | Budget funds |
| `cbr.funding.dep_corp` | series | Corporate deposits excluding individual entrepreneurs |
| `cbr.funding.dep_entrepreneur` | series | Individual entrepreneur funds |
| `cbr.funding.dep_ind` | series | Household deposits and funds including escrow |
| `cbr.funding.dep_ind_no_escrow` | series | Household deposits excluding escrow |
| `cbr.funding.escrow_accounts` | series | Escrow account balances |
| `cbr.funding.funds_all` | series | Client funds by published component |
| `cbr.funding.funds_clients` | series | Client funds |
| `cbr.funding.funds_org` | series | Organization funds |
| `cbr.household_finance.households_bm` | series | Household financial assets and liabilities, balances |
| `cbr.household_finance.households_om` | series | Household financial assets and liabilities, transactions |

A funding balance involving escrow and [the housing project survey](../08-Recipient-verification/04-Current-escrow-history.md) can have different reporting populations.

## 3. Other Bank of Russia series and reporting forms

The external debt identifier for currency and maturity contains a hyphen. The shared form feed and its eight series describe source availability in the catalogue. The [banking form calculation](../08-Recipient-verification/01-Current-banking-form-results.md#which-model-supplied-a-form) has six models. Forms 134 and 803 have series entries outside that calculation set.

| Source identifier | Kind | What to look for |
| --- | --- | --- |
| `cbr.banking_sector_structure.obs_table_20s` | series | Banking sector balance sheet and loan maturity structure |
| `cbr.exchange_rates.exchange_rate` | series | Exchange rate indices |
| `cbr.external_debt.debt_cur-mat_new` | series | External debt by currency and maturity |
| `cbr.external_debt.debt_maturity` | series | External debt by maturity and instrument |
| `cbr.external_debt.debt_new` | series | External debt overview |
| `cbr.monetary_statistics.annex_survey_dc` | series | Banking system survey annex |
| `cbr.monetary_statistics.balance_odc` | series | Credit institution balance sheet |
| `cbr.monetary_statistics.monetary_agg` | series | Monetary aggregates |
| `cbr.monetary_statistics.survey_cb` | series | Central bank survey |
| `cbr.monetary_statistics.survey_dc_new` | series | Banking system survey |
| `cbr.monetary_statistics.survey_odc` | series | Credit institution survey |
| `cbr.reporting_forms.f101` | series | Reporting form 101 |
| `cbr.reporting_forms.f102` | series | Reporting form 102 |
| `cbr.reporting_forms.f123` | series | Reporting form 123 |
| `cbr.reporting_forms.f134` | series | Reporting form 134 |
| `cbr.reporting_forms.f135` | series | Reporting form 135 |
| `cbr.reporting_forms.f802` | series | Reporting form 802 |
| `cbr.reporting_forms.f803` | series | Reporting form 803 |
| `cbr.reporting_forms.f805` | series | Reporting form 805 |
| `cbr.reporting_forms.publications` | feed | Shared reporting form archives |
| `cbr.securities.debt_securities` | series | Domestic debt securities issued, nominal and market values |
| `cbr.service_network.bank_offices` | series | Credit institution offices by bank and territory |
| `cbr.service_network.territorial_offices` | series | Credit institution offices by territory |

## 4. Tax registers and Ministry of Finance tables

For the Federal Tax Service use `fns`. The [register panel](../06-Edition-and-delivery/03-Current-register-panel-and-file-offers.md) distinguishes a snapshot from counts of events. For `minfin`, keep the budget perimeter and publication frequency. A monthly release can carry a cumulative row. Check the row before adding periods.

| Source identifier | Kind | What to look for |
| --- | --- | --- |
| `fns.1yur` | series | Form 1-YUR legal entity tables |
| `fns.sme` | series | SME register summary by territory |
| `minfin.conbud.annual` | series | Consolidated budget, annual |
| `minfin.conbud.monthly` | series | Consolidated budget, monthly |
| `minfin.conbud.quarterly` | series | Consolidated budget, quarterly |
| `minfin.fedbud.annex3.annual` | series | Federal budget Annex 3, annual |
| `minfin.fedbud.annex3.monthly` | series | Federal budget Annex 3, monthly |
| `minfin.fedbud.annex3.quarterly` | series | Federal budget Annex 3, quarterly |
| `minfin.nwf.flows` | series | National Wealth Fund movements |
| `minfin.nwf.preferred_shares` | series | National Wealth Fund preferred shares |
| `minfin.nwf.veb_deposits` | series | National Wealth Fund deposits with VEB |
| `minfin.nwf.volume` | series | National Wealth Fund volume |
| `minfin.subbud.annual` | series | Regional budgets, annual |
| `minfin.subbud.monthly` | series | Regional budgets, monthly |
| `minfin.subbud.quarterly` | series | Regional budgets, quarterly |

## 5. Rosstat publications and statistical series

[Find a population release by issue and role](../08-Recipient-verification/06-Current-population-releases.md#1-which-year-and-table) or [check the supplied industrial table](../08-Recipient-verification/07-Current-industrial-index-readings.md).

Use `rosstat`. The regional archive feed has its own ID. Appending `.industrial_production` identifies a narrower series. In the first three pairs the shorter name identifies the series instead.

| Source identifier | Kind | What to look for |
| --- | --- | --- |
| `rosstat.population_municipalities` | series | Municipal population estimates and applicable annual means |
| `rosstat.population_municipalities.publications` | feed | Municipal population bulletins |
| `rosstat.population_operational` | series | Operational January population estimates |
| `rosstat.population_operational.publications` | feed | Operational population tables |
| `rosstat.short_term_indicators` | series | Short-term economic indicators |
| `rosstat.short_term_indicators.publications` | feed | Short-term indicator workbooks |
| `rosstat.socioeconomic_regions` | feed | Regional socioeconomic archives |
| `rosstat.socioeconomic_regions.industrial_production` | series | Regional industrial production indices |
| `rosstat.socioeconomic_russia` | feed | National socioeconomic reports |

A national report can supply document evidence without a supported numerical table. For a local indicator workbook [check what survived the monthly sheet](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#which-kep2-rows-survived-the-monthly-sheet).

## 6. Supplied Frank RG reports

Use the domain `frank_rg`. Its feed and series have different prefixes. [Identify the supplied workbook](../02-Collection-and-decoding/03-Current-Frank-RG-archives.md) and [check the cells and dates](../08-Recipient-verification/03-Current-Frank-RG-observations.md). A report label alone cannot settle the accumulation period.

| Source identifier | Kind | What to look for |
| --- | --- | --- |
| `frank_rg.delivered_reports` | feed | Inventory of supplied reports |
| `frg.express.issuance` | series | Express issuance |
| `frg.express.issuance_cards` | series | Express card issuance |
| `frg.express.issuance_weekly` | series | Weekly issuance report |
| `frg.express.passives` | series | Express liabilities report |
| `frg.express.portfolios` | series | Express portfolios |
| `frg.rbm.portfolios_q` | series | Quarterly portfolio report |
| `frg.rbm.volumes_cards_q` | series | Quarterly card volumes |
| `frg.rbm.volumes_q` | series | Quarterly volume report |
| `frg.regional.issuance` | series | Regional issuance |
| `frg.regional.issuance_cards` | series | Regional card issuance |
| `frg.regional.issuance_mortgage` | series | Regional mortgage issuance |
| `frg.regional.portfolios` | series | Regional portfolios |
| `frg.regional.portfolios_mortgage` | series | Regional mortgage portfolios |
| `frg.special.mortgage_refinancing` | series | Mortgage refinancing report |

## 7. Monitoring and readable releases

These are the four [monitored feeds](../07-Monitoring-and-recovery/01-Current-publication-notices.md). Use the domain before the first dot. The first three belong to `russia` and the last to `world`.

| Source identifier | Kind | What to look for |
| --- | --- | --- |
| `domrf.analytics_archive` | feed | DOM.RF analytics archive across topics, latest observed day |
| `mineconomy.socioeconomic_forecasts` | feed | Ministry of Economic Development forecasts and scenario conditions, latest observed day |
| `moex.trading_results` | feed | Moscow Exchange monthly trading results, readable release |
| `jpmorgan.global_research` | feed | J.P. Morgan Global Research, latest observed day |

For the exchange, [check the job, report and separate copy](../07-Monitoring-and-recovery/07-Current-exchange-reports.md). Use the publication date and the reporting month independently.

A newer observed date gives a reason to inspect the publication. It supplies no forecast figures. The exchange feed can yield a verified readable document. Keep reporting month, publication day and news ID separate.
