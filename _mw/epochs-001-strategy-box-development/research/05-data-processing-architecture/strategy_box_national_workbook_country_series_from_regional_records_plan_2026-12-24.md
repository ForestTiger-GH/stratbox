# Bringing the Russia totals from regional statistics into the national workbook

**24 December 2026 · Engineering research and implementation plan · Russia · Monthly, quarterly and annual statistics · Observations through November 2026**

**Recommendation. Add 78 series to the existing 40, giving 118 indicators in 14 sections.** The three regional books already contain 8,521 numeric values for Russia that are absent from the national workbook. Reuse those exact country observations, keep the current national series and put the 18 SME lending indicators last. The proposed national book would hold 12,838 values. The regional workbooks, their statistical methods and their user interface stay unchanged.

The measurements below describe the published books and the records that produced them. Row positions, software changes and acceptance tests describe a proposal. No new estimate, aggregation across territories, data acquisition or workbook release forms part of this study. Quoted Russian strings identify workbook labels and source evidence.

## Contents

1. **The missing national series** — explains the selection defect and quantifies the result by frequency.
2. **Which values qualify** — separates published figures, existing derivations, auxiliary observations and empty country rows.
3. **The proposed workbook** — fixes the group order, captions, coordinates and navigation across four tabs.
4. **Data contracts and implementation** — describes how the two scenarios can share country observations without changing the regional product.
5. **Coverage and audit** — separates real gaps from inapplicable positions and preserves evidence for each number.
6. **Delivery and acceptance** — sequences the work, sets regression tests and defines a safe manual release.
7. **Indicator register** — maps all 93 regional identifiers to a proposed national row or a reason for exclusion.
8. **Verification scope** — records how to reproduce the measurements and where the evidence ends.

## 1. The missing national series

### 1.1 The records already reach the cascade

The national and regional projections use the same selection of 488 CSV tables. The current national catalogue admits 31 Rosstat short-term indicators and nine Ministry of Finance indicators when budget records are present. The national projection processes those two routes and skips the other regional targets. The regional projection uses the complementary routes and resolves the source-specific geography, publication dates, units and period rules. Sharing a snapshot proves input identity. It does not share the observations produced by the second scenario.

Consequently, changing acquisition, parsing the originals again or adding CSV paths to the selection would leave the missing national rows unresolved. The change belongs in the national projection and the exchange of verified results inside the existing publication cascade.

### 1.2 What the country row actually contains

The audit matched each worksheet to its domain definition and each date to its calendar. The country identity is `sb-ru:ru@source-declared`. In the reference books its label is `РОССИЙСКАЯ ФЕДЕРАЦИЯ` in B7. Every comparison uses the country, indicator, frequency and observation date together.

| Code | Regional data tabs | Tabs with a numeric Russia row | Tabs with an empty Russia row | Numeric Russia cells | Existing national cells | Proposed national cells |
|---|---:|---:|---:|---:|---:|---:|
| M · month | 92 | 77 | 15 | 6,042 | 3,018 | 9,060 |
| Q · quarter | 90 | 75 | 15 | 1,979 | 1,089 | 3,068 |
| Y · year | 91 | 73 | 18 | 500 | 210 | 710 |
| All frequencies | 273 | 225 | 48 | **8,521** | **4,317** | **12,838** |

There are **93 distinct regional metric IDs**. Of these, **78 have a numeric country value in at least one frequency**. Count a recurring ID once even if it is printed on three different sheets with different names. Monthly selection alone would lose the annual industrial index. Requiring data at all three frequencies would reduce the set to 72 indicators, dropping all three industrial indices and three project finance measures with no completed annual observation.

| Code | Publisher of additional series | Distinct indicators | M | Q | Y | Total values |
|---|---|---:|---:|---:|---:|---:|
| CBR | Bank of Russia | 72 | 5,641 | 1,900 | 474 | 8,015 |
| FNS | Federal Tax Service | 3 | 239 | 79 | 19 | 337 |
| ROS | Rosstat | 3 | 162 | 0 | 7 | 169 |
| Total | All three publishers | **78** | **6,042** | **1,979** | **500** | **8,521** |

### 1.3 No existing national row should be displaced

The 40 national and 78 admitted regional IDs are disjoint. The current national catalogue has no matching indicator title in any of the three regional plans. A review of subject, measure, counterparties, units and period bases also found no national equivalent to replace. For example, agricultural production measures output, while agricultural lending measures credit. Ministry of Finance consolidated regional budget totals are already national fiscal series. They do not represent bank lending to territories.

Use one explicit identity for each economic concept. If a later national source supplies an equivalent concept, resolve its perimeter, period basis, scale and revision priority before joining it. Flag a collision for review. A similar caption or an equal number on a single date gives insufficient evidence for merging series.

## 2. Which values qualify

### 2.1 Preserve existing results without calculating new totals

Use a simple test. If a person can select a numeric cell on the Russia row of the corresponding regional sheet, that value should be present in the national book on the same date and at the same frequency. A zero qualifies. An empty cell remains empty. The implementation uses the resolved observations behind the books. Reading the published XLSX files is an independent acceptance test only.

| Code | Status in the regional observation ledger | M | Q | Y | Total | Treatment |
|---|---|---:|---:|---:|---:|---|
| OBS | `observed` | 5,295 | 1,389 | 353 | 7,037 | Carry the value, source and time basis. This includes observed closing balances at quarter and year ends. |
| CAL | `calculated` | 747 | 590 | 147 | 1,484 | Carry the existing result and its derivation status. Keep its input references. |
| ZERO | `structural_zero` | 0 | 0 | 0 | 0 | Admit only an explicit numeric zero qualified by the regional rules. Never infer one from a blank. |

The distinction is material. A rule limited to `observed` would transfer 69 series and 7,037 values. It would drop every agricultural lending series, several quarterly and annual disbursements and two quarterly escrow figures already visible for Russia. Such a restriction would leave 1,484 discrepancies. The recommended interpretation of “no additional calculations” is to reuse finished results and prohibit any new economic derivation in the national path.

| Code | Existing calculation that explains the 1,484 cells | Cells |
|---|---|---:|
| APK | Nine agricultural lending series. Their monthly industry calculations supply 747 cells, the existing closing balances supply 210 quarterly and annual cells, and the existing period disbursements supply 105. | 1,062 |
| FLOW | Four other borrower groups, three currency views each. Existing quarterly and annual disbursements. | 420 |
| ESC | One completed quarter of escrow account releases, in number and amount. | 2 |

The national stage must never sum regions or districts, subtract one stock from another, derive a new share, average rates, derive a quarter from months, extrapolate a month or carry the latest stock forward. The same restriction applies when only one country date is missing. A row can qualify for inclusion while some of its cells remain empty.

### 2.2 The 15 exclusions reflect three different situations

| Code | IDs | Evidence at the reference cut | Decision |
|---|---:|---|---|
| SME-REGISTER | 12 | All 84 retained SME register extracts contain territorial records. Across 7,332 rows there is no explicit Russia total. All 36 corresponding country rows are empty. | Leave the register out. SME credit remains in scope. Never add regional counts or reconstruct totals from size bands. |
| POP | 1 | Six compact population tables for 1 January 2020 through 2025 contain 522 territorial rows. The national row is empty in all three books. The source includes overlapping territorial definitions. | Leave population out. A separate qualified country figure would be needed. |
| PF-RATES | 2 | Both project finance rate sheets are defined for federal districts. The regional extraction explicitly restricts percentage rows to that level. All six country rows are empty. | Exclude both district measures. Do not treat any district rate, blended average or aggregate of districts as Russia. |

**A separate opportunity for the owner.** The 83 escrow record tables include 46 reported weighted rate entries on rows marked `rf_total`, dated 1 February 2023 through 1 November 2026. The last is 10.01%. The earlier simple-rate field is blank on 34 comparable total rows. The source column and the current domain definition describe a district rate. A national value in the raw table merits a separate review of the publisher's definition, population and reporting date. Its absence from the regional Russia row excludes it from this transfer. If qualified later, give it a national definition and its own evidence. The 46 entries are outside every proposed count below.

### 2.3 Preserve the economic meaning of each family

| Code | Required treatment |
|---|---|
| LEND | Keep corporate and individual entrepreneur borrowers, households, agriculture, SMEs and the SME individual entrepreneur subset separate. Within each family keep debt, overdue debt and issuance distinct. Total, rouble and foreign currency plus precious metal views already exist. Never manufacture one from the others. |
| FUNDS | Keep customer funds, organisation accounts, corporate deposits excluding individual entrepreneurs, entrepreneur funds and both household definitions. Household funds with and without escrow are separate source series. A household loan series in the current catalogue covers the domain-defined household perimeter. Do not rename it as mortgage lending based on its storage location. |
| ESCROW | The rouble escrow series from bank funding statistics and the project finance escrow balance have distinct source definitions. For 31 October 2026 the national cells should retain **7,683.535** and **7,782.48211316815** billion roubles respectively. Neither overwrites the other. |
| PF | Keep total accounts separate from accounts with a balance. Both exist in the first half of 2026. The former ends in June. Published release flows first refer to July 2026, with a completed third quarter. Older cumulative releases have an unspecified origin. Do not recast them as monthly flows or subtract them. |
| LEGAL | Retain the three published legal entity series. The bankruptcy proceedings series starts in January 2021. Liquidations following bankruptcy carry `published_unspecified_accumulation`. Use the existing closing value and avoid presenting it as new liquidations during the month, quarter or year. |
| IPP | Separate the monthly index against the preceding month, the monthly index against the corresponding month a year earlier, and the annual January–December comparison. There is no quarterly industrial production series in this release. Annual data come from the existing annual projection only. |
| SME | Both lending blocks are Bank of Russia data. The individual entrepreneur block is a subset of the SME block. Their 2,124 existing cells belong at the bottom. The separate FNS legal entity statistics cover all legal entities and stay outside the SME section. |

## 3. The proposed workbook

### 3.1 One row map for the contents and three frequency tabs

Use this order in `Оглавление`, `Месячные`, `Квартальные` and `Годовые`. The physical positions below are a checked example for the current inputs. Build them from the ordered catalogue for each release. The first six rows retain their current functions. Each section consumes one green heading row.

| Code | Proposed Russian section | Heading row | Indicator rows | Retained | Added | Total |
|---|---|---:|---:|---:|---:|---:|
| G01 | Производство и инвестиции | 7 | 8–17 | 7 | 3 | 10 |
| G02 | Транспорт | 18 | 19–21 | 3 | 0 | 3 |
| G03 | Торговля и услуги | 22 | 23–40 | 18 | 0 | 18 |
| G04 | Труд и доходы | 41 | 42–44 | 3 | 0 | 3 |
| G05 | Государственные финансы | 45 | 46–54 | 9 | 0 | 9 |
| G06 | Юридические лица и банкротства | 55 | 56–58 | 0 | 3 | 3 |
| G07 | Кредитование ЮЛ и ИП | 59 | 60–68 | 0 | 9 | 9 |
| G08 | Кредитование физических лиц | 69 | 70–78 | 0 | 9 | 9 |
| G09 | Кредитование АПК | 79 | 80–88 | 0 | 9 | 9 |
| G10 | Средства клиентов · всего, организации и ИП | 89 | 90–101 | 0 | 12 | 12 |
| G11 | Средства физических лиц и счета эскроу | 102 | 103–109 | 0 | 7 | 7 |
| G12 | Проектное финансирование | 110 | 111–118 | 0 | 8 | 8 |
| G13 | МСП · кредитование | 119 | 120–128 | 0 | 9 | 9 |
| G14 | МСП · в том числе ИП | 129 | 130–138 | 0 | 9 | 9 |
| Total | 14 sections | | | **40** | **78** | **118** |

Retain the existing relative order of the 40 national indicators. Place the industrial indices immediately after agriculture. Existing rows 8–14 stay put. Existing rows 15–51, including their headings, move down three positions. Any external formula keyed to those old addresses needs review. Rebuild all internal targets from the same plan. The last row is 138 in this example. Do not hard-code that value.

The division between G10 and G11 makes the 19 funding lines easier to scan. The first row in G10 is for all customers and includes households. The grouping conveys reading order only. It creates no subtotals. Keep SME sections as a terminal block through an explicit sort key using the domain SME flag. A future admitted SME register section belongs within that terminal block. Ordinary entrepreneurship and individual entrepreneur deposits remain outside unless the domain identifies them specifically as SME.

### 3.2 Use one period-neutral Russian caption per economic concept

**Seventeen series have frequency-specific regional captions.** Fifteen are loan disbursements and two are escrow release flows. The union catalogue defaults to monthly wording for these families. Reusing the first title everywhere would label a quarterly amount as a monthly one.

Add a domain-owned national display form for these 17 IDs. Use one fixed caption in all four tabs. The existing regional caption and short sheet name for each frequency remain unchanged. Bind the other 61 added labels directly to their domain definitions. The workbook renderer should never translate a key, splice a regional sheet name or replace words using text patterns.

| Code | Example of the proposed domain-owned national wording | Treatment |
|---|---|---|
| LABEL-1 | `Кредиты физическим лицам · выдано за период · в рублях` | The selected data tab specifies the period. Apply the same domain template to all five borrower groups and three currency definitions. |
| LABEL-2 | `Проектное финансирование · раскрытые счета за период` | A count in units. |
| LABEL-3 | `Проектное финансирование · перечислено с раскрытых счетов за период` | A monetary flow in billion roubles. |
| LABEL-4 | `Индекс промышленного производства · месяц к предыдущему месяцу` | Keep the precise comparison basis even on tabs that have no values for it. |

Explain stock and flow timing in the national header. The existing blanket description of a period can mislead readers once balances are added. Keep row 2 empty, the title in row 3 and the Ministry of Finance cumulative qualification in row 5 when relevant. In row 4 use a short caption such as `Потоки и остатки` and a frequency-specific phrase such as `За квартал и на конец квартала`. Retain the meaning of the published liquidation counter. Check the wording in the actual merged width at the fixed font size.

### 3.3 Preserve the established workbook behaviour

| Code | Acceptance condition |
|---|---|
| NAV | Contents first, collapsed green sections, data tabs expanded. Preserve the three links at the top and the per-indicator links to column B of the correct row even when a frequency has no value. |
| TOP | Data tabs keep hidden A, the yellow B1 link and matching rectangle labelled `В ОГЛАВЛЕНИЕ`, row 1 at 36 pt, rows 2–6 at 18 pt and ordinary data rows at 16.5 pt. Freeze at E7. Keep fixed fonts, single-line labels and no automatic shrinking. |
| COLUMNS | B holds the indicator, C the publisher without a link, D the unit, E onward the dates from row 6. Preserve 84 monthly, 28 quarterly and 7 annual closing dates for the audited horizon. |
| DATES | Each frequency link shows the latest numeric observation for that indicator or `Нет данных`. Column E on the contents takes the maximum of the three valid dates. Sheet-level last dates use their own populated cells. Numeric zero is valid. |
| UNITS | The additions comprise 68 monetary series in billion roubles, seven counts and three percentage indices. Preserve the existing national wage in roubles, physical quantities and fiscal units. The display format shows zero decimals for absolute values and one for percentages. Keep the underlying precision. |

## 4. Data contracts and implementation

### 4.1 Keep the regional product unchanged and reuse its resolved evidence

The current graph calls `scenario.macro_mart.build` first. Its `proof` carries the input identity into `scenario.regional_mart.build`. The macro renderer has already closed the workbook before any regional observations exist. Appending names to the national catalogue would therefore create empty rows. Running the full regional assembly twice would duplicate source decoding, temporary storage and revision resolution.

**Recommended paired execution.** Keep the same two public products and the same two scenarios. Inside `cascade.marts.build`, evaluate the unchanged regional scenario first and pass its in-memory evidence to the national scenario. This reverses the internal scenario order. The public result still presents the national book first. The regional command already accepts a missing upstream `proof` and validates its own records. Transfer the identity check to the receiving national command and keep the final SDK check.

| Code | Step in the proposed graph | Data and invariant |
|---|---|---|
| P1 | Pin the same selected records once. | Verify digests, schemas, permitted issues, availability date, geographic registry and horizon. Keep `records` as the only external data input. |
| P2 | Run the existing regional projection once. | Reuse its resolved observations, gap ledger, source map and snapshot ID from the same execution. The regional writer, dates, sheet order, catalogue, totals and audit contract stay intact. |
| P3 | Select the country within the national command. | Bind the `snapshot`, `audit` and `evidence` fields of the regional output through the graph. Use field projections on the output port. Access the two compressed ledgers by key inside the reader. Do not pass an XLSX to the statistical projection. |
| P4 | Render the expanded national book once. | Join its native facts to the country series by reviewed identity and date. Freeze one row map, render all four national tabs, verify them and emit national diagnostics. |
| P5 | Release both results together. | Check that both refer to the same selection and that the observed regional-to-national correspondence is exact. Preserve the existing four-workbook publication boundary. |

The source for P3 is produced during the run. There is no dependency on GitHub Actions artifact retention, a prior checkout of `wiki`, Excel formulas, file naming conventions or an external data service. A paired run must fail if the required evidence is absent or mismatched. It must not quietly emit the former 40-row scope. The controller should permit the paired input only as a result of a successful upstream projection. Do not add a public option for injecting arbitrary country observations.

### 4.2 Keep standalone execution equivalent

| Code | Call | Expected behaviour |
|---|---|---|
| BOTH | `build_marts(records, scenario="both")` | One regional assembly, unchanged regional output, one enriched national output. Preserve the response keys `macro` and `regional`. |
| MACRO | `build_marts(records, scenario="macro")` | With regional targets selected, use the existing `_sources`, `Matrix` and `assemble` route once in temporary storage. Stream the same resolved facts to the same country selector, without writing or opening regional workbooks. Use the same input qualification and gap rules. The result must equal the macro part of BOTH. |
| NATIVE | A valid national selection without any regional target | Keep the current native-only path, including the conditional fiscal catalogue. Do not require a regional file or a territorial observation merely to render the existing national product. |
| REG | `build_marts(records, scenario="regional")` | Keep the existing behaviour and output. No macro dependency or new regional option. |

For the standalone macro path, reuse the established regional assembly and its export semantics, including the current gap function. Do not introduce a second implementation of financial calculations or territorial matching. A valid regional-only selection with country values can supply a national book containing just the admitted country rows. In that case omit native families for which no source was selected and evaluate the empty-output guard **after** admission. Keep failures for an invalid selected source or a completely empty national result. Treat this boundary as an explicit test, since the current native projection rejects empty national input before a join is possible.

### 4.3 Separate selection identity from the visible row plan

The current `snapshot.validate` hashes the declared national and regional catalogues together with the selected records and geography. Both the SDK and the action handlers validate this identity before rendering. Row admission depends on actual observations. Requiring a finished workbook to know the snapshot identity would create a cycle.

1. Keep a deterministic, pre-render description of the native catalogue and the country policy. Include the group keys, ordering, identity mapping, shared Russian captions, publisher, units, permissible frequencies and rules in its fingerprint. No source parsing or observation scan belongs in `catalogue(tables)`.
2. Build the actual layout once the country observations are available. For the native route preserve the established applicability rules. For additions, take the union of IDs with at least one valid numeric country fact on a displayed axis. Make that union common to all four tabs. Derive the ordering from the reviewed policy, never from input or dictionary arrival order.
3. Save the selected IDs, rejected or inapplicable IDs with reasons, section keys, row numbers, titles, supported roles and a layout digest in the national audit. A changed policy can give the same input CSVs a different snapshot ID. Compare the underlying input identities and horizon when reproducing this study.
4. Bind every country fact to a declared domain metric. An unknown numeric country series must be reported before publication so a missing mapping cannot silently drop a new source. A source outage must be distinguished from an intentionally narrower selection. Compare the admitted set with the preceding comparable release and explain every disappearance.

### 4.4 Project the country by identity, role, date and unit

| Code | Field or rule | Required check |
|---|---|---|
| K1 | Country | Resolve exactly one country row by `geo_id=sb-ru:ru`, `kind=country` and `perimeter_id=source-declared`. Match its full `row_id`. Never infer the country by the first nonempty row, text substring, geography alias or district grouping. |
| K2 | Identity | Match `metric_id` against `sheets_for(profile, role)`. Preserve source family, scope, currency, measure, comparison basis, native unit and scales. Order and short tab name are presentation only. |
| K3 | Cell key | Use `(metric_id, row_id, frequency, period_end)` inside a verified snapshot. Check the original interval, reporting basis and source coordinates. Reject duplicates after revision resolution, even if they would occupy the same formatted cell. |
| K4 | Dates | Use the resolved closing date. Do not shift it again from the original publication date. Map only dates from the selected role's axis. The first visible date is 31 December 2019. Keep earlier operand dates for traceability. |
| K5 | Status | Require a valid numeric status and a finite number. Keep `observed`, `calculated` and explicit `structural_zero` separate. Preserve absence reasons and raw evidence. A blank is never inferred from the formatted display. |
| K6 | Values | Read the decimal as text from the ledger. Use the same exact unit conversion as the regional projection once. Amounts in millions become billions by a factor of 0.001. Counts and percentage levels retain their original numerical scale. Keep negative values and zero. |
| K7 | Lineage | For monthly facts retain the source index resolved against the regional source map, record digest, issue, source date, coordinate, status and method. For lower frequencies follow `inputs` to the contributing facts and retain missing-input lists. The annual industrial comparison points to December's `year_to_date` entry. |
| K8 | Memory | Stream the two gzip ledgers. Keep only country entries, the operand references required to explain them and compact counters. Check cancellation while streaming. Keep the 488 payloads shared by reference inside the graph and measure peak memory and read counts. |

A subtle input boundary is worth a regression test. The complete observation ledger contains **8,993** entries for the country. Exactly **8,521** are displayed numeric cells. Another 165 monthly observations before the visible calendar support earlier intervals, 81 are intermediate year-to-date industrial comparisons, and 226 have nonnumeric statuses. The latter consist of 222 inapplicable and four incomplete records. Copying all numeric records would leak support history and duplicate industrial comparisons. A quarterly or annual value must come from its final role, with the original input dates retained as evidence.

### 4.5 Specific implementation responsibilities

| Code | Stratbox component or host responsibility | Change to make after approval |
|---|---|---|
| D1 | `domains/cbr/common/regional_display.py` and the domain national display definitions | Supply neutral period captions and reuse existing measure, currency and publisher metadata. Keep all existing regional `Sheet` definitions and their outputs unchanged. Rosstat and FNS supply their own captions and time bases. |
| D2 | `actions/products/economic_marts/snapshot.py` and a small national catalogue module | Separate native selection, static country policy and resolved layout. Adapt `Sheet.metric_id/source/native_unit/output_scale` to the national `key/publisher/source_unit/divisor` convention explicitly. Carry native scale separately. |
| D3 | A country selector under `actions/products/economic_marts` | Read the existing resolved evidence, apply K1–K8, return typed facts, lineage, admission decisions and scope. Use a single selector for the paired and standalone paths. |
| D4 | `actions/commands/marts/macro.py`, `actions/operations/wiki/marts/macro.py`, `actions/scenarios/macro_mart/build.py`, `actions/cascades/marts/build.py` and the economic runtime | Propagate the paired evidence fields, reverse the internal dependency and validate snapshot equality. Retain the single external records input. Check optional-port behaviour on both public standalone calls. |
| D5 | `actions/products/economic_marts/national.py` | Retain native revision logic and its accounting checks. Merge the two fact sets only after native verification. Extend `plan`, `rows`, `render` and the national audit to use one final selection, dates and period-neutral labels. |
| D6 | `sdk/economic_marts.py` and publication checks | Preserve caller-facing entry points and publication keys. Validate source and layout identity, partial status, checksums and paired consistency before installation. |
| D7 | Tabularium production reader | Replace the assumption that the table-only national catalogue is the complete visible row set. Read the selected plan, reconstruct the expected set independently from the regional books and source definitions, and reconcile every date. Keep the manual-only production trigger and restrict writes to the approved release. |

The regional scenario, its source filters, aggregation rules, eligibility windows, geography, layouts and output filenames are outside the change. The existing regional evidence is a read-only interface. The national title policy belongs in the domains and national presentation layer. The host checks the resulting files and never decides what a series means.

## 5. Coverage and audit

### 5.1 Count eligible country dates independently of all-territory coverage

The regional coverage summary describes a whole sheet. It includes geographic alternatives and supplementary observations. Its total rows, last date and number of filled cells cannot stand in for the Russia row. Use the same calendar, metric applicability and country perimeter as the regional projection. Compare each planned country slot with the resolved country records and gap ledger. The historical scope flag alone must not override a qualified supplementary numeric cell actually displayed for Russia. Record any such case separately. None occurs in this cut.

| Code | Native plan | Native filled | Added plan | Added filled | Combined plan | Combined filled | Combined missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| M | 3,108 | 3,018 | 6,113 | 6,042 | 9,221 | 9,060 | 161 |
| Q | 1,120 | 1,089 | 1,979 | 1,979 | 3,099 | 3,068 | 31 |
| Y | 280 | 210 | 500 | 500 | 780 | 710 | 70 |
| All | **4,508** | **4,317** | **8,592** | **8,521** | **13,100** | **12,838** | **262** |

The 78 proposed additions occupy 9,282 possible grid cells across 119 calendar columns. Exactly 690 positions fall outside the applicable frequency or publication window. A further 71 are genuine country gaps, all on 30 November 2026 with reason `no_record`. These include 45 lending, 19 funding and seven project finance positions. The 690 out-of-scope positions comprise 182 on absent indicator-frequency combinations, 282 with no eligible date or observation on an existing tab, 222 explicitly inapplicable entries and four incomplete windows outside the comparable series. The 71 gaps remain blank alongside the existing 191 national gaps. The full proposed 118-row grid has 14,042 positions, including 942 outside scope and 262 planned gaps. Retain the distinction in the audit.

### 5.2 Keep observed, calculated and missing status separate

The current national accounting counts `reported` values from its native streams. A country value with `calculated` status must satisfy a planned cell without being relabelled as reported. Preserve native status vocabulary and add a separate map to the common populated, missing and out-of-scope counters. Keep the existing identity for the native parser's input, outside-horizon, structural and superseded counts. A regional projection must not inflate native CSV input statistics or revision counts.

| Code | Required audit output | Failure detected |
|---|---|---|
| A1 | Snapshot ID, as-of date, calendar end, profile, source identity and layout digest | An apparently valid projection from another run or definition |
| A2 | Ordered family, canonical ID, publisher, unit, source scale, output scale, supported roles, row and admission reason | Silent omission, wrong label, wrong source or double conversion |
| A3 | Per ID and role, required, populated in scope, missing by reason, supplementary, latest numeric date, observed, calculated and zero counts | A calculated cell shown as missing, or a zero ignored in the date |
| A4 | Per nonempty country cell, original value, status, method, period, input dates, record references and exact converted value | An invented observation, lost precision, changed perimeter or unsupported carry |
| A5 | Explicit exclusions and country gap reconciliation, alongside the existing native revision evidence | A dataset losing a family without explanation or treating an inapplicable position as a gap |

Retain the existing distinction between publication of available data and mandatory completeness. The reference selection remains partial. Do not mask the 503 unresolved regional geography keys or reclassify them as 503 national gaps. The country comparison has its own evidence. The two products share observations, so their populated-cell counts must never be added to estimate the number of unique source observations.

### 5.3 Last dates and display checks

| Code | Proposed rows with at least one number | Last-date distribution for all 118 rows | Last populated date of tab |
|---|---:|---|---|
| M | 114 | November 2026 × 9, October × 74, August × 27, July × 3, June × 1, empty × 4 | 30 November 2026 |
| Q | 115 | September 2026 × 83, June × 32, empty × 3 | 30 September 2026 |
| Y | 103 | December 2025 × 103, empty × 15 | 31 December 2025 |

There are 87 genuine zeros in the additional cells. All belong to `credit.sme_ip.issued.source_fx`. Another 314 nonzero monetary amounts have an absolute value below half a billion roubles. They can look like zero at the required integer display precision. Use the numeric cell and its evidence for comparisons. Never parse a displayed string or use a truth-value test.

## 6. Delivery and acceptance

### 6.1 Suggested implementation sequence

| Code | Work package | Exit condition |
|---|---|---|
| I1 | Capture a reference test with explicit Russia, one ordinary region, a federal district, a zero, an empty national row, a revision, a calculated APK value and disjoint industry frequencies. | The test demonstrates the missing macro values and records the existing regional output before any renderer change. |
| I2 | Implement the domain captions, scope rules and row planner. | Every live ID has exactly one inclusion or exclusion decision. The same row map serves all four national tabs. A narrower fixture yields its own smaller map. |
| I3 | Implement the streaming country selector and the national merge with evidence. | The admission, slot, scale, lineage and zero tests pass. No regional worksheets are parsed as production inputs. |
| I4 | Wire the two scenarios and standalone calls. | Update the graph-order assertion in `tests/integration/standard_routes/test_economic_marts.py` together with proof validation. Verify one regional assembly in the paired run, standalone equivalence, unchanged regional-only behaviour and early failure on mixed inputs. |
| I5 | Render and read back the national book. | All current national values survive by ID and date. Validate 118 rows, 14 headings, 354 frequency links from the detail rows and three top-level links, plus three return links and three buttons. |
| I6 | Extend independent host checks and the human-readable workbook description. | Verify the actual Russia row against the national output, compare the retained series and confirm the three regional regression checks before publication. Update the documented execution order and scope. |
| I7 | After approval, pin the tested Stratbox revision in Tabularium and use only the existing manual records-to-workbooks stage. | Use a new release destination. Keep the three regional outputs identical for identical inputs, publish the four verified files and the audit together, and retain the prior release if a check fails. No schedules or new data acquisition. |

Run tests locally before a production dispatch. Exercise both missing-data policies. On this reference cut the strict policy must decline publication because the input is partial. The available-data policy may publish after the independent checks pass. No change to originals, readables, records, parsers or regional formulas is required. When the records or calendar change, derive fresh expectations and explain the differences. Keep these reference counts in regression fixtures only.

### 6.2 Read the finished books independently

1. Reopen each regional book using the frequency-specific domain plan and the registered country identity. Verify the unit, title and date headers. Read the actual country cells. Build a comparison keyed by metric, role and date. Reject duplicate keys, wrong sheet assignments and duplicate dates.
2. Independently collect the union of keys with at least one numeric value. Compare against both the proposed catalogue and the national workbook's actual rows. Check each published number and each expected blank. Use the source ID and exact comparison basis to distinguish similar titles. Include dates where all territories except Russia have values.
3. Reopen the national workbook and map each indicator using the ordered display contract. Compare 4,317 existing values by identity and period, including zeros, signed fiscal balances, the native unit and original precision. Require 8,521 additional values with zero mismatches, no nonempty additions outside the mapping and no change of frequency.
4. Verify section order, row addresses, both directions of navigation, coverage, fixed fonts, spacing, number formats and each last date. The national contents should show all 14 groups collapsed. The data tabs must expose all indicators, including those with no values at a specific frequency.
5. For the same records, horizon, dependency versions and deterministic writer, compare all three regional XLSX digests with the accepted release. Compare the regional plans, observation and gap evidence, geography decisions, titles, target links, values, units and dates. A change to the shared selection fingerprint alone does not justify any change to regional cells.

### 6.3 Known answers for regression tests

These are expected addresses for the proposed layout at this cut. Locate columns by their actual date in production. Read monetary values in billion roubles. The examples distinguish real zero, displayed zero, inapplicability and an expected gap.

| Code | Period and country source | Proposed national cell | Expected underlying value or condition |
|---|---|---|---|
| T01 | January 2020, industrial comparisons against December 2019 and January 2019 | M F15 and F16 | 85.3 and 101.8 percent. Never divide by 100. |
| T02 | Full year 2025, industrial comparison | Y K17 | 101.1 percent. Q rows 15–17 and M row 17 are empty. |
| T03 | November 2026, legal entities still active | M CJ56 | 3,032,391 from the 1 December register. No second date shift. |
| T04 | October and November 2026, corporate debt in all currencies | M CI60 and CJ60 | 92,279.481 followed by a blank. Latest date remains October. |
| T05 | October 2026, agricultural debt, all currencies | M CI80 | 5,549.246, already calculated by the regional route. |
| T06 | October 2026, funding escrow and project finance escrow | M CI109 and CI116 | 7,683.535 and 7,782.48211316815. Both survive. |
| T07 | Third quarter 2026, escrow accounts released and amount paid | Q AF117 and AF118 | 156,065 accounts and 1,101.23679630154 billion roubles. No backfill into Y rows 115, 117 or 118. |
| T08 | Third quarter 2026, total SME disbursements | Q AF126 | 3,730.305. Reuse the resolved quarter. |
| T09 | Third quarter 2026, SME individual entrepreneur disbursements in the foreign currency view | Q AF138 | Numeric zero. The corresponding contents link must show 30 September 2026. |
| T10 | October 2026, the same SME individual entrepreneur series | M CI138 | 0.012, which displays as zero. Preserve the underlying amount. |

### 6.4 Negative tests that must prevent a misleading publication

| Code | Injected error | Expected result |
|---|---|---|
| N1 | Remove the national observation but leave every underlying region present. | No inferred Russia figure. If the entire row loses its last number, explain the membership change. |
| N2 | Swap a district with Russia, include an ambiguous perimeter or use another snapshot's evidence. | Reject the attempted binding before rendering or publishing. |
| N3 | Change the scale twice, turn an actual zero into a blank, or round the original value before writing. | The unit, value or last-date comparison fails. |
| N4 | Send an intermediate year-to-date point into a monthly column, treat a stock as a flow, or substitute a cumulative escrow release for a monthly flow. | Reject the period or method mismatch. |
| N5 | Replace a quarterly label with a monthly one, link to a previous row number or copy the all-territory last date. | The independent display and navigation checks fail. |
| N6 | Supply a valid new country metric without a group, or change an existing metric's comparison basis under the same ID. | Surface a catalogue discrepancy for review before publication. |
| N7 | Lose or truncate a ledger, suppress a source rejection, or combine a partial country extract with complete native totals. | Fail verification. The available-data policy covers known gaps only. |

## 7. Indicator register

### 7.1 How to read the country row mapping

The first column is the proposed Excel row for the specified input selection. The regional tab is an example for finding the series, using the monthly tab when present and the annual tab for the full-year industrial comparison. For another frequency, join on the metric ID and use the domain's role-specific tab name. Names containing the month, quarter or year are different for the same flow.

M, Q and Y count numeric country values. A dash means that the domain omits the indicator from that frequency's regional plan. A zero means the regional sheet exists but the country row is empty. The three symbols record provenance in M/Q/Y order. **O** means observed, **C** means an existing calculation and **–** means no numeric values. A blank frequency still has a row in the national book when another frequency qualifies.

### 7.2 G01 · Производство и инвестиции

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 15 | `industrial_production.mom` | `ИПП_кПредМес` | 81 | — | — | O/–/– |
| 16 | `industrial_production.yoy` | `ИПП_кГоду` | 81 | — | — | O/–/– |
| 17 | `industrial_production.ytd` | `ИПП_годКГоду` | — | — | 7 | –/–/O |

### 7.3 G06 · Юридические лица и банкротства

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 56 | `fns.1yur.all.not_ceased` | `ЮЛ_НеПрекратили` | 84 | 28 | 7 | O/O/O |
| 57 | `fns.1yur.all.bankruptcy_proceedings` | `ЮЛ_ВБанкротстве` | 71 | 23 | 5 | O/O/O |
| 58 | `fns.1yur.all.ceased_bankruptcy_liquidation` | `ЮЛ_ЛиквБанкротство` | 84 | 28 | 7 | O/O/O |

### 7.4 G07 · Кредитование ЮЛ и ИП

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 60 | `credit.corp.debt.total` | `Кр_ЮЛИП_долг_все` | 83 | 28 | 7 | O/O/O |
| 61 | `credit.corp.debt.rub` | `Кр_ЮЛИП_долг_руб` | 83 | 28 | 7 | O/O/O |
| 62 | `credit.corp.debt.source_fx` | `Кр_ЮЛИП_долг_вал` | 83 | 28 | 7 | O/O/O |
| 63 | `credit.corp.overdue.total` | `Кр_ЮЛИП_проср_все` | 83 | 28 | 7 | O/O/O |
| 64 | `credit.corp.overdue.rub` | `Кр_ЮЛИП_проср_руб` | 83 | 28 | 7 | O/O/O |
| 65 | `credit.corp.overdue.source_fx` | `Кр_ЮЛИП_проср_вал` | 83 | 28 | 7 | O/O/O |
| 66 | `credit.corp.issued.total` | `Выд_ЮЛИП_мес_все` | 83 | 28 | 7 | O/C/C |
| 67 | `credit.corp.issued.rub` | `Выд_ЮЛИП_мес_руб` | 83 | 28 | 7 | O/C/C |
| 68 | `credit.corp.issued.source_fx` | `Выд_ЮЛИП_мес_вал` | 83 | 28 | 7 | O/C/C |

### 7.5 G08 · Кредитование физических лиц

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 70 | `credit.households.debt.total` | `Кр_ФЛ_долг_все` | 83 | 28 | 7 | O/O/O |
| 71 | `credit.households.debt.rub` | `Кр_ФЛ_долг_руб` | 83 | 28 | 7 | O/O/O |
| 72 | `credit.households.debt.source_fx` | `Кр_ФЛ_долг_вал` | 83 | 28 | 7 | O/O/O |
| 73 | `credit.households.overdue.total` | `Кр_ФЛ_проср_все` | 83 | 28 | 7 | O/O/O |
| 74 | `credit.households.overdue.rub` | `Кр_ФЛ_проср_руб` | 83 | 28 | 7 | O/O/O |
| 75 | `credit.households.overdue.source_fx` | `Кр_ФЛ_проср_вал` | 83 | 28 | 7 | O/O/O |
| 76 | `credit.households.issued.total` | `Выд_ФЛ_мес_все` | 83 | 28 | 7 | O/C/C |
| 77 | `credit.households.issued.rub` | `Выд_ФЛ_мес_руб` | 83 | 28 | 7 | O/C/C |
| 78 | `credit.households.issued.source_fx` | `Выд_ФЛ_мес_вал` | 83 | 28 | 7 | O/C/C |

### 7.6 G09 · Кредитование АПК

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 80 | `credit.apk.debt.total` | `Кр_АПК_долг_все` | 83 | 28 | 7 | C/C/C |
| 81 | `credit.apk.debt.rub` | `Кр_АПК_долг_руб` | 83 | 28 | 7 | C/C/C |
| 82 | `credit.apk.debt.source_fx` | `Кр_АПК_долг_вал` | 83 | 28 | 7 | C/C/C |
| 83 | `credit.apk.overdue.total` | `Кр_АПК_проср_все` | 83 | 28 | 7 | C/C/C |
| 84 | `credit.apk.overdue.rub` | `Кр_АПК_проср_руб` | 83 | 28 | 7 | C/C/C |
| 85 | `credit.apk.overdue.source_fx` | `Кр_АПК_проср_вал` | 83 | 28 | 7 | C/C/C |
| 86 | `credit.apk.issued.total` | `Выд_АПК_мес_все` | 83 | 28 | 7 | C/C/C |
| 87 | `credit.apk.issued.rub` | `Выд_АПК_мес_руб` | 83 | 28 | 7 | C/C/C |
| 88 | `credit.apk.issued.source_fx` | `Выд_АПК_мес_вал` | 83 | 28 | 7 | C/C/C |

### 7.7 G10 · Средства клиентов · всего, организации и ИП

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 90 | `funding.funds_clients.total` | `СрКлиентов_все` | 83 | 28 | 7 | O/O/O |
| 91 | `funding.funds_clients.rub` | `СрКлиентов_руб` | 83 | 28 | 7 | O/O/O |
| 92 | `funding.funds_clients.source_fx` | `СрКлиентов_вал` | 83 | 28 | 7 | O/O/O |
| 93 | `funding.funds_org.total` | `СчетаОрг_все` | 83 | 28 | 7 | O/O/O |
| 94 | `funding.funds_org.rub` | `СчетаОрг_руб` | 83 | 28 | 7 | O/O/O |
| 95 | `funding.funds_org.source_fx` | `СчетаОрг_вал` | 83 | 28 | 7 | O/O/O |
| 96 | `funding.dep_corp.total` | `ДепЮЛ_все` | 83 | 28 | 7 | O/O/O |
| 97 | `funding.dep_corp.rub` | `ДепЮЛ_руб` | 83 | 28 | 7 | O/O/O |
| 98 | `funding.dep_corp.source_fx` | `ДепЮЛ_вал` | 83 | 28 | 7 | O/O/O |
| 99 | `funding.dep_entrepreneur.total` | `СредстваИП_все` | 83 | 28 | 7 | O/O/O |
| 100 | `funding.dep_entrepreneur.rub` | `СредстваИП_руб` | 83 | 28 | 7 | O/O/O |
| 101 | `funding.dep_entrepreneur.source_fx` | `СредстваИП_вал` | 83 | 28 | 7 | O/O/O |

### 7.8 G11 · Средства физических лиц и счета эскроу

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 103 | `funding.dep_ind.total` | `ФЛСЭскроу_все` | 83 | 28 | 7 | O/O/O |
| 104 | `funding.dep_ind.rub` | `ФЛСЭскроу_руб` | 83 | 28 | 7 | O/O/O |
| 105 | `funding.dep_ind.source_fx` | `ФЛСЭскроу_вал` | 83 | 28 | 7 | O/O/O |
| 106 | `funding.dep_ind_no_escrow.total` | `ФЛБезЭскроу_все` | 83 | 28 | 7 | O/O/O |
| 107 | `funding.dep_ind_no_escrow.rub` | `ФЛБезЭскроу_руб` | 83 | 28 | 7 | O/O/O |
| 108 | `funding.dep_ind_no_escrow.source_fx` | `ФЛБезЭскроу_вал` | 83 | 28 | 7 | O/O/O |
| 109 | `funding.escrow_accounts.rub` | `Эскроу_руб` | 83 | 28 | 7 | O/O/O |

### 7.9 G12 · Проектное финансирование

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 111 | `project_finance.active_credit_contracts_count` | `ПФ_Договоры` | 73 | 24 | 6 | O/O/O |
| 112 | `project_finance.active_credit_contracts_amount_mln_rub` | `ПФ_СуммаДоговоров` | 73 | 24 | 6 | O/O/O |
| 113 | `project_finance.debt_mln_rub` | `ПФ_Долг` | 25 | 8 | 2 | O/O/O |
| 114 | `project_finance.escrow_accounts_count` | `ПФ_Счета` | 68 | 23 | 6 | O/O/O |
| 115 | `project_finance.escrow_accounts_with_balance_count` | `ПФ_СчетаСОстатком` | 10 | 3 | 0 | O/O/– |
| 116 | `project_finance.escrow_balance_mln_rub` | `ПФ_ОстатокЭскроу` | 72 | 24 | 6 | O/O/O |
| 117 | `project_finance.revealed_escrow_accounts_count` | `ПФ_РаскрытоСчетов_мес` | 4 | 1 | 0 | O/C/– |
| 118 | `project_finance.revealed_escrow_amount_mln_rub` | `ПФ_Перечислено_мес` | 4 | 1 | 0 | O/C/– |

### 7.10 G13 · МСП · кредитование

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 120 | `credit.sme.debt.total` | `Кр_МСП_долг_все` | 83 | 28 | 7 | O/O/O |
| 121 | `credit.sme.debt.rub` | `Кр_МСП_долг_руб` | 83 | 28 | 7 | O/O/O |
| 122 | `credit.sme.debt.source_fx` | `Кр_МСП_долг_вал` | 83 | 28 | 7 | O/O/O |
| 123 | `credit.sme.overdue.total` | `Кр_МСП_проср_все` | 83 | 28 | 7 | O/O/O |
| 124 | `credit.sme.overdue.rub` | `Кр_МСП_проср_руб` | 83 | 28 | 7 | O/O/O |
| 125 | `credit.sme.overdue.source_fx` | `Кр_МСП_проср_вал` | 83 | 28 | 7 | O/O/O |
| 126 | `credit.sme.issued.total` | `Выд_МСП_мес_все` | 83 | 28 | 7 | O/C/C |
| 127 | `credit.sme.issued.rub` | `Выд_МСП_мес_руб` | 83 | 28 | 7 | O/C/C |
| 128 | `credit.sme.issued.source_fx` | `Выд_МСП_мес_вал` | 83 | 28 | 7 | O/C/C |

### 7.11 G14 · МСП · в том числе ИП

| Row | Regional metric ID | Example regional tab | M | Q | Y | Origin M/Q/Y |
|---:|---|---|---:|---:|---:|---|
| 130 | `credit.sme_ip.debt.total` | `Кр_МСП-ИП_долг_все` | 83 | 28 | 7 | O/O/O |
| 131 | `credit.sme_ip.debt.rub` | `Кр_МСП-ИП_долг_руб` | 83 | 28 | 7 | O/O/O |
| 132 | `credit.sme_ip.debt.source_fx` | `Кр_МСП-ИП_долг_вал` | 83 | 28 | 7 | O/O/O |
| 133 | `credit.sme_ip.overdue.total` | `Кр_МСП-ИП_проср_все` | 83 | 28 | 7 | O/O/O |
| 134 | `credit.sme_ip.overdue.rub` | `Кр_МСП-ИП_проср_руб` | 83 | 28 | 7 | O/O/O |
| 135 | `credit.sme_ip.overdue.source_fx` | `Кр_МСП-ИП_проср_вал` | 83 | 28 | 7 | O/O/O |
| 136 | `credit.sme_ip.issued.total` | `Выд_МСП-ИП_мес_все` | 83 | 28 | 7 | O/C/C |
| 137 | `credit.sme_ip.issued.rub` | `Выд_МСП-ИП_мес_руб` | 83 | 28 | 7 | O/C/C |
| 138 | `credit.sme_ip.issued.source_fx` | `Выд_МСП-ИП_мес_вал` | 83 | 28 | 7 | O/C/C |

### 7.12 Excluded country rows

The following 15 metric IDs each have zero numeric country cells across the three books. The regional tabs stay in place. Reassess an exclusion if a qualified country value appears in a future regional release.

| Code | Regional metric ID | Example regional tab | Reason from section 2.2 |
|---|---|---|---|
| X01 | `project_finance.weighted_rate_federal_district_percent` | `ПФ_СтавкаВзвФО` | PF-RATES |
| X02 | `project_finance.average_rate_federal_district_percent` | `ПФ_СтавкаСредФО` | PF-RATES |
| X03 | `population.permanent` | `Население` | POP |
| X04 | `fns.sme.cnt_total` | `МСП_Всего` | SME-REGISTER |
| X05 | `fns.sme.cnt_ul_total` | `МСП_ЮЛ` | SME-REGISTER |
| X06 | `fns.sme.cnt_ip_total` | `МСП_ИП` | SME-REGISTER |
| X07 | `fns.sme.all_micro` | `МСП_Микро` | SME-REGISTER |
| X08 | `fns.sme.all_mini` | `МСП_Малые` | SME-REGISTER |
| X09 | `fns.sme.all_normal` | `МСП_Средние` | SME-REGISTER |
| X10 | `fns.sme.cnt_ul_micro` | `МСП_ЮЛ_Микро` | SME-REGISTER |
| X11 | `fns.sme.cnt_ul_mini` | `МСП_ЮЛ_Малые` | SME-REGISTER |
| X12 | `fns.sme.cnt_ul_normal` | `МСП_ЮЛ_Средние` | SME-REGISTER |
| X13 | `fns.sme.cnt_ip_micro` | `МСП_ИП_Микро` | SME-REGISTER |
| X14 | `fns.sme.cnt_ip_mini` | `МСП_ИП_Малые` | SME-REGISTER |
| X15 | `fns.sme.cnt_ip_normal` | `МСП_ИП_Средние` | SME-REGISTER |

## 8. Verification scope

### 8.1 Reproducible reference cut

Use the Tabularium production run **51585583466**, dated 24 December 2026, with a closing month of November 2026 and input snapshot `10af167f6a1fd64ea9b565d4e93de5449979e3ef66c1129d128607327aa20b28`. The workbook hashes in the release manifest match the four downloaded books and the two product audits. The manifest, source references and retained books give the durable reference. Detailed operational evidence is time-limited, so preserve compact regression fixtures or regenerate the ledgers from the pinned input when implementing the change.

| Code | Check performed | Result and boundary |
|---|---|---|
| V1 | Match selection, horizon, evidence and workbook digests. | Both product audits reference the same 488 records and input identity. Coverage agrees with the release manifest. |
| V2 | Read all 273 regional data tabs and verify the country label, domain titles, units and period axes. | 10,885 possible country positions in the actual regional grids. 8,521 numeric values and 2,364 blanks. These grids include the 15 excluded series and omit role-specific absent sheets. |
| V3 | Inspect the 987,930 observation entries and 12,245 gap entries for the exact country key. | 8,993 country observation entries and 71 country gaps. All visible numeric country cells have a resolved observation. For quarterly and annual facts, the referenced input dates resolve to country observations of the correct metric. |
| V4 | Read the worksheet XML and compare serialized numbers with the ledger after exact unit conversion. | All 8,521 regional country values and 4,317 existing national values match the writer's numeric representation. Every checked regional country blank lacks a displayable value. |
| V5 | Recheck 257 retained CSVs against their recorded digests and inspect relevant fields. | 84 SME register tables, 84 legal entity tables, six population tables and 83 project finance tables. The legal entity country fields reconcile to 239 monthly values, project finance to 329. The register, population and rate findings are detailed in section 2.2. |
| V6 | Compute the proposed placement from stable IDs and count every row once. | 40 existing and 78 new keys, no duplicates, 14 headings. Both SME credit groups follow every other group. The final row is 138 for this selection. |

**Precision boundary.** In 481 country cells the exact decimal in reporting units differs in the last digits from the numeric literal stored in worksheet XML. For example, an August 2024 corporate debt value of `73081.593` billion is encoded as `73081.59299999999`. Every such literal agrees with the existing numeric writer. Compare exact decimal facts before serialization and compare like-for-like Excel values after serialization. Copying numeric strings from Excel would introduce avoidable noise into the data lineage.

### 8.2 Regional regression baseline

Use these SHA-256 digests for a replay of the same cut with the same writer. They constrain the regional output while allowing the national workbook to change. Recompute the control baseline when the input selection genuinely changes.

| Code | Regional workbook | SHA-256 |
|---|---|---|
| M | Monthly | `3858f2a0937bc63a8508cdef0d348e0658706febbc831e7d91edc558fc4113cd` |
| Q | Quarterly | `79734aa771aa393495530df07b34fddc95125a503544467a5136c6fc26c37ccf` |
| Y | Annual | `84f0407c579662ffc71af9565bd8330b9ffd21d39ee680e2b8bdad3da50a583a` |

This audit establishes the contents of the accepted release and reconciles the country values to their recorded evidence. It does not independently reconstruct every original publisher table or validate the future implementation. The release counts are acceptance targets for a replay. The project finance weighted rate remains a separate research question.
