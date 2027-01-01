# Which publisher IDs can the reader actually find?

Work 09,05 and bounded 06, DEC-373 on 3271423df374b804f55c26e59d09d581f128e337. Ordinals in SRC-294 at 9340d34e. Let S mean src/stratbox and D mean S/domains. Compare the minimum population tested against the actual declarations at the SDK entrance. No library load or site call.

## 1. Recover both sets independently

G040 37 source_scope.json 1–115 and 38.14–41. Nine exact domain keys. The recursive search collects string IDs of objects through dataclass fields, mapping values, lists and tuples with a visited set. The assertion is inclusion. A nested object could satisfy that search without being a directly selectable record. Extra records are permitted. Test direct membership independently.

Use S/actions/catalog/domains.py 17–31,40–118,133–148, assembly.py 41–83,114–131, sdk/bootstrap.py 12–14 and sdk/client.py 25–49,179,227–234,269–301. Check the nine registered paths against all grouped domain.py files. Follow each domain's series and common publications mappings. Follow all twelve CBR series _manifest files and the four other series _manifest files. Resolve each named tuple entry to its import, file and SeriesSpec. For a publication attribute follow the same named assignment to its literal. For the second population entry use D/russia/rosstat/common/population/editions.py 7. Check the results against every SeriesSpec assignment across those files. Exclude helpers such as CBR series/regional_finance.py, which references other series. Check D/lifecycle.py 67–113,151–197, D/russia/cbr/common/service.py 57–79, surveys.py 16–33 and the Frank domain replacement for preservation of IDs. Count a nested publication separately only if expressly entered in the common publications mapping.

| Domain | Expected IDs | Actual series | Actual feeds | Expected IDs found as series | Expected IDs found as feeds |
| --- | ---: | ---: | ---: | ---: | ---: |
| cbr | 57 | 65 | 1 | 57 | 0 |
| domrf | 1 | 0 | 1 | 0 | 1 |
| fns | 2 | 2 | 0 | 2 | 0 |
| frank_rg | 14 | 14 | 1 | 14 | 0 |
| jpmorgan | 1 | 0 | 1 | 0 | 1 |
| mineconomy | 1 | 0 | 1 | 0 | 1 |
| minfin | 13 | 13 | 0 | 13 | 0 |
| moex | 1 | 0 | 1 | 0 | 1 |
| rosstat | 5 | 4 | 5 | 3 | 2 |
| Total | 95 | 98 | 11 | 89 | 6 |

The nine other series cover three corporate and SME issuance records, five household and mortgage records and regional industrial production. Five additional feeds serve the reporting forms, delivered reports and three Rosstat families. All 109 IDs differ. No missing member of the test set. In the previous Stratbox What and How even substring search over the full IDs misses 70 of the 95 and 83 of the 109. This measures a search limitation. It cannot count lost meanings.

## 2. Why correct searches disagree

S/actions/catalog/selection.py 9–57, S/shared/data/selection.py 23–48,67–129, S/actions/model/domains.py 130–160,194–213 and S/sdk/client.py 13–119. SourceAPI.source and descriptor use the underlying inclusive selection. Page and list default to series alone. List returns entries only with a default limit of 200. Page gives continuation with a default of 100. Plain text matches identifiers by casefolded substring, sorted by key. The 100th inclusive entry is moex.trading_results. The nine Rosstat entries follow. A typed query resolves globally including feeds and is then intersected with the selected domain and visibility of feeds. A domain filter cannot rescue an invalid full selection.

Exact with no inclusions gives nothing. All with no facets gives all. Predicate needs facets. All can take facets too. Match every specified field and at least one selected value per field. Add inclusions, remove exclusions, reject explicit unknown names and ordering outside the remainder. Apply order then surviving includes then sorted remainder. Reject selected count above max_items. The recorded basis covers all descriptors in key order. Preserve the final IDs as well as that basis and the query. G040 33.14–64 covers changed membership, explicit errors, identifier collisions and bounded results. Neither a source match nor a stage label grants execution.

Use S/sdk/client.py 65–111, S/sdk/machine.py 18–101 and D/readiness.py 55–218 with G040 547.32–124. Descriptions can be shortened. Readiness separates occurrences, declared versus executed evidence, implementation, current environment, scientific applicability and verification. Its cursor binds the snapshot, options and previous row. The page size is separate. A test of expected refusal can pass with no positive execution. Validate original evidence and its material scope independently. Recheck G028 58 under the historical mandate.

## 3. Eleven source feeds, four monitoring feeds

S/actions/catalog/publication_policy.py 31–63, sdk/publications.py 25–52,92–106,155–194. Scope by declaring domain, then take the three observation-only and one readable-release feeds. Sort by ID. The list uses the box domains. It has no snapshot parameter. It does not need the profile required for persistent operations. A group can be empty in a subset. Domain names and data geography have different meanings. G040 461.19–57,93–130 challenges unassigned additions, conflicts, another group's pending work and restart.

S/sdk/publication_monitoring.md 1–190, blob a21430a1dc7f97a51468e7c31eb602a593be178f. Keep 1–70 on latest state, finite operations and groups with the discovery route. Keep 71–99 on the first observation, regression and excluded revisions and 101–125 on subscription, effect reconciliation and dispatch with How 07/01. Preserve 127–174 on exchange paging, readback, correction, export and collision and 176–190 on separate operations for the release reader comparison. G040 460.95–248 supplies cases, including interrupted confirmation and a separate historical cursor. Read the actual owners before making a wider export claim. No endpoint or delivery test.

## 4. Reverse lookup

Relative to D, a series line identifies its authored assignment and a feed line its source literal, with the publishing domain and membership in the test set. Use the same ID to reach the intended row of the reader index. Follow the domain mapping in §1 for exposure.

| Domain | Kind | In test | File and line | Identifier |
| --- | --- | --- | --- | --- |
| cbr | series | yes | russia/cbr/series/banking_sector_structure/obs_table_20s.py 28 | cbr.banking_sector_structure.obs_table_20s |
| cbr | series | yes | russia/cbr/series/corporate_lending/corp_debt_a.py 24 | cbr.corporate_lending.corp_debt_a |
| cbr | series | yes | russia/cbr/series/corporate_lending/corp_debt_c.py 17 | cbr.corporate_lending.corp_debt_c |
| cbr | series | yes | russia/cbr/series/corporate_lending/corp_debt_subj.py 17 | cbr.corporate_lending.corp_debt_subj |
| cbr | series | yes | russia/cbr/series/corporate_lending/corp_new_loans_a.py 21 | cbr.corporate_lending.corp_new_loans_a |
| cbr | series | yes | russia/cbr/series/corporate_lending/corp_new_loans_c.py 17 | cbr.corporate_lending.corp_new_loans_c |
| cbr | series | no | russia/cbr/series/corporate_lending/corp_new_loans_subj.py 16 | cbr.corporate_lending.corp_new_loans_subj |
| cbr | series | yes | russia/cbr/series/corporate_lending/debt_0105a.py 20 | cbr.corporate_lending.debt_0105a |
| cbr | series | yes | russia/cbr/series/corporate_lending/fd_okved2.py 18 | cbr.corporate_lending.fd_okved2 |
| cbr | series | yes | russia/cbr/series/corporate_lending/issuance_0104a.py 20 | cbr.corporate_lending.issuance_0104a |
| cbr | series | yes | russia/cbr/series/corporate_lending/sme_borrowers_info.py 17 | cbr.corporate_lending.sme_borrowers_info |
| cbr | series | yes | russia/cbr/series/corporate_lending/sme_by_activity.py 17 | cbr.corporate_lending.sme_by_activity |
| cbr | series | yes | russia/cbr/series/corporate_lending/sme_debt.py 17 | cbr.corporate_lending.sme_debt |
| cbr | series | yes | russia/cbr/series/corporate_lending/sme_debt_activity.py 17 | cbr.corporate_lending.sme_debt_activity |
| cbr | series | yes | russia/cbr/series/corporate_lending/sme_debt_subj_f.py 24 | cbr.corporate_lending.sme_debt_subj_f |
| cbr | series | yes | russia/cbr/series/corporate_lending/sme_debt_subj_i.py 24 | cbr.corporate_lending.sme_debt_subj_i |
| cbr | series | yes | russia/cbr/series/corporate_lending/sme_fd_okved2.py 18 | cbr.corporate_lending.sme_fd_okved2 |
| cbr | series | yes | russia/cbr/series/corporate_lending/sme_ie_debt_activity.py 17 | cbr.corporate_lending.sme_ie_debt_activity |
| cbr | series | no | russia/cbr/series/corporate_lending/sme_new_loans_subj_f.py 16 | cbr.corporate_lending.sme_new_loans_subj_f |
| cbr | series | no | russia/cbr/series/corporate_lending/sme_new_loans_subj_i.py 16 | cbr.corporate_lending.sme_new_loans_subj_i |
| cbr | series | yes | russia/cbr/series/corporate_lending/structure_by_benchmark_interest_rate_type.py 17 | cbr.corporate_lending.structure_by_benchmark_interest_rate_type |
| cbr | series | yes | russia/cbr/series/exchange_rates/exchange_rate.py 21 | cbr.exchange_rates.exchange_rate |
| cbr | series | yes | russia/cbr/series/external_debt/debt_cur_mat_new.py 17 | cbr.external_debt.debt_cur-mat_new |
| cbr | series | yes | russia/cbr/series/external_debt/debt_maturity.py 17 | cbr.external_debt.debt_maturity |
| cbr | series | yes | russia/cbr/series/external_debt/debt_new.py 17 | cbr.external_debt.debt_new |
| cbr | series | yes | russia/cbr/series/funding/budget_all.py 17 | cbr.funding.budget_all |
| cbr | series | yes | russia/cbr/series/funding/dep_corp.py 17 | cbr.funding.dep_corp |
| cbr | series | yes | russia/cbr/series/funding/dep_entrepreneur.py 17 | cbr.funding.dep_entrepreneur |
| cbr | series | yes | russia/cbr/series/funding/dep_ind.py 17 | cbr.funding.dep_ind |
| cbr | series | yes | russia/cbr/series/funding/dep_ind_no_escrow.py 17 | cbr.funding.dep_ind_no_escrow |
| cbr | series | yes | russia/cbr/series/funding/escrow_accounts.py 19 | cbr.funding.escrow_accounts |
| cbr | series | yes | russia/cbr/series/funding/funds_all.py 17 | cbr.funding.funds_all |
| cbr | series | yes | russia/cbr/series/funding/funds_clients.py 17 | cbr.funding.funds_clients |
| cbr | series | yes | russia/cbr/series/funding/funds_org.py 17 | cbr.funding.funds_org |
| cbr | series | yes | russia/cbr/series/household_finance/households_bm.py 22 | cbr.household_finance.households_bm |
| cbr | series | yes | russia/cbr/series/household_finance/households_om.py 22 | cbr.household_finance.households_om |
| cbr | series | yes | russia/cbr/series/household_lending/mortgage_debt.py 17 | cbr.household_lending.mortgage_debt |
| cbr | series | yes | russia/cbr/series/household_lending/mortgage_debt_ind.py 24 | cbr.household_lending.mortgage_debt_ind |
| cbr | series | yes | russia/cbr/series/household_lending/mortgage_full.py 17 | cbr.household_lending.mortgage_full |
| cbr | series | yes | russia/cbr/series/household_lending/mortgage_ihc.py 17 | cbr.household_lending.mortgage_ihc |
| cbr | series | no | russia/cbr/series/household_lending/mortgage_new_loans.py 16 | cbr.household_lending.mortgage_new_loans |
| cbr | series | no | russia/cbr/series/household_lending/mortgage_quantity.py 16 | cbr.household_lending.mortgage_quantity |
| cbr | series | yes | russia/cbr/series/household_lending/mortgage_scpa_debt.py 17 | cbr.household_lending.mortgage_scpa_debt |
| cbr | series | yes | russia/cbr/series/household_lending/mortgage_scpa_full.py 17 | cbr.household_lending.mortgage_scpa_full |
| cbr | series | no | russia/cbr/series/household_lending/mortgage_scpa_new_loans.py 16 | cbr.household_lending.mortgage_scpa_new_loans |
| cbr | series | no | russia/cbr/series/household_lending/mortgage_scpa_quantity.py 16 | cbr.household_lending.mortgage_scpa_quantity |
| cbr | series | no | russia/cbr/series/household_lending/new_loans_ind.py 16 | cbr.household_lending.new_loans_ind |
| cbr | series | yes | russia/cbr/series/monetary_statistics/annex_survey_dc.py 21 | cbr.monetary_statistics.annex_survey_dc |
| cbr | series | yes | russia/cbr/series/monetary_statistics/balance_odc.py 22 | cbr.monetary_statistics.balance_odc |
| cbr | series | yes | russia/cbr/series/monetary_statistics/monetary_agg.py 23 | cbr.monetary_statistics.monetary_agg |
| cbr | series | yes | russia/cbr/series/monetary_statistics/survey_cb.py 23 | cbr.monetary_statistics.survey_cb |
| cbr | series | yes | russia/cbr/series/monetary_statistics/survey_dc_new.py 17 | cbr.monetary_statistics.survey_dc_new |
| cbr | series | yes | russia/cbr/series/monetary_statistics/survey_odc.py 17 | cbr.monetary_statistics.survey_odc |
| cbr | series | yes | russia/cbr/series/project_finance/escrow.py 22 | cbr.project_finance.escrow |
| cbr | series | yes | russia/cbr/series/reporting_forms/f101.py 23 | cbr.reporting_forms.f101 |
| cbr | series | yes | russia/cbr/series/reporting_forms/f102.py 23 | cbr.reporting_forms.f102 |
| cbr | series | yes | russia/cbr/series/reporting_forms/f123.py 23 | cbr.reporting_forms.f123 |
| cbr | series | yes | russia/cbr/series/reporting_forms/f134.py 22 | cbr.reporting_forms.f134 |
| cbr | series | yes | russia/cbr/series/reporting_forms/f135.py 23 | cbr.reporting_forms.f135 |
| cbr | series | yes | russia/cbr/series/reporting_forms/f802.py 23 | cbr.reporting_forms.f802 |
| cbr | series | yes | russia/cbr/series/reporting_forms/f803.py 22 | cbr.reporting_forms.f803 |
| cbr | series | yes | russia/cbr/series/reporting_forms/f805.py 23 | cbr.reporting_forms.f805 |
| cbr | feed | no | russia/cbr/series/reporting_forms/publications.py 23 | cbr.reporting_forms.publications |
| cbr | series | yes | russia/cbr/series/securities/debt_securities.py 22 | cbr.securities.debt_securities |
| cbr | series | yes | russia/cbr/series/service_network/bank_offices.py 21 | cbr.service_network.bank_offices |
| cbr | series | yes | russia/cbr/series/service_network/territorial_offices.py 22 | cbr.service_network.territorial_offices |
| domrf | feed | yes | russia/domrf/common/publications.py 2 | domrf.analytics_archive |
| fns | series | yes | russia/fns/series/legal_entities.py 26 | fns.1yur |
| fns | series | yes | russia/fns/series/sme.py 25 | fns.sme |
| frank_rg | feed | no | russia/frank_rg/common/delivery.py 20 | frank_rg.delivered_reports |
| frank_rg | series | yes | russia/frank_rg/series/express/issuance.py 17 | frg.express.issuance |
| frank_rg | series | yes | russia/frank_rg/series/express/issuance_cards.py 17 | frg.express.issuance_cards |
| frank_rg | series | yes | russia/frank_rg/series/express/issuance_weekly.py 17 | frg.express.issuance_weekly |
| frank_rg | series | yes | russia/frank_rg/series/express/passives.py 17 | frg.express.passives |
| frank_rg | series | yes | russia/frank_rg/series/express/portfolios.py 17 | frg.express.portfolios |
| frank_rg | series | yes | russia/frank_rg/series/rbm/portfolios_q.py 17 | frg.rbm.portfolios_q |
| frank_rg | series | yes | russia/frank_rg/series/rbm/volumes_cards_q.py 17 | frg.rbm.volumes_cards_q |
| frank_rg | series | yes | russia/frank_rg/series/rbm/volumes_q.py 17 | frg.rbm.volumes_q |
| frank_rg | series | yes | russia/frank_rg/series/regional/issuance.py 17 | frg.regional.issuance |
| frank_rg | series | yes | russia/frank_rg/series/regional/issuance_cards.py 17 | frg.regional.issuance_cards |
| frank_rg | series | yes | russia/frank_rg/series/regional/issuance_mortgage.py 17 | frg.regional.issuance_mortgage |
| frank_rg | series | yes | russia/frank_rg/series/regional/portfolios.py 17 | frg.regional.portfolios |
| frank_rg | series | yes | russia/frank_rg/series/regional/portfolios_mortgage.py 17 | frg.regional.portfolios_mortgage |
| frank_rg | series | yes | russia/frank_rg/series/special/mortgage_refinancing.py 17 | frg.special.mortgage_refinancing |
| jpmorgan | feed | yes | world/jpmorgan/common/publications.py 2 | jpmorgan.global_research |
| mineconomy | feed | yes | russia/mineconomy/common/publications.py 2 | mineconomy.socioeconomic_forecasts |
| minfin | series | yes | russia/minfin/series/consolidated_budget/annual.py 28 | minfin.conbud.annual |
| minfin | series | yes | russia/minfin/series/consolidated_budget/monthly.py 28 | minfin.conbud.monthly |
| minfin | series | yes | russia/minfin/series/consolidated_budget/quarterly.py 28 | minfin.conbud.quarterly |
| minfin | series | yes | russia/minfin/series/federal_budget/annual.py 28 | minfin.fedbud.annex3.annual |
| minfin | series | yes | russia/minfin/series/federal_budget/monthly.py 28 | minfin.fedbud.annex3.monthly |
| minfin | series | yes | russia/minfin/series/federal_budget/quarterly.py 28 | minfin.fedbud.annex3.quarterly |
| minfin | series | yes | russia/minfin/series/fund_movement.py 28 | minfin.nwf.flows |
| minfin | series | yes | russia/minfin/series/fund_shares.py 26 | minfin.nwf.preferred_shares |
| minfin | series | yes | russia/minfin/series/fund_deposits.py 26 | minfin.nwf.veb_deposits |
| minfin | series | yes | russia/minfin/series/fund_volume.py 26 | minfin.nwf.volume |
| minfin | series | yes | russia/minfin/series/regional_budgets/annual.py 28 | minfin.subbud.annual |
| minfin | series | yes | russia/minfin/series/regional_budgets/monthly.py 28 | minfin.subbud.monthly |
| minfin | series | yes | russia/minfin/series/regional_budgets/quarterly.py 28 | minfin.subbud.quarterly |
| moex | feed | yes | russia/moex/common/publications.py 4 | moex.trading_results |
| rosstat | series | yes | russia/rosstat/series/population.py 33 | rosstat.population_municipalities |
| rosstat | feed | no | russia/rosstat/common/publications.py 86 | rosstat.population_municipalities.publications |
| rosstat | series | yes | russia/rosstat/series/population.py 51 | rosstat.population_operational |
| rosstat | feed | no | russia/rosstat/common/publications.py 91 | rosstat.population_operational.publications |
| rosstat | series | yes | russia/rosstat/series/kep2.py 27 | rosstat.short_term_indicators |
| rosstat | feed | no | russia/rosstat/common/publications.py 50 | rosstat.short_term_indicators.publications |
| rosstat | feed | yes | russia/rosstat/common/publications.py 34 | rosstat.socioeconomic_regions |
| rosstat | series | no | russia/rosstat/series/regional_industry.py 21 | rosstat.socioeconomic_regions.industrial_production |
| rosstat | feed | yes | russia/rosstat/common/publications.py 11 | rosstat.socioeconomic_russia |
