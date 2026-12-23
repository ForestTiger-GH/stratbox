# Two Excel products from one set of statistical records — audit and staged delivery in Tabularium

**23 December 2026 · Engineering research and implementation plan · Stratbox, Tabularium, Rosstat, FNS, Bank of Russia, Ministry of Finance**

Start by proving that a clean process can read the saved statistical tables without the original workbooks or the catalogue of the process that wrote them. Then acquire the missing Bank of Russia publications. They account for **776,228 of 947,337 planned regional positions** at the reference cut. Rebuild the population tables from the 19 publications already retained. Preserve the FNS history and investigate two territorial definitions before filling the affected cells.

This study audits the implementation and the retained data, specifies one cascade containing two scenarios, and proposes three separate manual production stages. File observations and independent counts are distinguished below from code inspection and proposed behaviour. No production run, installation, data migration, workbook release or workflow change forms part of this study. Russian literals below specify the user interface or identify source evidence.

## Contents

1. Decisions and evidence — identify the blockers and the exact boundary of the audit.
2. Two scenarios and three stages — assign responsibilities and define the reusable inputs.
3. Regional coverage — reconstruct the plan for every worksheet family and frequency.
4. Records by source — qualify FNS, population, industrial production and bank statistics.
5. The national workbook — define the common row list, source priorities and period rules.
6. Excel presentation — specify coordinates, labels, links, colours and readback.
7. Physical storage — separate publication schedules from visible folder structure.
8. Running Stratbox in Tabularium — isolate runtime state and prove a clean checkout.
9. Manual production — define the three dispatches, handovers and recovery.
10. Acceptance and order of work — reconcile every cell and sequence implementation.
11. External evidence — locate the platform rules used in the operational design.

## 1. Decisions and evidence

### 1.1 What should move first

| Code | Finding at the reference cut | Consequence for delivery |
|---|---|---|
| A1 | A normal first open of the populated corpus as a Stratbox data space fails its root check. A successful managed open writes private state. | Give each run an empty temporary working root. Keep the corpus separate and transfer only declared files. |
| A2 | A regional period build can select originals, admit FNS archives, prepare missing materials and calculate series while building the product. | Add a strict records input contract. Make it work from a new checkout before scaling ingestion. |
| A3 | The three regional books plan 222 Bank of Russia data sheets. The retained banking tables describe offices. | Acquire the lending, funding and project finance sources. Office data cannot satisfy these requests. |
| A4 | Every retained regional population CSV has 37 columns. The current compact stock reader requires four. The underlying regional observations agree with their source cells. | Re-extract locally, split table roles, compare both representations and change the consumer and producer together. |
| A5 | Two FNS codes lack dated evidence of geographic inclusion. The industrial production releases revise 3,580 common values. | Preserve source rows, resolve territory and revision before rendering, and expose every unresolved position to the reviewer. |
| A6 | The registered regional scenario still binds the pilot. The period product uses a separate execution path. The national product is missing. | Promote the period implementation to the scenario contract, add one national scenario and compose both once. |
| A7 | The regional writer and its independent package checks assume internal links in column A only. | Introduce typed links per cell, change verification at the same time and keep external targets confined to the regional contents. |

### 1.2 What was checked

The comparison uses Stratbox commit `98cd47ca8456219986cf8a9a60f7fe12a982eaff` and the Tabularium corpus at `4ac4beb9284c2abb6e9e7a783a425b54735733df`. The planning date is 2026-12-23 in Moscow. The planning cut defines the observation calendar. Actual publication availability requires separate evidence. Stratbox source references below are relative to its Python package. The shorthand `periods` denotes `actions/products/regional_mart/periods`.

| Code | Method and extent | Limit of inference |
|---|---|---|
| E1 | Read the registered actions, period catalogue, date rules, selectors, geography, writers, validation, storage checks, tests and host conventions. Independently counted the planned positions. | Static analysis. The Python executor was unavailable. No claim of successful execution or measured runtime. |
| E2 | Parsed all 304 FNS CSVs and all 19 regional population CSVs. Checked the header and first row of each of the 19 municipal CSVs. | The municipal files total 540,349,864 bytes including headers. Full hierarchy and value reconciliation remains an acceptance task. FNS checks cover internal consistency. Upstream reconciliation remains open. |
| E3 | Followed retained population cell references into all 19 source publications, including legacy Excel members inside ZIP files. Compared the three components for stocks and annual means. | This verifies referenced cells. Detecting a source row omitted from both old output and evidence requires an independent extraction. |
| E4 | Read the industrial index workbook in each of two regional archives. Compared all relevant numeric source positions and mapped their 96 row labels against the reference panel. Inspected eight selected economic sections in each of 28 national workbooks and specific cells and notes. | The national inspection is a layout and value sample. It does not certify all indicators or all sheets of these publications. |
| E5 | Compared the authority data with the active regional profile and inspected the publication area. It contains guidance and no reference release of the four requested workbooks. | No existing end-to-end Excel output was available for readback. Counts of expected positions below are independent control totals for the first run. |

There are 49 relevant retained Rosstat originals, comprising 19 population releases, 28 national monthly publications and two regional archives. The statistical corpus includes 38 population, 125 SME and 179 legal-entity files. The 90 territorial and 79 bank-level office tables belong to another scope. The required lending, funding, project finance, industrial index, national short-term indicator and fiscal record sets are absent from this cut. An absent record set can coexist with a retained original.

## 2. Two scenarios and three stages

### 2.1 Where the current entry points lead

The two registered cascades are `cascade.sources.refresh` and `cascade.analysis.release`. The latter prepares individual member requests, binds a selected output port to `scenario.product.member` and calls preparation and publication scenarios. It cannot express the requested two-call product boundary by treating each workbook as a member. The seven registered scenarios include `scenario.kep2.render`, whose product is `rosstat.kep2.monthly`. A three-frequency national book needs a separate product.

The regional default `ru-macro` is a **regional profile**. In `actions/scenarios/regional_mart/recipe.py`, `build` validates pilot variants and uses pilot members. The production period path reaches `sdk/analytical/regional/run.py` through `sdk/space/execution/analytical.py` and uses `period_settings`, `prepare_period_edition` and `stage_period_edition`. Reuse that path's planning, matrix checks and three-book rendering. Move its product decisions behind the registered scenario. Keep any surviving pilot explicitly separate from the standard entry point.

### 2.2 Proposed call graph

| Code | Owner and proposed entry | Input | Output and boundary |
|---|---|---|---|
| C0 | Stratbox `cascade.marts.build` | One frozen records selection, as-of time, horizon, geography, row catalogues, domain definitions and publication policy | Exactly two scenario calls in the order below. Return both assessments and the complete named set of candidates. |
| C1 | `scenario.macro_mart.build` | National slice of C0 and the ordered row catalogue | One workbook with contents and three frequency projections. Return an independent row and cell assessment. |
| C2 | `scenario.regional_mart.build` | Regional slice of C0, the standard period profile and one territory panel | One coordinated regional edition with monthly, quarterly and annual workbooks plus assessments. Assemble once. |
| C3 | Tabularium publication step | Validated C0 result, expected corpus revision and previous accepted edition | Publish the four files together. This is a host write after the cascade, with no third scenario. |

C1 runs first. C2 reads the same frozen inputs directly. Neither product consumes the other's Excel output. If a candidate fails, retain diagnostics for both products where independent checks can continue. Publish no mixture of successful new and old files. Reuse each scenario independently for diagnosis. A full production run invokes each exactly once.

### 2.3 What each processing stage owns

| Code | Manual stage | Admitted inputs and work | Durable result |
|---|---|---|---|
| S1 | Acquire originals | Reviewed publication targets, existing checksums and a dated request plan. Download only missing or explicitly refreshed material. | Verified original bytes and identification of revisions. |
| S2 | Prepare records | Frozen originals, optional readable representations and existing authoritative direct records. Parse, validate source meaning, harmonise, calculate and check independently. | Self-contained source and derived statistical tables with reproducible identities. |
| S3 | Render wiki | The S2 records selection and static, pinned Stratbox definitions. No network acquisition, raw data access, or previous edition as a source. | C0 and its four verified Excel files. |

A readable is optional. Direct web-to-record routes such as the existing registers can supply previously saved records. A future network refresh for such a route belongs to an explicitly identified acquisition operation with its real output role. Do not fabricate an original or invoke a network parser inside S3. A Universe database is unnecessary for this delivery.

### 2.4 Why a records input contract is required

`sdk/analytical/regional/run.py::_intake` scans collections, calls preparation and can ensure population records. `sdk/analytical/regional/inputs.py` accepts several representations and can select another representation of the same source revision. `periods/inputs/economy_materials.py` can unpack the industrial table directly. The archive helper recognises only the two FNS tags `1-YUR` and `SME-REG`. Local preparation, rebuild mode and a saved snapshot each solve a narrower problem. None alone establishes that every selected observation came from portable records.

For S3, bind only declared record roles and fail on an attempted fallback. A selection must survive removing the original bytes, all previous private state and all network clients. Run the same check in another empty directory with the files in reverse order.

| Code | Portability requirement | Concrete implementation point |
|---|---|---|
| R1 | Identify each record by provider, series, issue, release channel, content digest, table role, dimensions, frequency, selected period range and source revision. Carry the transformation method, units and status semantics. | Recover deterministic fields from the domain specification, name and header. Keep any irreducible descriptors in a small, declared portable receipt associated with the records set. |
| R2 | Reopen a complete, verified group of tables. Reject mixed revisions, substitutions and partial groups passed as full coverage. | `shared/data/space/statistical_csv.py::encode_group` separates data, descriptor and identity. `sdk/space/acquisition/groups.py` checks profile and selection. Export enough to reconstruct those checks without a private catalogue. |
| R3 | Support typed records, compact population tables and existing wide FNS tables. | Reuse domain readers or a verified import into the temporary space. For `source-observations.v1` include the required source and method context and the escrow layout when applicable. Reject a CSV admitted on its suffix alone. |
| R4 | Keep native, harmonised and calculated observations distinguishable. Make computed values replayable. | Persist derived sets separately within `records`, with parent digests, formula or method, period support and quality status. Exclude them from native scans. Update the host's source-table convention explicitly before first publication. |
| R5 | Make loss of an input visible. | A missing declared digest or an undeclared revision fails selection. A recognised absent observation has a reason and a planned position. Never silently search a different layer. |

Tabularium currently assigns calculations and interpretations outside the source records layer. The proposed S2 scope requires a deliberate change to that rule. Preserve the literal tables and the existing direct captures as the native class. Introduce a separately named derived collection per owning domain under `records`. Declare the class, permitted uses and parent identity in the selection, and exclude this collection from publisher-observation discovery. This preserves the source meaning and lets S3 read every displayed number from a saved record. Do not mix derived values into a publisher CSV or publish calculated series before the host convention changes.

A practical first proof uses one FNS date, one compact population group, one rolling bank workbook, one dated industry workbook and one escrow issue. Write the records, destroy the working data space, reopen only the exported tables and verify equal observations, metadata and diagnostics. Extend this proof to the two Rosstat index releases and the national tables before S3.

## 3. Regional coverage at 23 December 2026

### 3.1 Independent denominator

The standard period calendar includes the 2019-12-31 comparison point before the main 2020 start. The last closed monthly, quarterly and annual dates are 2026-11-30, 2026-09-30 and 2025-12-31. This gives 84, 28 and 7 visible dates. A January observation supporting a December close retains its true source date. An early flow may need additional months of 2019 outside the visible axis.

The reconstruction follows `periods/catalog.py`, `periods/evidence.py` (`_period`, `_applicable`, `_scope_key` and `_counts`), the escrow comparability calendar and the FNS form epochs. The panel has 103 visible rows. Its first 96 contain one country, eight federal districts and 87 subject rows including alternative territorial definitions. For FNS and project finance, the two pairs of alternative definitions count as one position each where applicable. A reported value stays on its actual row. District rates use eight rows, population 87 and the SME register 85. Additional rows do not inflate coverage.

| Code | Workbook | Data sheets | With at least one due position | Sheets including contents | Bank of Russia | FNS | Rosstat | Planned positions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| M | Monthly | 92 | 92 | 93 | 548,328 | 108,146 | 16,161 | 672,635 |
| Q | Quarterly | 90 | 90 | 91 | 182,400 | 35,986 | 609 | 218,995 |
| Y | Annual | 91 | 88 | 92 | 45,500 | 8,926 | 1,281 | 55,707 |
| ALL | Three books | **273** | **270** | **276** | **776,228** | **153,058** | **18,051** | **947,337** |

The 93 distinct indicator definitions include 90 shared by all three books, two monthly indices and one annual index. The annual plan has three separate zero-denominator sheets within B08 and B12. Keep their place in the catalogue. The contents should say `Вне охвата`. Reporting 0% or 100% for them would be misleading.

### 3.2 Complete control matrix by family

Each frequency entry gives **eligible dates / planned positions**. Multiply the number of metrics by the planned territories and the eligible dates. A dash means the metric is absent from that frequency. Zero means the sheet exists with no comparable closed period. Codes here are audit references and stay out of Excel.

| Code | Family | Metrics | Territories | M dates / cells | Q dates / cells | Y dates / cells | Selection rule |
|---|---|---:|---:|---:|---:|---:|---|
| B01 | Corporate and individual entrepreneur credit | 9 | 96 | 84 / 72,576 | 28 / 24,192 | 7 / 6,048 | Debt, arrears, issuance × total, rubles, published FX group |
| B02 | Household credit | 9 | 96 | 84 / 72,576 | 28 / 24,192 | 7 / 6,048 | Same nine roles for all household lending |
| B03 | Agricultural sector credit | 9 | 96 | 84 / 72,576 | 28 / 24,192 | 7 / 6,048 | Nine derived roles from the reviewed economic activity set |
| B04 | Funding | 19 | 96 | 84 / 153,216 | 28 / 51,072 | 7 / 12,768 | Six triples plus ruble escrow accounts |
| B05 | Active project loan agreements | 2 | 94 | 74 / 13,912 | 24 / 4,512 | 6 / 1,128 | Number and amount from the November 2020 issue |
| B06 | Project finance debt | 1 | 94 | 26 / 2,444 | 8 / 752 | 2 / 188 | From the November 2024 issue |
| B07 | Escrow accounts | 1 | 94 | 68 / 6,392 | 23 / 2,162 | 6 / 564 | December 2020 to July 2026 issues inclusive |
| B08 | Escrow accounts with a balance | 1 | 94 | 11 / 1,034 | 3 / 282 | 0 / 0 | From the February 2026 issue |
| B09 | Escrow balances | 1 | 94 | 73 / 6,862 | 24 / 2,256 | 6 / 564 | From the December 2020 issue |
| B10 | Weighted district rate | 1 | 8 | 47 / 376 | 15 / 120 | 3 / 24 | From the February 2023 issue |
| B11 | Simple district rate | 1 | 8 | 34 / 272 | 12 / 96 | 3 / 24 | April 2020 to January 2023 issues inclusive |
| B12 | Released escrow accounts | 2 | 94 | 5 / 940 | 1 / 188 | 0 / 0 | Number and amount. Every input issue from August 2026 onwards |
| F01 | Legal entities active and liquidated in bankruptcy | 2 | 94 | 84 / 15,792 | 28 / 5,264 | 7 / 1,316 | Two separate form values at the boundary |
| F02 | Legal entities in bankruptcy | 1 | 94 | 71 / 6,674 | 23 / 2,162 | 5 / 470 | From the February 2021 issue |
| P01 | Permanent population | 1 | 87 | 7 / 609 | 7 / 609 | 7 / 609 | January stock at the preceding December close |
| I01 | Industrial production, monthly | 2 | 96 | 81 / 15,552 | — | — | Previous month and same month a year earlier |
| I02 | Industrial production, annual | 1 | 96 | — | — | 7 / 672 | January–December against the preceding January–December |
| B13 | SME credit | 9 | 96 | 84 / 72,576 | 28 / 24,192 | 7 / 6,048 | Nine roles for all SMEs |
| B14 | SME individual entrepreneur credit | 9 | 96 | 84 / 72,576 | 28 / 24,192 | 7 / 6,048 | Nine roles for this subset |
| F03 | SME register | 12 | 85 | 84 / 85,680 | 28 / 28,560 | 7 / 7,140 | Seven reported fields plus five calculated totals |

B04 covers client funds, organisation accounts, corporate deposits excluding entrepreneurs, entrepreneur funds, household funds with and without escrow, plus the single ruble escrow series. B13, B14 and F03 together give 30 SME sheets per book. Retain the agreed scope. A generic household debt workbook located in the publisher's mortgage section does not imply a mortgage-only indicator. Dedicated mortgage breakdowns and office network data are outside this profile.

### 3.3 What can and cannot explain the gaps

| Code | Conditional accounting for the reference plan | Monthly | Quarterly | Annual | Total |
|---|---|---:|---:|---:|---:|
| G1 | Banking inputs absent in the corpus | 548,328 | 182,400 | 45,500 | 776,228 |
| G2 | FNS slots requiring territorial evidence if all other admission checks pass | 2,494 | 830 | 206 | 3,530 |
| G3 | Population stock on 2026-01-01 absent | 87 | 87 | 87 | 261 |
| G4 | Remaining candidates from FNS and the retained Rosstat material after successful processing | 121,726 | 35,678 | 9,914 | 167,318 |

G1–G4 sum to the independent plan. G4 is an estimate of potential coverage. Actual workbook coverage awaits readback. It includes the industrial indices still inside archives, source population needing conversion and register totals requiring calculation. It assumes every remaining input is accepted and mapped correctly. Additional rejections reduce it. G1 alone represents 81.94% of planned positions.

Separate freshness from coverage. Industrial index eligibility stops at the last reviewed August 2026 issue. September through November can therefore be missing from the source programme even when every eligible industrial position is filled. Track the distance from the closed horizon to the last reviewed release, to the last acquired release and to the last accepted observation separately. Adding three reviewed complete months would add 576 monthly positions for the two indices. Recompute the plan when its calendar changes.

## 4. Records by source

### 4.1 FNS — preserve history and resolve two territorial definitions

The SME register covers 125 releases from 2016-08-01 to 2026-12-10 and 10,814 data rows. The legal-entity series covers 179 releases from 2012-01-01 to 2026-12-01 and 17,096 rows. Preserve the missing July 2015 release as a documented historical gap and the four-column June 2019 variant as its own layout. Keep the special 2016-08-01 SME file outside the normal tenth-day alignment. An unbounded archive scan that asks `boundary` to align this file can fail before reaching the intended window. Apply the requested calendar first.

| Code | Source window for this edition | Checks performed | Treatment in S2 |
|---|---|---|---|
| T1 | SME, 84 issues from 2019-12-10 through 2026-11-10, 7,332 rows | Total equals the sum of the six legal-form by size fields in every selected row. The same check holds across all 10,814 rows. | Keep the seven reported fields. Derive legal-entity and entrepreneur subtotals and three combined size classes. Require all operands. |
| T2 | Legal entities, 84 issues from 2020-01-01 through 2026-12-01, 8,000 rows | 84 national rows, 672 district rows and 7,244 coded rows. The 22,791 applicable totals equal commercial plus non-profit counts. | Use the three form totals. The in-bankruptcy measure starts at the 2021-02-01 release. Retain the form value of bankruptcy liquidations without summing it across dates. |
| T3 | Crosswalk of the selected SME rows | 6,972 matched core rows, 192 supplementary rows and 168 requiring territorial evidence. | Preserve source names and codes as text. Never create national or district totals by summing the register panel. |
| T4 | Crosswalk of the selected legal-entity rows | 7,644 matched core rows, 188 supplementary rows and 168 requiring territorial evidence. | Keep actual national and district totals. Reconcile identifiers jointly with role, source and issue date. |

The in-scope wide tables contain 51,324 SME measure tokens and 785,568 legal-entity measure tokens. All were unsigned integer strings. The independent check found no duplicate row key under the wide-reader identity rules or duplicate matched core row within one issue. For these historical layouts exercise the R4 SME and R2 legal-entity profiles in `domains/fns/methods/products/inputs.py`. R4 omits both legal-form subtotal columns. Compute them only for the verified omission. A protected blank or suppressed field in another profile stays protected.

These are independent checks of stored data and dictionary rules. The tenth of the month describes that month's SME snapshot. Use the tenth of the last month of a quarter and 10 December for a year. A legal-entity issue on the first describes the preceding close. For November 2026 use 10 November and 1 December respectively. Exclude 10 December 2026 while December is open. The legal mapping is reviewed through 2026-12-01. Extend it explicitly before consuming later layouts.

For codes `29` and `72`, `shared/reference/geography/_regional_match.py` requires evidence keyed by family, date and code. The reference resource contains no dated FNS perimeter entries in this cut. Confirm whether Arkhangelsk includes the Nenets Autonomous Okrug and whether Tyumen includes both autonomous okrugs. Recover the form instructions and separately published component rows. Use a total identity only where its definition and all components are documented. Record the evidence, its applicable dates and the selected row for each family. Code alone, a similar name, an adjacent row or a successful match in another family cannot establish the definition.

The exposure is `2 × 12 × (84 + 28 + 7) = 2,856` SME positions plus `2 × [2 × (84 + 28 + 7) + (71 + 23 + 5)] = 674` legal positions. Preserve a reason for each unresolved cell. The 336 source rows and 3,530 projected positions measure different things. Readback must preserve the 88 zero in-bankruptcy values and 186 zero liquidation values wherever their rows are eligible. A blanket FNS rebuild would leave the missing perimeter evidence unresolved.

### 4.2 Rosstat population — rebuild the representation from the retained publications

The retained releases are 13 bulletins for 2012–2024 and six operational issues for 2020–2025. Ten publications are ZIPs and nine are standalone XLSX files. They cover 1,646 regional stock rows and 609 annual mean rows. Using the old evidence coordinates, the check compared `(1,646 + 609) × 3 = 6,765` positions across all releases. **6,763 numeric values and two source blanks matched, with no mismatches.** For stocks, 1,644 complete triples satisfy total equals urban plus rural. In the 2022 and 2023 operational St Petersburg rows the rural component is blank. The two bulletin rows have numeric zero. Preserve this distinction in the CSV, the status evidence and Excel.

All 435 overlapping stock totals for 2020–2024 match between the two channels. Four component pairs differ. Besides the two St Petersburg cases, urban population differs in Kaliningrad in 2020 (786,313 bulletin, 786,325 operational) and North Ossetia–Alania in 2023 (430,138 and 430,141). Never merge the components of two releases. Prefer an eligible bulletin as a whole. Use an operational table when the bulletin is absent. Stop on unresolved same-channel revision conflicts or an unsupported preferred layout. An explicit historical pin must reproduce the selected release.

| Code | Compact statistical role | Required columns | Filename grammar and migration check |
|---|---|---|---|
| POP1 | Regional stock | `region,total,urban,rural` | `YYYY-01-01_POPULATION.csv`. Append `-OP` before the extension for operational releases. Expect 19 tables and 1,646 stock rows. |
| POP2 | Mean population | `region,total,urban,rural` | `YYYY_POPULATION-AVG.csv`. Use the observation year preceding the bulletin. Expect seven tables, 2017–2023, with 609 rows. |
| POP3 | Municipalities | `region,municipality,total,urban,rural` | `YYYY-01-01_POPULATION-MUN.csv` with optional final `-OP`. Review hierarchy, parentage and repeated labels. |
| POP4 | Localities | `region,locality,total,urban,rural` | `YYYY-01-01_POPULATION-LOC.csv` with optional final `-OP`. Emit only an applicable nonempty role. |

Keep these four roles together in the flat population collection for records. The legacy 19 regional and 19 municipal tables have 37 and 34 fields respectively. The new shape requires semantic splitting. Simple column deletion would lose means, release context and hierarchy.

1. Copy the old selection into a disposable comparison area. Pin source digests, member names, sheets, row and column coordinates, source status, territory and channel before extraction. Preserve the original committed data until the candidate passes.
2. Replace the host adapter's obsolete `operation.rosstat.population.extract` request and assumed pair of output ports. Invoke `operation.records.extract_group` with the reviewed target, material and parameters `format` and `issue_id`. Read the returned `tables` by role and the corresponding `metadata` entries. The host's current check for unequal existing bytes is a conflict guard. Implement an explicit migration path for verified replacements.
3. Rebuild all 19 issues using `domains/rosstat/common/population`. Use the current compact reader to reopen every written member. Compare old evidence to compact observations plus the retained lineage. Check exact dates, channel, qualified regional labels, component blanks, hierarchy, row counts, source hashes and every diagnostic. Keep issue identities unique when normalising visually similar Latin and Cyrillic letters in filenames.
4. Exercise `tests/integration/space/test_population_corpus.py` with `STRATBOX_POPULATION_FIXTURES` actually populated. Its per-release expectations sum to 442,067 non-empty totals in the hierarchy checks. This fixture target counts hierarchy observations. Measure compact municipal row counts independently. Account for known fractional persons, component discrepancies and repeated territorial roles distinctly. A skipped corpus test is incomplete evidence.
5. For the regional product select 2020–2024 bulletins and the 2025 operational stock. Six January stocks support the December 2019–2024 closes, or 522 of 609 planned positions in **each** frequency. For example Adygea should show 500,591 at the 2023 close and 500,731 at the 2024 close. No forward fill over the other eleven months. Keep annual averages separate.
6. The 2025 close requires the 2026-01-01 stock. The corpus and reviewed `LAYOUTS` lack that issue. Search for the appropriate publication in S1, verify its structure and add its fixture before admission. Until then retain 87 explicit gaps per book. A 2025 bulletin, if located, can improve the 2024 close but cannot supply the 2025 close.

Compare and replace only the accepted population roles in one migration commit. Preserve the old revision as the rollback point. Existing releases need no repeat download for the format change.

### 4.3 Rosstat industrial production — keep revisions independently addressable

Both the June and August 2026 releases contain the industrial production index workbook with three distinct comparison bases. For each of its six sheet instances, rows 5–100 mapped to 96 distinct planned panel rows using the source-specific and generic aliases. Preserve the leading space in the first sheet selector until the interpreter explicitly normalises it. The reviewed interpreter accepts these two editions.

| Code | Comparison basis | Numeric positions in August at product dates | Common with June | Changed numeric values | Example for Russia, June release → August release |
|---|---|---:|---:|---:|---|
| I1 | Month against the same month of the prior year | 7,776 | 7,584 | 1,752 | January 2020, `AX5`, 101.6 → 101.8 |
| I2 | January–December against the prior January–December | 672 | 672 | 100 | 2020, `BI5`, 97.9 → 97.3 |
| I3 | Month against the preceding month | 7,776 | 7,584 | 1,728 | January 2020, `AX5`, 83.0 → 85.3 |
| IT | All selected index positions | **16,224** | **15,840** | **3,580** | 384 additional monthly positions cover July and August. |

The comparison used raw numeric cells for the 81 eligible month ends from December 2019 through August 2026 and seven December cumulative observations. It excludes other year-to-date observations from the annual count. These figures control extraction. S3 still needs an independent readback test.

In S2, preserve the two releases separately, including comparison basis, actual interval, territory, source coordinate and publication identity. Select the latest qualified edition allowed by the pin and log revisions. Preserve explicit missing statuses in the selected edition. Do not repair them from an older issue without an approved rule. `periods/evidence.py::put` already distinguishes later releases from conflicting observations. Resolve the selection deterministically before projection so that reversing discovery order changes no result. Prove a June-only replay retains the earlier values. Never derive a quarterly industrial index by averaging monthly percentages or reading a March cumulative as a universal quarter.

### 4.4 Bank of Russia — the largest missing input

The regional credit and funding catalogue has 64 metrics, followed in scope by ten project finance metrics. The control plan below follows `domains/cbr/common/workbooks.py`, `sdk/analytical/regional/prepare.py::_issues` and `domains/cbr/common/escrow.py`. Counts are requested carriers or table roles. Actual publication availability, download success, file size and historical depth require a live inventory.

| Code | Product requirement | Candidate source units | Extraction and controls |
|---|---|---:|---|
| K1 | Corporate, SME and SME entrepreneur lending, C01–C06 | 6 rolling | Three groups of six stock and three issuance roles, 27 in total. Check the real earliest and latest periods in each. |
| K2 | Household lending, H01–H02 | 2 rolling | Six debt and overdue roles plus three issuance roles. Check the scope in the workbook heading. |
| K3 | Funding, F01–F07 | 7 rolling | Six currency triples and one ruble-only table, 19 roles. Preserve the distinction between escrow in deposits and the project finance survey. |
| K4 | C07, `debt_0105a` | 84 dated | January 2020 to December 2026. Six native tables per issue. Retain the six qualified sector results separately. |
| K5 | C08, `issuance_0104a` | 95 dated | February 2019 to December 2026. Three native and three derived tables per issue. Include the support months for the opening quarter and year. |
| K6 | Project finance and escrow | 84 survey slots | January 2020 to December 2026. Use the actual survey dates 2020-02-03 and 2020-03-02 for the two exceptional slots. Validate basis and comparability before admitting any fact. |

The acquisition estimate is `15 + 84 + 95 + 84 = 278` candidate units. Under full availability, K1–K5 imply `55 + 84 × 6 + 95 × 3 = 844` native table roles and up to 789 derived sector roles across issues. K6 has its own format and is excluded from these table counts. A workbook containing a complete time series needs one fetch for the chosen revision. A dated source needs one selected release per required slot. Deduplicate identical requests shared with the national product.

Validate the two industry families against the domain's agricultural sector calculation, including included activities, coefficients, period, geographic perimeter, source status and completeness. Never substitute a raw industry line for a qualified agricultural sector result. Preserve the publisher's FX grouping as published, without assigning a specific currency. Verify the amount unit before comparison. Use the same edition for all siblings of a table group.

The two district rates have distinct definitions and validity windows. Account counts with a balance overlap the previous count series for several months in 2026. Keep them separate. Off-calendar releases can retain evidence without qualifying as first-day balances. For released accounts and amounts, retain older cumulative observations with their original basis. Only a comparable preceding-month observation can feed the monthly series. Require every month of a quarterly or annual flow. Never treat a cumulative value with unknown start as one month.

The existing worksheet parity test in `tests/integration/space/test_regional_worksheet_parity.py` supplies a valuable one-date control. It expects 17 lending and funding workbooks, 73 retained entries and 64 selected outputs after reopening. Run the publisher case with `STRATBOX_CBR_REGIONAL_CASES` populated. Add the separate escrow family, full time coverage, missing and revised siblings, changed units and a second run from portable files. A one-date success leaves the historical depth question open.

### 4.5 Reusable calculations end before presentation

`periods/derived.py` currently computes lower-frequency results inside the regional matrix. The register product can derive five SME totals, and the industry adapter accepts several native representations. Move reusable calculations to S2 and make their declared outputs selectable like other records. Preserve the existing rules as independent checks in S3.

| Code | Observation type | Projection rule and rejection case |
|---|---|---|
| V1 | Point-in-time balance, debt or register | Select the qualified boundary. Preserve the native observation date. A missing boundary stays blank. |
| V2 | Monthly flow | Sum three or twelve comparable, non-overlapping complete months for a derived result. Missing operands produce an incomplete result with an operand list. |
| V3 | Published quarter, year, rate or index | Prefer a qualified original-frequency value. Apply the exact interval and comparison basis. Never sum rates or combine percentage bases. |
| V4 | Change of scale | Harmonise exactly once under a domain rule. For example, 1,500 million rubles equals 1.5 billion rubles. Store scale and conversion evidence. |
| V5 | Calculated observation | Store the input keys and digests, method, period, scope and status. A pre-existing but stale child of a revised parent is ineligible. |

For a pure end-of-period selection, a direct reference to the source record is sufficient. A new numerical series requires its own records. Product-only grouping, ordering, axis selection, formatting and navigation stay in the product.

## 5. The national workbook

### 5.1 One ordered catalogue, three independent applicability masks

The first national catalogue needs a row-level decision. The following scope is proposed for qualification. It starts with the eleven topics in `domains/rosstat/common/kep2.py` and identifies separate extensions. Treat it as a way to test and expand the full national product. The 31 candidate measures below require qualification individually. The wider national catalogue remains open.

Compile the catalogue once from reviewed domain members. Each entry has a stable key, group rank, within-group rank, Russian public label, Russian unit, Russian publisher, geographic definition, quantity kind, scale, comparison basis, admitted source bindings by frequency and a rule for choosing releases. Store that definition with the processing procedure. Pin its digest for the whole edition. Build the union of approved rows first. Apply date and frequency eligibility to the cells only. A missing frequency cannot remove, reorder or rename a row.

| Code | Proposed Russian group | Fixed rows on all three sheets | Ordered member families |
|---|---|---|---|
| N1 | `Производство и инвестиции` | 3 heading, 4–10 indicators | 4–6 fixed capital investment, 7–9 construction work, 10 agricultural production index against a year earlier |
| N2 | `Транспорт` | 11 heading, 12–14 indicators | 12–14 freight turnover |
| N3 | `Торговля и услуги` | 15 heading, 16–33 indicators | 16–18 retail, 19–21 food including the defined associated categories, 22–24 non-food goods, 25–27 catering, 28–30 wholesale, 31–33 paid household services |
| N4 | `Труд и доходы` | 34 heading, 35–37 indicators | 35–37 nominal accrued monthly wages of employees of organisations |

For each three-row family the proposed order is the level, the index relative to the same period a year earlier, then the index relative to the previous period. Use separate, fully authored Russian labels for every measure, including price basis where meaningful. For instance `Оборот розничной торговли` and `Индекс физического объёма оборота розничной торговли к соответствующему периоду предыдущего года` have different meanings and units. Do not expose a bare topic as the name of three distinct statistics. The agriculture member is a single year-on-year index. The starting size is `10 × 3 + 1 = 31` plus four section headings. This is a proposed layout fixture. Before admitting the full set, qualify each binding and publish any uncovered candidates in the audit. An unimplemented parser is a blocker for an in-scope member.

### 5.2 Evidence from the 28 national releases

The retained short-term indicator workbooks span 2024-05 to 2026-08. A publication month differs from the history inside that publication. Build S2 records at native frequency with release lineage. Select one approved observation per national key, interval, frequency, basis and unit, applying the cut to release availability as well as economic time. Keep revisions available for replay. A release carrying some historical values does not establish a uniform last date for every row.

| Code | Direct observation | Required control |
|---|---|---|
| N5 | In the August 2026 workbook, investment section `1.6`, `A95` explains quarterly observation from 2016. Monthly investment levels for 2019–2025 are absent in the inspected layouts. `C32` and `D32` contain 6,634.6 and 9,586 for the first two quarters of 2026. | Keep the monthly row, leave the structurally unavailable cells blank and show the actual quarterly values. Never divide by three. |
| N6 | Retail `1.12`, `C32` is 15,347.8 billion rubles. The displayed monthly values `G32:I32` add to 4,912.1 + 4,844.4 + 5,591.4 = 15,347.9. | Prefer the published quarter. A diagnostic may recognise rounding. Never overwrite the source or silently count a rounding residual as data loss. |
| N7 | Wages `4.2`, `C34` is 106,979 rubles. The three monthly values are 103,612, 103,900 and 112,654. The same issue carries wages through July and retail through August. | Use the published wage statistic. A simple mean would be 106,722. Keep the last available period per series. |
| N8 | Construction `1.7 A3` includes `(в фактических ценах соответствующих лет)`. Paid services `1.13 A3` includes `(по данным оперативной отчетности)`. The headings recur across the 28 releases. Retail comparison rows `A33` and `A63` include `(в сопоставимых ценах)` in the August example. | The current exact title-plus-unit and marker comparisons can reject these qualified literals. Review allowed variants, bind their economic qualifiers, test every release and reject unknown variants. Avoid broad substring matching. |
| N9 | The GDP cell `1.1 B35` contains the string `214 2617)`. The first header in column B of `1.14` is January, while `3.5` uses a year. | Preserve source text and footnote evidence. Require verified section-specific parses. Blind digit stripping or a universal column rule can generate plausible but false numbers. |

`domains/rosstat/methods/interpretation/kep2.py` already distinguishes B for annual, C–F for quarterly and G–R for monthly in its reviewed layout. Validate year, quarter and month headings before using it. Test section boundaries, parent and child headings, ambiguous duplicate years, nominal versus real wages, suppressed tokens, percent formats, uncached formulas and unsupported editions. A domain-held layout review is required for every additional pattern. The dedicated monthly renderer cannot serve as the source for this book.

### 5.3 Expansion by economic meaning

| Code | Next group | Candidate source and condition of entry |
|---|---|---|
| N10 | `Выпуск и цены` | National accounts, industrial production and consumer prices from reviewed Rosstat tables. Distinguish current prices, volume indices, previous period and prior December. Qualify specific national observations, including the national row in the regional industrial table if its definition is identical. |
| N11 | `Государственные финансы` | Ministry of Finance federal Annex 3, consolidated Annex 8 and subject-budget Annex 6, each with monthly, quarterly and annual assets. Start with revenue, expenditure and balance, with the budget perimeter in each label. Check the actual period basis and balance sign. |
| N12 | `Кредит и сбережения` | Reuse qualified national totals for lending, overdue debt and funds from the same Bank of Russia records when their definitions match. Keep the comparison basis and published currency group explicit. |
| N13 | `Предпринимательство и население` | Use documented national register and demographic totals only. Subject rows with overlapping perimeters cannot establish a national total. |

Freeze the actual release scope before assessing coverage. The reference calendar can start at the same December 2019 comparison as the regional books for a first joint run. Retain longer published history in records independently. Earlier limits on general KEP and SEP expansion require a focused change of scope for the selected national measures and the three regional industrial comparisons. No unrelated Rosstat catalogue expansion is necessary.

## 6. Excel presentation

### 6.1 Four deliverables, one navigation rule

| Code | Workbook | First tab | Remaining tabs |
|---|---|---|---|
| X1 | `Макроэкономическая_витрина.xlsx` | `Содержание` | `Месячные`, `Квартальные`, `Годовые` in that order |
| X2 | `Региональная_витрина_месячная.xlsx` | `Содержание` | 92 indicators in the reference profile |
| X3 | `Региональная_витрина_квартальная.xlsx` | `Содержание` | 90 indicators |
| X4 | `Региональная_витрина_годовая.xlsx` | `Содержание` | 91 indicators |

Open every book on its visible contents tab. Every other sheet has the literal `ГЛАВНАЯ` in a separate, unmerged A1 with a solid bright yellow fill, dark bold underlined text and a real internal link to `'Содержание'!A1`. The reference package has **280 worksheets, 276 return links and 273 regional report links**. A contents heading or separator is not an indicator row. No technical or hidden diagnostic tabs.

### 6.2 National layout

1. On the contents tab, place each group and indicator in catalogue order. Provide three internal jumps per indicator to the same row number on the three data tabs. Use frequency names in Russian. Where a frequency is inapplicable, retain the jump and the fixed row.
2. On each frequency tab, A1 is the return link. Place the Russian period title to its right. Row 2 has A `Показатель`, B `Ведомство`, C `Единица измерения` and real Excel dates from D onward. Freeze at D3. Use short period formats that distinguish months, quarters and years. Retain the actual period end under the display format.
3. Render the same ordered row keys, Russian titles, group positions, units and plain publisher names across all three tabs. Column B contains values such as `Росстат`, `Банк России`, `ФНС России` and `Минфин России`. It never contains a URL, a hyperlink or a form identifier.
4. Keep unavailable cells blank, with a reason outside the user workbook. Remove internal IDs, acquisition paths, build labels, hashes, formula codes, transliterated placeholders and debug text. Require the freeze, label and row comparisons to pass even if the entire monthly investment row is blank.

### 6.3 Regional layout

1. Contents columns A–F are `Показатель`, `Единица измерения`, `Ведомство`, `Отчёт`, `Заполнено / план` and `Пропуски`. A links to the data sheet. C is plain text. D is an external link labelled `Открыть отчёт`. Keep the coverage summary and any user-facing limitations here. Use section bars for topic groups. Every indicator row, including a zero-denominator row, needs a publisher and a report destination.
2. On a data sheet A1 is the yellow return link. B1 contains the full domain-authored Russian indicator name. A2 reads `Единица измерения` and B2 holds the unit. A3 reads `Территория`. Dates begin at B3 and data at B4. Freeze at B4. Retain the common territory order, distinguish the country and districts visually and keep territorial IDs in the audit only.
3. Give B1 sufficient width and height for the longest qualified title, wrapping across an appropriate horizontal span without merging A1. Remove repeated source, book interval, filled count, separate last date, snapshot, profile and technical codes from the detail area. Do not generate alternative display titles inside the renderer.
4. Keep Russian short sheet names unique under case-insensitive comparison and within Excel's name constraints. Require a reviewed short name from the domain if needed. Avoid arbitrary clipping that can make different currency groups or periods look identical.

### 6.4 Domain-owned metadata

`periods/catalog.py` currently composes many labels, units and source strings locally. Replace those strings with a binding to the exact domain member and its applicable variant. A member must resolve a long and short Russian title, unit and scale, publisher and public report destination. The product owns ordering, grouping, layout and the selected period. It may choose the domain's monthly, quarterly or annual wording for a flow. It may not assemble statistical meaning by concatenating technical names.

| Code | Domain evidence and gap | Required change |
|---|---|---|
| L1 | `domains/cbr/common/indicators.py` can append a workbook stem and a table role. Some native money fields are in millions while the common definition is in billions. | Supply human labels per dimension combination. Bind the unit to the value actually selected. Check both raw and converted examples. |
| L2 | `domains/cbr/common/escrow_indicators.py` defines two common concepts. The regional programme needs ten measures with different windows. | Cover the remaining source members explicitly with Russian titles and units, including both rate definitions and period-specific flows. A display title does not confer comparability. |
| L3 | FNS distinguishes reported, calculated and restricted measures. The bankruptcy liquidation member permits a source display with unknown accumulation interval. | Use the domain wording, e.g. `Юридические лица, ликвидированные вследствие банкротства`. Retain its restricted status. Distinguish published SME totals from totals calculated in the wide-file adapter. |
| L4 | Rosstat has population terminology, two release channels and three industrial comparison bases. | Bind stock, mean and index basis independently. Distinguish a source release identifier from the agency name. |

For a derived indicator with a single underlying publisher, show that publisher. For a genuinely multi-source series require an explicit list of publishing agencies and a reviewed report destination. A missing Russian name, unit, publisher or required link is a catalogue error caught before rendering.

### 6.5 Report destinations and link verification

Resolve the report from the source definition. A topical landing page is sufficient. A stable publisher workbook link is useful when that is the only specific destination in a fixed series. The following are verified configuration bindings, without a claim about live HTTP availability.

| Code | Regional family | Configured locator to resolve |
|---|---|---|
| U1 | Lending, activity splits and funding | Bank of Russia `SORS_INDEX` where applicable or the individual series' fixed report URL, such as the organisation account workbook in the Borrowings collection |
| U2 | Housing project finance | Bank of Russia `ESCROW_INDEX` for the construction finance section |
| U3 | Legal entities and SME register | FNS `LEGAL_INDEX` for the statistical forms and `SME_INDEX` for register statistics. Avoid service endpoints returning raw JSON. |
| U4 | Population | Rosstat `POPULATION_PUBLICATION.landing_url` for a mixed bulletin history. Retain the operational locator with the corresponding evidence. Use the operational page for an operational-only selection. |
| U5 | Industrial production | Rosstat `REGIONS.landing_url` for the regional socioeconomic release |

Use the domain catalogue as the only source of destinations. Validate the scheme, publisher and section in S1, following approved redirects in a separate availability check. S3 verifies the pinned targets offline. Never replace an unresolved destination with an arbitrary homepage.

The existing `_Row.link`, `_write` and `_verify_sheet` in `periods/workbooks.py` assume a single internal link in A. `inspect_layout` checks a strict set of ZIP parts and the current pane checks require A8 or C9. Changing the colour or the strings alone will fail readback. Add typed links keyed by cell, allow the regional contents worksheet relationship part, resolve each external relationship to the exact planned HTTPS destination and reject extras. Permit multiple cells to share a reviewed target. Keep the ban on external workbook references, formulas, data connections, macros, unexpected parts and links from data cells. Update the publication readback, pane assertions, home name and positional tests together.

### 6.6 Proposed visual standard

| Code | Use | Colour |
|---|---|---|
| C01 | Title and country bands, white text | `#104D42` deep sea green |
| C02 | Main table header and active section, white text | `#087454` |
| C03 | Districts and secondary sections, dark green text | `#CFECE0` |
| C04 | Alternating data row and plain row | `#F2FAF6` and `#FFFFFF` |
| C05 | Internal links and public report links | `#075940` underlined |
| C06 | A1 on all data sheets | `#FFEA00` with `#143A2D` text |

Use the same style definitions for both products. Replace navy and purple section bands with the green hierarchy. Use explicit coverage text alongside colour. Test the longest titles, narrow screens, frozen panes, print width, value precision and the difference between blank and zero. Read the actual style and fill referenced by each A1 cell after writing.

## 7. Physical storage for originals and readables

### 7.1 One routing decision shared across hosts

Interpret the common domain directory as the publishing authority below the country and authority hierarchy. Apply this proposal to `originals` and `readables` for Stratbox-managed publications. Keep the logical collection, asset, release, revision and partition in the identity even when the visible path becomes shallower. This change does not flatten `records`, corporate disclosures or unrelated manual material.

| Code | Publication behaviour | Proposed visible rule under either layer | Examples |
|---|---|---|---|
| D1 | Single document or rolling history replaced at the same publisher location | One portable filename directly under the domain | Bank of Russia lending and funding workbooks. A frequency inside a table has no effect on folder depth. |
| D2 | Several rolling workbooks for different reporting frequencies | Each directly under the domain, with distinct meaningful filenames | Federal, consolidated and subject-budget tables with frequency in the filename |
| D3 | Independent dated issues of one source family | One child for the dated family. Put the date in the filename. No extra year, month, day, issue or archive-member levels. | `debt-0105a`, `issuance-0104a` and `project-finance` under the Bank of Russia domain |
| D4 | Repeated Rosstat releases and parallel channels | Retain a single dated-series child per family | `short-term-indicators`, `socioeconomic-regions` and the shared `population-municipalities` collection for both channels |
| D5 | A readable and its companion, or several readable members of one archive | Same folder decision as the parent. Distinguish members with stable filenames. | Use the source date, series, table and part only where needed to disambiguate. Never restore an archive's directory tree. |
| D6 | Direct record capture | Preserve the authorised direct route and its own naming rules | Register tables and office observations do not require empty source directories. |

The decisive question is whether each date identifies a different publication that must remain separately retrievable. An extraction timestamp, a date in a file's display name, a spreadsheet full of dates or a monthly refresh cadence alone does not qualify. A correction keeps the issue key and gets a new revision digest. Keep prior material retrievable by its corpus revision. Do not retain renamed duplicates just to record download times.

### 7.2 Why this needs a shared implementation

`shared/data/space/refs.py::FileRef.relative_path` projects the first four prefix components, including the collection, into visible paths. An original uses one filename. `sdk/space/layout/naming.py::readable_names` can add a year. A simple change to the filename formatter cannot remove the fourth component consistently. Changing the logical prefix globally would also change records discovery and identity.

1. Add an explicit visible storage mode to the domain route, using the existing partition and publication specification to propose defaults. Review ambiguous cases including captures, multi-asset families and annexes. Validate the rule for every registered source, including those outside the first acquisition selection.
2. Use one pure path resolver in original and readable publication, incoming discovery, material adoption, lookup, offline reopening, projection repair and export. Keep the full logical identity for selection. Scanner and writer must agree in both directions. Avoid a special Tabularium rename after the SDK writes.
3. Produce an old-to-new manifest with owner, identity, size and digest before any move. Check Unicode normalisation, case folding, Windows portability, reserved names, same-basename assets, companions, conflicting channels, traversal, redirects and symlinks. Reject collision of distinct identities even when a new release happens to have identical bytes. Resolve names in the domain.
4. For dated families already at the required depth, leave files in place. Move only verified owned material, preserving exact source bytes. Update source lookup and references using stable identities. Run a second plan expecting no change. Obsolete paths are removed only in a verified migration commit with a complete rollback map.

## 8. Running Stratbox in Tabularium without leaving runtime files

### 8.1 Static compatibility verdict

**Opening the populated corpus in place is unsuitable.** `sdk/space/session.py` passes `originals` and `regional-archive` as the eligible pre-staged input directories. In `core/storage/space/store.py` a fresh ordinary local root with no `.stratbox/space.json` must be empty or contain only accepted source directories. The corpus root and the populated data directory fail this check. With `create=False` the marker is mandatory. The host's own layout validator requires its populated data roles and documentation. Creating a marker manually or excluding a few files in Git would not resolve the contract mismatch.

The old population adapter also states Python 3.10+ and targets an earlier operation. The audited Stratbox package declares Python 3.11 or newer. In the legacy adapter, a role is read directly from the invocation result. The current operation returns the roles inside a table map. The changes in section 4.2 are required even if imports work. Other host scripts operating on direct files are independent of this managed-open check.

| Code | Trigger | State to keep outside both checkouts |
|---|---|---|
| H1 | Successful managed creation or open | `.stratbox/space.json`, `space.lock`, `catalog.sqlite3` and any database journals, private objects and transactions |
| H2 | Installation of data routes, commits and pins | `_registry/routes`, catalogue receipts and snapshots. Preserve the host's public index area as it was. |
| H3 | Regional execution and delivery | Geography dictionary material, staging area, temporary matrix database, run metadata, private edition evidence and recovery state as applicable |
| H4 | Python and host tools | Bytecode, caches, virtual environments, extracted archives, logs, transfer fragments and temporary workbooks |

H1–H4 describe possible writes on the relevant paths. An early rejected open does not imply they all appeared. Offline mode controls network use. It does not make a managed session read-only. The corpus ignore rules cover Python bytecode and do not provide isolation.

### 8.2 Proposed execution arrangement

Use a pinned public Stratbox source checkout outside the corpus and a separate, newly allocated directory for each run. GitHub exposes a job-specific temporary directory through `runner.temp` [GH2]. Place the managed space, working files, cache and candidate outputs below separate temporary children. An ordinary local execution uses the same arrangement under an operating-system temporary directory. Reuse shared library functions for interpretation. The host owns input selection, filesystem checks, publication and exit status.

| Code | Boundary | Required enforcement |
|---|---|---|
| H5 | Python | Select a supported interpreter, initially 3.12. Import from the pinned source tree and verify the resolved module and package resources. Disable bytecode writes with `-B` or `PYTHONDONTWRITEBYTECODE`. Avoid installing Stratbox into the checkout. |
| H6 | Dependencies | Check only the required feature groups before changing data. HTTP for S1, openpyxl and XlsxWriter as needed, legacy XLS support including xlrd and olefile, dataframe dependencies for relevant readers and a working RAR reader for retained RAR cases. No vendored dependency bundle. |
| H7 | Input | Snapshot the expected corpus revision and approved input digests. Copy the necessary inputs into the temporary area or expose read-only streams. Avoid writable hard links. In S3 give the product only the records selection and static reference definitions. |
| H8 | Working data | Initialise a fresh space before importing anything beyond the accepted input roots. Register portable records through a supported adapter. Reuse the bounded detached-reader path in `sdk/space/acquisition/compact.py` where it can verify a whole requested table. A pending detached match still needs verification. |
| H9 | Temporary writes | Set process-local scratch, user-home and cache locations outside the checkout for the processing subprocess. Point the Excel writer and archive extraction there. Close all sessions and file handles before hash comparison and cleanup. |
| H10 | Export | Validate regular files, real parents, MIME signatures, extensions, sizes, digests and their stage-specific destinations. Copy only the expected release members. Never copy a complete managed root, runtime registry or staging tree. |

### 8.3 How to prove the absence of litter

1. Validate the corpus layout. Inventory both working trees outside Git internals, including ignored and untracked paths, empty directories, file modes, symlinks and content hashes. Record the initial staged and working differences. Refuse an unexpected publication baseline.
2. Exercise import only, ordinary open on a **disposable replica** of the populated tree, managed temporary open, each stage in preview, cancellation, a failed workbook, a failed transfer and a repeat run. Check the exact rejection or success as appropriate. Record filesystem creation events during execution as well as a post-run comparison so that transient writes cannot escape the test.
3. Before export require zero unexpected writes. In preview require both trees unchanged. In a write run require the difference to equal the frozen export plan exactly. Check Git status including ignored paths as a second view. A clean Git diff alone misses empty directories and ignored files.
4. Deliberately plant a stale record, wrong source digest, same-name collision, redirect, missing descriptor, orphan workbook and unexpected cache in a temporary test copy. Every case must fail before publication, leaving unrelated host files intact.
5. Remove only the new temporary working directory after handles close. Repeat from a new checkout and compare the selected records, workbook contents and normalised release digests. A runtime test is still required to turn this design into an operational guarantee.

## 9. Three manually initiated production stages in Tabularium

### 9.1 Dispatch and handover

Use three separate workflows in the public data host. Each has only `workflow_dispatch`. Place their definitions on the default branch for manual operation [GH1]. No schedules, automatic downstream runs, push triggers or polling. A published result from one stage is an input to a later manual decision. Keep unrelated existing jobs unchanged. Do local tests and development outside Actions.

| Code | Proposed visible action | Common inputs plus specific choices | Success report |
|---|---|---|---|
| W1 | Acquire statistical originals | Selected providers, supported collections, missing-only or explicit refresh, issue bounds and maximum planned bytes | Expected, unchanged, acquired, revised, missing, refused and unsupported releases. Approved paths, digests and resulting input revision for W2. |
| W2 | Prepare statistical records | Exact W1 input revision, included direct-record revision, approved table roles and optional explicit population migration | Counts by record family, selection identity, parent digests, unknown layouts, disagreements and resulting records revision for W3. |
| W3 | Build economic workbooks | Exact records revision, common as-of date, closed horizon, national catalogue, regional profile and publication policy | Two scenario outcomes, four workbook digests, coverage by sheet, reasons, source freshness and accepted edition or withheld publication. |

All three accept a full Stratbox commit, an expected data commit, a bounded scope, an as-of date in Moscow and a preview or write mode. Pin supporting actions and dependency versions in the operational definition. Use reviewed enumerations and bounded dates. Validate any text inputs before use. Default to preview for the rollout. A write run repeats the same checks against the same selection. An unchanged preview or an idempotent write can hand over the existing commit. Do not rely on a previous runner's disk, cache or temporary artefacts for the next stage.

The processing job can read the corpus and the pinned public library. The publication step alone needs permission to write approved data. Validate the public host and expected default branch before allowing a write. A private target is excluded. Keep the runner's credentials outside the processing tree and out of logs. Publish only public materials eligible under the host's data rules. If a carrier cannot be stored publicly, record the reason and stop the dependent route.

### 9.2 First production sequence

1. **W1.** Inventory the two product catalogues together. Preserve verified existing Rosstat bytes. Request the rolling bank inputs first, then the dated activity and project finance history with support dates. Check for additional population and industrial releases. Include fiscal sources only for the selected national scope. The SDK's initial network policy covers the Bank of Russia. Use registered providers and an explicit source allowlist when requesting other publishers. Log blocked requests separately from a confirmed missing publication.
2. **W2.** Start a fresh offline process at the accepted revision. Read the direct FNS captures from the same pin. Qualify or re-extract source tables. Follow the population migration gate and resolve industrial revisions. Create comparable amounts and the authorised derived tables. Compare required versus admitted inputs before writing. Run the independent cold read with originals absent. Changes to one revision invalidate its children only.
3. **W3.** Start another fresh offline process from the verified records revision. Recompute the expected axes independently of the records found. Run the national scenario and then the regional scenario. Reopen all four candidates, reconcile both directions and decide once for the release. Preserve the last accepted edition on any failure.

Long backfills may be split into explicit W1 or W2 batches by family and date range. Each batch reports its remaining work. Require a complete reconciled input manifest across those batches before W3. No batch can trigger the next one.

### 9.3 Prevent unrelated writes and recover from failure

Use one shared write-concurrency group for these three stages with cancellation of an active writer disabled. The host already has separate office and publication-monitor jobs, including FNS activity. A push-based office validation also watches the shared corpus path helper and the records policy document. Check those existing filters when planning the later policy change. Their locks are independent. Compare the current remote head to the expected base just before publishing. If it changed, retain the preview, inspect the changed inputs and replan against the new head. Use a normal fast-forward update. Never force-push or overwrite a concurrent change.

Stage explicit approved files only. Reconcile the staged diff against the plan, including renames and deletions. Prohibit blanket staging and empty commits. Check compressed and expanded sizes, temporary free space and persistent Git growth before acquisition. Ordinary GitHub storage blocks files larger than 100 MiB [GH3]. The current regional workbook reader also caps compressed books at 96 MiB and expanded content at 512 MiB. Apply the stricter relevant limit. Do not silently split an original, remove checks or change storage mechanisms.

Publish the four files under one product, scope and edition following the host's wiki convention. A proposed product name is `economic-marts` with scope `ru`. Include a short release note with source commit, table references, method and dictionary identities, publication date, assumptions, coverage limitations, the expected four filenames and their digests. Preserve the detailed exception report with the execution evidence and a reproducible way to regenerate it. Keep raw logs, SQLite catalogues, execution journals and temporary indexes out of the public tree.

Treat missing technical inputs, corrupted releases, inconsistent calculations, unapproved labels and failed readback as hard errors. Retain provisional books only in a clearly separated review area. The existing regional option defaults to permitting partial output. Set the cascade's release policy explicitly. A qualified partial edition needs an explicit decision, named limitations and a separate identity. It must not replace the full edition. A correction produces a separately identifiable release. Revert an erroneous publication by a targeted corrective commit while preserving approved source history.

## 10. Acceptance and order of work

### 10.1 Account for every position and every eligible source row

The primary test is whether a reviewer can trace an empty or populated cell back to the exact decision that produced it. Construct the expected plan from the product catalogue, reference geography, eligibility and closed calendar before inspecting available values. Persist an independent audit outside the visible workbook. Use the same process for the national rows with the country as the sole geography.

| Code | Evidence per workbook, indicator and period | Check |
|---|---|---|
| Q1 | Planned metric, period, frequency, territory or eligible perimeter group, expected sheet and address | Every eligible position exists once in the plan. A zero-denominator sheet remains in the catalogue. |
| Q2 | Expected publication, chosen issue and revision, table, record digest, source coordinates, native amount and status | Every selected value has a record. Where the source is missing, retain the requested identity and failed stage. |
| Q3 | Normalised territory, definition, unit, scale, method, selected value, operands and rejection reason | A held value has a precise reason. Recompute derived results independently and protect source blanks and suppressed operands. |
| Q4 | Expected Excel address, actual value and cell type, actual unit and date, display and link checks | Reopen the XLSX from bytes and compare to the selected record, independently of the writer's row generator. Confirm blank versus zero and numeric versus protected text. |
| Q5 | Reverse disposition of each eligible input | Every admitted record contributes, supports a calculation, is superseded, is supplementary or has a documented exclusion. Detect records silently dropped by filters. |
| Q6 | Summary for each sheet, whole product and release | Cross-check the contents against the independent counts. Compare to the previous accepted edition for regressions without using old values as inputs. |

Retain an exception table keyed by book, sheet, metric, territory, period and address. Include stage, reason, source key, selected revision, expected and actual states, and a concise investigation hint. Stream the full comparison and persist the exception set plus control totals. This avoids adding nearly a million technical rows to Excel. Expose a count of completed and remaining units at acquisition, extraction, calculation, rendering and verification.

| Code | Example of a blank or discrepancy | Interpretation and next action |
|---|---|---|
| Z1 | Monthly investment or an annual survey flow before a full comparable year | Outside defined frequency or date coverage. Keep the row, exclude the position from the denominator. |
| Z2 | December 2025 population | Eligible, next January source absent and layout unreviewed. Seek the issue and qualify the form. |
| Z3 | Bank workbook requested but absent | Identify missing release, denied access, transport failure, bad bytes or unsupported layout separately. Retry only the appropriate stage. |
| Z4 | Population file with 37 columns passed to the compact reader | Wrong record contract. Rebuild and reopen the correct role. |
| Z5 | FNS code 29 or 72 with a numeric source value | Unresolved territorial inclusion. Preserve the source and leave the destination pending. |
| Z6 | Withheld entry, true source blank, unparsed token or valid zero | Distinct statuses. Never impute zero. A valid zero must be numeric and visible. |
| Z7 | Missing month of issuance, incomplete sector set or mixed parent revisions | Incomplete derived record. List the missing or stale operands. |
| Z8 | Record selected and mapped but linked to the wrong period, missing in XML or changed in scale | A projection defect blocks the release. Retain the source key, sheet, address and value difference. |
| Z9 | Later source revises a historical cell | Track both revisions. Check the chosen pin and distinguish an intended revision from input loss. |

Assign one primary disposition to each expected position. Keep additional causes as evidence. Count a position once even when both permissible territorial definitions are printed. Either perimeter can satisfy a collapsed slot, only on its own row. Preserve the checks already expressed in `periods/qualification.py`.

- `required = satisfied + missing`
- `observed + calculated = satisfied + supplementary`
- `missing = sum of mutually exclusive primary gap counts`
- `published numeric cells without eligible records = 0`
- `unexplained gaps, dropped eligible facts and incorrect readbacks = 0`

A documented source limitation is different from a transfer error. An exception explanation never changes a missing position into a satisfied position. Exclude an out-of-scope cell only by a reviewed rule defined before reading the records.

### 10.2 Concrete readback cases for the proposed layout

These addresses assume the proposed regional header in rows 1–3, the unchanged 103-row territory order, ascending closed dates and the reference horizon. The expected values come from the inspected inputs. Recompute the addresses from the independent plan if a layout changes.

| Code | Worksheet and address | Expected result and trace |
|---|---|---|
| EX1 | Monthly SME register total, `CG23` | Moscow, 2026-11-30. The 2026-11-10 issue reports 906,817. The same row and column of the two derived subtotal sheets must contain 391,273 legal entities and 515,544 entrepreneurs. |
| EX2 | Monthly SME register total, `CG27` and `CG29` | The source reports 35,329 for code 29. Hold both alternatives until its perimeter is evidenced. Once resolved, put the number on one qualified row and count one slot. |
| EX3 | Monthly legal-entity totals, `CG4` | Russia, 2026-11-30, from 2026-12-01. The corresponding three sheets show 3,032,391 non-ceased entities, 34,476 in proceedings and 280,441 as the liquidation form value. |
| EX4 | Annual population, `F38`, `G38`, `H38` | Adygea. At the reference cut these are 500,591 for 2023, 500,731 for 2024 and blank for 2025 with the missing 2026 issue recorded. |
| EX5 | Monthly industrial year-on-year index, `C4` | Russia, January 2020. A June pin gives 101.6 and an August pin gives 101.8, in percent. Check both the numeric magnitude and number format. |
| EX6 | National retail level, quarterly `AC16` | With the shared December 2019 opening and proposed row order, 2026 Q1 is the 26th quarterly column. The August release gives 15,347.8 billion rubles. |
| EX7 | National investment, row 4 | The Russian indicator name, agency and unit are identical across the three data tabs. The 2026 Q1 and Q2 cells show 6,634.6 and 9,586. Monthly cells in that interval are blank. |

### 10.3 Implementation sequence and exit tests

| Code | Change and owner | Exit evidence required before the next dependency |
|---|---|---|
| STEP0 | Stratbox and host. Freeze the reference plan and define the records boundary, neutral path resolver and temporary execution arrangement. | A populated replica rejects an ordinary first open as predicted. A disposable managed run, failed preview and repeated cold read leave both checkouts unchanged. |
| STEP1 | Stratbox. Complete route symmetry and the portable readers. Host. Implement the thin W1 adapter and manifest checks. | Flat rolling and one-child dated layouts round-trip. Duplicate names, changed content and unrelated files fail safely. Missing-only acquisition can repeat without a diff. |
| STEP2 | Stratbox and host. Qualify compact population migration, both FNS layouts and the two regional industrial editions. | All source comparisons in section 4 reproduced, full municipal bodies reconciled, direct records preserved, territorial exceptions explicit and revised indices replayable. |
| STEP3 | Stratbox. Qualify bank history, funding, escrow and the national candidates. Host. Complete W2 and its scoped derived-record convention. | Complete input-to-record lineage. The supporting 2019 months, late survey dates, native quarters, known revisions, scaling and missing operands pass. A second process can reopen everything without originals. |
| STEP4 | Stratbox domains and products. Complete Russian metadata, national row plan, shared presentation and regional verification. | Three identical national row sequences, all 273 regional detail sheets accounted for, all 276 yellow return links and 273 regional destinations verified at this cut. |
| STEP5 | Stratbox actions and SDK. Register both standard scenarios and the exact two-call cascade. Host. Complete W3. | Both independent builds and the combined build agree. An induced failure in either candidate leaves the previous public edition untouched. |
| STEP6 | Host. Perform the first authorised production cycle manually, in W1, W2, W3 order. | Three explicit handovers with the recorded pins, four accepted files together, coverage and freshness evidence, clean filesystem comparison and an unchanged repeat run. |

Engineering work can start with the retained material while bank acquisition is being prepared. The first operational run still begins with the explicit originals inventory. Do not spend the first production cycle troubleshooting missing inputs in a presentation workbook. A release is ready when the records alone can reproduce what the reader sees and explain every planned absence.

## 11. External evidence

| Code | Platform rule applied above | Official reference |
|---|---|---|
| GH1 | A manual workflow uses `workflow_dispatch` and must be present on the default branch. | [GitHub Docs — Manually running a workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) |
| GH2 | The runner context exposes a temporary directory for the job. The design also performs explicit cleanup. | [GitHub Docs — Runner context](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#runner-context) |
| GH3 | GitHub blocks files larger than 100 MiB in ordinary Git repositories. The acquisition plan must check sizes in advance. | [GitHub Docs — About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) |
