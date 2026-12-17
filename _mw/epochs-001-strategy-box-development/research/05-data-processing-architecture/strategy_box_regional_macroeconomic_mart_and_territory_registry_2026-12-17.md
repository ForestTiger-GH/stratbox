# A regional macroeconomic mart from one data root

**17 December 2026 · Research and implementation design · Regional banking, enterprises, demographics, industrial production, territory identity and workbook delivery**

One run should produce three linked workbooks under `wiki/regional-mart`. A shared territory dictionary should also serve an analyst who only wants to standardize a list of names. The design keeps the same results for the same selected evidence in restricted Jupyter, a transient Colab session and a corpus build. Only preparation changes. A missing historical bank snapshot leaves a blank in the evidence-based view.

The reviewed pilot can issue three files. It cannot yet populate this product across regions. An experiment over **466 dated CSV files and 206,639 source rows** distinguishes finding a name from understanding what the territory covers. The proposed rules recognize every sampled label. They leave **5,133 rows** without an automatic workbook destination. The revised base design contains **132 tabs including navigation**, with three legal-entity totals and only the publisher's total across currencies for mortgages. These counts describe the design. No release of a production dictionary, workbook or scenario is asserted.

## Contents

1. Product and scope. Choose the visible output and distinguish available scripts from planned coverage.
2. Measured behavior. Locate the failures between valid source data and workbook cells.
3. Execution environments. Prepare inputs, pin a selection and rebuild offline from one root.
4. Territory registry. Separate identities, source perimeters, display order and map membership.
5. Reusable name operations. Resolve lists, preserve ambiguity and govern future aliases.
6. Source checks. Quantify coverage and reconciliation across four archived series.
7. Economic definitions. Bind sheets to series, calculations, units and allowed dimensions.
8. Calendar and missing history. Align periods once and keep blanks meaningful.
9. Observation and publication contracts. Trace a value, revise it and deliver a coherent edition.
10. Scale and implementation. Remove pilot bottlenecks without removing safeguards.
11. Acceptance cases. Prove the result across environments and revisions.
12. Ordered territory profile. Locate the 103 reporting rows and disjoint map subset.
13. Metric catalogue. Identify the exact 132 base positions and separately proposed additions.
14. External evidence. Locate public definitions used to qualify the design.

## 1. One product, three calendars and explicit coverage

### 1.1. What an analyst should see

Open one root, select the regional scenario and receive links to the monthly, quarterly and annual workbooks, in that order. Use the existing localized names in `actions/products/regional_mart/profile.py::BOOK_NAMES`. Every book begins with 31 December 2019, then follows a common analysis horizon starting on 1 January 2020. Each edition has one scope, input selection, registry version, worksheet order and monthly matrix. Quarter ends select March, June, September and December. Year ends select December. Shared dates have identical values, units, source dates, methods and statuses. The March flow in a quarter-end column still describes March. A quarter's flow would require a separately defined measure.

Keep the data-space grammar `wiki/regional-mart/<scope>/<edition>/<member>`. Offer a stable default selector for the latest accepted edition of a named scope, for example `ru-core`. Keep a distinct partial selector. A notebook lists just the three XLSX members. Store the immutable evidence index and completion proof with the managed product, outside the analyst's list of downloads. Never replace three unrelated files in place. The active edition changes only after all members pass verification. No year or month subdirectories are needed inside this product.

Each data sheet has one table. Its first two columns are the stable reporting row key and localized full name. Subsequent columns are typed Excel dates with a day-month-year display format. Freeze headers and both identifier columns. Put a link home in A1, a short definition and units above the table, and the same ordered 103 rows below it. On the first sheet put links by economic topic, the coverage count, last observed month per series, outstanding manual inputs, warnings and a concise explanation of period selection. Distinguish an empty date axis from a date with no available value. Do not scatter audit worksheets through the product.

### 1.2. The size of the product is a decision

| ID | Family | Proposed base tabs | Decision |
| --- | --- | ---: | --- |
| NAV | Home | 1 | One index per book |
| CR | Lending | 60 | Five populations, four measures and three published currency scopes |
| MT | Mortgages | 21 | Three populations and seven measures, published total only |
| FD | Funding | 19 | Six families with three scopes each plus a ruble escrow series |
| LE | Registered legal entities | 3 | All entities only, across three distinct measures |
| SM | SME register | 12 | Nine direct counters in the full native schema and three size totals |
| OF | Offices | 15 | Three sector measures and twelve individual bank series |
| POP | Population | 1 | Explicit headcount on a date |
| BASE | Total | **132** | 131 metric tabs and one index |

Do not expand 37 legal categories into 111 visible tabs. The three overall fields remove 108 tabs. Suppressing both separate currency components for mortgages removes another 42. Relative to the 11 December 2026 regional product design the arithmetic is `282 - 108 - 42 = 132`. The mortgage scope filter applies before extraction and calculation for this scenario. Other products may still use the full source. Of a possible further 17 mortgage tabs only three year-to-date counts remain eligible. The eight rate and term variants lack a published all-currencies counterpart in the selected definitions. The other six are currency splits. None of the three optional counts enters the base automatically.

Separate **profile commitment** from **input availability**. A reviewed profile fixes its own order, even when some dates or regions lack data. A field without implemented semantics stays outside the active profile. A missing local file for an implemented field leaves its cells blank. This stops a clean installation from showing dozens of speculative sheets while keeping comparable editions independent of the day's network conditions.

| ID | Nearest dependency for the 132 positions | Count | Consequence |
| --- | --- | ---: | --- |
| D | Domain method or component calculation exists | 45 | 18 corporate balances, 12 agricultural measures, 3 legal-entity totals and 12 SME counters or combinations. Require regional projection and tests. |
| O | Two office datasets | 15 | Qualify historical column sets, dates, bank identities and absence semantics. |
| P | Population table | 1 | Qualify regional grain and date. |
| L | Table known, semantic layout still needed | 37 | Six household balances, twelve mortgage balances or rights and nineteen funding measures. |
| G | Exact series absent from the checked route definitions | 33 | Twenty-four lending flows plus nine mortgage flows or counts. Alternative publications need a separate equivalence test. |
| N | Navigation | 1 | Generate from the selected profile. |

A feasible development scope takes D, O, P and N (62 positions) and examines ten project-finance fields and three industrial indices that already have dedicated methods. This yields **75 candidate positions** after qualification. Adding those thirteen to the full 132 would yield 145. Keep the three optional counts separate. These are successive coverage choices for the same three files. Start with a small accepted subset and register a larger version only when its bindings pass. No automatic discovery of new measures from arbitrary numeric columns.

## 2. Where the current pilot loses information

### 2.1. Reproducible local checks

The implementation baseline is Stratbox `15a90827e7e9ed2b709bc95c3b62f86ed887b084`. Paths below are relative to `src/stratbox` unless explicitly qualified. Tests of pilot behavior used disposable local roots and controlled input fixtures. Archive counts in section 6 are separate observations on real CSV content. A live enterprise installation and live end-to-end remote acquisition were outside these tests.

| ID | Probe | Observed behavior | Design consequence |
| --- | --- | --- | --- |
| P01 | Open an offline space with escrow XLSX, SME JSON and territorial office XLSX for October 2026 | National default succeeds for 3/3 expected cells. Three books and five delivery members. Quarter and year axes empty. | Preserve the common edition and calendar machinery. |
| P02 | Add Moscow to the same selection, allow partial coverage | 3/6. All three Moscow cells blank. | `sources.py` selects escrow country totals, level 2 SME totals and a national office total. Native readers must emit all qualified levels. |
| P03 | Three prepared Moscow CSVs with subject perimeter | A typed direct workspace manifest succeeds for 3/3. The managed data-space route fails with zero books. | `sdk/_space_mart.py` assigns one source-declared perimeter to every asset. `matrix._read_rows` requires matching asset, row and geography perimeters. |
| P04 | Refresh four source families and pin their ordinary records | The pinned selection is rejected. Unpinned selection succeeds via three originals and zero records. | The selector accepts `regional-observations-v1`. Refresh produced `source-observations.v1` and `cbr.bank-offices.wide.v1`. Add schema-aware projections. |
| P05 | One synthetic office record on 1 November, count 11 | October, November and December all receive 11. The last two use a prior snapshot aged 29 and 60 days. | Separate official boundary alignment from carry rules. |
| P06 | Omit the office input and supply a reported SME zero | Permitted partial output gives 2/3, a blank office cell and numeric zero. | Preserve the distinction and extend the diagnostics. |
| P07 | Run the office adapter on 90 territorial CSVs | Domain extraction produces 49,220 observations. The workbook adapter emits zero matching totals. | A category calculation is a required step even for the national column. |
| P08 | Render and verify a synthetic profile of 15, then 16 data sheets | 24 ZIP parts pass. The 25th triggers a package budget error. | Scaling the registry alone cannot deliver the workbooks. |

### 2.2. Change the functional boundaries together

The selector currently keys by `(target, day)`. An input snapshot also constrains series, issue and representation. A rolling book can hold many observation dates, and a single issue can require several members. Admit a logical asset group with versioned physical members, table roles, partitions and a completeness declaration. Select a revision for each group. Resolve overlapping economic coordinates only after decoding the actual dates and scopes. A more recently copied file cannot resolve a contradiction in meaning.

The matrix converts series into a single sheet lookup. Native routes depend on the first three positions in `SHEETS`. Replacing that tuple with a longer one would lose sibling measures. Use a decoder keyed by series, physical schema and edition family. Bind **one source to many metrics** and **one derived metric to many source operands**. Build a reverse index from dependencies to affected outputs. Validate the coverage of each row against its source profile. A container holding countries, districts and subjects needs an explicit mixed layout.

## 3. Preparation and rebuild in three environments

### 3.1. Roots, permissions and local supply

| ID | Environment | Preparation policy | Rebuild |
| --- | --- | --- | --- |
| J | Restricted Jupyter Notebook | One persistent `DATA_ROOT`. Default `mode="update", network="cbr"`. Local deliveries for other families. | Retained evidence and a pinned selection. Offline intake remains available for new manual files. |
| C | Google Colab | Default `/content/stratbox`. Opt into `network="registered"` for supported public publications. Admit uploaded history before preparing gaps. | Reopen the same selection in the session or restore retained evidence in a later session. |
| T | Tabularium | Read a pinned corpus selection through an adapter. Use source identity and schema to locate evidence. | Build in a designated writable data space. Treat the corpus as read-only by default. |
| D | Desktop | The host supplies the business data root. | Reuse the same SDK and product profile. |

The network policy belongs to preparation. An operator can start a single visible action that plans the missing deliveries, acquires permitted inputs, pins the resulting selection, then calls the local scenario. The standalone build is usable without that first step. No hidden downloads while pivoting a sheet. In restricted Jupyter the operator can first validate the root and see required deliveries, then rerun the same cell after placing files. No package install from the internet, cloud mount, browser-specific download helper or interactive prompt belongs to that path.

The existing entry point supports the following inspection. This is path resolution, not an invocation of an expanded regional scenario.

```python
from stratbox.sdk import DataSpace

with DataSpace.open(DATA_ROOT, mode="update", network="cbr") as space:
    for target in ("fns.1yur", "fns.sme", "rosstat.socioeconomic_regions"):
        print(target, space.incoming(target, create=False))
```

Compute the network plan before making requests. Skip discovery for disallowed families, including redirects and alternative endpoints. The default CBR policy restricts requests to the declared CBR hosts. With `mode="offline"` allow local deliveries. With `mode="rebuild"` reopen retained inputs. A known snapshot must bind exactly its recorded members and registry version. A fresh query and a historical reproduction are distinct operations. A network failure should report its stage, date and eligible fallback, with retained history still usable under the declared policy.

### 3.2. Where each file belongs

Use `_registry` for routes and reviewed dictionary releases, `originals` for publisher files, `readables` for faithful conversions, `records` for source-specific observations, `universe` for an optional integrated snapshot, and `wiki` for the three books. Keep runtime state private to the space. Create only touched paths. No intermediate incoming directory, new role for ZIP export, duplicate calendar tree, mandatory SQL server or full-space initialization side effect.

| ID | Relative collection under a source role | Binding |
| --- | --- | --- |
| C1 | `russia/authorities/cbr/project-finance` | Escrow issues and year-partitioned dated records |
| C2 | `russia/authorities/cbr/service-network` | Bank captures and territorial tables in separate slots |
| C3 | `russia/authorities/cbr/corporate-lending` | Regional balances and dated industry tables |
| C4 | `russia/authorities/cbr/household-lending` and `russia/authorities/cbr/funding` | Multiple publisher workbooks, selected by series and role |
| F1 | `russia/authorities/fns/1yur` and `russia/authorities/fns/sme` | Manual or registered deliveries with source dates and historical layouts |
| R1 | `russia/authorities/rosstat/population-municipalities` and `russia/authorities/rosstat/socioeconomic-regions` | Annual books and archives with qualified members |
| X1 | `russia/surveys/frank-rg/regional` | Explicit supplied survey reports when a binding is approved |

Treat `space.incoming` as a path operation. Keep publisher filenames by default. Resolve a manual date from reliable content or declared issue evidence. A copied file's modification time is insufficient. Register an imported historical CSV with its schema and date basis. Dropping arbitrary bytes into `records` must not manufacture provenance. A host-specific archive layout is translated once by the importer. Use an integrated snapshot only when its definitions, coverage and source versions match the direct route.

### 3.3. A bounded preparation plan

Deduplicate discovery operations across the selected series. Download a rolling book once and enumerate the historical cells it actually contains. A fixed URL cannot reconstruct each past vintage. For dated publications resolve the available issue index and fetch the missing members. Include the following month's first day for closing balances and January through the first requested month for year-to-date calculations. Do not turn a current bank directory into a historical acquisition loop. Keep an unambiguous original, extracted records and a derived observation linked. Choose one qualified route per value and compare alternatives without summing them.

A notebook result should expose the three workbook links, edition identity, latest direct observations, missing manual inputs with the resolved folder, rejected rows and a resume command. After a kernel restart the run reopens by identifier. Preflight local spreadsheet dependencies, archive support, space availability and write permissions before large downloads. A concurrent writer must observe the active writer lease or defer. The filesystem's actual publication guarantees determine how a completed edition is exposed.

## 4. A single registry for distinct statistical questions

### 4.1. Stable display versus historical membership

Use `shared/reference/geography` as the definition owner. Its existing resolver, rule assertions, snapshots and temporal transitions are the starting point. The checked packaged dictionary contains 15 alias rules for 12 identities and 20 dated records for 18 identities. With no source context, resolving the 96 original 0105A labels yielded eight exact matches and 88 unmatched names. Treat the reviewed layout in `domains/cbr/methods/tables/corporate_lending/industry/geography.py` as an order fixture. Reuse its testable structure without making a lending-specific parser the owner of all geography.

| ID | Entity in one released dictionary | Essential fields and invariant |
| --- | --- | --- |
| T | Identity | Stable key, type, full and short localized names, validity. Preserve existing identities via explicit crosswalks. National totals, districts, subjects and statistical categories are typed. |
| P | Statistical perimeter | Inclusion set or source-defined coverage, validity, relationship to other perimeters. A source may identify a territory while leaving the perimeter unresolved. |
| R | Reporting row | Immutable row ID, identity, perimeter, profile, order, display parent, label overrides and map eligibility. The position is never an ID. |
| M | Membership | Parent and child, relationship, effective interval, source definition and evidence. Keep display grouping separate from period membership and additivity. |
| A | Alias | Raw variant, normalized key, language, source family, table, column role, row level, eligible editions, rule ID, decision and review evidence. |
| X | Source code | Namespace, textual code including leading zeroes, date, label, parent and match role. Permit concurrent reuse of the same publisher code. |
| G | Map | Boundary dataset and edition, feature key, row ID, short label and eligibility. A missing shape is a separate condition from a missing number. |

Maintain one reviewed definition, compile one immutable release to `_registry/dictionaries/geography/<edition>` on demand, and pin the content digest. Use proposed research tokens as join aids. Where a package identity already exists, bind it explicitly rather than minting a second production identity. Import additional aliases into a review queue. Show changed resolutions, ambiguity, newly unbound numbers, affected sheets and date ranges before publication. A historical build retains the previous dictionary. A short-name correction affects rendering. A change to coverage or membership requires replay of impacted calculations.

### 4.2. The 103-row proposal

The 1 June 2026 0105A layout yields 96 positions. It includes a national row, eight district rows and 87 regional presentations. The disjoint layout contains 85 units in groups of 18, 11, 8, 7, 14, 6, 10 and 11. Two additional positions are the overlapping regional totals. Preserve the published order and group each district heading in uppercase above its regions. Distinguish Moscow from Moscow Oblast, Saint Petersburg from Leningrad Oblast, the Altai Republic from Altai Krai, and a constituent region from a district containing it.

Four additional labels in the sampled CBR office tables and FNS data have no corresponding district grouping in those office rows. Show them in the source-code order 90, 93, 94, 95 after the eight groups, without inventing a ninth current district. End with the **historical Crimean federal district**, the publisher's **abroad** category and the explicit **other** category. The last two are statistical categories. Unknown labels never enter either. Preserve the specified single-word uppercase Russian spelling of the abroad row and accept the two-word variant only in a qualified geography field. The ordering is a statistical presentation convention scoped to these publications.

The result has **103 unique row IDs, 101 distinct display identities and 103 distinct short labels** in the candidate profile. The labels are at most 13 characters in this edition, a measured design outcome rather than a global length rule. The country, districts and aggregate rows do not belong on a subject-level choropleth. Use a reviewed 85-feature mapping for 0105A, and a separately qualified extended mapping when a publication and boundary layer support additional features. Do not treat 85 as a universal fact about all dates.

### 4.3. Perimeters must survive the join

For an additive measure with compatible units, date, definitions and evidence, check row 24 against rows 25 + 26, and row 69 against 70 + 71 + 72. Choose the exclusive parent plus its autonomous districts or the inclusive parent for an aggregate. Never use both partitions. Without a verified perimeter the name alone cannot authorize either destination. Retain the published source total separately from any regional check.

In the 10 December 2026 SME extract the value for code 72 is 82,650. Codes 86 and 89 sum to 85,778. A universal rule that the Tyumen label includes both would violate containment. For additional offices in the 1 December territorial table the displayed Tyumen total of 527 reconciles to 238 + 97 + 192. Thus both the source and the layout matter. Likewise an absent separate Nenets row in a legal-entity form proves neither zero entities nor the composition of code 29.

The older tax table on 1 January 2012 reports Moscow Oblast plus Baikonur (223,602), Moscow Oblast (223,232) and Baikonur (370). The first two share code 50. Route the second to the region. Keep the composite and the city as two source-only identities with evidence. They are outside the 103 visible lines. The same issue reports 24,864 for Arkhangelsk with Nenets, of which 23,962 and 902 form an explicit partition. A verified edition-specific rule could assign the exclusive component. Avoid a global shortcut. The measured candidate deliberately leaves unqualified labels unresolved at the perimeter step.

The archive contains 58 occurrences of the historical Crimean district from April 2014 through February 2019, with a missing issue. At 1 June 2015 it reports 32,440 = 24,400 + 8,040. A publisher can preserve an older grouping. Select historical membership using the source's date and classification. The registry already dates transitions for Buryatia and Zabaykalsky Krai. Never rebuild a past district by summing its present-day display children.

## 5. Reusable operations for arbitrary lists and table columns

### 5.1. Proposed public behavior

| ID | Operation concept | Input and output |
| --- | --- | --- |
| A1 | Resolve | Scalar or ordered list of raw labels with shared context or one context per item. Return one decision for each input, with original position, normalized form, identity, row, perimeter, rule, alternatives, status and release digest. |
| A2 | Format | Render resolved identity or row as full name, short label, stable key or source spelling. An identity-only result can supply a neutral name but cannot claim an inclusive or exclusive geographic row. |
| A3 | Replace | Compose A1 and A2 for a list or named column. Retain length, index, nulls and duplicates. Default to keeping an unrecognized input plus diagnostics. Strict mode returns the failed positions before modifying any output. |
| A4 | Order | Materialize the selected reporting profile or reorder a resolved table deliberately. Reject multiple values per final coordinate unless an approved aggregation applies. |
| A5 | Review | Summarize unknown variants, code conflicts, changed historical matches and usage counts. Produce proposed rules and regression cases for a new release. |

These are proposed operation contracts. The existing `RegionNameResolver.resolve_many` shares one context for the entire iterable. Group by context to reuse that resolver, then restore the original positions. Use the existing NFKC, case, space and dash normalization. Make optional spelling folding explicit. Keep words such as “without”, “including” and “of which”. Resolve a source code through its own namespace. Cross-check the literal label, field role and validity before choosing a rule. Disagreeing code and text yield a conflict. An ambiguous abbreviation yields candidates. Fuzzy suggestions are review material only.

For example, a list containing a city label, its enclosing region, the same city again, an ambiguous Altai token, a null and an unknown token returns six results in the same order. Only the two city positions share an ID. A generic total label maps to the country solely with an explicit national-total role. A Frank RG residual in a product column cannot be interpreted as a geography row. A short name is an output convention. Enable input matching for it only under a reviewed alias assertion.

### 5.2. Evidence from a candidate dictionary

Build 183 distinct normalized-label and source-context pairs. Of these, 116 have label evidence in repository data, 34 in examined source extracts, three reflect the requested labels and 30 are proposed variants. Evidence for a spelling does not prove its scope. The prototype passed source-context rules to the existing resolver, then associated a matched rule with its candidate reporting row. The additional role, date and code checks remain implementation requirements. The following counts are regression coverage on the inspected corpus after extending the dictionary, not an independent estimate of accuracy.

| ID | Series | Files | Source rows | Recognized identities | Candidate reporting rows |
| --- | --- | ---: | ---: | ---: | ---: |
| G1 | FNS Form 1-YUR | 179 | 17,096 | 17,096 | 16,610 |
| G2 | FNS SME | 125 | 10,814 | 10,814 | 10,564 |
| G3 | CBR territorial network | 90 | 8,120 | 8,120 | 8,120 |
| G4 | CBR bank by region | 72 | 170,609 | 170,609 | 166,212 |
| SUM | Total | **466** | **206,639** | **206,639** | **201,506** |

The 5,133 unassigned rows comprise 486 legal-entity records, 250 SME records and 4,397 bank-by-region records. Of those, 170 are the two historical source-only labels. The remainder require perimeter evidence. These are counts of source rows, not distinct territories or affected cells. These archive tests include pre-2020 data to qualify historical aliases. Section 8 applies the narrower workbook window. The denominator for an actual workbook must be defined per applicable metric, date and row.

## 6. What the archived data can actually supply

### 6.1. The three legal-entity measures and SME controls

Across the examined Tabularium extracts from January 2012 through December 2026, Form 1-YUR has 179 of 180 possible monthly dates. The missing issue dated 1 July 2015 is an archive test outside the workbook horizon. The three selected fields retain 40,983 published values (17,096 + 6,791 + 17,096) instead of processing every one of the 1,060,606 numeric positions for workbook presentation. The underlying source can retain its full detail.

| ID | Exact selected field | Issues | National value at 1 December 2026 | Interpretation |
| --- | --- | ---: | ---: | --- |
| LE1 | `le_not_ceased__all` | 179 | 3,032,391 | Registered entities without recorded cessation. Economic activity is a separate concept. |
| LE2 | `le_bankruptcy_proceedings__all` | 71 | 34,476 | Status at the reference date. First available on 1 February 2021. |
| LE3 | `le_ceased_bankruptcy_liquidation__all` | 179 | 280,441 | Source figure for liquidation in bankruptcy. Preserve the form cutoff. The accumulation interval remains unresolved. |

Use the application-defined field names across editions, including the total code change from 1010 to 1000 in March 2019. The bankruptcy procedure column changes from 09 to 08 in February 2023. The liquidation column changes from 11 to 12, 13 and 12 through the respective layouts. Preserve the native mapping and branch on the dated edition. Never derive new monthly cases from LE2 or sum LE3 into an annual flow. Never add legal forms together to reproduce the total.

All 125 SME files, from August 2016 through December 2026, have seven counters in the retained extract. In 10,814 rows the six size components reconcile to the total. For 10 December 2026 the sum of the 89 regional totals is 6,948,996. It is a calculated control when the extract contains only regional observations. The native JSON provides nine counters [E6] and level 0, 1 and 2 rows for subjects, districts and the country. For an extract missing the two legal-type subtotals, sum each complete trio of size classes and mark the result as calculated. Three additional size sheets combine legal persons and entrepreneurs. Preserve an explicit published zero. The first file is dated 1 August 2016, the other 124 use the tenth. Qualify the initial date separately.

### 6.2. Sector offices cannot be recovered from a single total column

For the 90 territorial files, July 2019 through December 2026, the first 33 have eight count columns. Fifty-seven have five. The domain validates the CSVs and projects 49,220 observations. The pilot requires a national metric literally meaning “total”. None supplies it. Design a dated component calculation using the publisher's category change [E3] and the mobile transition [E4].

| ID | Rule | Check |
| --- | --- | --- |
| S1 | Before 1 April 2022 add head offices, branches, additional offices, external cash desks, credit and cash offices and operating offices. | 1 March 2022 gives 364 + 470 + 18,480 + 614 + 1,970 + 4,638 = 26,536. |
| S2 | From 1 April 2022 use head offices, branches and additional offices. | 1 April gives 365 + 467 + 25,486 = 26,318. |
| S3 | Preserve mobile points and mobile offices as a dated lineage and record the definition change. | On 1 December 2026 stationary = 358 + 362 + 20,460 = 21,180. Mobile = 463. |
| S4 | Add comparable stationary and mobile values from one issue. Exclude representative offices throughout. | The same national row yields 21,643 service locations. Keep the 37 representatives separate. |

Comparing each national component to a disjoint sum of regional rows yielded 12 differences in 549 raw-column checks. For December 2026 the mobile sum is 466 against the publisher's 463. Preserve the national figure and the difference of minus three. A reconciliation flag is distinct from a replacement rule. In August 2026 the inclusive Tyumen cell contains `4**`. The strict token check omits the whole mobile column, yielding 368 rather than 460 projected observations for that file. Resolve the footnote with the official issue. Otherwise isolate the affected cell and retain the other independently valid rows. The raw comparison excludes the inclusive parent and therefore remains computable for that date.

### 6.3. Individual bank offices have a different history

There are 72 snapshots spanning 28 March 2020 through 16 December 2026, but only 34 distinct months and two exact month ends. The longest interval is 326 days. Nine files use the older layout and 63 use the newer layout. Across 170,609 rows, the combination of raw region and bank registration number was unique within each file. Published totals reconcile numerically to the sum of populated components. This check grants no license to coerce a blank component into a published zero. The 16 December extract contains 2,195 pairs and 358 banks. Its total is 21,128. It describes another date and scope from the 1 December sector table.

Use the reported stationary total per bank and region [E5]. Match by dated registration identity. Number 3542 does not occur in eight of the examined files. An absent row may be interpreted as zero only under a proven complete enumeration for that bank, date and territory, with explicit absence semantics. A selected peer list cannot establish sector coverage, even if the two totals happen to coincide. Never synthesize bank-level history from the sector table.

## 7. Economic binding rules before worksheet construction

### 7.1. Lending, mortgages and funding

Currency is a dimension of a source measure. An all-currencies monetary series may be expressed in a ruble equivalent. Read the unit, scale and coverage from the source definition. A currency group and the reporting unit are separate fields. Preserve rounding tolerances by publication. Keep the aggregate, ruble and foreign-currency scopes for ordinary lending and the selected funding series. **For mortgages select only the published total across currencies**, including counts and rights [E2]. Retain the complete publisher file when authorized. Never request split-specific intermediate outputs for this scenario. If a sheet has only component values, leave the total unqualified. A ruble-only shortcut would change historical balances.

| ID | Source family and publication keys | Economic projection and controls |
| --- | --- | --- |
| C01 | Corporate lending 01_05_D, 01_13_F, 01_13_I | Corporate and entrepreneur debt, SME debt and the entrepreneur subset of SME debt. Each has balance and overdue amounts across three scopes. Never add nested populations. |
| C02 | Corporate 01_04_D, 01_12_F, 01_12_I and household 02_04 | Regional monthly issuance and complete year-to-date flows. These four direct routes need bindings. A national or activity-only table cannot substitute. |
| C03 | Industry 01_04_A and 01_05_A | Reuse the qualified industry engine for issuance, balance and overdue debt. Preserve industry selection and date before summing. |
| C04 | Household 02_05 | Six balance and arrears measures for all household lending. Mortgage debt is a nested perimeter. |
| M01 | Mortgage 02_14 and 02_18 | Total mortgages and the shared-construction agreement subset (DDU). Four measures per perimeter, plus compatible differences outside DDU. |
| M02 | Mortgage 02_11 and 02_16 for value, 02_10 and 02_15 for quantity | Total-currency monthly amounts, year-to-date amounts and monthly counts. These direct series require registration or demonstrated equivalence. |
| F01 | Funding 02_02, 02_04, 02_05, 02_07, 02_06 and 02_27 | Clients, organization accounts, corporate deposits, entrepreneur funds and two independently published household series with and without escrow. |
| F02 | Funding 02_28 | Separate ruble escrow balance. National 02_01 is a control. Distinguish the project-finance publication with its own definitions. |

The file family is part of the identity. Code 02_04 in funding is a different object from 02_04 in household lending. Statistics may locate a borrower, an office or another economic unit [E1]. Geographic agreement alone cannot establish equal coverage. Never infer lending activity from a bank's registered headquarters. Restrict 01_03_C and 01_12_A to their declared district-by-activity grain. Preserve published values separately from inferred industry cells.

For agriculture reuse `domains/cbr/calculations/industry/apk.py`. Let A be agriculture and hunting with relevant services, B the broader agriculture, hunting and forestry group, F food, beverages and tobacco, M agricultural and forestry machinery, W wood products. Compute forestry as B minus A, the forest sector as W plus forestry, then agriculture complex as A + F + M + forest sector. Preserve all five input checks even if algebra allows cancellation. Apply within the same territory, period, metric and currency. No component implies no qualified calculation.

For mortgages the four stock measures are ordinary debt, overdue debt, purchased claims and the portfolio including purchased claims. Overdue is already within debt. Preserve the publisher's portfolio value if supplied and retain any reconciliation. Outside DDU equals total minus DDU for the same measure, period, geography, definition, currency total and units. Do not equate it with a secondary-market classification. A missing operand, an incompatible vintage or a material negative difference needs a diagnostic. Nothing in that subtraction authorizes computing averages by difference. The base is exactly 3 populations times 7 measures. Separate currency rates and maturities are excluded.

The relevant dedicated corporate observations can live in `dataset.native` while `sdk/_space_sources_tables.py` writes `dataset.rows`. Add a tested projection to stored source records and a reload test for those publications. Generic tabular extraction in `domains/cbr/methods/interpretation/statistics.py` can identify physical rows while leaving a source-row identifier or a generated metric. Verify row, period, currency, unit, totals and label roles before promoting any such cell. Use data before the independent industry workbook renderer. A rendered workbook should never be the only interface to its calculations.

### 7.2. Additional methods worth retaining

| ID | Dedicated evidence | Scope decision |
| --- | --- | --- |
| PF | `cbr.project_finance.escrow` | Ten possible fields. Contract count and amount, debt, account count, accounts with balance, total balance, two district rates, revealed account count and amount. Restrict rates to their source level. Monthly release wording and cumulative wording produce different period semantics. |
| IP | `rosstat.socioeconomic_regions.industrial_production` | Month over previous month, month over same month last year and year to date over the corresponding period. Match archive member 01-01. The checked layouts accept June and August 2026 releases with historical columns for 2016 through 2026. |
| PO | `rosstat.population_municipalities` | Reviewed editions for 2022 through 2024 on 1 January. Use an explicit, qualified regional total. Avoid summing multiple municipal levels, settlements, cities and their parents. |
| RS | Regional statistical archives beyond 01-01 | Investment, financial results and wages need distinct archive members, frequencies, unit mappings and tests. One archive does not constitute one interpreted series. |
| MF | `minfin.subbud` | The checked interpretation has the national subject over regional budgets. Retain the scope. It cannot populate individual regions. |
| FR | `frg.regional.*` | Supplied issuance, card, mortgage and portfolio reports need reviewed table rules. File recognition alone cannot supply metrics. The residual category is admissible only as an explicit geographic row. |

In reviewed industrial excerpts, rows 5, 6, 7 and 94 over 2016 and 2026 produced 288 values or statuses, 216 reported and 72 blank. A key of metric, period, subject and perimeter collided eight times. Adding frequency removed all eight collisions. In January two comparison bases can share identical period boundaries. Retain `comparison_basis` explicitly. Population excerpts produced 468,340, 497,985 and 500,591 for Adygea on three January reference dates. Ten sample rows in 2024 contained nine distinct identifiers. Preserve the physical row and level. These checks cover excerpts, not entire archives.

## 8. Dates, missingness and the office-history decision

### 8.1. Choose one monthly axis before rendering

Retain the measured interval or as-of date, official release date when known, capture time, declared archive label, vintage, display date and information cutoff. For a retrospective rebuild allow the selected revision. For an as-known-at calculation reject later evidence even if it describes an earlier period. Unknown release time cannot establish historical availability.

| ID | Fact | Month-end rule |
| --- | --- | --- |
| DT-01 | Qualified opening balance on 1 April | 31 March, retaining the actual source date |
| DT-02 | March issuance | 31 March, with March as the period |
| DT-03 | January through March issuance | 31 March, preserving the interval. Use a published compatible cumulative value or all required monthly operands. |
| DT-04 | SME as of 10 March | 31 March by product convention. Treat the first atypical issue separately. |
| DT-05 | 1-YUR status on 1 April | 31 March. Display the liquidation figure at the same form cutoff with unresolved accumulation interval. |
| DT-06 | Official sector office table on 1 April | 31 March as a direct boundary observation. This is different from an arbitrary capture on 1 April. |
| DT-07 | Bank-level snapshot | Exact qualified month-end date in the evidence-only view. Preserve other snapshots for separately requested comparisons. |
| DT-08 | Population on 1 January | Previous 31 December when the closing interpretation is qualified. Leave intervening dates blank. |
| DT-09 | Industrial comparison | Last day of the reference period. A June cumulative index covers January through June. |

**Fix the first date of every workbook at 31 December 2019.** It is the opening comparison point for the analysis beginning 1 January 2020. Always include it exactly once in all three date sets. Build subsequent columns from January 2020 through the last fully closed month at the authorized cutoff, regardless of the earliest available file. A later source start masks values, never the date headers. An incremental refresh interval changes the work to perform, not the output horizon.

| ID | First columns | Last eligible date on 17 December 2026 | Date count |
| --- | --- | --- | ---: |
| M | 31 Dec 2019, 31 Jan 2020, 29 Feb 2020, 31 Mar 2020 | 30 Nov 2026 | 84 |
| Q | 31 Dec 2019, 31 Mar 2020, 30 Jun 2020 | 30 Sep 2026 | 28 |
| Y | 31 Dec 2019, 31 Dec 2020, 31 Dec 2021 | 31 Dec 2025 | 7 |

Apply a single date predicate to the common axis. Positional slicing starting in January would select the wrong months after the comparison column is added. A start parameter for a full build must admit December 2019. Keep analysis-start and first-display-date distinct. A full historical dataset can contain older supporting inputs without displaying extra years. A December monthly flow remains December. A cumulative December figure needs the annual observation or the full January through December 2019 support if derived. Missing evidence leaves the opening cell blank. Start 2020 accumulation afresh.

For the specified horizon the observed archive includes 84 legal-entity issues (8,000 rows, 71 issues with bankruptcy procedures), 84 SME issues (7,332 rows), and 84 territorial office issues (7,592 rows and 44,996 decoded component observations). Only 57 bank captures fall on or before the November closing date. Two match month ends, on 31 July 2025 and 30 November 2026. A matching archive label still requires a qualified date basis and applicable bank row.

| ID | Opening comparison cell | First 2020 close | Evidence |
| --- | ---: | ---: | --- |
| T1 | 3,744,617 | 3,723,626 | National non-ceased entities on 1 January and 1 February 2020 |
| T2 | blank | blank | Bankruptcy proceedings first appear at the 31 January 2021 display date. Thirteen initial monthly positions are blank. |
| T3 | 235,493 | 236,126 | Published liquidation fields at the same two form cutoffs |
| T4 | 5,924,681 | 5,916,906 | Sums of 85 regional SME totals on 10 December 2019 and 10 January 2020, calculated controls |
| T5 | 29,849 | 29,730 | Stationary offices computed from the six national component fields on 1 January and 1 February 2020 |
| T6 | blank | blank | No corresponding bank-specific snapshots in the examined archive |

Use a calendar convention agreed for the deployment. Freeze the evaluation date and timezone in the run. The cutoff here is an illustration of the last closed month, not a forecast of the availability of every measure.

Calendar arithmetic must include leap years. A December capture on the sixteenth cannot assert the thirty-first. Do not roll December flows into January cumulative values. A January-to-September index is neither a third-quarter index nor a sum of monthly percentages. Quarterly and annual workbooks preserve the same monthly column meanings by construction.

### 8.2. Historical absence is visible

The default proposal is **direct evidence**. With no supplied past bank snapshots, leave historical bank cells blank. A publication with a genuine historical series may still populate its covered dates. A bank-level capture cannot fill a different month by default. Keep the official sector boundary rule even when the bank archive is empty. Expose a last-observed date on the home sheet, including a recent mid-month capture that has no exact closing cell.

Preserve a separately named optional archive estimate policy for users needing continuity. Select direct evidence first, then the latest applicable past source date, then the earliest future date within seven calendar days only in a retrospective view with no eligible past observation. Do not allow this policy to create history before the first retained evidence for a new empty workspace. Flag the use of future data, original date, age, definition changes, bank succession, coverage breaks and explicit missing markers. Never carry an estimate into another estimate. The strict and estimated scopes need different edition selectors.

An availability simulation across 81 month ends from March 2020 through November 2026 used archive dates only. The last earlier or equal snapshot was more than 30 days old at 48 points, more than 90 days old at 21 and as old as 296 days. These are upper-bound availability examples, not proof that a particular bank row exists or is comparable. They explain why silent carry is inappropriate for a default reporting view.

### 8.3. Status is part of the cell

| ID | Evidence | Display and coverage |
| --- | --- | --- |
| V | Published value, including reported zero | Numeric, source coordinate required |
| Z | Structural zero | Numeric only under an explicit applicable rule, record the rule ID |
| D | Qualified calculation | Numeric, reference all operands and method version |
| E | Optional estimate | Numeric only in its own policy, with date, age and reason |
| M | Missing input or missing history | Blank, show expected source and remedy |
| NA | Outside the method, date or territory perimeter | Blank, exclude from the expected denominator |
| S | Withheld, blank or unresolved source symbol | Blank with literal token and source semantics preserved |
| U | Ambiguous row, conflicting revision, parse failure or unsupported schema | Quarantine the affected unit, keep a reason and indicate whether remaining coverage can be determined |

Build the applicability mask before measuring coverage. Denominators must not depend on observed rows. Separate direct, derived, estimated, missing, excluded and unresolved counts. Allow a known partial edition in a distinct scope when requested by the working profile. Reject unknown coverage, an invalid identity, a corrupt snapshot or conflicting coordinates that cannot be isolated. No inputs should return a preparation report instead of a misleading complete product. Keep the previous good release available.

## 9. From selected evidence to an immutable edition

### 9.1. Data contracts and selection

1. Resolve the scenario profile, geographic release, cutoff, calendar, information policy and expected cells. Calculate only the relevant source dependencies.
2. Inventory authorized input collections. Record series, slot, issue, carrier, checksum, revision, table and part, date basis, declared coverage, schema and source provenance. Select one completed group per logical delivery, with explicit replacement rules.
3. Reuse typed records where compatible. Otherwise decode the original or qualified readable once. Reject a CSV of unknown provenance. Associate each extracted observation with a workbook cell, HTML row, JSON pointer or CSV row and its raw token.
4. Align the source's subject role, code, literal label, parent and perimeter to the pinned registry. Keep alternate matches and failures. Authoritative evidence stays at the published level.
5. Declare an economic key of metric definition, population, reporting row, reference interval, frequency, basis, currency scope, unit and any bank or activity identifier. Resolve revisions before calculations. Equivalent sources may share a value with multiple proofs. Contradictions require a documented precedence rule or a conflict.
6. Compute compatible operands. Reconcile independently, then assign one cell to `(profile, sheet, row_id, display_end)`. A collision requires action. Refuse silent last-write-wins behavior. Generate all three axes from that same snapshot.
7. Stage, reopen and compare the books with the accepted matrix. Persist the three hashes, shared identity, input selection, registry and calculation versions, date axes, counts and evidence references. Commit the completed edition and only then update its selector.

For the legal-entity total at the national row on 30 November 2026 the input date is 1 December, measure `le_not_ceased__all` and value 3,032,391. Its path to the monthly cell includes the input digest, exact row, total category, field and date rule. No November column belongs in the quarter or year projections. At a shared December closing date all three refer to one observation ID.

### 9.2. Revisions and recovery

Separate a logical scope from a run ID and the selected immutable content. A growing history must not create an unrelated product identity on each later cutoff. Pin an exact edition for links in a report. A corrected March amount invalidates March and affected cumulative totals through December, plus all projections containing changed columns. A changed regional perimeter invalidates the dependent geographic joins and totals. Renaming a label should not trigger a network refresh.

Use per-partition progress and a resumable journal for acquisition, decode, alignment, coverage, calculation, rendering, verification and commit. Notify only from recorded transitions. Observers cannot decide publication success. If interruption occurs after writing two books, readers still receive the previous complete edition. On restart validate staged hashes against the selected inputs and resume only compatible work. A separate export can package a directory or selected members on demand.

## 10. Scale, technical ownership and delivery sequence

### 10.1. Measured workbook limits

At the 17 December 2026 cutoff the 132-tab profile already has 1,133,412 possible monthly coordinates and 1,605,667 across the three books. This exceeds a single million-member expectation set. For 131 metrics, 103 rows and 120 months there are 1,619,160 possible monthly cells and 2,293,810 displayed coordinates across 120, 40 and 10 dates. At 240 months the monthly grid is 3,238,320. These are geometric bounds, not expected counts of applicable observations.

A local synthetic test used XlsxWriter 3.3.5 in constant-memory mode, 132 sheets including navigation, 103 rows, two identifier columns, real dates, internal links and deterministic dense integers from zero through 9,999,999. Openpyxl 3.1.5 reopened the names and dimensions. ZIP CRC checks passed. This tests carrier size, not actual data validation or deployed performance.

| ID | Monthly, quarterly, annual dates | XLSX sizes in MiB | ZIP members per book |
| --- | --- | --- | ---: |
| B26 | 84, 28, 7 | 8.32 / 3.03 / 0.98 | 140 |
| B10 | 120, 40, 10 | 11.74 / 4.16 / 1.28 | 140 |
| B20 | 240, 80, 20 | 23.31 / 7.95 / 2.25 | 140 |

B26 uses the revised catalogue names and actual month-end grid. B10 and B20 are separate dense capacity probes with equivalent tab counts and illustrative headings. The pilot admits 32 territories, 240 months, 100,000 input observations and a bounded expectation set of one million members. It applies 16 MiB per source file, 512 MiB to selected inputs, a 16 MiB book ceiling and 24 ZIP parts. Even a small book fails the structural cap. A compressed sparse workbook can still imply a large grid. Keep explicit input and output limits, derive package expectations from the profile, and validate both compressed and expanded content.

Partition by source edition, metric and period range. Decode a rolling source once. Stream sheet rows in profile order from a sorted relation and use a compact status bitmap or bounded coordinate batches. Persist partition digests and evidence locators instead of a giant JSON copy of every cell. Reopen one workbook and compare one sheet at a time. Avoid a full matrix lookup, a full tuple projection and a second copy for the index simultaneously. Preserve exact decimal evidence while verifying Excel's numeric representation within the declared unit precision.

### 10.2. Implementation packages

| ID | Owner and change | Exit evidence |
| --- | --- | --- |
| I1 | Shared geography, reviewed resources and public list operations | Versioned profile, short labels, dated context, source-only cases, deterministic replay and unknown-label report |
| I2 | Space selection and prepared inputs | Mixed perimeters, multiple members per issue, native and retained forms, exact rebuild without network |
| I3 | Product engine and writer | Multiple metrics per series, calendar projection, explicit applicability, scalable verification and edition proof |
| I4 | FNS and service network | Three legal totals, nine plus three SME measures, historical office compositions and independent bank snapshots |
| I5 | Project finance, industrial production, population and corporate methods | Regionalized native records, repeated code tests, agricultural formula, stored record parity |
| I6 | Funding, household and mortgage bindings | Reviewed 37 existing-layout positions, 33 additional direct-route positions, only aggregate mortgage data |
| I7 | All hosts | Equivalent matrix and statuses on identical frozen inputs. One-click update or local build. Missing-input guidance and restart tests. |

Start with a vertical slice spanning one manually supplied tax issue, one territorial office issue and a retained bank snapshot. Include both a district and its nested subjects. This tests the shared boundary before expanding the source count. A host should never need its own copy of an alias table, an economic formula or a path tree.

## 11. Acceptance cases

| ID | Test | Observable result |
| --- | --- | --- |
| A01 | Resolve an arbitrary list with duplicate names, mixed spelling, empty and ambiguous items | Stable positions and length. No silent replacement of an unknown with the residual category. |
| A02 | Decode 0105A, then a different office layout | Ordered 96-row fixture, 103 display rows, 85 compatible map features. Source-only entities remain traceable. |
| A03 | Same label in two sources, repeated code 50 and historical district | No double counting, crosswalk decision per edition, explicit uncovered values. |
| A04 | Rebuild identical mixed inputs in restricted Jupyter, Colab and a corpus workspace | Same metric, row, period, unit, value, status, rule and evidence identity, allowing different absolute roots. |
| A05 | Offline after restart, then CBR-only mode with missing tax files | Zero unauthorized requests. Manual folder guidance, known partial state, no full tree creation. |
| A06 | Empty bank archive plus one current capture | Historical bank blanks, independently qualified sector dates and no fabricated zero. |
| A07 | Real March and April 2022 tables, August 2026 footnote | 26,536 and 26,318 stationary locations. Flag the footnote with its affected coordinate. |
| A08 | Legal-entity history before February 2021, including opening 31 December 2019 | Thirteen initial procedure blanks, three sheets only. No implied new bankruptcy flow. |
| A09 | Mortgage file includes all currencies, rubles and foreign currencies | Only published aggregate operands reach the calculation. Twenty-one base sheets. No split-specific work or fallback. |
| A10 | One activity component absent or one month missing from a derived cumulative flow | Missing aggregate with explicit reason. Other valid series remain usable. |
| A11 | Opening comparison date, leap day, December boundaries and revision | Calendar subsets exact, no carry across an unapproved boundary, common dates equal. |
| A12 | Multiple source revisions, partial delivery, changed registry, concurrent run or interruption | A pinned build is stable. No replacement of complete output by an invalid or partial edition. |
| A13 | Large dense and sparse books with legal and excessive part counts | Check the expected XML members, bounded storage, formulas, dates, numeric values, navigation and coordinate coverage. |

## 12. Ordered territory profile

The compact tokens below identify proposed statistical rows. The pair of token and perimeter is stable within a registry version. Display group is for navigation only. The final column measures the localized short name in characters, not the width of the map label. Test actual label rendering on the target map. Keep the two historical tax-only identities outside this display order.

| Order | Territory token | Perimeter | Display group | Map 0105A | Short label length |
| --- | --- | --- | --- | --- | --- |
| 1 | ru | source-declared | none | no | 2 |
| 2 | fd-central | source-district | ru | no | 3 |
| 3 | belgorod | subject | fd-central | yes | 12 |
| 4 | bryansk | subject | fd-central | yes | 8 |
| 5 | vladimir | subject | fd-central | yes | 12 |
| 6 | voronezh | subject | fd-central | yes | 11 |
| 7 | ivanovo | subject | fd-central | yes | 10 |
| 8 | kaluga | subject | fd-central | yes | 9 |
| 9 | kostroma | subject | fd-central | yes | 11 |
| 10 | kursk | subject | fd-central | yes | 7 |
| 11 | lipetsk | subject | fd-central | yes | 8 |
| 12 | moscow-oblast | subject | fd-central | yes | 10 |
| 13 | orel | subject | fd-central | yes | 9 |
| 14 | ryazan | subject | fd-central | yes | 9 |
| 15 | smolensk | subject | fd-central | yes | 10 |
| 16 | tambov | subject | fd-central | yes | 10 |
| 17 | tver | subject | fd-central | yes | 8 |
| 18 | tula | subject | fd-central | yes | 8 |
| 19 | yaroslavl | subject | fd-central | yes | 11 |
| 20 | moscow | subject | fd-central | yes | 6 |
| 21 | fd-northwestern | source-district | ru | no | 4 |
| 22 | karelia | subject | fd-northwestern | yes | 7 |
| 23 | komi | subject | fd-northwestern | yes | 4 |
| 24 | arkhangelsk | with-nao | fd-northwestern | no | 10 |
| 25 | nenets | subject | fd-northwestern | yes | 3 |
| 26 | arkhangelsk | without-nao | fd-northwestern | yes | 12 |
| 27 | vologda | subject | fd-northwestern | yes | 11 |
| 28 | kaliningrad | subject | fd-northwestern | yes | 10 |
| 29 | leningrad | subject | fd-northwestern | yes | 9 |
| 30 | murmansk | subject | fd-northwestern | yes | 10 |
| 31 | novgorod | subject | fd-northwestern | yes | 12 |
| 32 | pskov | subject | fd-northwestern | yes | 9 |
| 33 | saint-petersburg | subject | fd-northwestern | yes | 3 |
| 34 | fd-southern | source-district | ru | no | 3 |
| 35 | adygea | subject | fd-southern | yes | 6 |
| 36 | kalmykia | subject | fd-southern | yes | 8 |
| 37 | crimea | subject | fd-southern | yes | 4 |
| 38 | krasnodar | subject | fd-southern | yes | 12 |
| 39 | astrakhan | subject | fd-southern | yes | 12 |
| 40 | volgograd | subject | fd-southern | yes | 10 |
| 41 | rostov | subject | fd-southern | yes | 10 |
| 42 | sevastopol | subject | fd-southern | yes | 11 |
| 43 | fd-north-caucasian | source-district | ru | no | 4 |
| 44 | dagestan | subject | fd-north-caucasian | yes | 8 |
| 45 | ingushetia | subject | fd-north-caucasian | yes | 9 |
| 46 | kabardino-balkaria | subject | fd-north-caucasian | yes | 12 |
| 47 | karachay-cherkessia | subject | fd-north-caucasian | yes | 12 |
| 48 | north-ossetia | subject | fd-north-caucasian | yes | 11 |
| 49 | chechnya | subject | fd-north-caucasian | yes | 5 |
| 50 | stavropol | subject | fd-north-caucasian | yes | 11 |
| 51 | fd-volga | source-district | ru | no | 3 |
| 52 | bashkortostan | subject | fd-volga | yes | 12 |
| 53 | mari-el | subject | fd-volga | yes | 8 |
| 54 | mordovia | subject | fd-volga | yes | 8 |
| 55 | tatarstan | subject | fd-volga | yes | 9 |
| 56 | udmurtia | subject | fd-volga | yes | 8 |
| 57 | chuvashia | subject | fd-volga | yes | 7 |
| 58 | perm | subject | fd-volga | yes | 10 |
| 59 | kirov | subject | fd-volga | yes | 9 |
| 60 | nizhny-novgorod | subject | fd-volga | yes | 10 |
| 61 | orenburg | subject | fd-volga | yes | 12 |
| 62 | penza | subject | fd-volga | yes | 10 |
| 63 | samara | subject | fd-volga | yes | 9 |
| 64 | saratov | subject | fd-volga | yes | 11 |
| 65 | ulyanovsk | subject | fd-volga | yes | 11 |
| 66 | fd-ural | source-district | ru | no | 3 |
| 67 | kurgan | subject | fd-ural | yes | 10 |
| 68 | sverdlovsk | subject | fd-ural | yes | 12 |
| 69 | tyumen | with-khmao-yanao | fd-ural | no | 9 |
| 70 | khanty-mansi | subject | fd-ural | yes | 9 |
| 71 | yamal-nenets | subject | fd-ural | yes | 4 |
| 72 | tyumen | without-khmao-yanao | fd-ural | yes | 11 |
| 73 | chelyabinsk | subject | fd-ural | yes | 11 |
| 74 | fd-siberian | source-district | ru | no | 3 |
| 75 | altai-republic | subject | fd-siberian | yes | 11 |
| 76 | tuva | subject | fd-siberian | yes | 4 |
| 77 | khakassia | subject | fd-siberian | yes | 7 |
| 78 | altai-krai | subject | fd-siberian | yes | 9 |
| 79 | krasnoyarsk | subject | fd-siberian | yes | 13 |
| 80 | irkutsk | subject | fd-siberian | yes | 9 |
| 81 | kemerovo | subject | fd-siberian | yes | 7 |
| 82 | novosibirsk | subject | fd-siberian | yes | 10 |
| 83 | omsk | subject | fd-siberian | yes | 6 |
| 84 | tomsk | subject | fd-siberian | yes | 7 |
| 85 | fd-far-eastern | source-district | ru | no | 3 |
| 86 | buryatia | subject | fd-far-eastern | yes | 7 |
| 87 | sakha | subject | fd-far-eastern | yes | 6 |
| 88 | zabaykalsky | subject | fd-far-eastern | yes | 10 |
| 89 | kamchatka | subject | fd-far-eastern | yes | 8 |
| 90 | primorye | subject | fd-far-eastern | yes | 8 |
| 91 | khabarovsk | subject | fd-far-eastern | yes | 12 |
| 92 | amur | subject | fd-far-eastern | yes | 8 |
| 93 | magadan | subject | fd-far-eastern | yes | 11 |
| 94 | sakhalin | subject | fd-far-eastern | yes | 11 |
| 95 | jewish-ao | subject | fd-far-eastern | yes | 12 |
| 96 | chukotka | subject | fd-far-eastern | yes | 7 |
| 97 | zaporizhzhia | subject | none | no | 11 |
| 98 | donetsk | subject | none | no | 3 |
| 99 | luhansk | subject | none | no | 3 |
| 100 | kherson | subject | none | no | 10 |
| 101 | fd-crimean-historical | historical | none | no | 11 |
| 102 | abroad | source-abroad | none | no | 10 |
| 103 | other | source-other | none | no | 6 |

## 13. Metric catalogue

Keys 1 through 132 define the revised base in display order. Keys 133 through 145 are additional candidates from dedicated methods. Keys 146 through 148 are optional counts. A binding class indicates the nearest implementation dependency described in section 1. Domain indicates a component method and still requires qualification. A publication gap refers to the checked direct route. These research keys carry no API compatibility claim.

| No. | Metric or navigation key | Binding class |
| --- | --- | --- |
| 1 | `home` | navigation |
| 2 | `credit.corp.debt.total` | domain |
| 3 | `credit.corp.debt.rub` | domain |
| 4 | `credit.corp.debt.source_fx` | domain |
| 5 | `credit.corp.overdue.total` | domain |
| 6 | `credit.corp.overdue.rub` | domain |
| 7 | `credit.corp.overdue.source_fx` | domain |
| 8 | `credit.corp.issued.total` | publication gap |
| 9 | `credit.corp.issued.rub` | publication gap |
| 10 | `credit.corp.issued.source_fx` | publication gap |
| 11 | `credit.corp.issued_ytd.total` | publication gap |
| 12 | `credit.corp.issued_ytd.rub` | publication gap |
| 13 | `credit.corp.issued_ytd.source_fx` | publication gap |
| 14 | `credit.sme.debt.total` | domain |
| 15 | `credit.sme.debt.rub` | domain |
| 16 | `credit.sme.debt.source_fx` | domain |
| 17 | `credit.sme.overdue.total` | domain |
| 18 | `credit.sme.overdue.rub` | domain |
| 19 | `credit.sme.overdue.source_fx` | domain |
| 20 | `credit.sme.issued.total` | publication gap |
| 21 | `credit.sme.issued.rub` | publication gap |
| 22 | `credit.sme.issued.source_fx` | publication gap |
| 23 | `credit.sme.issued_ytd.total` | publication gap |
| 24 | `credit.sme.issued_ytd.rub` | publication gap |
| 25 | `credit.sme.issued_ytd.source_fx` | publication gap |
| 26 | `credit.sme_ip.debt.total` | domain |
| 27 | `credit.sme_ip.debt.rub` | domain |
| 28 | `credit.sme_ip.debt.source_fx` | domain |
| 29 | `credit.sme_ip.overdue.total` | domain |
| 30 | `credit.sme_ip.overdue.rub` | domain |
| 31 | `credit.sme_ip.overdue.source_fx` | domain |
| 32 | `credit.sme_ip.issued.total` | publication gap |
| 33 | `credit.sme_ip.issued.rub` | publication gap |
| 34 | `credit.sme_ip.issued.source_fx` | publication gap |
| 35 | `credit.sme_ip.issued_ytd.total` | publication gap |
| 36 | `credit.sme_ip.issued_ytd.rub` | publication gap |
| 37 | `credit.sme_ip.issued_ytd.source_fx` | publication gap |
| 38 | `credit.apk.debt.total` | domain |
| 39 | `credit.apk.debt.rub` | domain |
| 40 | `credit.apk.debt.source_fx` | domain |
| 41 | `credit.apk.overdue.total` | domain |
| 42 | `credit.apk.overdue.rub` | domain |
| 43 | `credit.apk.overdue.source_fx` | domain |
| 44 | `credit.apk.issued.total` | domain |
| 45 | `credit.apk.issued.rub` | domain |
| 46 | `credit.apk.issued.source_fx` | domain |
| 47 | `credit.apk.issued_ytd.total` | domain |
| 48 | `credit.apk.issued_ytd.rub` | domain |
| 49 | `credit.apk.issued_ytd.source_fx` | domain |
| 50 | `credit.households.debt.total` | layout |
| 51 | `credit.households.debt.rub` | layout |
| 52 | `credit.households.debt.source_fx` | layout |
| 53 | `credit.households.overdue.total` | layout |
| 54 | `credit.households.overdue.rub` | layout |
| 55 | `credit.households.overdue.source_fx` | layout |
| 56 | `credit.households.issued.total` | publication gap |
| 57 | `credit.households.issued.rub` | publication gap |
| 58 | `credit.households.issued.source_fx` | publication gap |
| 59 | `credit.households.issued_ytd.total` | publication gap |
| 60 | `credit.households.issued_ytd.rub` | publication gap |
| 61 | `credit.households.issued_ytd.source_fx` | publication gap |
| 62 | `mortgage.all.debt.total` | layout |
| 63 | `mortgage.all.overdue.total` | layout |
| 64 | `mortgage.all.claims.total` | layout |
| 65 | `mortgage.all.debt_with_claims.total` | layout |
| 66 | `mortgage.ddu.debt.total` | layout |
| 67 | `mortgage.ddu.overdue.total` | layout |
| 68 | `mortgage.ddu.claims.total` | layout |
| 69 | `mortgage.ddu.debt_with_claims.total` | layout |
| 70 | `mortgage.non_ddu.debt.total` | layout |
| 71 | `mortgage.non_ddu.overdue.total` | layout |
| 72 | `mortgage.non_ddu.claims.total` | layout |
| 73 | `mortgage.non_ddu.debt_with_claims.total` | layout |
| 74 | `mortgage.all.issued.total` | publication gap |
| 75 | `mortgage.all.issued_ytd.total` | publication gap |
| 76 | `mortgage.all.count.total` | publication gap |
| 77 | `mortgage.ddu.issued.total` | publication gap |
| 78 | `mortgage.ddu.issued_ytd.total` | publication gap |
| 79 | `mortgage.ddu.count.total` | publication gap |
| 80 | `mortgage.non_ddu.issued.total` | publication gap |
| 81 | `mortgage.non_ddu.issued_ytd.total` | publication gap |
| 82 | `mortgage.non_ddu.count.total` | publication gap |
| 83 | `funding.funds_clients.total` | layout |
| 84 | `funding.funds_clients.rub` | layout |
| 85 | `funding.funds_clients.source_fx` | layout |
| 86 | `funding.funds_org.total` | layout |
| 87 | `funding.funds_org.rub` | layout |
| 88 | `funding.funds_org.source_fx` | layout |
| 89 | `funding.dep_corp.total` | layout |
| 90 | `funding.dep_corp.rub` | layout |
| 91 | `funding.dep_corp.source_fx` | layout |
| 92 | `funding.dep_entrepreneur.total` | layout |
| 93 | `funding.dep_entrepreneur.rub` | layout |
| 94 | `funding.dep_entrepreneur.source_fx` | layout |
| 95 | `funding.dep_ind.total` | layout |
| 96 | `funding.dep_ind.rub` | layout |
| 97 | `funding.dep_ind.source_fx` | layout |
| 98 | `funding.dep_ind_no_escrow.total` | layout |
| 99 | `funding.dep_ind_no_escrow.rub` | layout |
| 100 | `funding.dep_ind_no_escrow.source_fx` | layout |
| 101 | `funding.escrow_accounts.rub` | layout |
| 102 | `fns.1yur.all.not_ceased` | domain |
| 103 | `fns.1yur.all.bankruptcy_proceedings` | domain |
| 104 | `fns.1yur.all.ceased_bankruptcy_liquidation` | domain |
| 105 | `fns.sme.cnt_total` | domain |
| 106 | `fns.sme.cnt_ul_total` | domain |
| 107 | `fns.sme.cnt_ip_total` | domain |
| 108 | `fns.sme.cnt_ul_micro` | domain |
| 109 | `fns.sme.cnt_ul_mini` | domain |
| 110 | `fns.sme.cnt_ul_normal` | domain |
| 111 | `fns.sme.cnt_ip_micro` | domain |
| 112 | `fns.sme.cnt_ip_mini` | domain |
| 113 | `fns.sme.cnt_ip_normal` | domain |
| 114 | `fns.sme.all_micro` | domain |
| 115 | `fns.sme.all_mini` | domain |
| 116 | `fns.sme.all_normal` | domain |
| 117 | `offices.stationary` | office |
| 118 | `offices.mobile` | office |
| 119 | `offices.total_service` | office |
| 120 | `offices.bank.1481.stationary` | office |
| 121 | `offices.bank.1000.stationary` | office |
| 122 | `offices.bank.354.stationary` | office |
| 123 | `offices.bank.3251.stationary` | office |
| 124 | `offices.bank.1326.stationary` | office |
| 125 | `offices.bank.2673.stationary` | office |
| 126 | `offices.bank.963.stationary` | office |
| 127 | `offices.bank.2312.stationary` | office |
| 128 | `offices.bank.1978.stationary` | office |
| 129 | `offices.bank.3542.stationary` | office |
| 130 | `offices.bank.3027.stationary` | office |
| 131 | `offices.bank.841.stationary` | office |
| 132 | `population.permanent` | perimeter |
| 133 | `project_finance.active_credit_contracts_count` | domain |
| 134 | `project_finance.active_credit_contracts_amount_mln_rub` | domain |
| 135 | `project_finance.debt_mln_rub` | domain |
| 136 | `project_finance.escrow_accounts_count` | domain |
| 137 | `project_finance.escrow_accounts_with_balance_count` | domain |
| 138 | `project_finance.escrow_balance_mln_rub` | domain |
| 139 | `project_finance.weighted_rate_federal_district_percent` | domain |
| 140 | `project_finance.average_rate_federal_district_percent` | domain |
| 141 | `project_finance.revealed_escrow_accounts_count` | domain |
| 142 | `project_finance.revealed_escrow_amount_mln_rub` | domain |
| 143 | `industrial_production.mom` | domain |
| 144 | `industrial_production.yoy` | domain |
| 145 | `industrial_production.ytd` | domain |
| 146 | `mortgage.all.count_ytd.total` | publication gap |
| 147 | `mortgage.ddu.count_ytd.total` | publication gap |
| 148 | `mortgage.non_ddu.count_ytd.total` | publication gap |

## 14. External evidence

| ID | Public evidence | Specific use |
| --- | --- | --- |
| E1 | [Bank of Russia, methodology for lending and funding tables](https://www.cbr.ru/statistics/pdko/sors/summary_methodology/) | Borrower geography depends on registration, relevant branch or residence rules. A shared geographic ID does not imply the same assignment basis as a branch address. |
| E2 | [Bank of Russia, housing and mortgage lending methodology](https://www.cbr.ru/statistics/pdko/Mortgage/sum_meth_hl/) | Distinguishes housing credit, mortgage credit and loans secured by rights under shared-construction agreements. The total-only selection is a product decision. |
| E3 | [Bank of Russia Statistical Bulletin, June 2022, printed page 88, table and footnote 1](https://www.cbr.ru/Collection/Collection/File/42147/Bbs2206r.pdf#page=90) | The April 2022 reclassification accounts for the discontinuity in additional offices and the disappearance of three separate categories. |
| E4 | [Bank of Russia, mobile office announcement](https://www.cbr.ru/press/event/?id=14684) | The 1 October 2023 transition changed the designation of mobile cash points and the permitted service range. |
| E5 | [Bank of Russia, credit institution subdivisions by region](https://www.cbr.ru/banking_sector/credit/cstat/) | The public table identifies a bank by registration number and exposes head offices, branches, additional offices and a total by region. The live page alone cannot attest to past captures. |
| E6 | [Federal Tax Service, SME register statistics](https://rmsp.nalog.ru/statistics.html) | The register distinguishes business-size and entity-type categories. The end-of-month display policy is a mart convention. |
