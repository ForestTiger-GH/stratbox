# Bank of Russia workbooks in Stratbox — lending, funding, sheet records and agricultural credit

**23 December 2026 · Research and implementation design · P19 · CBR, statistical records, harmonisation, calculations and Wiki**

Give each statistical worksheet its own address, independent result, readable CSV and coverage statement. Acquire a book once. Let one shared reader serve similar layouts, with a small, explicit specification for each series and specialised code for genuine exceptions. Start with **15 rolling workbooks and two dated series**. They account for 55 regional source roles and nine industry source roles. Calculate nine additional agricultural credit roles in `records`. Both a time-series workbook and a publication-style reconstruction belong in `wiki`. The host chooses independently whether to keep the publisher bytes, the statistical tables and the products.

This is a proposal for implementation. The counts come from the series declarations, parser contracts and test expectations. The publication indexes, methodology and two historical HTML surveys establish independent checks on meaning. The current XLSX bodies could not be inspected directly during this review. A declared role is a testable hypothesis about a physical worksheet. Section 11 specifies the workbook evidence required for acceptance. No runtime change, live workbook certification or measured performance improvement is claimed.

## Contents

1. **Delivery order** — the useful first cut, the two meanings of 64 and explicit deferrals.
2. **Workbook register** — find any of the 40 lending and funding series by source file, role or task.
3. **Record names** — identify a sheet after a rename, revision, export or offline transfer.
4. **Existing implementation** — locate reusable mechanisms and conflicts in the code.
5. **Parsing** — choose the smallest reader that proves the worksheet structure and meaning.
6. **Statistical records** — specify grain, values, evidence, lossless storage and reopening.
7. **Indicator catalogue** — align amounts, dates, territories and perimeters after parsing.
8. **Agricultural credit** — calculate, check, retain and present APK independently.
9. **Execution** — combine requests, select editions, share work and control persistence.
10. **Downstream uses** — migrate regional books, SORS and project finance with separate acceptance rules.
11. **Workbook qualification** — collect reproducible source evidence and contain layout changes.
12. **Implementation sequence** — assign changes, dependencies, removals and release gates.
13. **Acceptance matrix** — exercise success, disagreement, missing data and resource use.
14. **External evidence** — locate the publisher definitions and observed examples.

## 1. Deliver the regional data first

### 1.1. Count series, sheet roles and results separately

The domain assembly in `src/stratbox/domains/cbr/domain.py:10–46` and the family manifests give 65 series in 12 families. The reporting-forms publication feed is additional infrastructure (`series/reporting_forms/_manifest.py:10–13`). Of those 65, 40 series cover the three families below. Their locators include 36 rolling workbooks and four dated patterns. Project finance adds a separate dated, multi-format series. The Bank also publishes other cuts, including location of the lending office, benchmark breakdowns and preferential lending [E1]. Extend the register only for a named use and a proven perimeter.

| Wave | Series | Named native roles | First usable result |
| --- | ---: | ---: | --- |
| A | 15 | 55 | Four borrower populations × (six balances and overdue roles + three flows), plus six three-way funding books and one ruble-only book |
| B | 2 | 9 | One dated debt matrix with six roles and one dated issuance matrix with three. Nine matching APK outputs are separate derived tables |
| C | 10 | 45 | National and activity histories, client components and budget funds, including a blocked SME flow binding |
| D | 6 | 36 | Two twelve-role mortgage books and four three-role amount or count books |
| E | 7 | 11 plus two open sets | Three mixed mortgage books, two single-role declarations and two district workbooks requiring an actual roster |
| Total | 40 | **156 plus two open sets** | Scope for layout review, before any calculated output, edition, period or selection multiplier |

The mechanical count of `expected_members` is 70 corporate, 54 household and 25 funding entries. Remove two catch-all placeholders and add the nine specialised industry roles absent from those tuples. Thus 149 − 2 + 9 = 156. Two single-role and nine mixed declarations still require physical confirmation. A role can contain many measures. A parameterised dated series produces a new set of results for each issue.

**Two different sets have size 64.** A + B gives 64 native roles per complete example with one issue of each dated book. The regional product expects 55 direct roles + 9 APK roles. With all parents and all APK results retained, this example yields **73** tables before optional LPK or other calculations. `domains/cbr/series/regional_finance.py:4–37` lists the 15 rolling sources. `tests/integration/standard_routes/test_regional_finance.py:42–110` constructs synthetic books and checks 64 product metrics. It does not certify 64 publisher tabs.

### 1.2. Boundary with other CBR work

| Scope | Decision for this cycle | Condition for expanding it |
| --- | --- | --- |
| Funding | Bring all nine declarations into this design alongside lending. Seven use the same regional machinery | Validate two remaining component structures independently |
| Project finance | Preserve the HTML and workbook alternatives, align coverage and controls in parallel with A–B | Independent dated evidence and historical definitions in §10 |
| `cbr.banking_sector_structure.obs_table_20s` | Keep discovery, comparison, optional originals and bounded sheet inventory. Exclude from automatic extraction, indicator expansion, national aggregation and Wiki refresh in this programme | A named question, measured file bounds and a reviewed hierarchy. Ten declared roles cover assets, liabilities, separate currency valuations and maturity cuts. Preserve the encoded Cyrillic suffix in `obs_tabl20%D1%81.xlsx` (`series/banking_sector_structure/obs_table_20s.py:10–24,41`) |
| Other large workbooks | Preserve existing explicit uses. No implicit traversal of monetary surveys, external debt, securities or household-finance matrices | An approved sheet, section, requested fields and resource envelope. Native parsing can precede indicator work |
| Forms and offices | Separate intake for eight forms and two service-network series. Preserve their existing routes, including direct statistical observations | Continue the forms and offices workstreams separately. Do not model DBF components or an office listing as workbook tabs |
| Exchange rates and Universe | Treat exchange conversion as a separately sourced calculation. Supply typed comparable results to a future integration adapter | No database, speculative FX conversion or extra storage layer required for this work |

## 2. Forty series, one explicit worksheet register

### 2.1. Reading the register

The series suffix is also the module name below `src/stratbox/domains/cbr/series/<family>/`. Use the existing `main` asset and the collection slots from `domains/cbr/routes.py:25–82`. File names preserve source spelling, case and prefixes. `YYYYMMDD` means a dated index entry. Other names identify rolling locators. A numeric prefix alone collides across families. The wave, reader and short role codes below are design notation for this document. Only the expanded identifiers enter the API.

| Role set | Proposed table IDs within one series | Match and check |
| --- | --- | --- |
| D6 | `debt.{total,rub,source_fx}`, `overdue.{total,rub,source_fx}` | Six separately attested stocks. Overdue is part of debt |
| I3 | `issued.{total,rub,source_fx}` | Money over an explicit interval |
| Q3 | `issued_count.{total,rub,source_fx}` | Count over an explicit interval |
| MR12 | D6 plus `acquired.{total,rub,source_fx}`, `including_rights.{total,rub,source_fx}` | Four distinct rights and debt concepts for each denomination group |
| B3 / B1 | `balance.{total,rub,source_fx}` / `balance.rub` | Series defines the funding scope. B1 has one published denomination |
| M3 | `measures.{total,rub,source_fx}` | One table per source tab with multiple typed row or block roles |
| P1 | `measures` | One declared data tab, retain subdivisions as row/block roles |
| ? | Candidate `district.<measure>.<basis>` only after inspection | Require an enumerated title, header, period and axis signature per statistical tab. If one tab mixes measures, use one `district.measures` table |

Readers are **R** for territorial histories, **A** for category or portfolio histories, **X** for dated territory × industry matrices, **F** for dated district × section matrices and **M** for mixed blocks. R and A share a grid implementation. Candidate layouts in waves C–E may change after inspection. Workbook order never determines a role.

### 2.2. Corporate lending, SMEs and individual entrepreneurs

Prefix `cbr.corporate_lending.`.

| ID | Series suffix | Publisher workbook | Proposed file stem | Wave · reader · roles | Review and use |
| --- | --- | --- | --- | --- | --- |
| C01 | `corp_debt_subj` | `01_05_D_Debt_subj.xlsx` | `01-05-d-corp-regions` | A · R · D6 | Corporate and IE debt by borrower territory. First stock and overdue pair |
| C02 | `corp_new_loans_subj` | `01_04_D_New_loans_subj.xlsx` | `01-04-d-corp-regions` | A · R · I3 | Same population. First monthly vs cumulative test |
| C03 | `sme_debt_subj_f` | `01_13_F_Debt_sme_subj.xlsx` | `01-13-f-sme-regions` | A · R · D6 | SME debt including qualifying individual entrepreneurs (IE). Local tab aliases |
| C04 | `sme_new_loans_subj_f` | `01_12_F_New_loans_sme_subj.xlsx` | `01-12-f-sme-regions` | A · R · I3 | SME issuance. Optional SME prefix only inside this series |
| C05 | `sme_debt_subj_i` | `01_13_I_Debt_sme_subj.xlsx` | `01-13-i-sme-ie-regions` | A · R · D6 | IE within SME. Separate shortened overdue spelling |
| C06 | `sme_new_loans_subj_i` | `01_12_I_New_loans_sme_subj.xlsx` | `01-12-i-sme-ie-regions` | A · R · I3 | IE within SME issuance. Optional IE prefix |
| C07 | `debt_0105a` | `01_05_A_Debt_corp_YYYYMMDD.xlsx` | `01-05-a-corp-industries` | B · X · D6 | Territory by published industry. Debt and overdue parents of APK |
| C08 | `issuance_0104a` | `01_04_A_New_loans_corp_YYYYMMDD.xlsx` | `01-04-a-corp-industries` | B · X · I3 | Territory by published industry. Month before report date. Issuance parent of APK |
| C09 | `corp_debt_a` | `01_02_A_Debt_corp_by_activity.xlsx` | `01-02-a-corp-sectors` | C · A · D6 | National legacy category history. Keep parent and child codes |
| C10 | `corp_new_loans_a` | `01_01_A_New_loans_corp_by_activity.xlsx` | `01-01-a-corp-sectors` | C · A · I3 | National legacy issuance. Qualify accumulation per block |
| C11 | `corp_debt_c` | `01_02_C_Debt_corp_by_activity.xlsx` | `01-02-c-corp-okved2` | C · A · D6 | National OKVED2 class history. Preserve classifier dates |
| C12 | `corp_new_loans_c` | `01_01_C_New_loans_corp_by_activity.xlsx` | `01-01-c-corp-okved2` | C · A · I3 | National OKVED2 class issuance. Verify the local FX spelling |
| C13 | `sme_debt` | `01_11_Debt_sme.xlsx` | `01-11-sme-portfolios` | C · A · D6 | National portfolio rows distinguish SME and SME IE on each sheet |
| C14 | `sme_debt_activity` | `01_11_F_Debt_sme_by_activity.xlsx` | `01-11-f-sme-okved2` | C · A · D6 | SME by OKVED2 class. Compare only matching classifier cuts |
| C15 | `sme_ie_debt_activity` | `01_11_I_Debt_ie_by_activity.xlsx` | `01-11-i-sme-ie-okved2` | C · A · D6 | IE within SME by OKVED2 class. No addition to C14 |
| C16 | `sme_by_activity` | `01_10_F_New_loans_sme_by_activity.xlsx` | `01-10-f-sme-okved2` | C · A · I3 | SME issuance candidate. Hold semantic publication until the stock conflict is closed |
| C17 | `fd_okved2` | `01_03_C_Loans_corp_by_fd_activity_YYYYMMDD.xlsx` | `01-03-c-corp-districts` | E · F · ? | District by section, mixed measures. Replace catch-all after physical census |
| C18 | `sme_fd_okved2` | `01_12_A_Loans_sme_by_fd_activity_YYYYMMDD.xlsx` | `01-12-a-sme-districts` | E · F · ? | SME district by section. Review separately from C17 |
| C19 | `sme_borrowers_info` | `02_02_SME_Borrowers_info.xlsx` | `02-02-sme-borrowers` | E · M · P1 | Borrower stocks, borrowers receiving loans and loan counts need distinct roles |
| C20 | `structure_by_benchmark_interest_rate_type` | `02_03_Debt_structure_by_benchmark_interest_rate_type.xlsx` | `02-03-corp-benchmarks` | E · M · P1 | Separate fixed and floating bases, claim coverage and rates from amounts |

### 2.3. Household lending and mortgages

Prefix `cbr.household_lending.`.

| ID | Series suffix | Publisher workbook | Proposed file stem | Wave · reader · roles | Review and use |
| --- | --- | --- | --- | --- | --- |
| H01 | `mortgage_debt_ind` | `02_05_Debt_ind.xlsx` | `02-05-households` | A · R · D6 | All resident household loans despite the internal mortgage prefix |
| H02 | `new_loans_ind` | `02_04_New_loans_ind.xlsx` | `02-04-households` | A · R · I3 | Resident household lending. Test historical YTD and monthly regimes |
| H03 | `mortgage_debt` | `02_14_Debt_mortgage.xlsx` | `02-14-mortgages` | D · R · MR12 | Mortgage principal, overdue, acquired and inclusive rights |
| H04 | `mortgage_scpa_debt` | `02_18_Debt_scpa_mortgage.xlsx` | `02-18-mortgages-scpa` | D · R · MR12 | Shared construction agreement perimeter. Retain the same four distinctions |
| H05 | `mortgage_new_loans` | `02_11_New_loans_mortgage.xlsx` | `02-11-mortgages` | D · R · I3 | Mortgage issuance amount by territory |
| H06 | `mortgage_scpa_new_loans` | `02_16_New_loans_scpa_mortgage.xlsx` | `02-16-mortgages-scpa` | D · R · I3 | Shared construction mortgage issuance amount |
| H07 | `mortgage_quantity` | `02_10_Quantity_mortgage.xlsx` | `02-10-mortgages` | D · R · Q3 | Number of mortgages issued. No monetary scale rule |
| H08 | `mortgage_scpa_quantity` | `02_15_Quantity_scpa_mortgage.xlsx` | `02-15-mortgages-scpa` | D · R · Q3 | Number under shared construction agreements |
| H09 | `mortgage_full` | `02_02_Mortgage.xlsx` | `02-02-mortgages` | E · M · M3 | Mortgage history by measure. Separate terms, rates, amounts and counts |
| H10 | `mortgage_scpa_full` | `02_03_Scpa_mortgage.xlsx` | `02-03-mortgages-scpa` | E · M · M3 | Shared construction history. Check rights and weights independently |
| H11 | `mortgage_ihc` | `02_41_Mortgage_ihc.xlsx` | `02-41-mortgages-ihc` | E · M · M3 | Individual housing construction. Resolve child count under amount heading |

### 2.4. Client and budget funds

Prefix `cbr.funding.`.

| ID | Series suffix | Publisher workbook | Proposed file stem | Wave · reader · roles | Review and use |
| --- | --- | --- | --- | --- | --- |
| F01 | `funds_clients` | `02_02_Funds_clients.xlsx` | `02-02-clients` | A · R · B3 | Client funds by place of attraction. Broader than deposits |
| F02 | `funds_org` | `02_04_Funds_org.xlsx` | `02-04-org-accounts` | A · R · B3 | Organization accounts. Exclude deposit substitution |
| F03 | `dep_corp` | `02_05_Dep_corp.xlsx` | `02-05-corp-deposits` | A · R · B3 | Corporate deposits excluding IE. Separate certificate treatment |
| F04 | `dep_entrepreneur` | `02_07_Dep_enterpreneur.xlsx` | `02-07-ie-funds` | A · R · B3 | IE accounts and deposits. Preserve the publisher spelling of the file |
| F05 | `dep_ind` | `02_06_Dep_ind.xlsx` | `02-06-households-incl-escrow` | A · R · B3 | Household deposits and other funds including escrow |
| F06 | `dep_ind_no_escrow` | `02_27_Dep_ind_excluding_escrow.xlsx` | `02-27-households-excl-escrow` | A · R · B3 | Household funds excluding escrow. Respect the applicability boundary |
| F07 | `escrow_accounts` | `02_28_Escrow_accounts.xlsx` | `02-28-household-escrow` | A · R · B1 | Household escrow. Rubles only in the declaration |
| F08 | `funds_all` | `02_01_Funds_all.xlsx` | `02-01-client-components` | C · A · B3 | National client funding components. Use matching total as a check |
| F09 | `budget_all` | `02_29_Budget_all.xlsx` | `02-29-budgets` | C · M · B3 | Budget components. Establish the exact axes and aggregation scope before alignment |

### 2.5. Translate local codes exactly once

Use `series/corporate_lending/_common.py:6–12`, `series/household_lending/_common.py:6–8`, `series/funding/_common.py:6`, `series/_regional_issuance.py:26–34` and the individual modules as starting hypotheses. The following orders are **lookup sequences for declared variant IDs**, never positions to use in Excel.

| Mapping | Local keys in corresponding order | Meaning |
| --- | --- | --- |
| C01, C09, C11, C13–C15, H01 | `total, table_2, rub, table_4, fx, table_6` | `debt.total, overdue.total, debt.rub, overdue.rub, debt.source_fx, overdue.source_fx` |
| C03, C05 | `table_1` through `table_6` | The same D6 sequence. Separate SME and IE abbreviations and punctuation |
| H03, H04 | `total, table_2, table_3, table_4`, then `rub, table_6, table_7, table_8`, then `fx, table_10, table_11, table_12` | In each group, debt, overdue, acquired, including rights. Thus `table_4` is inclusive total here and ruble overdue in C01. Ruble overdue here is `table_6` |
| I3, Q3, B3, M3 rolling | `total, rub, fx` | Prefix with the table role for the series. Preserve the source definition of the third group |
| C07, C08 | Reviewed title signatures for rubles, foreign currency with precious metals and combined total, twice for C07 when split by arrears | Resolve via `methods/tables/corporate_lending/debt/schema.py:11–100` and `issuance/parser.py:39–78`. Preserve the source code and title as evidence |
| F07, C19, C20 | `rub`, or the local `table_1` | Bind to a single qualified balance or a mixed sheet. Verify extra tabs explicitly |

## 3. Make the table easy to find and the physical sheet auditable

### 3.1. Stable identity and readable names

The stable address of a native table is `(series, asset, table)`. Resolve a specific result by adding occurrence, source byte digest, actual layout and parser identities, kind, profile and canonical selection. Include the definition and operand identities for a derived result. A title, its normalized spelling, the tab index, position of a value, retrieval time and visible filename are evidence or projections. None is a sufficient table key.

Use `rolling` as a typed logical occurrence for a fixed URL, mapped at the publication boundary to its native empty issue. Persist a nonempty occurrence in statistical data. Dated files retain their exact ISO issue. Keep the report date, observation date or interval, release evidence, observed instant and optional analytical closing date in distinct fields. A rolling book with 200 columns remains one current multi-period sheet record per role. One dated book supplies a separate set at each issue. An amended file is an edition of the same occurrence.

Keep the existing source collections and internal routing slots. Give each series one stable public stem as proposed in §2. Use the familiar publication code and a short description of the population or axis. Lock this stem in the series declaration. A renamed publisher file or tab cannot change it automatically. Separate the stem, optional ISO issue and role with `--`. Render dots and underscores inside a role as hyphens and append `.csv`. For native full scope the name ends there. Add `-aligned` only for explicitly retained enrichments, `-sel-<digest>` for a slice and `-ed-<digest>` when exporting multiple editions together. Keep the calculation in the derived table ID, for example `apk.debt.rub`. No path components from raw tab text. For long names cap the readable stem and extend an identity suffix on collision. Compare portable names after Unicode normalization and case folding. A short digest is only a display hint.

| Example | Proposed visible path below `data/` | Interpretation |
| --- | --- | --- |
| N1 | `originals/russia/authorities/cbr/corporate-lending/01_05_D_Debt_subj.xlsx` | Optional original, publisher bytes and filename preserved |
| N2 | `records/russia/authorities/cbr/corporate-lending/01-05-d-corp-regions--debt-total.csv` | Rolling history for one debt tab |
| N3 | `records/russia/authorities/cbr/corporate-lending/01-05-d-corp-regions--overdue-rub.csv` | Another tab in that same edition |
| N4 | `records/russia/authorities/cbr/household-lending/02-14-mortgages--including-rights-total.csv` | Explicit rights treatment |
| N5 | `records/russia/authorities/cbr/funding/02-27-households-excl-escrow--balance-source-fx.csv` | Funding definition and denomination remain visible |
| N6 | `records/russia/authorities/cbr/corporate-lending/2026/01-05-a-corp-industries--2026-07-01--debt-rub.csv` | Dated published activity columns |
| N7 | `records/russia/authorities/cbr/corporate-lending/2026/01-05-a-corp-industries--2026-07-01--apk-debt-rub.csv` | Independently reusable derived APK |
| N8 | `records/russia/authorities/cbr/corporate-lending/2026/01-04-a-corp-industries--2026-07-01--apk-issued-total.csv` | June flow, July report key |
| N9 | `wiki/industry-apk/2026/01-05-a-corp-industries--2026-07-01--apk-report.xlsx` | Styled single-issue product |
| N10 | `wiki/industry-apk/apk-issuance-history.xlsx` | Multi-issue presentation with declared span and filters in its product manifest |

The examples are proposed standard visible names. Implement them in the existing layout projection, separate from internal revisions, profile hashes and store prefixes. Keep one current visible copy per declared default scope. A custom export never replaces that copy. The publication code remains searchable in the descriptor and catalogue. The internal slot can stay unchanged as these new tables are added. Show descriptive bilingual titles, borrower, period coverage and revision in discovery, particularly for H01. A later semantic rename of a series is a deliberate catalogue migration.

A dry expansion of the 40 proposed stems against the explicit role sets produced 156 native and nine APK file names with one example issue, 2026-07-01. All **165** ASCII file names were distinct even in a flat directory. The longest was 62 characters. This checks the proposed naming grammar only. The two open district rosters, custom slices, multiple editions and host-specific path limits remain separate tests.

### 3.2. One workbook inventory, three different names

For every sheet store the verbatim tab text, workbook relationship and part, visibility, ordinal, sanitized diagnostic rendering with suspicious code points and offsets, normalized lookup keys, sampled title and header cells, matched rule, stable table ID and decision. The visible product title comes from the approved terminology. Escaping invisible characters for diagnostics must leave the raw string intact.

The generic matcher in `domains/cbr/methods/tables/statistics/extraction.py:20–24` applies a case-insensitive full regular expression directly to the name. Some patterns contain literal spaces and others use flexible whitespace. `methods/interpretation/statistics.py:394–403` skips an unrecognized tab with a diagnostic. `methods/interpretation/measurement.py:205–216` can infer kind from the available variants when none matches. The regional reader in `actions/products/regional_mart/periods/inputs/finance.py:50–84,223–243` removes spaces, dots and asterisks, handles prefixes and abbreviations and checks for duplicate recognized metrics. The industry readers already use content. Unify the **decision** in the domain and reuse it during selection, extraction, validation, reopen and product preparation.

### 3.3. Controlled stress test of worksheet names

The probe used one representative literal per Wave A role from the declarations. For regional issuance it used the three ordinary names in `tests/unit/cbr_catalog/test_source_bindings.py:109–139`, including the SME or IE prefix where applicable. It compared the declared full-match patterns with two candidate keys using an independent string probe. This models the matcher for these inputs only. It excludes the separate regional parser, physical files and Python execution. The probe changed all existing ASCII spaces in each replacement case, skipped unchanged examples and excluded variants longer than 31 characters. Padding adds one ordinary space on each side. Insertion adds a character after the first letter. Each case is independent.

| Probe | Changed names tested | Raw full match ignoring case | Space folding | Scoped compact candidate |
| --- | ---: | ---: | ---: | ---: |
| Baseline, unchanged | 55 | 55 | 55 | 55 |
| U+00A0 no-break space | 45 | 10 | 45 | 45 |
| U+202F narrow no-break space | 45 | 10 | 45 | 45 |
| U+2009 thin space | 45 | 10 | 45 | 45 |
| Double spaces | 43 | 10 | 43 | 43 |
| U+200B instead of spaces | 45 | 0 | 0 | 45 |
| Spaces removed | 45 | 0 | 0 | 45 |
| Padded names | 54 | 0 | 54 | 54 |
| U+200B inside the first word | 55 | 0 | 0 | 55 |
| U+2060 word joiner inserted, negative control | 55 | 0 | 0 | 0 |

Across the eight positive mutations, raw patterns recovered 40 of 377 cases. The compact lookup recovered a unique **candidate** in each of the 377 cases within its own series. Across all series the 55 baseline labels collapsed to only **19** compact spellings. Eleven spellings were shared, one by 11 series. The negative control stays visible for review. These synthetic ratios measure neither publisher error frequency nor statistical accuracy. They demonstrate exactly why global matching and silent punctuation stripping are unsafe.

### 3.4. Resolve names with evidence from the worksheet

1. **Bind the publication first.** Constrain by series, asset, applicable layout, date range and recognized source. Never guess the source from a short tab or from a filename prefix shared across families. Keep the original label and the workbook part identifier before transformation.
2. **Build candidate keys.** Try exact known label first. Build a comparison-only NFC and case-folded form. Map the declared Unicode whitespace set to a single space, trim ends and collapse runs [E7, E8]. In a separate weak key remove those spaces and explicitly listed U+200B and U+FEFF, logging the differences. The experiment used the relevant spacing subset and lowercase for its Cyrillic labels. Reject unexpected direction controls, flag U+2060 and other unknown format characters. Avoid blanket deletion of all format characters, punctuation, digits, currency signs, parentheses or qualifiers. Never apply this algorithm to numbers or legal identifiers.
3. **Apply a finite local dictionary.** Allow the distinct shortened overdue abbreviations of C03 and C05, optional population prefixes of C04 and C06, local FX wordings and the unsuffixed overdue title of H01 only in their declared contexts. Review truncated tab titles against the full heading, including the last MR12 inclusive-rights variant. Preserve stars as pointers to notes. A Latin look-alike, an unseen abbreviation or an absent space inside a significant identifier is a finding. Fuzzy similarity can propose an alias for review. It gives no authority to publish.
4. **Probe the contents.** For each plausible tab collect bounded heading rows, merged anchors, date and unit cells, denomination, population, rights treatment, axis signatures and representative category labels. A recognized heading with a wholly different tab name may identify the role if a reviewed content-only rule proves all discriminators. C07/C08 are the first such case. For R, a generic amount heading shared by three currency sheets provides insufficient evidence for a new name. A weak alias needs the additional evidence declared for that layout. A contradiction overrides even an exact title.
5. **Resolve across the workbook.** Create the small bipartite graph of physical parts and qualifying roles. Enforce one part per role and one role per data tab. Test uniqueness per connected component, never assign the last unknown sheet by elimination. If two raw names fold to one key, report both, keep both candidates and block that component until independent declared content rules prove distinct roles. Two copies of the same role remain ambiguous. Keep unrelated proven sheets available. A reordered tab changes provenance, not the table ID.
6. **Classify every tab.** Mark as requested data, recognized but outside scope, required control, documented notes/navigation, unknown, conflicting or ambiguous. Include hidden and very hidden sheets in the census. Read their data only under an explicit rule. Unknown data-like sheets block a claim of full workbook coverage. A selected role can still succeed if its identity, checks and independence are proven.
7. **Emit actionable evidence.** Return the edition, raw and escaped labels, proposed roles, rejected predicates, observed anchors and action required. Example finding — `sheet.ambiguous_role`, C03, `overdue.rub`, two part IDs, identical compact key, two valid headings. Resolve by reviewing the edition and adding a scoped rule with a regression fixture. Never teach the matcher a new alias during an ordinary run.

## 4. Keep the execution system and repair the boundaries

Paths in this and later sections are relative to `src/stratbox/` unless they begin with `tests/`. The obligations below concern the transition from existing source datasets to typed sheet records. Existing extraction, legacy CSV and regional products can already be useful without satisfying the new contract.

| Finding | Current evidence | Change |
| --- | --- | --- |
| A01 | `domains/cbr/domain.py:39–46` assembles series, methods, calculations and products. `series/_statistics.py:20–58` binds standard commands | Register the missing statistical indicators, members, field bindings, extraction plans, record profiles and property rules in that same assembly. Keep one series per publication |
| A02 | `domains/cbr/methods/publications/discovery.py:47–49` creates a fixed asset with an empty issue. `sdk/space/acquisition/sources.py:121–162` understands a rolling query and the already obtained response | Reuse that material and acquisition method. `actions/preparation/goals.py:88–121` parses dates, `selection.py:104–126` demands a service and exact day even for an original. Split occurrence resolution from statistical field planning |
| A03 | `sdk/space/execution/producers.py:85–107,151–162` builds an exact issue query and one native output. `actions/preparation/sharing.py:66–87` unions fields by entrance identity and checks | Support rolling, sheet-aware masks and multiple named table results. Internally share one workbook across them. Retain the solver, work scheduler, cancellation, limits and journal |
| A04 | `sdk/space/access.py:135–203` already resolves a profiled table, while the inventory query omits it. `sdk/space/planning/named.py:39–95` scans candidates by target, asset, issue and coverage. Missing time evidence can pass a cut | Include table, edition, kind, requested temporal span and eligibility in inventory, gaps, pins, qualification and selection. Require proved availability at a historical cut |
| A05 | `domains/cbr/methods/interpretation/statistics.py:60–105,506–538` supports a model-only input with empty rows, also generic rows and a second corporate extraction. Unbound row identity includes the sheet name and occurrence | Retain generic axis and unit tools. Build one source-level interpretation. Project SORS separately. Keep legacy hashes as evidence, never turn them into harmonised indicators |
| A06 | `sdk/space/acquisition/writer.py:97–131` understands a corporate grid, ruble millions, month ends and marker states. `acquisition/records.py:54–65` excludes period selections on that replay path | Move measurement and status decisions into the CBR domain. Give a retained slice an exact positive coverage contract. Leave generic encoding in shared code |
| A07 | `sdk/space/acquisition/groups.py:23–45` already scopes by table but always uses `table/part-0001.csv`. `sdk/space/layout/naming.py:94–121` drops a sole primary table from the leaf. `layout/audit.py:43–62` expects the prefix to end in the slot | Pass an explicit table name to the leaf builder and audit profiled prefixes. Retain the single-member group contract for ordinary sheets |
| A08 | `core/storage/space/record_groups.py:43–63` binds descriptor, scope, request and generation. `core/storage/space/store.py:364–388` refuses denominator changes and weakened controls | Separate immutable edition groups from the current selection. Allow reviewed rolling growth without disabling the existing protection |
| A09 | `sdk/space/results/shared_metadata.py:18–44,111–135` projects a restricted metadata subset. `sdk/space/acquisition/groups.py:59–78` requires a descriptor, group digest and matching profile and selection | Provide a bounded, typed export and import for the complete statistical group. Reuse the descriptor companion already tested in `tests/integration/space/fns/test_goal_delivery.py:38–52`. A bare CSV has reduced authority |
| A10 | `sdk/analytical/regional/inputs.py:39–53,102–125,186–234` recognizes statistical groups for the registers, groups by source and occurrence and favors a verified workbook for financial tables of the same revision | Admit the CBR profiles, select one coherent edition and the required set of sheets, then prefer qualified records within it. Keep restrictions on older carriers |
| A11 | `actions/catalog/statistics.py:107–141,214–235` supports dated qualified addresses and ambiguity checks. A role can currently be found in any extraction part | Require the named table and specific part to contain the role. Compile the reverse search down to sheets and blocks. Choose the applicable methodology per observation |
| A12 | `actions/operations/calculations/formula.py:9–18` exposes `member`, while `domains/cbr/calculations/industry/debt_apk.py:10–14` binds `metrics`. `core/commands/calculations.py:25–31` refuses unbound statistical formulas | Bind each calculated member explicitly to a domain method, including direct operation calls. Test the selection reaching the method. Keep the generic refusal of arbitrary expressions |

### 4.1. Put each future change with its owner

| Owner | Proposed home | Maintains |
| --- | --- | --- |
| Common spreadsheet reader | `core/formats/spreadsheets/{workbook_input,decoding,cells}.py`, add `inventory.py` and `selection.py` as needed | Bounded package census, physical part IDs, sparse probes, merges, cell tokens, format and formula evidence. No CBR vocabulary |
| CBR catalogue | `domains/cbr/series/<family>/<suffix>.py`, family `_common.py`, `common/workbooks.py` | Locator, edition rules, reusable role templates and small per-series exceptions. Keep one authored declaration, derive expectations and aliases from it |
| CBR parsing | `domains/cbr/methods/tables/statistics/{extraction,matching,history,blocks}.py`, `tables/corporate_lending/{debt,issuance,industry}/`, `tables/project_finance/` | Classify sheets, extract native blocks, dispatch exceptions, retain a small trace of the decision |
| CBR measurement | `domains/cbr/methods/interpretation/{statistics,measurement,industries,project_finance}.py`, `methods/validation/` | Time, unit, native subject, geography notes, sheet and workbook checks |
| Statistical declaration | `domains/cbr/common/indicators/{credit,funding,project_finance}.py`, family `bindings.py`, `methods/{records,alignment}/`, `domain.py` | Indicators, bilingual titles, members, dated correspondences, record profiles, selection closure and domain proof rules |
| Common contracts | `shared/data/{datasets,space,harmonisation}/`, `actions/{catalog,preparation,commands,operations}/` | Typed table, evaluator, formula verification dispatch, request grammar, effects and identity |
| Calculation and consumption | `domains/cbr/calculations/{industry,sors}/`, `domains/cbr/{products,methods/views,methods/rendering}/`, `actions/products/regional_mart/` | Formula definitions, model eligibility, report design and presentation policy respectively |
| SDK and storage | `sdk/space/{planning,execution,acquisition,layout,results}/`, `sdk/analytical/{regional,history}/`, `core/storage/space/` | Policy, transport, orchestration, typed handoff, receipts and recovery. No currency regex, activity list or duplicate computation |

## 5. Write individual specifications, share the parsers

### 5.1. Small specification for the common case

Each series references a layout and lists just its differences. Require a role ID, local selectors, header predicates, axes, native value role, units and period rules, valid range, expected controls, publishable scope and fixtures. Derive named outputs, catalogue entries and expected tab sets from that declaration. Reject incompatible overrides when building the catalogue. The following sketches are design data, not executable configuration.

```text
C01  history(territory, as_of)  roles D6  population corporate_including_ie
     sheet overdue.rub  local table_4  require overdue + rubles + stock
     header money_RUB_million  geography borrower_location
     control debt.rub for overdue_bound  check complete_triplet on full release
C03  like C01  population sme_including_ie  local role keys table_1..table_6
     alias set sme_debt  allow only this layout's shortened ruble overdue form
F07  history(territory, as_of)  roles B1  household_escrow
     geography attraction_location  controls no_currency_triplet
C08  industry(territory, activity)  roles I3  title_rule issuance
     date_from filename + heading  period previous_calendar_month
     control industry_catalogue + territorial_perimeter + currency_policy
```

### 5.2. Layout algorithms and limits

| Reader | Extract and retain | Reject or isolate |
| --- | --- | --- |
| R | Find the smallest qualified period band. Read merged year anchors plus monthly children or explicit dates, hierarchy labels, notes, row role and one fact per period. Include pre-window points required for differences | Two columns for the same native key, a detached year, unexplained scale or a missing territory hierarchy. The existing first-eight-rows and column-A shortcuts in `finance.py:173–221` are profile hints |
| A | Reuse R with an activity, component or portfolio axis. Keep the raw code, ancestor path, local classification and source row scope. C13 contains separate SME and SME IE totals | Avoid treating all category rows as regions or all rows as leaf codes. Reject a changed classifier under an old map |
| X | Use C07/C08 readers. Validate A1, A2, source name, sector hierarchy and region identity independently of order. Resolve column mapping per sheet and compare complete signatures. Map only requested values and required controls | A second sheet claiming the same role, an unknown sector used by APK, a month/file mismatch or a changed aggregate boundary |
| F | Inspect title, report date or flow period, explicit section column band, district rows and other category. Retain each statistically distinct tab or mixed tab separately | `DISTRICT_DEBT_VARIANTS` currently accepts any name. `methods/tables/corporate_lending/observations.py:193–221` uses a ten-heading heuristic in the first rows. Require a reviewed role map before promising a complete export |
| M | Segment by merged headers, repeated annual blocks, hierarchy and local unit. Keep distinct block and row roles inside one worksheet table. Use specialised column readers for genuinely different geometry | A child count under a parent amount, ambiguous percentages or cumulative basis. See the existing H11 conflict in `methods/interpretation/statistics.py:517–526` |
| Escrow | Retain the document decoder, historical HTML reader and dated workbook reader. Map equivalent source tables to the same declared role only with compatible evidence | Format preference alone cannot decide between conflicting releases |

Use the period helpers in `methods/interpretation/statistics.py:109–274`, the period and unit checks in `measurement.py:205–277` and the native name and heading checks in `tables/corporate_lending/{debt/parser.py:213–246,issuance/parser.py:153–192}`. Keep the source formula, cached token, number format, workbook date system and merge anchor for every interpretation they affect. A formula with no valid cached result is unresolved. Never execute publisher formula text or fill a missing amount from the preceding row. An ambiguous date cannot be guessed from file modification time.

### 5.3. Physical selection and statistical selection

`core/formats/spreadsheets/workbook_input.py:29–31,347–377` and `decoding.py:25–75` impose archive checks and a default five-million-cell check before selection. The packed limit is 128 MiB. The selector in `cells.py:53–69,80–103,168–239` can restrict materialized sheets. Shared strings, safety checks and workbook-wide inspection can still entail substantial work. Binary XLS/XLSB decoding has weaker token and formula evidence. Keep that qualification explicit.

1. Enumerate physical parts once under the original safety limits. Probe compact headers for all relevant candidates, including differently named tabs. Reuse opened parts or the bounded probe cache. Record bytes and cells scanned separately from cells built.
2. Resolve requested roles, mandatory control sheets, section rows, time ranges, ancestor labels, reference totals and boundary periods. Union physical ranges for compatible requests. Treat merged anchors, date formats, local units and notes as required dependencies.
3. Materialize only selected ranges where supported. Separate the mask for full controls from the output mask. `issuance/parser.py:183–193` converts cells before the selection filter. Move avoidable conversion behind the control and selection decision. If a global invariant still needs the entire matrix, stream those checks and report the cost.
4. Bind the actual selected physical scope to the reusable decode result. `actions/commands/workbook/decode.py:21–27` ignores the target in logical identity, so a different hidden selector cannot share a partial result merely because the source bytes match. A proven superset may supply a projection.
5. Where a reader only supports full decode, expose that cost before execution. Permit it within an explicit budget. Otherwise return a bounded refusal with the requested scope. Do not relax archive protection, load OBS20 incidentally, or claim sparse I/O based on the row count returned.

## 6. One native statistical group per data sheet

### 6.1. Canonical shape

Use one long, typed table per sheet for this first implementation. It handles intervals, mixed units, sparse releases and region × sector matrices with the existing reversible CSV path. A row is one published value position, including an explicit missing or suppressed cell when its coordinates are known. A sheet containing four measures still has one native table. Do not scatter one sheet into separate files by period, region, row indicator or currency unless the publisher actually separates them into tabs. A transposed matrix for a user is a projection. Make a separate wide storage profile contingent on measured benefit and exact inverse tests.

`shared/data/datasets/statistical.py:36–61,65–105,125–169` already handles exact values, interval endpoints, evidence, unique keys, kinds and parent restrictions. `shared/data/space/wide.py:12–37` expects single-issue integer counts with scale one. Leave that contract with its eligible sources. Represent the following information without repeating long header strings in every cell.

| Block | Required fields or bound references | Invariant |
| --- | --- | --- |
| G1 Group | series, asset, occurrence, edition, source name, media type, byte identity, source receipt, known/observed times, table, profile, schema, selection, layout and method digests | The descriptor alone identifies the origin even if the workbook was never retained |
| G2 Sheet | actual part, raw label and visibility, matched rule, header paths, note IDs, merge ranges used, units, observed time axis and applicability ranges | Record the source expressions separately from their interpreted roles |
| G3 Native grain | block, native measure, subject kind and source key, perimeter, activity/classifier, denomination, rights basis, period kind, period and accumulation basis | Bind constants at table level where the schema fixes them. Use explicit inapplicable dimension values. Reject duplicate semantic keys before adding any artificial occurrence suffix |
| G4 Source evidence | source row ID and label, parent and order, raw column or period text, `source_a1`, exact `raw_token`, `source_status`, format or formula reference, `evidence_ref` | Distinguish two occurrences of the same word by their actual hierarchy. A cell coordinate belongs to the edition |
| G5 Measurement | `value`, `value_status`, `unit`, `scale`, source reporting date and reference period | Use lossless integer or finite Decimal. Dates are as-of points or inclusive ordered day pairs. Preserve source precision and original magnitude |
| G6 Coverage | expected or unknown, observed, missing, withheld, disputed, unavailable, excluded, controls and applicable uses, selection and supporting evidence | Prove completeness for a specific question. An unknown denominator stays unknown. A control observed on another sheet binds its edition and result |
| G7 Additions | calculated parents and formula proof, or enrichment columns with property receipts according to kind | Keep original measurement intact. Preserve exclusions, unresolved mappings and eligibility across export |

A workable repeated-row key is `(block, native_role, subject_key, activity_key, denomination, perimeter, rights, period_kind, period, basis)`. Include further axes declared by a mixed layout. Use stable source dimensions where available. Keep raw labels, code, date validity and parent evidence when a source has no durable ID. Do not use a row number to reconcile different editions. `shared/data/space/statistical_csv.py:44–70` computes the coordinate of a composite key from its fingerprint. Reserve `source_a1` for the physical position. An Excel address in `coordinate` would fail validation.

### 6.2. Example rows and status translation

The following values and cells are illustrative. The containing descriptor fixes series, population, edition and source. All amounts use RUB at scale 1,000,000.

| Table | Native subject and role | Native period | Token → statistical result | Separate analytical interpretation |
| --- | --- | --- | --- | --- |
| C01 `debt.rub` | Country, principal including overdue | `2026-07-01` | `1250.50` → reported 1250.50 | Optional June closing date and 1.25050 billion RUB |
| C01 `overdue.rub` | Same subject, overdue portion | `2026-07-01` | `25.01` → reported 25.01 | With the preceding stock, derived share 0.02 or 2% for display |
| C02 `issued.total` | Country, loans issued | `2026-06-01..2026-06-30` | `0` → reported 0 | A true zero counts as observed |
| F05 `balance.source_fx` | Region, household funds | `2026-07-01` | Dash → missing pending marker semantics | No implied zero or exchange-rate conversion |
| C08 `issued.total` | Region, published food category | `2026-06-01..2026-06-30` | Decimal-comma text → exact value with raw evidence | Industry is a dimension of issuance |

Keep `numeric`, `numeric_text`, `formula_cached`, `formula_unresolved`, `marker`, `blank` and `unparsed` in the source field (`methods/tables/corporate_lending/observations.py:132–149`). Map proven numbers to `reported`, including a cached formula only under a reviewed rule. Map an unexplained dash or blank in an expected cell to `missing` with a reason, an unavailable basis to `unavailable`, a contradiction to `disputed` and explicit suppression to `withheld`. Unparseable required cells fail that use. A structurally inapplicable coordinate is excluded with a reason. Mark `derived` only after successful arithmetic. Preserve coverage even for a missing calculated point. Reconcile this with the regional reader's current blanket interpretation of dashes as suppressed and the industry adapter's literal `blank` and `dash` outputs.

### 6.3. Storage, portable transfer and growth

1. **Keep the existing reversible long codec.** Declare exact native, optional enriched and derived profiles by compatible grain. Register only eligible profiles on each series. Qualify, encode, validate, commit and reopen through the same methods. The header, canonical types, counts, data digest, group identity, scope, controls, method, profile and use must agree. Validate the entire selected group before disclosing a row.
2. **Constrain evidence size.** `shared/data/space/statistical_csv.py:20–35,137–206` caps CSV at 128 MiB, descriptor at 8 MiB and portable trees at 500,000 nodes. Its basis includes coverage and additions. A hypothetical 96 × 240 history has 23,040 coordinates. Even one 64-character digest per coordinate costs 1,474,560 characters before encoding overhead. Measure native and enriched descriptors independently. Intern repeated evidence, encode dense expected ranges and sparse exceptions with a verifiable inverse where necessary. Prefer transient alignment if only the final product is requested. Do not duplicate the full result in the registry.
3. **Support two delivery levels.** A CSV alone is available for human use. A portable ZIP contains the selected CSV files and a manifest with the bounded descriptors or their verified members, content identities, control and parent evidence, and a readme of units if requested. Export no local absolute paths, credentials or runtime handles. Import into an empty store offline, check every declared member, reject collisions or traversal and reconstruct through the same inverse. Distinguish verified integrity from trusted origin. Managed descriptors stay in the existing registry. There is one public CSV per ordinary sheet.
4. **Separate immutable groups from visibility.** Bind a new group slot to edition and selection. Publish a manifest of independently verified table references with compare-and-swap on the current edition. Scope manifests by occurrence, use and selection. Maintain a distinct pointer for the last complete release and the latest observed candidate. A failed refresh never passes off the old release as current. An explicit historical read may still select it.
5. **Validate transitions across editions.** Same digest and rules allow reuse. A new month normally extends coverage. Compare the overlapping key space for restatements, vanished periods, disappearing sheets, scope and control drift. Accept an evidenced revision with the diff and prior reference. Require an explicit boundary for a shortened rolling window. Keep prior editions readable under retention policy. A smaller requested slice gets its own slot. Never weaken the same-generation denominator check to permit appends.
6. **Bound exceptional layouts.** If one sheet exceeds resource limits, return a scoped limitation or offer a requested slice. Only introduce physical parts after a measured need, with one logical result and verified ordering, disjointness and completeness. Such a change must update the single-member inverse and atomic publication together.

## 7. Harmonise after parsing through a CBR-owned list

### 7.1. Catalogue entries to author

Use one approved concept with explicit dimensions whenever the meaning and quantity agree. Local row strings, abbreviations, workbook codes and sector names stay in bindings and reference tables. Provide Russian and English full and short names per concept and per value of a controlled dimension. The English labels below identify the meaning for bilingual authoring. A published dimension member, a series and an indicator have separate identities. A source may bind to another owner's concept only with an explicit correspondence.

| ID | Proposed catalogue ID and English label | Quantity and binding restrictions |
| --- | --- | --- |
| I01 | `cbr.credit.portfolio` · Loan portfolio | Outstanding debt including the overdue portion. Point in time, rights treatment explicit |
| I02 | `cbr.credit.overdue_portfolio` · Overdue loan portfolio | Overdue component. Exclude the interpretation “entire exposure of borrowers in arrears” [E2] |
| I03 | `cbr.credit.issuance` · Loans issued | Monetary flow with explicit start, end and accumulation rule |
| I04 | `cbr.credit.overdue_share` · Share of overdue debt | Derived I02 / I01 at identical scope, positive denominator. Store a ratio and define display rounding |
| I05 | `cbr.credit.issued_count` · Loans issued, number | Period count. No balance or currency conversion |
| I06 | `cbr.credit.borrowers_outstanding` · Borrowers with debt | Stock count of borrowers. Never add nested populations |
| I07 | `cbr.credit.borrowers_issued` · Borrowers receiving credit | Period borrower count. Distinct from loan or tranche count [E2] |
| I08 | `cbr.credit.acquired_claims` · Acquired loan claims | Rights-only stock with published valuation and transfer basis |
| I09 | `cbr.credit.portfolio_including_rights` · Loan portfolio including acquired claims | Preserve the inclusive published series. Validate potential identities only after reconciling definitions |
| I10 | `cbr.credit.weighted_rate` · Weighted lending rate | Percentage level with a stated weight rule. Preserve percentage points and Excel formatting evidence |
| I11 | `cbr.credit.weighted_term` · Weighted loan term | Duration in the published time unit. Require an explicit weighting method |
| I12 | `cbr.funding.client_funds` · Client funds | Non-bank client balances. Include residency and escrow scope, exclude subordinated funding under the applicable definition [E2] |
| I13 | `cbr.funding.organization_accounts` · Organization account balances | F02, distinct from deposits |
| I14 | `cbr.funding.corporate_deposits` · Corporate deposits | F03 excludes IE and includes the defined deposit certificate perimeter |
| I15 | `cbr.funding.entrepreneur_funds` · Individual entrepreneur funds | F04 includes accounts and deposits |
| I16 | `cbr.funding.household_funds` · Household deposits and other funds | F05 and F06, required escrow inclusion axis. Both extend beyond pure deposits [E2] |
| I17 | `cbr.funding.household_escrow` · Household escrow balances | F07, real-estate settlement perimeter. Distinguish the housing-project survey |
| I18 | `cbr.funding.budget_balances` · Budget balances | Budget level and account scope mandatory. Bind components after F09 review |
| I19 | `cbr.project_finance.escrow_balance` · Housing project escrow balance | Qualified survey balance only. Earlier cumulative amounts require a distinct historical definition |
| I20 | `cbr.project_finance.active_contracts` · Active development credit contracts | Count as of issue with dated scope. Separate the amount, account populations and release flows in the survey register |

For mixed rows and survey metrics, publish only reviewed members. Keep unclassified data as native evidence with a gap in indicator discovery. APK uses I01, I02 and I03 with an explicitly calculated industry aggregate and method, independent of the published sector classification. Its meaning is a Stratbox analytical grouping, never an assertion that the Bank publishes an official APK series.

### 7.2. Binding, units and purpose

An address includes series, asset, schema, layout, sheet role, native field role, qualifiers and applicability interval. Require the exact `table_id` as a qualifier wherever roles repeat. The binder must verify that the extraction part actually supplies it. Resolve forward to one definition and in reverse to one or more eligible source plans. A request for I01 alone may need borrower, segment, territory basis, currency, activity, lender, rights, coverage and date before selecting a table. Surface incomplete scope, never silently add multiple publishers of the same amount.

| Example | Binding and dependency | Required behavior |
| --- | --- | --- |
| B01 | C01 `overdue.rub` → I02, corporate including IE, borrower geography, RUB denomination | Match the stock to C01 `debt.rub` for the bound or ratio. Keep H03 `including_rights.total` separate |
| B02 | C03 and C05 → I01/I02 with SME and IE-within-SME axes | Never add those populations or infer that corporate totals exclude IE |
| B03 | C16 `series/corporate_lending/sme_by_activity.py:8–32` declares flow in the corporate role and quantities, debt stock in semantics and measurement | Quarantine automatic indicator binding. Check actual title, unit, interval, accumulation and an adjacent month. If confirmed, change both stock declarations to issuance, update tests and invalidate affected interpretations. Split dated layouts if evidence differs |
| B04 | H07/H08 use the same flow machinery as amounts | Require a count unit and I05. Reject I03 even if dates, tab title and geography match |
| B05 | F05 and F06 → I16 with different escrow qualifiers | Apply the exclusion from the reporting date 2019-07-01 as specified by the publisher [E2]. Earlier equivalence requires affirmative evidence. Their difference is at most a scoped check against F07 |
| B06 | C07/C08, native sector code on a measure × currency sheet | Move the current industry-as-metric projection (`methods/interpretation/industries.py:58–78`) into a role plus activity dimension. Preserve the published column and calculated grouping separately |

Standardise only requested properties and their registered prerequisites. Resolve role and dimensions, indicator, dated territory, quantity, optional analytical date, localised names and then comparability for the requested use. An individual name lookup need not load territorial history. One common quantity rule applies to every consumer of the same definition. A report-specific display unit, sorting, date caption or rounding belongs to that product.

For the first monetary acceptance test propose RUB billions for the common aligned I01–I03 amount family, pending domain approval of the concrete list. Retain RUB millions natively where published. With an approved rule, `1250.50 × 10^6 / 10^9 = 1.25050` exactly. A second consumer reads the same proof. A change of rule recomputes from the original amount. The `source_fx` denomination group can include precious metals and still be **measured in RUB**. No currency trade or conversion follows from the sheet name. Preserve the explicitly proven composition for each family.

`shared/data/harmonisation/evaluate.py:14–44,68–93` supports exact same-unit scaling. `harmonisation/proof.py:35–53` carries one unit pair per receipt. For M sheets, partition evaluation by homogeneous definition, applicability interval, native unit, magnitude and rule. Attach a disjoint row selection and proof to each block, verify their union and input order, then assemble one result for the sheet. Until block proofs exist, permit a homogeneous selection or native-only use. Do not stamp a whole mixed sheet with a single scale.

### 7.3. Time, geography and cross-checks

- **Measurement date.** Preserve a first-of-month stock exactly. Where the source supports closing equivalence, add the previous calendar month's end. A published month-end stays unchanged. Leave other instants alone unless a dated rule proves a mapping. The regional calendar and its 2020 window with an opening point in December 2019 remain product choices.
- **Flows.** The methodology distinguishes older cumulative lending from monthly reporting around 2019-02-01 [E2]. Confirm each block using the actual header and applicable rule. An issue may contain both regimes. Monthly derivation from YTD needs the preceding cumulative value within the same year, except January. Use the same edition, perimeter and unit. Preserve the YTD value. A negative inferred monthly issuance requires investigation and a gap in this use. A recurring monthly difference requested as a dataset gets its own derived record.
- **Geography.** The borrower or qualifying borrowing branch, location of funds attraction, lending office and survey district have different meanings [E1, E2, E4, E5]. Preserve the location basis even when all labels resolve to the same region ID. Keep federal districts, national rows, areas with and without autonomous districts, supplementary and abroad rows separate. Use dated reference membership. `domains/cbr/common/regional_finance.py:22–46` already narrows starred exceptions to five funding layouts with changes in 2016 and 2018. Unknown notes stay unresolved.
- **Reconciliation.** For a complete compatible triplet measure the signed residual `total − rub − source_fx`. Preserve the reported total, rounding step and residual counts. For C07/C08 the existing warning threshold is above one million RUB. Apply that threshold only where declared. Test overdue ≤ debt and component ≤ parent on matched scopes. Missing terms leave an unevaluated check. Aggregation requires a proven disjoint partition.
- **Mortgages.** Match borrower, security, construction, acquired-claim treatment and period. The publisher's monthly methodology weights term by volume and rate by volume times term [E3, E4]. Do not average regional rates or apply a convenient volume-only formula without the required inputs. A published rate can remain usable when reconstruction is unsupported.

## 8. Persist agricultural credit as a calculated statistical result

### 8.1. Preserve the existing economic definition and remove duplicate arithmetic

Use `cbr.corporate_lending.debt_apk` on C07 and `cbr.corporate_lending.issuance_apk` on C08. Keep `command.calculate.formula` and `operation.calculate.formula`. Each parent supplies a single series, sheet and occurrence per calculation. Use the existing source target and `main` asset for storage routing, a distinct derived profile and output table, and the calculation ID as the producer. This separates acquisition from calculation without inventing a publisher of APK files.

| Symbol | Exact published-category key in `domains/cbr/calculations/industry/actions.py:11–26` | Role |
| --- | --- | --- |
| A | `agriculture_hunting_services` | Child of B, required for forestry remainder and parent check |
| B | `agriculture_hunting_forestry` | Published broad group |
| F | `manufacturing_food_beverages_tobacco` | Food, beverages and tobacco |
| M | `manufacturing_machinery_agriculture_forestry` | Agricultural and forestry machinery |
| W | `manufacturing_wood_products` | Wood products |

- **LPK** = W + B − A. Three arithmetic inputs. Validate A ≤ B and reject a negative implied remainder.
- **APK** = A + F + M + LPK = F + M + W + B. Four arithmetic inputs. Never add A again to B. The aggregate includes the forestry components by the existing Stratbox definition. Changing its economics requires a separate definition and a comparability decision.
- **Worked fixture.** A = 70, B = 100, F = 30, M = 10, W = 20 gives LPK = 50 and APK = 160. The older implementation uses this example in `tests/unit/macrobanks/test_cbr_industries_0105a_debt_corp.py:550–583`.

Distinguish a formula's inputs from its release checks. `tests/unit/macrobanks/test_apk_native_qualification.py:120–127` expects APK 40 from only four operands. `tests/integration/standard_routes/test_regional_finance.py:189–212` requires the cancelled operand A for the regional product. Suppressing that one ruble operand leaves a gap for rubles with 116 for the FX group and 174 for the published total branch. Preserve both behaviors under explicit uses.

| Use | Required values for each point | Consequence if A alone is absent |
| --- | --- | --- |
| Arithmetic APK | B, F, M, W | A numeric result remains reproducible with a limited-use finding |
| Standard reusable APK for regional publication | B, F, M, W plus A as a check and applicable source controls | The affected coordinate lacks regional eligibility. Keep a gap and a reason. Do not silently downgrade the request to arithmetic |
| LPK | W, B, A | Missing calculated value |
| Both | Union of the five roles, one parent check | Keep the separately qualified APK and LPK outcomes |
| Full publication-style copy | Complete approved native matrix and qualified derived columns from the same edition | Report the missing requirement. A narrower product must be requested explicitly |

### 8.2. Exact processing and retention

1. **Compile dependencies from the formula registry.** Replace the five-field blanket expansion and APK-only special case in `methods/tables/corporate_lending/industry/selection.py:14–50`. Pass the selected columns and validation scope into `methods/interpretation/industries.py:23–51`. Preserve the source token, published role and original evidence. Parse each input once at the highest necessary scope.
2. **Prove the group.** Require the same parent series, issue, source edition, sheet measure, currency group, territory and perimeter, reference date or interval, classification, source unit and scale. C07 stock is as of the report date. C08's filename day must be the first of a month and A2 the preceding month, including December at year rollover (`methods/publications/corporate_lending/issuance_rules.py:15–39`). Use the actual reference month as the flow interval.
3. **Check each operand.** Require one approved input per role and coordinate. Reconcile structurally absent rows against an expected set before grouping, including a region with no operands at all. Distinguish an unsupported column across the release, a duplicate, a missing cell, a withheld amount and zero. Unsupported structure blocks the affected role. Missing values produce local gaps. Reject derived input as a fresh source. A strict release fails its own completeness gate without losing independently valid outputs.
4. **Compute in one exact implementation.** Keep the finite Decimal checks and precision policy in `calculations/industry/actions.py:87–144`. Replace the independent Float64 route in `calculations/industry/apk.py:149–193,239–268`. In `actions/products/regional_mart/periods/inputs/finance_industry.py:24–48,75–133` remove raw parsing, synthetic invocation context and calculation. In `sdk/analytical/history/industry.py:124–126,274–329` consume the same typed result. Retire direct paths only after equivalence tests.
5. **Validate separately.** Check nonnegativity, A ≤ B, matching overdue ≤ debt and signed currency residual on complete branches. Preserve existing source warnings above one million RUB and record their basis (`debt/parser.py:99–150`, `issuance/parser.py:83–117`). Calculate each denomination from its own published operands. A published total may differ from components after rounding. Keep it independent.
6. **Produce derived records.** For C07 use `apk.debt.{total,rub,source_fx}` and `apk.overdue.{total,rub,source_fx}`. For C08 use `apk.issued.{total,rub,source_fx}`. Substitute `lpk` only when requested. Each table contains one result per eligible territory for the issue, no appended source rows and no invented source cell. For the 96-row layouts the nine complete outputs contain 864 coordinates. Source matrices of 96 × 26 yield 14,976 debt and 7,488 issuance positions. These are fixture-specific structural counts, never unconditional historical constants.
7. **Seal a reproducible proof.** Include parent table identity and source digest, exact source coordinates, role names, signed coefficients, statuses and values, validation-only inputs, source and derived grain, control receipts, method and definition digests, rounding policy, row identities, output and limitations. Bind every row to its evidence digest. A constant formula label is insufficient. Intern repeated metadata. Require the registered formula to reproduce the result and gaps without loading the entire parent book.
8. **Separate replay from recomputation.** A valid derived group alone can supply an eligible history, ZIP or Wiki after a cold reopen. Proof confirms the recorded arithmetic and its accepted provenance. Restating against a changed parent requires qualified new parents. A digest or an embedded operand subset cannot supply an unrelated native table. Replacing an operand, formula, control, status or period invalidates reuse.

### 8.3. The shared validation change that must come before retention

`shared/data/space/statistical_csv.py:85–107,129–130` directs declared formulas to an integer sum verifier using region fields, period identical to issue, nonnegative integers and fully derived rows. An APK monetary interval, negative coefficient for LPK or explicit gap cannot pass that contract. Keep that verifier for its existing family. Add a registry-selected verifier for bounded signed linear combinations with exact numeric values, expected operand keys, period compatibility, control-only roles and explicit gap handling. Use domain policy for the industry mapping. Dispatch from the admitted profile, never from an arbitrary string in the file. Verify on encode, commit and open. Reject missing or unknown verifiers, including a calculated profile that omits its formula declaration.

`shared/data/datasets/statistical.py:135–166` requires parents for a derived table and prohibits native enrichment fields on it. `shared/data/harmonisation/evaluate.py:39–44` also refuses derived input. Preserve that boundary. Calculate on the qualified native magnitude. For comparative use, project the verified derived result through the same domain quantity and dimension rules in a separate typed projection with a derived basis receipt. It must reference the derived identity, definition and checks. Never relabel a calculation as published, or rescale an already converted amount.

### 8.4. Two Wiki products, one source of numbers

`sdk/analytical/catalog.py:212–213` already classifies the industry task as Wiki. `domains/cbr/products/industry_workbook.py:13–36` declares `cbr.industries.workbook` with published and derived entrances. `methods/views/industries.py:54–79` and `methods/rendering/industries.py:14–39` build a region × dates history with six debt or three issuance sheets and optional metadata. Preserve this product and its explicit geography policy. `sdk/analytical/history/industry_replay.py:17–51` currently needs a parent identity and saved acceptance. Add a direct derived-record entrance with no dependency on that live cache.

A one-issue replica is a different proposed product, `cbr.industries.issue_workbook`. Render territory × published columns, the approved order and groups, headings, widths, formats, units and notes, with a visibly separated calculated APK column and optionally LPK. Label it in the chosen language as a Stratbox calculation based on Bank of Russia data. Verify the values, period captions, role order, shape, rounding and distinction between reported and calculated cells after rendering. Use an owned layout template. No template workbook is needed in originals. A derived-only input can support an APK history or a specifically scoped report. It cannot reproduce the remaining 26 native columns. A Wiki file, even one renamed to resemble a publication, cannot receive a publisher receipt or enter automatic source discovery.

## 9. Execute a single request with independent outputs

### 9.1. Use existing verbs, add table-aware parameters

| Step | Existing entry point or proposed extension | Responsibility and return |
| --- | --- | --- |
| O1 | `operation.inventory.inspect`, `operation.processing.assess` | Inspect local O/R/W and reasons for gaps by table, selection, occurrence, purpose and cut. Estimate remaining work without network |
| O2 | `operation.source.check`, `command.publication.scan`, `command.issue.select`, `command.source.assess` | Resolve a fixed response or dated links, assess identity and revisions. Keep unknown, unchanged listing and unchanged material distinct |
| O3 | `operation.series.acquire`, `operation.originals.open`, `operation.originals.retain` | Obtain one identified material, use supplied bytes or open a pin. Retain the exact source only on request |
| O4 | `command.workbook.decode`, `command.table.extract`, `command.table.interpret`, `command.observations.validate` | Common physical evidence, matched source table, interpreted native rows, separate checks. Expose a bounded inventory-only query to inspect an unfamiliar release |
| O5 | `operation.series.extract_workbook` or `operation.series.extract_any` | Reuse the existing extraction graph. Add scoped planning and named output projection, preserving per-role findings and one typed table for a single role |
| O6 | `operation.records.encode`, `operation.records.retain`, `operation.records.open` | Seal, optionally persist, or reopen a specific profile and proof. Include exact coverage for partial selections |
| O7 | `operation.observations.standardise`, `operation.observations.align` | Apply individual properties or prove suitability for a specified comparative purpose. Expose unresolved dimensions and reference dependencies |
| O8 | `operation.calculate.formula`, `operation.calculate.ratio`, `operation.calculate.flow` | Bind typed members and compatible inputs before invoking arithmetic. Extend eligibility where necessary. Persist outputs separately via O6 |
| O9 | `operation.product.render`, `operation.product.retain`, `operation.delivery.files`, `operation.delivery.zip` | Prepare a view from qualified results, verify its representation, optionally retain or deliver explicit members. Make an encoded group deliverable without a managed write |
| O10 | Proposed `command.coverage.observe` | Replace survey-specific orchestration with a generic expectation contract and a domain method. Keep table validation and physical workbook membership independently visible |

`actions/operations/records/extraction/workbook.py:7–17` already accepts fields and statistical selection. `actions/preparation/lowering.py:70–130` already separates extraction, projection, optional writes, enrichment and rendering. Extend the existing graph. Avoid commands for each sheet, a scenario per bank table, or a scheduler within the reader. A large named request expands into typed roots. Scenarios provide reusable choices of roots and policy. Cascades reuse accepted outputs and bind dependent goals. Neither owns financial interpretation.

### 9.2. Proposed SDK calls and result contract

The sketches extend `Goal` with `table`, `periods`, `calculation`, `member`, `use` and typed rolling support. `C01`, `C07` and `F01` below stand for the full series IDs in §2. These calls specify future behavior. In the first example, the caller explicitly requests a fresh external read. A book-level convenience call expands the declared statistical roles into individual goals and a release summary. No ambiguous implicit first sheet.

```python
C01 = "cbr.corporate_lending.corp_debt_subj"
C07 = "cbr.corporate_lending.debt_0105a"
F01 = "cbr.funding.funds_clients"

request = Request((
    Goal("principal", target=C01, issue="rolling", table="debt.rub",
         result="records", retain=("records",)),
    Goal("arrears", target=C01, issue="rolling", table="overdue.rub",
         result="records", retain=("records",)),
    Goal("balance", target=F01, issue="rolling", table="balance.total",
         result="standardised", parameters={"properties": ("quantity",)}),
    Goal("package", action="operation.delivery.zip",
         inputs={"selection": Members(Ref("principal", "group"),
                                      Ref("arrears", "group"))}),
), read_from=("external",), network="cbr", forbid=("originals",))
```

Two book acquisitions, one physical pass per book apart from bounded probes, two durable native results, one transient standardisation and one explicitly scoped ZIP. If funding fails, the ZIP remains available. If arrears fails, this exact ZIP is blocked while the principal result remains addressable. Packaging the successful subset requires an explicit partial-delivery policy and a manifest of omissions.

```python
from_saved = Request((
    Goal("june", target=C01, issue="rolling", table="debt.total",
         periods=("2026-07-01",), result="aligned", use="regional"),
), network="offline", read_from=("records",))

agriculture = Request((
    Goal("published", target=C07, issue="2026-07-01", table="debt.rub",
         result="records", retain=("records",)),
    Goal("apk", target=C07, issue="2026-07-01", table="apk.debt.rub",
         calculation="cbr.corporate_lending.debt_apk", member="apk",
         result="records", use="regional", retain=("records",)),
), network="offline", read_from=("originals",))
```

The first call reads the published July point as a June close only after calendar proof. The second opens the retained workbook once. The declaration of `apk.debt.rub` resolves to the same parent and its controls. An APK-only request may omit the published output and store only the calculated table. If `read_from=("records",)`, first look for a qualified derived group, then an eligible set of native operands. If both are missing, return the exact missing dependencies. Product requests bind this output by reference or resolve the same table requirements from a product profile. The history product requires the other corresponding sheets too.

Preserve `result.goal(key)`, typed ports, source-use evidence, status, selection, checks, coverage, references and timings. Keep `dataset` available without files. Use `group` for an encoded statistical group or durable references under an explicit type, `material` for an original and `representation` for Wiki. Distinguish computed value, write receipt and delivery offer. A failed write must never claim persistence. A consumer requiring the value alone may still finish.

### 9.3. Host policy and source selection

| Route | Permitted reads | Retain | Expected work |
| --- | --- | --- | --- |
| R01 | External | Originals | One transfer per selected book, identify and retain. Zero statistical extraction |
| R02 | Local originals | Records | Open the pinned edition once. No external lookup |
| R03 | External | Records | Parse and commit selected records, optionally derived only. Zero original writes |
| R04 | External | Originals and records | Fork from the same material. Never reopen the saved original during that run |
| R05 | External | Wiki only, or nothing | Transient source → native → requested enrichment or calculation → rendered result or transfer |
| R06 | Records | Nothing, derived records or Wiki | No workbook, original lookup or internet requirement when eligible data and necessary references are present |
| R07 | Records, originals, then external if authorized | Explicit union per goal | Verify local coverage first for a reuse request. For a fresh request assess the source before choosing an edition |
| R08 | Supplied bytes, pinned group or portable transfer | Nothing unless requested | Respect the pin and allowed uses. Refuse silent network fallback or substitution of a different vintage |
| R09 | Inventory only | Nothing | List available tables, dates, status and estimated work. Distinguish missing, incomplete, unverified, inaccessible and unsupported |

Tabularium can choose independent source and record retention per collection. A Colab session may return only an archive or workbook. Isolated Jupyter can consume a transferred set of descriptors, CSVs and required reference snapshots. A local application may retain both layers. The same calls and definition digests apply everywhere. Temporary spooling, trace events and cache lifetime are separate from retaining files in the data tree. Constrain scratch bytes and guarantee cleanup after cancellation. No scheduler or infrastructure change follows from a host preference.

### 9.4. Revisions, reuse and partial failures

- **Authority first.** Constrain by access policy, selected issue or rolling occurrence, explicit pin and knowledge cut. Require trusted `known_at` or equivalent evidence for an as-known request. A historical column in today's rolling book cannot prove what was available last year. No timestamp means an indeterminate vintage. Check stored times on the group as well as its parent.
- **Refresh separately from reuse.** An unchanged list of links cannot prove unchanged bytes (`domains/cbr/methods/publications/assessment.py:39–45,71–88`). A fixed endpoint may already supply the body during checking. Reuse it for acquisition. Compare exact content, layout, covered keys, values, statuses and notes. Distinguish an old-cell correction from a new month, and a representation-only change from a changed measurement. Rebind evidence even if comparable values are identical.
- **Coherent inputs.** Choose the required edition first, then eligible carriers within it. A workbook can fill a missing role from the same digest. Never patch a new debt table with older arrears. For different series, freeze an explicit set of compatible cuts and record each source digest separately. Two series need not have identical file hashes.
- **Share by compatible work.** Fetch by request, access and selected occurrence. Decode by byte identity, physical profile, limits and covered ranges. Parse by edition, layout, sheet, fields, periods and checks. Harmonise by native identity, properties, references and definition. Calculate by verified operands and method. Write by destination, table, profile, selection, intent and expected generation. Render by selected values and product options. Never share a weaker proof into a stricter use.
- **Observe actual work.** Parallelize independent acquisitions under provider limits, budget physical memory and avoid an unbounded worker per tab. Report requested, completed, remaining, skipped, shared, blocked and failed sheets or periods. Track transfers, body bytes, parts probed, cells scanned, values converted, persistent reads and writes, evidence size, peak scratch and wall time. Journal consumer links and validation reasons. Notifications subscribe to recorded outcomes. Keep progress by logical goal separate from physical work counts.

## 10. Preserve the consumers that already know the difficult cases

### 10.1. Regional books

Move the measurement rules from `actions/products/regional_mart/periods/inputs/{finance,finance_rules,finance_industry}.py` into the domain. Leave the comparison window, display calendar, grouping requested by the particular product, row order and captions with the mart. The mart should request a named set of approved roles through one provider and consume typed points. It must not guess the meaning of an Excel tab or reparse serialized dimensions. Preserve the product key mapping, including `credit.apk.issued.total` and `funding.escrow_accounts.rub`, as product metadata.

The following are regression oracles from `tests/integration/standard_routes/test_regional_measurement.py:55–108,165–211`. They apply at the current product boundary before any new display scaling.

| Case | Source positions for January, February, March | Monthly interpretation | Q1 |
| --- | --- | --- | --- |
| M01 Monthly amount | 10, 20, 30 | 10, 20, 30 | 60 |
| M02 Cumulative amount | 10, 20, 30 | 10, 10, 10 | 30 |
| M03 Cumulative gap | 10, absent, 30 | 10, gap, gap | Gap under complete-month coverage |
| M04 Cumulative fall | 10, 0, 30 | 10, gap, 30 | Gap with an invalid decrement finding |
| M05 Stock on the following first days | 10, 20, 30 | 10, 20, 30 | 30 |
| M06 Monthly zero | 10, 0, 30 | 10, 0, 30 | 40 |

An independently reported quarter total could support a different purpose. A missing middle month remains a gap in a complete monthly history. Replace the old assertion favoring originals in the same-revision case only for positively verified statistical groups. Continue to reject a legacy flow with missing measurement evidence. A selected goal must work when the directory contains no XLSX files.

### 10.2. SORS restoration

`domains/cbr/calculations/sors/inputs/dependencies.py:36–48` requires ten source roles, C07, C09, C11, C17, C13, C14, C15, C18, C03 and C05. C01 is optional validation and history. Project from the same parsed source values when coverage is sufficient. Keep the existing independent model admission until equivalence is proven.

- `inputs/regional_traditional.py:38–69` checks full validation, a specific geographical reference, all expected industries, six complete physical roles, a common source digest and unique dimensions. Reassemble from six qualified native groups of one edition with their workbook controls. An APK column, a narrowed native slice and a regional Wiki matrix cannot substitute.
- Preserve distinct national classifications, including the two portfolio scopes in C13. The existing model checks 12 national totals, 486 selected national class observations and 576 regional observations for the corresponding SME adapters (`inputs/sme.py:14–67`). `inputs/federal_district_okved2.py:10–25` checks 256 observations in its model slice. These are model inputs, not evidence that a district workbook has only one tab.
- The 96-row industry reference includes country, districts and overlapping territorial presentations. The model uses 85 atomic regions in the cited test snapshots. Do not sum 96 rows. Establish the dated membership of each aggregate and its relationship to the atomic partition.
- Preserve published values, withheld cells, reconstructed bounds and inferred values as distinct data with distinct provenance. Require matching report dates, publication step and classifier reference for every mandatory input. Explicitly exclude derived APK and LPK from source constraints.

Use `tests/integration/cbr_sors_restoration/test_real_snapshot.py:24–35,71–126` for the June and July 2026 expectations, including 85 atomic regions, 88 classes and 89,760 atomic components. `tests/cbr_sors_restoration/test_real_20260701_multiscope.py:43–85` expects 18,266 source observations for its own fixture. These tests are conditional on external fixtures. A skipped case cannot qualify a migration.

### 10.3. Two escrow populations and a real historical break

F07 describes household escrow for shared construction and real-estate purchases [E2]. `cbr.project_finance.escrow` describes a project survey [E9]. Bind these independently. The following publisher HTML totals provide a small direct control, including a real scale-conversion example independent of workbook acquisition.

| Survey | Contracts | Accounts | Published balance field, million RUB | Meaning and test |
| --- | ---: | ---: | ---: | --- |
| 2020-10-01 [E5] | 1,912 | 215,806 | 730,492.3 | Footnotes include ended contracts, released accounts and transferred money. Require the historical definition |
| 2020-12-01 [E6] | 2,026 | 274,949 | 1,019,371.5 | Active contracts and open accounts. The applicable balance becomes 1,019.3715 billion RUB under the example scaling rule |

The difference between these totals cannot establish a comparable two-month flow. The October district rate also must not propagate into blank regional cells. Recognize historical fields through `domains/cbr/methods/tables/project_finance/historical.py:48–110`. Preserve the local calendar in `domains/cbr/common/escrow.py:15–24,60–68`. It distinguishes active contracts from November 2020, the later balance from December, average versus weighted rates across February 2023, debt from November 2024, funded versus all accounts in February–July 2026 and explicitly monthly release fields from August 2026. Treat those dates as current domain assertions to verify against each edition. An unspecified cumulative start stays unspecified.

Generalize `actions/commands/observations/escrow_coverage.py:9–21` to the proposed `command.coverage.observe`. Move the three group names and role-specific assessment into the project finance declaration. Bind the existing `methods/tables/project_finance/{coverage,fulfillment}.py` logic to declared expectations for publications, geography and indicators. Preserve open observations when discovery is incomplete. A missing regional debt amount qualifies as withheld only when the reviewed condition is proven, including an observed active contract count below ten. A missing column or an unknown count cannot prove suppression. Keep the different calendar dates 2020-02-03 and 2020-03-02. Do not synthesize month-end observations for them.

## 11. Qualify against actual workbook editions before enabling each family

### 11.1. Capture the facts the declarations cannot prove

A short list of expected tabs cannot establish the exact current spelling, hidden sheets, merged regions, date representation, unit conflicts or shape changes. Before implementing a batch, produce the following evidence from the actual publication or an identified retained copy. Keep reproducible, minimal fixtures and expected results separate from the optional storage of full publisher originals.

| Evidence | Record for each series, issue and digest | Acceptance criterion |
| --- | --- | --- |
| Q01 Source | Publication path, final locator where applicable, actual name, issue basis, byte count, digest, access time and provenance | Distinguish the moving URL, the captured edition and the observation dates |
| Q02 Census | Every tab in order, raw and escaped name, visibility, part ID, used bounds, nonempty counts and merged ranges required for the probe | Every tab has a decision. A wildcard or a raw sheet count alone cannot pass |
| Q03 Structure | Exact heading cells with addresses, parent bands, row labels, notes, period grammar, unit evidence and observed value types | One reviewed signature or an explicit unsupported layout per data tab |
| Q04 Numerical controls | Independently read a national row, district, ordinary territory, overlapping area, first and last applicable period and a gap or zero where available | Values, precision, status, unit, dates and membership agree. Preserve the source anchors for every expected result |
| Q05 Comparison | Earliest available compatible issue, representative change boundary, recent issue, known correction if available. For rolling files seek distinct captured digests | Record title-only changes, time-axis extension, restatements and changed scopes separately. Limit accepted periods if earlier evidence is unavailable |
| Q06 Runtime | Measure full and selected paths on the same bytes with identical controls. Record package reads, cells, maximum memory, scratch, descriptor size, time and output digests | Equal selected facts and qualifications with attributable costs. A reported optimization must reduce measured work without reducing mandatory checks |

For A, sample all 15 books, both sides of any visible historical basis change and every distinct title family. For B, include January/December rollover, a leap-year month, early 2019 files if available and both mid-2026 SORS snapshots. For C16 test the actual amount heading and interval. For H03/H04 verify all twelve roles including rights treatment. For H11 keep the conflicting unit example. For F05–F07 inspect the escrow exclusion boundary. For C17/C18 inspect all tab signatures before assigning any count. For E, pin examples of different blocks and units within one sheet. Optional historical material unavailable to a run is an explicit coverage limit.

### 11.2. Changes to a publication

| Change | Automatic action | When review is needed |
| --- | --- | --- |
| D01 Reordered tabs, familiar title variation | Resolve the same stable roles and refresh evidence for the new bytes | An ambiguous candidate, escaped character outside the policy or disagreement with the heading |
| D02 Entirely new tab caption | Use only an approved content-only rule with complete discriminators, log the new caption | Weak or generic header, conflicting spelling or duplicate role |
| D03 Extra navigation or statistics | Classify known auxiliary tabs, retain unexpected candidates in inventory and limit completeness | A new data block requires a declared use and role |
| D04 Revised old values | Compare exact coordinates and dependent result identities. Rebuild only affected calculations and products after acceptance | Incompatible definition, unexplained coverage loss or mixed revisions |
| D05 Unit, period or perimeter change | Stop the affected comparative route, preserve native evidence where interpretable | Add a dated binding, tests on both sides and an explicit continuity decision |
| D06 Oversize or malformed book | Stop within limits. Keep other requests and prior accepted editions usable | Choose a bounded scope or review the reader with measured evidence |

## 12. Implementation sequence and release decisions

Treat the following as work packages inside P19. The funding extension is intentional because its seven regional books already share the same selection and measurement problems. Each package includes a concrete exit check. The first useful delivery is a working sheet route for C01, C02 and F01. A targeted H03 counterexample keeps that first solution general.

| Package | Depends on | Implementation and affected owners | Required test and exit result |
| --- | --- | --- | --- |
| P19.0 Evidence | Existing runtime | Build the §11 census and fixtures. Start with C01, C02, F01, H03, C07 and C08. Inventory all A/B tabs. Pin the C16 ambiguity and F07 scope | Every observed name and signature has an outcome. Record unavailable evidence and block only unsupported scope |
| P19.1 Identity | 0 | Extend `actions/preparation/{goals,selection}.py`, `shared/data/space/inventory.py`, `sdk/space/{access,planning/named,intake/recognition}.py` for rolling occurrence, table, period predicates, edition and known-at proof | Fixed URL with no fake date, exact dated issue, wrong-table rejection, original-only goal independent of statistical service. Existing register goals still pass |
| P19.2 Storage | 1 | Extend `sdk/space/{acquisition/groups,layout/naming,layout/audit,results/shared_metadata}.py`, `core/storage/space/{record_groups,store}.py`. Add coherent manifest promotion and portable group import | Two tabs, two revisions, partial selection, append, restatement, failed promotion and cold ZIP restore all preserve correct names and qualifications |
| P19.3 Physical selection | 0–1 | Extend `core/formats/spreadsheets/` and workbook command parameters. Build the domain matcher in `methods/tables/statistics/` and consolidate the existing aliases | Replay §3 probes, collision and content-only cases. Compare selective and full data on real inputs. No arbitrary first-tab fallback |
| P19.4 First native route | 1–3 | Add the R reader, native profile and role projection for C01, C02, F01. Update `actions/preparation/{sharing,lowering}.py` and `sdk/space/execution/producers.py`. Preserve standard operation contracts | Twelve named native roles across these three books. Select one, several or all. Fresh local reopen with zero publisher bytes, zero network and no forced write |
| P19.5 Common meaning | 4 | Register I01–I04 and I12, bilingual titles and exact field maps. Update `actions/catalog/statistics.py`, domain validation and `shared/data/harmonisation/`. Exercise the H03 collision | Direct stock, overdue, issuance, ratio and exact scale in two independent consumers. H03 `table_4` cannot bind as C01 arrears |
| P19.6 Regional breadth | 5 | Add C03–C06, H01–H02 and F02–F07, with dated geography and calendar rules. Complete the approved funding terms | Fifteen rolling series and 55 individually addressable native roles. Verify §10.1, historical coverage and local spelling differences |
| P19.7 Dated matrices | 3–5 | Adapt the two existing `tables/corporate_lending/` parsers, `interpretation/industries.py` and `methods/records/` to nine native tables. Pass selections before conversion where safe | C07 six and C08 three. Prove sector identity, currency, dates, source coordinates, full validation and selective equivalence |
| P19.8 Formula proof | 2, 5, 7 | Add admitted exact arithmetic verification to `shared/data/space/statistical_csv.py` and formula bindings. Consolidate `domains/cbr/calculations/industry/`. Support independent derived reopening and use-specific checks | Four-input APK, strict five-field release, signed LPK, local gaps, parent correction, nine derived roles, tamper rejection and offline replay. Preserve existing count-sum tests |
| P19.9 Products | 6–8 | Migrate `sdk/analytical/{regional/inputs,history/industry,history/industry_replay}.py` and `actions/products/regional_mart/periods/inputs/`. Extend industry products and rendering. Remove direct spreadsheet and formula paths after parity | 64 regional outputs on the complete fixture, both Wiki designs, one physical computation per eligible input, no forged originals |
| P19.10 Activity and funding | 5–7 | Implement A, component and budget layouts C09–C16 and F08–F09. Resolve C16 in its series declaration, semantics, quantity and selection | 45 declared roles each qualified or explicitly blocked with exact evidence. No stock binding for an unverified flow |
| P19.11 Mortgages | 5–6 | Extend R to H03–H08 and M to H09–H11. Add rights, count, rate, term and construction definitions and block-scoped receipts | Verify 36 single-measure roles and nine mixed candidates. Reject malformed or unsupported mixed quantities locally |
| P19.12 District and model | 7, 10 | Replace wildcard bindings C17–C18, add C19–C20 block rules, project reviewed native tables into `calculations/sors/inputs/` | Exact roster for each supported edition. SORS parity at the required ten-source scope or an explicit hold on model cutover. No APK as an operand |
| P19.13 Project finance | 1–5, parallel with 6–12 | Generalize `actions/commands/observations/escrow_coverage.py`, adapt `domains/cbr/methods/tables/project_finance/` and register dated metrics. Remove old command after callers migrate | HTML and XLSX, historical totals, applicability, withholding, independent expectation groups and percentage handling all pass |
| P19.14 Consolidation | 9–13 | Remove redundant CBR parsing from the generic writer and mart, retire duplicate arithmetic and broad shortcuts on migrated routes, update catalogue census, operating documentation, examples and supported-scope list | Full regression matrix, measured resource report, no silent fallback. Keep each blocked role visible. OBS20 remains outside the automatic path |

A family can enter production for its proven periods while a different family remains under review. A blocked role is an honest planning outcome. It does not count as a functioning parser. Remove old code for a migrated route after the accepted examples agree or a reviewed correction explains the difference. Existing files are evidence. Inspect and qualify them explicitly, never mass rename, rewrite or delete them during discovery.

## 13. Acceptance matrix

Run the following checks first with deterministic fixtures, then against the applicable pinned publications. Store outcomes by series, layout, edition, table and use. Proposed tests belong under `tests/unit/cbr_catalog/`, `tests/unit/macrobanks/`, `tests/integration/space/cbr/`, `tests/integration/standard_routes/` and the existing SORS suites.

| Check | Request or fault | Required observation |
| --- | --- | --- |
| T01 | Compile catalogue and generate role lists | 20 + 11 + 9 series, no filename-only identity, exact role expansion, no duplicate address or ambiguous default |
| T02 | Repeat §3 mutations, mixed-case captions, literal tab characters in comparison inputs, BOM, missing separator inside a prefix and hidden duplicate | Display raw names safely. Known candidates recover only with required evidence. Collision blocks the affected role |
| T03 | Arbitrary new name with proven C07 heading, then a misleading known title with conflicting heading and a generic anonymous balance tab | Accept the qualified first case. Isolate both insufficient or conflicting cases |
| T04 | Reorder tabs, swap physical part numbers, duplicate a role, add notes and an unknown data sheet | Stable IDs, preserved new evidence, unchanged unaffected outputs. No false complete-workbook claim |
| T05 | C01 versus H03 fourth local key, H01 versus mortgages, duplicate numeric prefixes across families | Return the correct distinct indicators, population and rights scopes in both forward and reverse lookup |
| T06 | One overlapping period or duplicate territory path, merged headers, repeated annual blocks, leap day, split headings | Correct axes and source paths or a precise conflict. No last-value-wins |
| T07 | Blank, zero, dash, withheld, numeric text, cached and unresolved formula, nonfinite value, currency and percentage formats | Exact status and source token round-trip. No guessed zero, formula execution or double scaling |
| T08 | Rolling stock, monthly, cumulative, break in 2019, January reset, missing predecessor | Match §10.1 and preserve original dates and periods. Block ambiguous regimes |
| T09 | Starred districts and changed notes, overlapping areas, published abroad, incompatible geographical basis | Resolve only dated compatible membership. No double-counting or fallback to a similarly spelled territory |
| T10 | Run R01–R09 under a clean root and an offline root without originals | Only permitted positions written. Zero external reads in offline mode. R01 performs zero statistical parses |
| T11 | Ask for C01 ruble debt, arrears, ratio and two presentations together, plus F01 | One source transfer per fresh fixed book, one compatible physical decode per edition, independent progress and no intermediate reread |
| T12 | A request for overdue alone needs debt as a control | Only requested result exposed. Record the support read and control proof. Missing control limits the stated use |
| T13 | Slice plus full request, repeated request, incompatible checks, changed reference map | Reuse lawful supersets. Separate stricter validation. No evidence leak or false complete status |
| T14 | Revise one old column with no new month, then add a month, remove a tab, interrupt a commit or retry an intent | Exact revision diff and invalidation. One durable effect per intent. No mixed edition or silent downgrade |
| T15 | Earlier cut, unknown availability, pinned edition, later correction and same filename | Respect the pin and cut. Return an explicit availability gap where proof is absent |
| T16 | Deliver one CSV and a portable ZIP, verify in a fresh store, corrupt descriptor, data or parent evidence | Plain export is distinguishable. Verified transfer restores scope and lineage. Corruption blocks admission |
| T17 | Apply quantity, names, territory and date independently, then full alignment twice and with changed rules | Immutable native values, one effective conversion, same results for all consumers, approved block-specific proofs only |
| T18 | C16 contradictory stock/flow, H07 count as amount, H11 conflicting unit, F05/F06 inclusion boundary | No guessed definition. Unaffected source positions remain available |
| T19 | Currency rounding difference, incomplete triplet, excessive arrears and anomalous parent/child hierarchy | Signed residual for a complete compatible set, never replace published values, block invalid uses |
| T20 | APK 160 and LPK 50 fixture, four-input 40 fixture, issuance 174, missing A in one currency, denominator zero | Match §8 and local eligibility. Zero denominator gives an unavailable ratio. No fabricated zero |
| T21 | Save only APK, restart offline, request history, full replica and a second APK calculation on APK | Eligible history works. Replica reports missing native columns. Recalculation on a derived input is refused |
| T22 | One full issue and both Wiki layouts, followed by intake of the generated workbook under a renamed file | Verify the six or three data sheets and product metadata. A generated workbook never gains original status |
| T23 | Compare source, cold records and in-memory routes across all A/B products | Same qualified values, gaps and semantic scopes for all 64 product positions. Distinct transport receipts allowed |
| T24 | Remove one mandatory SORS role, supply a derived replacement, then provide the full verified set | Reject the substitutions. Restore the reference model outputs only from admitted parents |
| T25 | Distinguish household escrow from project finance. Recheck the two HTML controls and later transition fixtures | Correct population, footnotes, time basis, withheld evidence, reported amounts and territory scope |
| T26 | Oversize package, rejected sparse selection, cancellation, observer delay, one network failure and an unrelated successful ZIP | Bounded work, cleanup, retained independent results, accurate blocked branches, no observer on the critical computation path |
| T27 | Run an ordinary lending refresh with OBS20 and unrelated publications in the same directory | Zero materialization or harmonisation of unrelated workbooks. A specific inspection stays bounded |
| T28 | Replay the same bundle through notebook, local and scheduled-host policies using equivalent definitions and cuts | Identical statistical identities and qualifications. Only explicitly chosen durable outputs differ |

**Completion rule.** Demonstrate the smallest vertical path first, then the 55 native regional roles, the nine native industry roles, the nine derived APK roles and the 64 regional product positions. Keep four separate ledgers of evidence for declaration, observed physical layout, accepted native results and eligibility by downstream purpose. No file count substitutes for a numerical or semantic check.

## 14. External evidence

- **E1.** [Bank of Russia — loans and funds publication index](https://www.cbr.ru/statistics/bank_sector/sors/). Distinguishes dynamic tables, dated regional and activity cuts, and additional branches by location of the lending institution or its units.
- **E2.** [Bank of Russia — methodology for lending and funds attracted](https://www.cbr.ru/statistics/pdko/sors/summary_methodology/). Defines borrowers, outstanding and overdue debt, historical accumulation, monthly issuance, attraction geography, funding components and the household escrow exclusion date.
- **E3.** [Bank of Russia — housing and mortgage lending publications](https://www.cbr.ru/statistics/bank_sector/mortgage/). Separates market participation, mortgage lending and shared-construction reporting. Use the corresponding release for each population.
- **E4.** [Bank of Russia — mortgage methodology](https://www.cbr.ru/statistics/pdko/Mortgage/sum_meth_hl/). Defines arrears and rights treatment, geographical conventions and the different weights for average maturity and rate.
- **E5.** [Bank of Russia — project finance survey dated 1 October 2020](https://www.cbr.ru/analytics/finansirovanie-dolevogo-stroitelstva/2020-10-01/). The total row and notes 2–6 establish the earlier population and district-only rate in §10.3.
- **E6.** [Bank of Russia — project finance survey dated 1 December 2020](https://www.cbr.ru/analytics/finansirovanie-dolevogo-stroitelstva/2020-12-01/). The total row and notes 2–3 establish the open-account and active-contract basis used in the second control.
- **E7.** [Unicode property list](https://www.unicode.org/Public/UCD/latest/ucd/PropList.txt). The White_Space property includes the no-break, thin and narrow no-break spaces used in §3. Handling of zero-width characters is a separate application decision.
- **E8.** [Unicode Standard Annex 15 — normalization forms](https://www.unicode.org/reports/tr15/). Canonical normalization supplies an intermediate comparison form. Semantic equivalence of two sheet titles still requires domain evidence.
- **E9.** [Bank of Russia — shared-construction project financing index](https://www.cbr.ru/statistics/bank_sector/equity_const_financing/). Identifies the separate developer credit and project escrow survey population.
