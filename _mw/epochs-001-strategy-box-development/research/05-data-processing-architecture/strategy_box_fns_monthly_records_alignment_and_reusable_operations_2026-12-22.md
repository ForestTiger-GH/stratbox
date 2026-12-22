# From monthly FNS releases to comparable observations in Stratbox

**22 December 2026 · Research and implementation proposal · Form 1-YUR, SME register, records, alignment, Wiki, Universe and delivery**

**Keep the two FNS series independent and make their observations reusable.** A user asking for legal entities in bankruptcy proceedings and corporate microenterprises in Tula Oblast should be able to request either measure or both. The answer for the common reporting date 1 December 2026 is 243 and 13,169. The first count was measured on 1 December, the second on 10 November. A correct table must preserve both source dates even when the presentation uses one column. The same two observations should support a spreadsheet, a slide and a later model contribution.

The central change is to complete the existing `operation.observations.align` and make it available from every qualified records entrance. The domain supplies dated definitions, selection and calendar rules. Shared actions supply a common way to run them, check the results, retain selected outputs and deliver files. Findings combine source inspection with independent checks of 304 archived statistical tables. The proposed capabilities are design work. They add no scenario, cascade, database service or deployment.

## Contents

1. **The requested answer** shows what a user selects and what one observation carries.
2. **Evidence from the archive** measures coverage, numerical checks and the cost of a naive join.
3. **Where the current routes disagree** traces the direct, managed, regional and model paths.
4. **Action boundaries** assigns each result to a callable command or operation.
5. **Publication and update rules** separates discovery, availability, retrieval and revision choice.
6. **Form 1-YUR** defines the selected part, historical fields, controls and admission limits.
7. **SME register** separates legal entities, entrepreneurs, totals and derived values.
8. **Records that work independently** specifies compact tables and their inverse reading.
9. **One domain dictionary and one observation contract** defines identities, names and statistical dimensions.
10. **Time and territory** sets out forward and inverse calendar rules and safe joins.
11. **Permitted routes and delivery** enumerates independently selectable outputs and retention policies.
12. **Execution of a combined request** shows sharing, bounded concurrency and recovery.
13. **Wiki and Universe** defines two consumers of the same observations.
14. **Operating environments** applies the design to Tabularium and disconnected or connected hosts.
15. **Implementation and acceptance** orders the changes and supplies measurable tests.
16. **Applying the method to other publishers** transfers the principles to lending workbooks and KEP2.
17. **External evidence** identifies the publication and methodology behind each source claim.

## 1. The requested answer

### 1.1 Start with the two statistical questions

For an example monthly panel, choose Tula Oblast, territory code `71` within the relevant FNS series. Request a common boundary of 1 December 2026. A report organized by month-end can display 30 November 2026. These are selection and display choices. The observations below are drawn from actual source-derived regional rows.

| Case | Source and selected population | Source date | Aligned date | Value in entities | Basis |
|---|---|---|---|---:|---|
| Y1 | 1-YUR, all legal forms, entities that have not ceased activity | 2026-12-01 | 2026-12-01 | 22,134 | Reported |
| Y2 | 1-YUR, all legal forms, entities in bankruptcy proceedings | 2026-12-01 | 2026-12-01 | 243 | Reported subset of Y1 |
| Y3 | 1-YUR, cessations through bankruptcy liquidation | 2026-12-01 | 2026-12-01 | 2,131 | Published count, accumulation interval unresolved |
| S1 | SME register, legal entities, micro | 2026-11-10 | 2026-12-01 | 13,169 | Reported |
| S2 | SME register, legal entities, small | 2026-11-10 | 2026-12-01 | 1,598 | Reported |
| S3 | SME register, legal entities, medium | 2026-11-10 | 2026-12-01 | 163 | Reported |
| S4 | SME register, legal entities, all sizes | 2026-11-10 | 2026-12-01 | 14,930 | Sum of S1, S2 and S3 in this archive projection |
| S5 | SME register, legal entities and individual entrepreneurs, all sizes | 2026-11-10 | 2026-12-01 | 55,964 | Reported overall count |

The original JSON can contain a reported S4. The archived table used here retains its components. A calculation from this table must keep its own origin even if the answer agrees with a later recovery of the published subtotal. The 40,739 individual microentrepreneurs in the same row are outside S1. A request for all microenterprises would produce 53,908 instead of 13,169. The population choice changes the fact.

### 1.2 Separate four user choices

| Axis | Question | Example |
|---|---|---|
| Q1 | What information is required? | Y2 and S1, by region, on the December boundary |
| Q2 | Which evidence may supply it? | Approved saved records, saved originals, supplied bytes, authorized publisher or a pinned model selection |
| Q3 | What must remain after completion? | Only the workbook, the source tables as well, the exact publications as well, or just a returned value |
| Q4 | What should the recipient receive? | Selected files, one ZIP or the resulting values in the calling session |

Resolve these choices separately. A request for Y2 alone has no dependency on the SME register. A request for a ZIP of two sources has no dependency on numerical interpretation. A request for the two measures on one slide needs interpretation even when neither intermediate table is saved.

### 1.3 One semantic step after records

```mermaid
flowchart TD
    E["External publication"] --> O["Exact original"]
    E --> R["Validated source table"]
    O --> R
    F["Existing records file"] --> R
    R --> A["Domain alignment"]
    A --> W["Wiki representation"]
    A --> U["Model admission"]
    U --> S["Pinned Universe selection"]
    S --> W
```

Here R can be a transient value or a durable table. A is an operation result with statistical meaning. It creates no additional storage level. The acquisition of exact bytes can feed both O and R in a single run. A decoded workbook or a JSON array is a parser input. Neither FNS source needs an AI transcription or a file under `readables`. Delivery can branch from each requested artifact independently.

## 2. Evidence from the archive

### 2.1 Scope and checks performed

The independent data check covered the two monthly Tabularium series available on 22 December 2026 through their December observations. It read each dated CSV separately. The date sets were cross-checked against the publication events, collapsing multiple events for one reference date. For each file the checks required a unique header, the declared identifying columns, uniform row width, a nonempty territory name, digit strings for nonempty codes, uniqueness of the code and name pair, and nonnegative integral value tokens. All files in this bounded sample used unquoted fields and LF line endings. A production reader still needs proper CSV quoting support.

| Test | Form 1-YUR | SME register |
|---|---:|---:|
| A01 · Dates | 179 of 180 monthly positions from 2012-01-01 to 2026-12-01 | 125 from 2016-08-01 to 2026-12-10 |
| A02 · Territory rows including published aggregates where present | 17,096 | 10,814 |
| A03 · Numeric fields across all rows | 1,060,606 | 75,698 |
| A04 · Explicit numeric zeros | 266,106 | 2,020 |
| A05 · Distinct ordered header layouts | 7 | 1 |
| A06 · Files with a repeated nonempty code | 85 | 0 |
| A07 · Rows lost by keeping only one occurrence of each nonempty code in each file | 128 | 0 |
| A08 · Blank numeric cells within the actual headers | 0 | 0 |

A missing column still matters. For the three all-legal-form measures, 40,983 values are available across 51,288 potential cells. The 10,305 other positions precede publication of the proceedings column in this archive. Filling them with zero would manufacture a history of no bankruptcy proceedings. The 1 July 2015 gap contributes no table at all. It is an archive coverage gap for reviewed Part I.

The three selected measures account for 3.86% of all numeric fields in the 1-YUR archive. Retain the selected values and the controls needed to accept them. This ratio describes output selectivity. It gives no direct estimate of elapsed time saved when an XLS reader must decode the entire workbook.

### 2.2 Cross-checks across all rows

| Test | Method | Observed result and limit |
|---|---|---|
| A09 | Compare the all-forms count to the sum of commercial and nonprofit counts for each of the three measures whenever all three fields exist. | 40,797 equalities checked, zero differences. The sparse June 2019 edition lacks the two components. |
| A10 | Check proceedings against entities that have not ceased activity for the same published geography and date. | All 6,791 available comparisons satisfy the subset bound. |
| A11 | Compare the register total to all six disjoint size and entity components on each territory row. | 10,814 equalities checked, zero differences. The CSV alone cannot establish independently published legal-entity or entrepreneur subtotals. |
| A12 | Compare the set of retained indicator prefixes by date in the publication evidence with the dated mapping. | 85 dates use 01 and 11, 23 use 01 and 12, 24 use 01, 09 and 13, and 47 use 01, 08 and 12. All 179 match. |
| A13 | Inspect adjacent published liquidation counts before inferring a cumulative series. | The national value falls from 249,949 to 227,557 between February and March 2019. Tula falls from 1,863 to 1,732. The layout also changes. A simple difference would imply negative liquidations. |

The observations establish useful regression targets. They cannot certify the primary publications, prove a cause for a discontinuity or establish the meaning of an unresolved interval. Original workbooks and HTTP responses were not replayed through Python in this research. Implementation findings below are static. Numerical checks were performed on the retained tables independently of the Stratbox runtime.

### 2.3 A deliberate failure experiment with territory codes

Move only the 124 tenth-day SME issues to the following first day. Withhold the exceptional first issue from this experiment. Match those 124 dates to the 1-YUR archive. There are 123 common dates, from 1 October 2016 through 1 December 2026. The December 2026 SME release belongs to January 2027, outside the available 1-YUR range. For a panel specifically requiring proceedings, only 71 common dates contain that column.

For each of the 10,641 SME rows on the 123 common dates, count the 1-YUR rows with an equal nonempty code. This deliberately weak rule illustrates the risk before any geographic adjudication.

| Test | Result | Interpretation |
|---|---:|---|
| J1 · SME rows with at least one match | 10,522 | Matching codes give candidates, with geographic comparability still open. |
| J2 · SME rows with no match | 119 | Code 83 accounts for 115. Codes 90, 93, 94 and 95 account for one each. |
| J3 · SME rows with two matches | 29 | Each ambiguity concerns code 50. |
| J4 · Rows produced by a naive inner join | 10,551 | 10,522 plus 29 duplicates. The excess and the omissions conceal one another. |

On 1 April 2013, code 50 describes both Moscow Oblast including Baikonur (222,573) and Moscow Oblast alone (222,190). Across the entire 1-YUR history, the excess code occurrences split into 85 for code 50 and 43 for code 29. Code identity fails even within a single publication. Geography requires a dated perimeter. Section 10 gives the acceptance rule.

## 3. Where the current routes disagree

### 3.1 Existing capabilities worth preserving

Implementation locators in this study are relative to `src/stratbox/` unless prefixed with `tests/`. The inspection scope is 22 December 2026. The standard action manifests declare 98 commands, 52 operations, seven scenarios and two cascades. The two FNS series already share standard action identifiers. `domains/fns/routes.py` binds `fns.1yur` to `main` and `legal-entities`, and `fns.sme` to `statistics` and `counters`. Both use a daily partition for monthly issues. Their common directory suffixes are `russia/authorities/fns/1yur` and `russia/authorities/fns/sme`.

The six positions already have a complete transition matrix in `shared/data/space/positions.py`. It classifies E → R as direct and E → W or E → U as composed. A transient intermediate is still required to satisfy its own statistical contract. `actions/operations/_transitions.py:130–174` currently infers a position from port names, including assigning technical tables to readables. Record the input basis explicitly so a decoded JSON object can travel without creating a spurious transcription requirement.

### 3.2 The same request passes through different owners

| Finding | Current behavior | Required change |
|---|---|---|
| F01 | `actions/scenarios/series/_recipe.py:10–55` accepts material, physical evidence, tables or a dataset. It aligns only on request, then retains or ingests the selected dataset. | Keep separate handles for source and aligned values. Retaining R always selects the former. A product requiring alignment declares that dependency. |
| F02 | `sdk/space/execution/series.py:120–144,184–218` writes fresh source records, then aligns when `align` or `product` is requested. The product uses record file references as parents. | Make the R value compulsory for extraction and its durable write conditional. An ephemeral parent needs evidence even if it has no file reference. |
| F03 | `actions/products/regional_mart/periods/inputs/economy_materials.py:92–127` constructs a context and calls decode, select and interpret directly. The standard observation validation and alignment calls are absent here. | Invoke the same qualified source operations for all original inputs. Preserve the ability to build the book without a preceding series run. |
| F04 | `actions/products/regional_mart/periods/inputs/real_economy.py:93–204` translates wide rows, maps native legal fields, selects all legal forms, derives SME totals and sets dates. | Lift statistical meaning into FNS. The workbook owns worksheet selection, display dates and formatting. |
| F05 | `sdk/analytical/regional/prepare.py:26–39` already selects the previous month's tenth for a boundary. `periods/catalog.py:108–126` under the regional mart owns three legal and twelve register labels. `periods/evidence.py:359–384` owns separate applicability logic. | Derive the inverse date, observation eligibility and full labels from the same definitions used by alignment. Keep short sheet names in the product. |
| F06 | `sdk/space/acquisition/contributions.py:38–56` reads records for model use. The FNS alignment method is outside that reader. | Supply the model with the same resolved definitions and source dates. Integration retains responsibility for competing contributions and model acceptance. |

### 3.3 Concrete incompatibilities

An SME row with `cnt_ul_mini` becomes `ul_small` in `domains/fns/methods/alignment/sme.py`. The workbook verifies the native `COUNTERS` and constructs `fns.sme.cnt_ul_mini`. Feeding the aligned name into that native path fails the counter check. For 1-YUR the workbook expects a native coordinate such as `c08_1000` or a wide alias. The aligned row already has `metric=bankruptcy_proceedings` and `legal_kind=all`. Applying the native mapping again has no valid meaning. The product needs a typed entrance for aligned observations.

Both alignment methods currently pass through the input semantics. In `domains/fns/methods/alignment/legal_entities.py` the kind moves from a composite field code into a separate dimension. Rebuild the declared grain and test it after conversion. Otherwise two legal forms can share the same apparent post-alignment key. The distinct `IntegratedDataset` class inherits `SourceDataset` in `shared/data/datasets/models.py`. A type check that accepts every subclass would allow the wrong stage to enter the mapper again.

The validation certificate is a real requirement of `actions/commands/observations/align.py:12–28`. The operation wrapper currently exposes only the dataset, while the command also returns its assessment. Preserve the assessment and issue a result-specific basis for the transformed grain. A successful validation of source rows alone cannot attest to the correctness of a later mapping.

## 4. Action boundaries

### 4.1 When to use a command, operation, scenario or cascade

| Kind | Unit of responsibility | FNS example | Direct use |
|---|---|---|---|
| C · Command | One typed action with explicit requirements and named outputs | Interpret decoded JSON counters, select an archive member, validate counts or prepare a request | A caller already has exactly the input the command requires. |
| O · Operation | One independently useful result with all required checks and explicitly requested effects | Extract a validated table from an archive, align an admitted table or deliver a fixed selection | The caller specifies the expected result and can inspect the acceptance outcome. |
| S · Scenario | Several operations serving a user task | The existing `scenario.series.refresh` can request acquisition, interpretation and a product. | Use when the task itself is already defined. |
| K · Cascade | A composition of scenarios with separate logical outcomes | Existing source refresh grouping can consume the same underlying work. | No FNS-specific cascade is required for a two-source query. |

The operation and its principal command can have a one-to-one implementation today. Their contracts answer different questions. `command.observations.align` applies the selected method. `operation.observations.align` promises a usable aligned selection and should make its support, coverage and unresolved cases visible. One row is a unit of statistical meaning. Running a separate action for every cell would multiply scheduling, validation and serialization costs.

### 4.2 Minimal callable surface

The following IDs already exist unless marked **proposed**. A standard ID can be bound to either target through a declared series method. The available entry points differ between a direct `StrategyBox` invocation and managed `DataSpace` operations.

| ID | Callable and essential inputs | Result and boundary |
|---|---|---|
| C01 | `command.request.prepare` with target and index or selected asset | A request specification. No HTTP call. |
| C02 | `command.publication.scan` with supplied index bytes, then `command.issue.select` with the requested scope | Observed issues followed by an explicit selection. Scanning supplied material stays local. |
| C03 | `command.source.assess` with evidence and optional baseline | A comparison qualified by its scope. An index and a file have different proofs. |
| O01 | `operation.source.check` with target and query, optionally supplied index or listing | A discovered selection, assessment and supporting evidence. Extend discovery for multiple official pages in Section 5. |
| O02 | `operation.series.acquire` with a source selection, or `operation.material.acquire` for a single known material | Exact materials, with storage only for requested effects. Reuse an already received body. |
| O03 | `operation.material.receive` or an admitted local input with explicit series and issue evidence | Local receipt and identity. The originating host and asserted publisher remain distinguishable. |
| C04 | `command.material.inspect`, archive inspection and `command.archive.select` for 1-YUR where needed, then `command.workbook.decode` or `command.json.decode` | Physical evidence. An exact retained container and its selected member have distinct identities. |
| C05 | `command.table.extract` then `command.table.interpret` | Selected tables followed by native `SourceDataset` observations. A decoded worksheet alone is insufficient. |
| O04 | `operation.series.extract_any`, with explicit alternatives `operation.series.extract_workbook`, `operation.series.extract_archive` and `operation.series.extract_structured.json` | A validated source table with issue and scope. Dispatch on the verified input and target. |
| O05 | `operation.observations.validate` over an admitted native value | Validate the source key, values, controls and applicable coverage. Use the certificate already returned by extraction when valid. |
| O06 | `operation.records.open` with material and claim | Currently verified rows and evidence. Extend with the inverse statistical reader in Section 8 so a saved table can stand alone. |
| O07 | `operation.observations.align` over validated R with the applicable series binding | An aligned dataset on the shared grain, definitions and restrictions. Expose a managed value entrance and optional selection. |
| O08 | `operation.product.prepare`, `operation.product.build` or the existing regional assembly operations for their respective purposes | A product view or edition under its profile. Keep preparation, rendering, retention and publication separately observable. |
| O09 | `operation.universe.integrate` and `operation.universe.slice` | Existing model commitment and query boundaries. FNS model mappings and an ephemeral integration entrance remain future work. |
| O10 | `operation.delivery.files` and `operation.delivery.zip` over the same frozen selection | Separate transfers of identical chosen members. The transfer ZIP is temporary. |

### 4.3 Fill gaps without multiplying source-specific actions

| Proposal | Minimum contract | Preferred implementation |
|---|---|---|
| P01 · Inspect availability | Target, issue or aligned range, input permissions, requested fields, evidence limits → candidate inventory and missing coverage per issue | Promote the existing inventory and preflight logic to a directly callable read-only inspection. Preflight can call it. No implied publisher check. |
| P02 · Retain an exact source | Verified material, occurrence and naming policy → exact O reference and receipt | Reuse managed capture and the existing acquisition effect. Expose it independently for an already fetched material. |
| P03 · Encode and retain R | Validated native value plus statistical table profile → projected bytes, typed proof and optional managed R reference | Split the current managed writer into pure projection and an explicit commit. Register a standard independently invocable operation for each independently useful result where missing. |
| P04 · Reconstruct R | Accepted table and dated profile → source observations, coverage, permitted uses and evidence | Extend O06 with a separate reconstruction step. Keep exact internal restoration and projection-based admission distinct. |
| P05 · Resolve a selection | Metric identities or names, dimensions, dates and intended use → required sources, columns, controls, dependencies and applicable rules | Expose a pure domain catalog query through the common SDK. Use the same result during planning and extraction. |
| P06 · Compute an approved subtotal | Compatible selected components, complete formula and output coordinate → derived observation with parents | Use the calculation surface and FNS rules. Reconciliation can verify the operands while calculation is separately requested or required by a product. |

`operation.dataset.retain` encodes an internal value and commits an artifact. `operation.dataset.ingest` invokes a dataset sink. Neither existing name establishes that a clean R table was saved or that a model accepted a statistical fact. Keep distinct result types for these effects. `sdk/space/api.py:110–148` and `sdk/space/planning/goals.py:17–34` expose a managed subset. The common facade should show which actions are directly invocable, available through a goal, or restricted to a transfer context. Avoid advertising every direct ID as a valid managed task.

### 4.4 A direct call and its managed counterpart

This call shape uses the existing direct facade. Assume an open `StrategyBox` named `box` and an admitted `Material` named `body` holding the JSON response for 10 November 2026. A valid input must identify the same series. The code illustrates the existing entry points. It was not executed in this study.

```python
source = box.invoke(
    "operation.series.extract_structured",
    target="fns.sme",
    inputs={"material": body},
    parameters={"format": "json", "as_of": "2026-11-10"},
)
if source.outcome != "succeeded":
    raise RuntimeError(source.diagnostics)
native = source.output("dataset")
result = box.invoke(
    "operation.observations.align",
    target="fns.sme",
    inputs={"dataset": native},
)
if result.outcome != "succeeded":
    raise RuntimeError(result.diagnostics)
aligned = result.output("dataset")
```

The current method maps the counter to `ul_micro`. It does not yet produce the complete calendar and dictionary result in Section 9. Inspect `aligned.assessment` before using it. In a managed session the corresponding request should accept a verified R reference or an eligible series occurrence, use the same commands and return the aligned value. The session-value handling in `sdk/space/execution/operations.py:80–110` already separates value proof from persistent snapshot recovery. Adopt that distinction here. This keeps a single-call alignment useful even when there is no product and no storage destination.

## 5. Publication and update rules

### 5.1 Bind the publication before downloading it

| Source | Discover | Select and receive | Check before numerical use |
|---|---|---|---|
| E1 · `fns.1yur` | Read the official forms index and the reviewed annual cards covering the request. Collect dated attachment links and the referencing page. | Select the precise first-day issue and `main` asset. GET the selected XLS, XLSX, ZIP or RAR. | Verify carrier, issue, part, geometry, expected controls and dated measures. Keep a publisher archive intact when O is requested. |
| E2 · `fns.sme` | Inspect the statistics page for available issue dates. Validate the date control in scope. | Send a read-only POST to `https://rmsp.nalog.ru/statistics-proc.json` with `statDate=DD.MM.YYYY` for each selected date. | Require one matching `stat_date` across the response, recognized levels, valid codes and counts. Keep exact JSON if O is requested. |

The distinction is functional. An SME response has no inherent per-date attachment name. `sdk/space/acquisition/sources.py:164–175` constructs a dated JSON filename. All monthly SME requests share one URL. A cache keyed only by that URL would serve the wrong month. Include the normalized form body, method and effective source scope.

### 5.2 The 1-YUR index needs a bounded second step

The report for 1 January 2026 is on the 2025 card [E01]. The 2026 card lists the 1 December 2026 observation and carries an 8 December publication date [E02]. Never infer the source date from the card year, publication timestamp or filesystem modification time.

`domains/fns/common/access.py` points to the general forms index. `methods/publications/discovery.py` under FNS scans supplied list items for one date and an attachment URL. It has no traversal of annual cards. `tests/integration/space/test_regional_prepare.py:113–141` supplies a synthetic direct link under the general index. That test establishes the direct-link case. It leaves the path from an actual catalog through an annual card unproved.

1. For a requested date range generate the bounded candidate years and include the previous card for January. Use observed links or reviewed card bindings. Allow direct attachments when independently verified.
2. Scan one provided page at a time with a pure command. Return typed next-page candidates or issued assets. The standard discovery operation owns permitted retrieval, repeat detection, page budgets and cancellation.
3. De-duplicate occurrences by series, issue, asset and verified source identity. Two competing attachments for one issue require a revision decision. A partial page scan cannot establish absence from the complete catalog.
4. Support an explicit local attachment or annual card without fetching the general index. Report unavailable history, ambiguous link and failed discovery separately.

For SME, `scan_sme` collects date-shaped option values. Constrain that search to the register date selector before treating the set as authoritative. Keep the exceptional register date separate from the normal monthly cadence [E03, E04]. A valid response for a different date fails the requested occurrence.

### 5.3 Local presence and external freshness are different results

| Status | Meaning | Next action |
|---|---|---|
| L1 · Available | The selected immutable material or table verifies and covers the goal. | Reuse within the explicit freshness policy. |
| L2 · Unregistered | A matching incoming file exists. | Verify its identity and applicable scope, then admit or use transiently as requested. |
| L3 · Recoverable | A cataloged revision can be restored. | Restore only if permitted. An offline run cannot fetch a substitute. |
| L4 · Insufficient | The material is authentic but lacks a requested field, scope or acceptable method. | Look for a compatible broader R or O. Reacquire only when allowed and useful. |
| L5 · Conflict | Divergent bytes, ambiguous revision, altered member or contradictory dates. | Preserve candidates and explain the choice required. Avoid silent replacement. |
| L6 · Missing | No eligible input exists in the inspected scope. | Report the missing unit or perform authorized discovery. |
| L7 · Unchanged index | The observed issue list matches an earlier list. | Body freshness remains unknown. Recheck according to policy. |
| L8 · Confirmed body | Equivalent validated content, or a valid conditional response tied to the exact retained revision. | Reuse that material. Evaluate extraction and alignment dependencies separately. |

`domains/fns/methods/publications/assessment.py:24–61` already distinguishes equal listings from equal material hashes. Preserve that distinction. `sdk/space/acquisition/retention.py:141–164` allows some captures without a reusable conditional baseline. In particular, do not assume a read-only POST supports conditional GET behavior. A refresh with no retained body can compare digests but cannot return missing original bytes from a digest.

### 5.4 Handle corrections without replacing history by accident

Track the logical occurrence `(series, source_date, asset)` separately from the received edition. Keep capture time, publisher time when substantiated, material identity, canonical table content and the applicable rules separately. Compare the selected fields as well as the bytes. A repacked archive can change while all selected values remain equal. That changes the receipt for an exact O request. It need not change a numerical result whose scope and meaning are provably identical. Record the new evidence without inventing a second observation.

A correction to an accepted value invalidates dependent calculations and products at their precise coordinates. A pinned earlier result stays reproducible if its supporting evidence remains available. A mutable latest selection must resolve afresh. For an as-known-at request exclude bodies first observed later unless independently supported historical availability is part of the stated policy. Finish a conflicting refresh without discarding the last accepted edition.

## 6. Form 1-YUR

### 6.1 Select the required series before expanding the workbook

Start with the three reviewed Part I measures across all legal forms. This default is a proposal for a compact analytical request. The archive has a broader preservation purpose. Keep that broader profile independently selectable. A request can choose one measure, additional reviewed legal forms or any subset of the applicable dates.

| Layout | Inclusive issue dates in the reviewed sample | All / commercial / nonprofit sheet codes | Not ceased | In proceedings | Ceased through bankruptcy |
|---|---|---|---|---|---|
| A | 2012-01-01 to 2013-04-01 | 1010 / 1020 / 1030 | 01 | Absent | 11 |
| B | 2013-05-01 to 2019-02-01 | 1010 / 1020 / 1040 | 01 | Absent | 11 |
| C1 | 2019-03-01 to 2021-01-01 | 1000 / 1100 / 1200 | 01 | Absent | 12 |
| C2 | 2021-02-01 to 2023-01-01 | 1000 / 1100 / 1200 | 01 | 09 | 13 |
| C3 | 2023-02-01 to 2026-12-01 | 1000 / 1100 / 1200 | 01 | 08 | 12 |

These are printed indicator numbers. Physical offsets depend on the layout. `domains/fns/common/mappings.py:19–28,121–184` owns the date intervals and aliases. The C3 fallback currently extends beyond the sample. Require geometry and semantic guards before accepting a new release. An issue date alone cannot certify the template.

| Measure | Native coordinate for C3 | Wide record | Statistical interpretation |
|---|---|---|---|
| Y1 | `c01_1000` | `le_not_ceased__all` | Legal entities that have not ceased activity. Point-in-time count. Includes entities undergoing procedures. The narrower phrase “operating businesses” would overstate what is known. |
| Y2 | `c08_1000` | `le_bankruptcy_proceedings__all` | Legal entities in bankruptcy proceedings at the source date. One entity is the unit. Adding Y2 to Y1 double counts. |
| Y3 | `c12_1000` | `le_ceased_bankruptcy_liquidation__all` | Legal entities whose activity ceased through bankruptcy liquidation. Keep the published count at its stated reporting date with an unresolved interval. Exclude from automatic stock differences, flow aggregation and interpolation. |

### 6.2 A matching alias can hide a change in definition

For the proceedings column, the 2022 instructions refer to status codes 114–117 under indicator 9 [E05]. The 2026 instructions use 113–117 under indicator 8 [E06]. A rule that maps both to Y2 preserves the analytical subject. It does not prove a continuous identical population. Track three independent properties per occurrence.

1. **Layout** determines the worksheet, printed indicator, header anchors and cell range.
2. **Statistical definition** identifies the covered statuses, population, measure and time basis.
3. **Comparability** records which other definitions support a given calculation and under what restrictions.

Do not infer the effective date of a change in the status list from the column movement alone. Until the intervening methodology is qualified, allow a labeled display with a scope warning and reject calculations crossing an unqualified break. For Y3 the instructions describe cessations during a reporting period within a block organized as of the reporting date [E06]. Preserve that qualification. The observed values in A13 independently show why a universal differencing rule is unsafe.

The same issue appears in the legal-form axis. In layout B, form 1023 excludes additional-liability companies. It cannot be renamed as the later inclusive class. The existing mapping omits it from that canonical projection. An explicit calculation combining two rows would have different evidence. Keep it outside the source projection.

### 6.3 A selective parser still needs controls

| Check | Rule |
|---|---|
| Y10 · Carrier | Inspect the actual bytes and distinguish a ZIP package from an OOXML workbook. Archival evidence identifies a RAR container under a ZIP suffix on 2016-09-01. Preserve declared name and actual format separately. The local suffix checks in `sdk/space/intake/recognition.py:153–171` can reject this combination before the parser. A verified exception can dispatch to the correct available decoder. Otherwise return a diagnosed format conflict. |
| Y11 · Member | Use the existing Part I selection in `methods/tables/legal_entities.py`. Reject multiple viable Part I members and a Part II-only archive. A single unmarked workbook still has to pass layout checks. Bind the chosen member to its container. |
| Y12 · Source date | Match the requested date, publisher issue and available workbook date evidence. A manually declared date remains a declaration until independently supported. Never substitute the acquisition date. |
| Y13 · Location | Use the national summary and printed identifiers to validate the dated sheet and column plan. Verify the header, selected captions, type, boundaries and geographic rows. Exclude registration-record counts and unreviewed sections. Treat a disagreement as evidence of change. |
| Y14 · Observation | Preserve region code as text, published name, level, legal kind, indicator and source date. Admit exact nonnegative integers. Keep missing, withheld, invalid and unavailable-by-design distinct. |
| Y15 · Control | Check the selected values against the transposed representation when available. Check commercial plus nonprofit against the all-forms total when applicable. Retain national and district totals exactly as reported. Conflicts affect the disputed observations and their permitted uses. |
| Y16 · Coverage | Distinguish an intentionally excluded legal form from a missing required sheet. A missing required control may limit the grade of the result. Unrequested values need not enter R. |

`methods/tables/legal_rows.py:156–248` currently discovers many kind sheets and builds observations across them. `methods/interpretation/legal_entities.py:31–76` projects through a CSV buffer, reads the projection, reconstructs geography lookups and locates cells again. Replace that round trip with one typed iterator carrying the source field, territory, value and coordinate. Encode CSV only at a requested output. Index the territory rows once per required sheet and reuse those positions across the selected indicators. Collect source control facts during the same pass.

For 2019-06-01 the current explicit exception recognizes only sheet 1000 as geographically complete, with 32 incomplete sheets missing Novgorod Oblast (`legal_rows.py:274–305`). The regional file contains 93 rows and two measures. A request for those all-forms measures can succeed with limited control coverage. A request for the missing categories must identify the gap. A sparse future issue cannot inherit the exception solely because it looks similar.

### 6.4 Completeness has a denominator

`methods/interpretation/legal_entities.py:77–96` always reports partial publication coverage for reviewed Part I. `products/legal_entities_regional.py` explicitly admits known partial coverage in its restricted scope. `sdk/space/acquisition/records.py:57–68` requires complete coverage for ordinary record reuse. Thus a sound table for the requested fields can repeatedly miss the ordinary reuse test.

Keep the publication assessment. Add an explicit requested scope with required observations, controls, exclusions and permitted uses. Accept a cached subset only when every required field, row and applicable control has evidence. A partial release can answer Y2 for one territory completely. It cannot establish full national coverage or an unrestricted publication. An omitted or disputed member never becomes valid just by selecting a smaller result.

## 7. SME register

### 7.1 Decode one monthly response once

`domains/fns/common/semantics.py` declares nine counts. `methods/interpretation/sme.py` checks the statistical date, level, subject, duplicates and exact integer counts. `methods/validation/sme.py` supplies arithmetic checks. Keep the entity dimension separate from size. The register includes individual entrepreneurs [E03]. A request for legal entities defaults to the legal-entity population only.

| ID | JSON field | Wide alias | Entity class | Size class | Statistical name in English |
|---|---|---|---|---|---|
| M01 | `cnt_total` | `total` | All | All | Registered SME subjects |
| M02 | `cnt_ul_total` | `ul_total` | Legal entity | All | Legal entities in the SME register |
| M03 | `cnt_ip_total` | `ip_total` | Individual entrepreneur | All | Individual entrepreneurs in the SME register |
| M04 | `cnt_ul_micro` | `ul_micro` | Legal entity | Micro | Microenterprises registered as legal entities |
| M05 | `cnt_ul_mini` | `ul_small` | Legal entity | Small | Small enterprises registered as legal entities |
| M06 | `cnt_ul_normal` | `ul_medium` | Legal entity | Medium | Medium-sized enterprises registered as legal entities |
| M07 | `cnt_ip_micro` | `ip_micro` | Individual entrepreneur | Micro | Individual entrepreneurs in the micro category |
| M08 | `cnt_ip_mini` | `ip_small` | Individual entrepreneur | Small | Individual entrepreneurs in the small category |
| M09 | `cnt_ip_normal` | `ip_medium` | Individual entrepreneur | Medium | Individual entrepreneurs in the medium category |

Each source observation is a stock on `stat_date`, monthly frequency, count at scale one. `mini` denotes the small category and `normal` the medium category. A generic translation of the tokens would lose their meaning. The initial corporate request needs M02 and M04–M06. Preserve the distinction between fields read for checks, fields retained in a given table, and fields requested for display. Employees, social enterprise indicators and new registrations remain outside this scope.

### 7.2 Source geography and date checks

1. Establish one issue date from the response. Reject mixed dates or a mismatch with the requested issue. Keep source date independent of the API observation time.
2. Preserve level 0 territory, level 1 publisher grouping and level 2 national total separately. For level 0 preserve `ssrf` as text. The archive projection uses `name` while the present Stratbox interpreter uses `cnt_name`. Preserve both when supplied. Apply an explicit alias rule, then qualify a discrepancy before territorial matching.
3. The native reader accepts one to three digits for the regional code. The current regional CSV admission expects two or three. Define one dated code representation per profile. Reject lossy coercion and avoid implicit numeric conversion.
4. Unknown auxiliary fields are evidence of publication coverage. A changed required field or ambiguous population blocks its dependent results. Separate those cases from a harmless new auxiliary field.
5. The register publishes information monthly on the tenth [E04]. Apply the calendar policy in Section 10 only after the native date is verified. Protect the original exception on 1 August 2016.

### 7.3 Checks and optional calculations

| ID | Equality or calculation | Use |
|---|---|---|
| V01 | M02 = M04 + M05 + M06 | Verify the legal-entity subtotal or derive the requested subtotal if allowed. |
| V02 | M03 = M07 + M08 + M09 | Equivalent check for individual entrepreneurs. |
| V03 | M01 = M02 + M03 | Check total across the entity classes. |
| V04 | M01 = M04 + M05 + M06 + M07 + M08 + M09 | Independent check even when both published subtotals are absent. |
| V05 | All micro = M04 + M07, all small = M05 + M08, all medium = M06 + M09 | Three optional derived observations, maintaining the register sheet coverage. |

Prefer the reported subtotal when verified. A conflicting subtotal blocks dependent admission. A missing subtotal can be produced only from complete compatible components and an authorized formula. A protected or withheld cell must stay protected. A blank cannot become a calculated value until the source profile explains the blank. Never estimate an individual component as the residual of a total.

`real_economy.py:184–204` currently inserts a temporary reported status together with a calculation marker. The emitter subsequently marks the cell as calculated. Store the origin directly on the observation so every consumer sees the same result. The ordinary source table contains reported values. A requested durable calculation, if supported, gets its own derived table contract and parents. It cannot overwrite the published series.

## 8. Records that work independently

### 8.1 Define the statistical table before its file format

A source record answers “what did this publication report?” It can already use stable aliases, normalized integer types, consistent column order and verified source dates. A source-derived alias is admissible when the translation is one-to-one within the dated layout. Calendar alignment, cross-source comparison and computed totals require their own rules. A wide source file can supply the same logical observations as a long internal dataset.

| Profile | Population and columns | Evidence preserved separately |
|---|---|---|
| R1 · Compact 1-YUR | Published territorial rows in source order. Code, published name and applicable Y1–Y3 fields for all legal forms. Retain the source level or its unambiguous declared encoding. | Part, sheet, printed indicator, cell, exclusions, source controls, definition and actual territory roles |
| R2 · Archive 1-YUR | Same territory basis with all directly mapped fields admitted by the archival profile. Date-dependent width. | Exact dated correspondence and omission reasons. No synthesis of a missing class. |
| R3 · Compact SME legal entities | Source-date territory rows with published M02 and M04–M06 as available. Retain original levels if requested. | Control fields read outside the projection, arithmetic outcomes and original labels |
| R4 · Archive SME regions | Only level 0. `region_code,region_name,total,ul_micro,ul_small,ul_medium,ip_micro,ip_small,ip_medium` | Source date, aliases, omitted levels and the scope of any checks actually performed |
| R5 · Full approved register counts | Up to nine reported counters by selected geography levels. Preserve level and native identity. | Unmapped fields and restrictions by issue. No employee, sector or establishment fields by default. |

R1 and R3 are proposed narrow profiles, R2 and R4 reproduce the statistical scope of the existing archive, and R5 corresponds to the reviewed native counter set. A series may supply several projections from one native pass. Only the requested projections are written. A narrow table must never occupy the same storage slot as the archival profile.

Use UTF-8, comma-separated fields, standard quoting, one header, deterministic LF endings, exact integer lexemes and string identifiers. The logical primary key includes issue, territory level and source territory identity including perimeter, plus any non-pivoted dimensions. Every value column supplies the remaining dimensions. An empty geography code can represent a published aggregate when the profile identifies its level and source label. A single issue can live in the filename and admitted table descriptor. An unaccompanied export must carry a recoverable date, named measure and unit. Repeat the date and source level as columns for a merged or multi-period table.

Keep the existing archive leaf forms `2026-12-01_1-YUR.csv` and `2026-11-10_SME-REG.csv`. Candidate names for distinct compact exports are `2026-12-01_1-YUR_ALL.csv` and `2026-11-10_SME-REG_LEGAL.csv`. The date always follows the source. `sdk/space/layout/naming.py:94–115` can omit the primary table name for a single series member. Use a declared table code and profile where a downloaded file needs that context. A path is a way of locating the selected object. Its immutable identity includes its content and declared scope.

### 8.2 Distinguish the three existing entrances

| Entrance | Current behavior | Common required exit |
|---|---|---|
| R10 · Fresh table | The series extractor can produce `SourceDataset` in memory. | Keep that exact value through validation. Avoid serializing and parsing it to feed the next action. |
| R11 · Managed long table | `sdk/space/acquisition/writer.py:133–179` writes `source-observations.v1` with typed metadata, an optional dataset shell and identity. `acquisition/records.py:139–166` can reconstruct a qualified value. | Restore the typed value when possible. Keep backend fields and execution evidence out of user-facing statistical columns. |
| R12 · Wide dated table | `sdk/analytical/regional/archive.py:24–67` recognizes the two wide schemas. The regional reader expands them. Generic `acquisition/records.py:97–121` has no ordinary FNS regional-archive reader. | Move both inverse mappings into the domain. Provide one directly callable intake shared by products, analysis and later integration. |

`command.records.open` currently verifies a claim and returns rows and evidence. `core/commands/space_readers.py:18–39` checks the entire member even for a requested page. Keep that safety property. A tuple of verified rows still needs a table definition, observation semantics and validation before alignment. Appending a header to a random CSV cannot confer the authority of a published table.

### 8.3 Reopen a compact table without originals

1. Resolve the profile from an explicit binding or an unambiguous series, filename, date and header. Reject disagreement. Verify file and evidence identity where present. Recover only the authority the input can actually establish.
2. Check encoding, field allowlist, row shape, order requirements, typed counts, missing-value conventions, uniqueness and limits through the last row. Abort partial writes on failure.
3. For `le_bankruptcy_proceedings__all`, use the filed alias and date to resolve Y2 directly. Check that the measure existed in that layout. For `ul_small` use the registered size and entity class. A wide column does not need to impersonate an original XLS cell or a JSON field.
4. Interpret once into source coordinates. Keep actual CSV line and field as evidence. Attach the original workbook location only if corroborating evidence is available. If an alias has several historical origins, retain the unresolved detail and restrict uses that depend on it.
5. Apply domain validation to the recoverable scope. Preserve the difference between a check rerun from available fields and a check attested by the original extraction. Bind a new validation certificate to this exact value and scope.
6. Permit direct selection, alignment and delivery. A request to reproduce the original bytes remains unsatisfied unless those bytes are actually available.

A portable table and a richer internal object need only agree on the facts both can recover. Test equality by statistical coordinates, values and qualifications, then check evidence independently. A CSV line reference and a workbook cell reference are expected to differ. Internal object identity equality applies to a lossless managed round trip only.

## 9. One domain dictionary and one observation contract

### 9.1 Ownership and resolution

Author the statistical definitions next to each source. Compile an immutable lookup from the existing domain catalog when the application loads. A user can search across domains without moving the meaning of an FNS field into a global workbook catalog.

| Owner | Proposed responsibility | Boundary |
|---|---|---|
| D1 · Shared statistical types | Observation coordinates, measure kind, units, scale, localization fields, coverage and statuses | No FNS dates, sheet numbers or counter tokens |
| D2 · `domains/fns/common` | Dated field plans, approved indicators and dimensions, Russian and English titles, units, calendars, source profiles, controls and approved formulas | Static data consumed by the FNS series. One source of each rule. |
| D3 · `domains/fns/series` and `methods` | Bind definitions to each target. Select, interpret, verify and align using the same definitions in both directions. | No network side effects in a parser, no file writes inside alignment |
| D4 · Shared reference geography | Stable geographic identities, aliases, dated perimeters, parent relationships and conflict results | FNS states how to identify a row. The resolver applies the pinned reference edition. |
| D5 · Common actions and SDK | Expose selection, preflight, typed calls, scheduling, persistence and delivery | A project-specific host supplies authorized resources. No business rules in a notebook. |
| D6 · Products | Sections, filters, language choice, display period, sorting, aliases, formatting and completeness requirements | A product may shorten a heading. It cannot change a measure's population. |
| D7 · Model | Reviewed equivalences across series, contribution admission, conflict resolution and reproducible slices | A shared display name never authorizes a merge. |

Use the existing static series bindings. Suggested additions inside `domains/fns/common/` are `indicators.py`, `record_profiles.py` and `calendars.py`. Extend `mappings.py` and `semantics.py` or let them supply those declarations directly. Move the wide inverse methods under `domains/fns/methods`. Avoid a second parallel registry of executable actions. The shared registry can hold frozen reference material and indexes generated from one authoritative declaration.

### 9.2 A dictionary entry must answer a real query

| Field group | Required contents |
|---|---|
| D10 · Identity | Stable concept ID, source target, population, permitted dimensions and values, applicability interval, exact definition identity and comparison restrictions |
| D11 · Source selection | Accepted member, section, sheet or JSON role, printed codes, approved header anchors, row selectors, native fields, wide aliases, control dependencies and exclusions |
| D12 · Meaning | Full Russian name, full English name, short localized names, definition, unit code, localized unit labels, scale, quantity kind, time basis, frequency and aggregation rule |
| D13 · Scope | Publication levels, legal form, entity class, size, applicable perimeter and source identity rules. Explicit totals and disjoint components. |
| D14 · Time | Native date extractor, allowed dates, exceptional issues, forward and inverse alignment, permitted display axes, period boundaries where known |
| D15 · Qualification | Completeness denominator, expected evidence, validation rules, permitted calculations, missingness states and rules for unsupported data |
| D16 · Provenance | Identities of the extraction, semantic definition, mapping, calendar and reference content used. Linked supporting material and restrictions. |

Use Russian as the default display language. Bind the Russian titles for Y1–Y3 to the reviewed meanings currently shown in `actions/products/regional_mart/periods/catalog.py:108–114`. For M01–M09 combine the register, explicit entity class and size in the full title. Preserve the distinction between all subjects and legal entities even on a one-line chart. Retain the compact Russian worksheet labels separately. The English titles in Sections 6 and 7 are candidate values for the same entries. Both languages should be authored and reviewed, without deriving a statistical name from a code at rendering time.

Expose a catalog query returning identity, localized title, unit, dimensions, availability by date, applicable levels, formula when derived, and intended-use restrictions. Search either language and controlled synonyms. Resolve a unique result to the stable ID plus dimensions. If a query for “bankruptcy” matches both Y2 and Y3, return both choices and their different time meanings. Never resolve an ambiguous name by list order. Save stable identities in the product definition so changing a spelling cannot change the data.

### 9.3 Example of the resolved cells

Proposed fields below illustrate a logical contract. Store localized names once per definition and allow a flat view to join them onto each row. Each row remains usable even when the internal storage is columnar or streamed.

| Field | Y2 for Tula | S1 for Tula |
|---|---|---|
| Source | `fns.1yur` | `fns.sme` |
| Concept | `fns.1yur.bankruptcy_proceedings` | `fns.sme.registered` |
| Dimensions | `legal_kind=all` | `entity_class=legal_entity, size=micro` |
| Source field in this archive | `le_bankruptcy_proceedings__all` | `ul_micro` |
| Geographic key | `sb-ru:tula@subject` | `sb-ru:tula@subject` |
| Source code and level | `71`, subject | `71`, subject |
| Native date | 2026-12-01 | 2026-11-10 |
| Alignment policy and date | First-day identity, 2026-12-01 | Tenth to next first, 2026-12-01 |
| Quantity, unit and scale | Stock, count of legal entities, 1 | Stock, count of legal entities, 1 |
| Value and origin | 243, reported | 13,169, reported |
| Evidence on these inputs | Dated 1-YUR table, line 19 and selected field | Dated SME regional table, line 72 and selected field |

**Grain.** Identify a source observation by source series, issue and selected edition, source territory including perimeter, source measure and all applicable dimensions. Identify a common statistical coordinate by concept, exact definition or authorized equivalence, territory and perimeter, dimensions, native instant or interval, time basis and compatible units. Keep the aligned date as an additional index under an identified calendar rule. Multiple contributions can share a coordinate. Never overwrite one when values or qualifications differ.

**After alignment.** Validate dimensional completeness, expected kinds and units, collision freedom, legitimate aliases, coverage and evidence links. Return an accepted set, unresolved contributions and explicit gaps. A previously aligned value under the same rules is reusable. A request to realign it under different rules returns to its native basis. A separate evidence lookup can resolve any displayed value to edition, source locator, formula operands and rules. Execution IDs, file paths and hashes do not need to appear in the visible statistical table.

### 9.4 Resolve both input forms into exactly one selection

These examples specify the proposed lookup behavior. The fields are data in the owning domain. A renderer can request a concept without ever seeing a file token.

| Binding | Native locator | Admitted R alias | Output predicate | Guard |
|---|---|---|---|---|
| D20 | Part I, all forms, indicator 09 in C2 or 08 in C3 | `le_bankruptcy_proceedings__all` | `fns.1yur.bankruptcy_proceedings` with `legal_kind=all` | Applicable issue, corroborating heading and valid source perimeter. Bind the definition separately from layout. |
| D21 | Register level 0, field `cnt_ul_micro` | `ul_micro` | `fns.sme.registered` with `entity_class=legal_entity`, `size=micro` | Published territory, verified register date and valid count |
| D22 | Register level 0, field `cnt_ul_total` | `ul_total` when present | `fns.sme.registered` with `entity_class=legal_entity`, `size=all` | Reported only when supplied by the accepted input |
| D23 | Formula V01 over M04, M05 and M06 | No reported alias in R4 | Same predicate as D22, derived origin | Complete unrestricted inputs and an explicit allowance for derivation |

At catalog assembly reject duplicate active locators, overlapping time rules with incompatible meanings, missing unit or language entries, unbound source columns, circular formula dependencies and multiple unqualified inverses for one requested coordinate. At execution resolve D22 before D23 when a reported value is available, check the independent sum and emit one selected result. Separate the right to display a number from the right to integrate or compare it.

## 10. Time and territory

### 10.1 Make the calendar bidirectional

Define a pure FNS rule with two queries. The forward query produces the common date for an admitted native issue. The inverse query computes only candidate source dates required by the requested axis. Validate the chosen issue against publication evidence afterwards. Keep a separate rule for each series.

| Test | Source issue | Aligned boundary | Existing closing display | Meaning |
|---|---|---|---|---|
| T1 | 1-YUR 2026-12-01 | 2026-12-01 | 2026-11-30 | First day remains unchanged. |
| T2 | SME 2026-11-10 | 2026-12-01 | 2026-11-30 | First day of the following calendar month |
| T3 | SME 2026-12-10 | 2027-01-01 | 2026-12-31 | December crosses the year. |
| T4 | SME 2024-02-10 | 2024-03-01 | 2024-02-29 | Leap year |
| T5 | SME 2016-08-01 | Unassigned pending a dedicated exception | Preserve the source date in a native view | The tenth-day rule has no authority over this issue. |
| T6 | Unexpected SME day | No automatic match | Gap with a reason | Inspect the issue and qualify the rule before extending it. |

For a requested boundary B on the first of a month, the 1-YUR candidate is B. The regular SME candidate is `(B - one day).replace(day=10)`. The inverse yields a candidate even if the corresponding issue was never published. Check existence. The native August 2016 case remains selectable by source date. An approved exception could explicitly place it on the September boundary later. No silent shift is needed to preserve that evidence today.

For the existing closing view, `display_end = aligned_date - one calendar day`. An aligned-date table uses `aligned_date` itself. A source-date table uses `source_date`. The annual 2026 close requires the December 2026 SME snapshot and January 2027 legal snapshot. On 22 December 2026 the latter is outside the available releases. A policy requiring both leaves the close open. A register-only request may still succeed. Quarter and year stocks use their exact closing observations. Never add twelve monthly stocks.

Keep `source_date`, `aligned_date`, `published_at`, `observed_at` and `display_date` distinct. Only source and aligned dates are normal statistical fields for this comparison. Publication and capture times qualify availability. The presentation decides which label to display. The official publication date of a page does not certify the precise release time of every historic attachment on that page.

### 10.2 A safe geographic join

1. Preserve the native tuple of target, date, level, code, label and available perimeter evidence. Match it using the **source date**. The future aligned month might have a different territory definition.
2. Resolve against the shared territory registry. For FNS codes 29 and 72, `shared/reference/geography/_regional_match.py:137–164` requires confirmed coverage where nested territories are ambiguous. A missing decision gives an unresolved contribution. It may still be inspected in its native row.
3. For the historical 50 collision keep the composite and member separate. Code 83 missing from a publication does not prove its inclusion in another row. Never copy a value into both a composite and an exclusive region.
4. Use the resolved geographic ID, perimeter and level for the statistical join. A different panel may display a row for every requested region, with explicit gaps. Preserve actual national totals. A sum of rows with overlaps cannot replace them.
5. Check cardinality before pivoting. One cell must resolve to one accepted observation or a documented calculation. Duplicates with different revisions, source dates or coverage produce a conflict until an explicit selection resolves them.

### 10.3 Display compatibility and calculation compatibility

Y2 and S1 can share a reporting column. Their native dates differ, so a same-instant ratio remains ineligible. A registered SME entity is also a different statistical population from the entire register of legal entities. A share requires independent subset and denominator evidence. Keep `domains/fns/calculations/stock_share.py` and `stock_change.py` restrictions. Reject a zero denominator, an unresolved event interval, an unqualified break in status definitions or unequal perimeters. A valid difference of two stocks is a net change. The difference alone cannot count registrations or closures.

## 11. Permitted routes and delivery

### 11.1 Treat persistence as a requested effect

The matrix states the target behavior for **each** FNS source and for a selection containing both. “Saved” lists new durable statistical artifacts. Input files remain untouched. Receipts and diagnostic evidence follow their own policy. A denotes the aligned working value.

| Route | Available input and goal | Computation | Saved | What the caller can obtain |
|---|---|---|---|---|
| P10 | Local presence only | Inspect authorized inventory and verify selected identities | None | Availability, gaps and conflicts |
| P11 | Check publisher for updates | Discover and compare selected occurrences | None | Listing and freshness assessment |
| P12 | External, originals only | Receive and verify bytes | O | Exact file or files, transfer ZIP optional |
| P13 | External, records only | Receive transiently, extract and validate | R | Selected tables as files or ZIP |
| P14 | External, both stages | Receive once, preserve and extract once | O and R | Either set independently or both |
| P15 | Saved originals, offline | Reopen and verify O, extract and validate | R if requested | Native data or tables, zero HTTP requests |
| P16 | Supplied bytes, transient analysis | Verify, extract, validate, align | None | Native or aligned values in the session |
| P17 | External or saved O, Wiki only | Extract transient R, align, project and verify W | W | Workbook, table, slide input or another supported representation |
| P18 | Saved R only, offline | Open, validate, align and optionally project | None or W | Observations or a product, zero source downloads |
| P19 | External, table and report | Share one native value between R writer and A | R and W | Table and report, with O optional |
| P20 | External, original and report | Share exact bytes, use transient R and A | O and W | Original and report |
| P21 | Existing or transient R, model goal | Align, admit contributions under a reviewed model | U if admitted | Future FNS model result, optional W from the selected snapshot |
| P22 | Approved model selection | Query an exact slice and project | W if requested | Selected table, graph input or product with no source fetch |
| P23 | Any eligible artifact already available | Freeze selection and deliver | None | Individual files or a temporary ZIP |
| P24 | External, download only | Receive exact material or create a transient statistical export | None in the data root | Consumer copy with an explicit lifetime and outcome |

Add any compatible preservation effects independently. The complete O + R + W request is P19 with O enabled. When a single request both forbids and requires an intervening write, fail before I/O. Distinguish “no need to save” from “must not persist.” The former can share a producer with another authorized goal requiring retention. The latter must obey the scope of the prohibition, including shared caches. If a batch-wide prohibition conflicts with a sibling, reject the batch or require separate policy scopes.

### 11.2 What the managed route can and cannot promise today

The routes default to an originals entrance. In `sdk/space/execution/series.py:81–104` saving follows the entrance role or the explicit retention flag. Setting `retain_original=False` alone cannot suppress a default originals entrance. `shared/data/space/routes.py:125–133` and `sdk/space/planning/requirements.py:67–107` allow an explicit records representation. That is a credible existing path for P13. Test the complete call with `output="records"`, `representation="records"` and a prohibition on new originals. Inspect the store and retained bodies after restart. A helper test that writes a parentless table is insufficient to certify this path.

For ordinary Wiki goals `sdk/space/planning/goals.py:291–316` rejects a prohibition on R, `planning/routes.py:116–129` budgets an R write, and the series executor creates record references before publishing. The regional reader can already interpret originals without prior FNS record files. These are different paths. Make retention an independent property of each output of a shared plan and preserve the useful in-memory behavior.

For P18 the ordinary reuse path in `planning/resolution.py:146–174` checks a parent and one eligible table. The detached shortcut in `planning/objectives.py:140–176` is specific to technical readables. Resolve compatible R directly from issue, edition, table, requested scope, evidence and method. A missing O must block an exact-original request only. A record-only import can prove statistical facts without proving the original publication bytes are recoverable.

### 11.3 Universal delivery

Use `space.freeze` for a verified selection and `space.offer` with the files or ZIP operation. Existing `sdk/space/results/selection.py` handles registered members, folders, products and bounded projections. A publisher ZIP remains one opaque O member. Asking for an outer delivery ZIP never expands the publisher archive. Frozen names must be safe, unique and stable across delivery modes. When two members collide, use their distinct source-relative paths or require explicit renaming.

Add a bounded session-backed member for P24. It exposes a name, media type, exact length, digest, readable stream and expiry, using the same verification and transfer contract. Allow bounded temporary spooling only where the host permits it. A strict no-local-copy policy requires approved streaming or a preflight refusal. A temporary copy cannot silently become an original, a record or a product in the data root.

Keep preparation, complete consumption and confirmation by the destination distinct. Record partial transfer by member. A failed transfer can be retried from the exact selected artifact without acquisition or parsing. Reconcile an uncertain destination result before a repeat. On expiry, close readers and remove temporary files. Reopening an expired session-only result requires a new request or retained evidence. Never claim replayability from a hash.

## 12. Execution of a combined request

### 12.1 One request, multiple independently useful results

Suppose a user requests the two tables for the December boundary, a monthly display of Y2 and S1, a summary for a slide using S4, and a ZIP of the tables. The following is a **proposed logical request**, expressed as data to expose the choices. It is not a callable SDK example. The local codes Y2, M04 and M02 refer to the definitions above. A real request uses stable concept IDs and dimensions.

```yaml
calendar: first_day_boundary
aligned_dates: ["2026-12-01"]
inputs: [verified_records, verified_originals, permitted_publisher]
goals:
  - id: legal_table
    target: fns.1yur
    profile: compact_all_forms
    retain: [records]
  - id: register_table
    target: fns.sme
    profile: corporate_counts
    retain: [records]
  - id: panel
    select: [Y2, M04]
    geography: subjects
    display: month_end
    retain: [wiki]
  - id: slide_input
    select: [M02]
    geography: ["sb-ru:tula@subject"]
    allow_derived: true
    return: values
delivery:
  select_goals: [legal_table, register_table]
  format: zip
```

The compact register profile must specify whether the reported M02 is required. If a historic input supplies only the three components, it can satisfy the slide request by calculation. It cannot satisfy an explicit demand for a reported M02 in the saved table. Resolve that difference before declaring a common input sufficient.

### 12.2 Plan backward, then validate forward

1. Expand the metric selection, dates, source populations, controls and approved formulas. Deduplicate identical required coordinates. Keep requested output, supporting control, evidence and diagnostic roles separate.
2. Freeze inventory and resolve each required edition under the network, temporal, completeness and retention policies. A pinned choice wins only if it meets the request. Reject incompatible evidence before comparing execution cost.
3. For each missing qualified input, compare admissible paths. Prefer a verified R covering the goal, then a verified O, then permitted retrieval under a reuse policy. A freshness request may require a publisher check. A required extraction cannot be optimized away.
4. Union compatible column sets per occurrence, including only the controls necessary to achieve the requested assurance. Where one larger parse costs more than separate small reads, share the exact material first and select a measured reading strategy. Never widen a restricted caller's access.
5. Produce one immutable native value for each selected source and scope. Publish a verified original if requested. Pass the native value to a source writer and an alignment consumer independently. Use the same accepted observations for every downstream representation.
6. Commit only complete requested groups. Deliver only the selected accepted members. Return one status per original goal, including units skipped due to failed dependencies. Keep a single physical artifact when multiple goals refer to it.

### 12.3 Share at the correct granularity

| Key | Include in equality | Safe reuse or invalidation |
|---|---|---|
| K1 · Index | Permitted source scope, normalized request, observation window and freshness policy | Share one observation per distinct eligible page. Rescan independently where page meanings differ. |
| K2 · Body | Effective request including POST fields, asset, edition selection and access scope | One producer for simultaneous equivalent requests. Distinguish November and December even at one URL. |
| K3 · Decode | Material digest, selected member, actual format, reader and applicable limits | Share verified decoding. Distinct provenance remains attached to every use. |
| K4 · Native table | Source issue and content, extraction rules, layout, covered fields, required controls and parser parameters | A broader verified projection can serve a subset only if grain, checks and permitted uses match. |
| K5 · Alignment | Accepted R identity, definition, mapping, geographic reference, calendar and requested scope | A calendar or perimeter correction recomputes affected alignments without downloading the publication. |
| K6 · Derived result | Qualified operands, formula, unit and time rules | A corrected operand invalidates its dependants. A different display language does not. |
| K7 · Representation | Ordered facts, qualifications, display labels, axes, language, template and completeness policy | A translated caption can require rendering only. |
| K8 · Transfer | Frozen member identities, names, format, destination and attempt | The file and ZIP branches share member selection. Sending remains a distinct effect. |

Keep localized labels outside numerical identity when the definition is unchanged. `sdk/space/acquisition/writer.py:20–27` currently fingerprints nearly every source command. A change to alignment settings can therefore invalidate extraction. Split dependency identities by the work they actually affect, including changes to executable methods and referenced data. A configuration digest that omits an imported mapping is also unsafe.

### 12.4 What can run concurrently

`sdk/space/acquisition/indexes.py:52–69,77–132` already shares index work and expires preview observations. `sdk/space/planning/objectives.py:186–196,227–268` treats a normal records selection as a table choice and shares compatible cold requests for different output positions, with exclusions for Wiki and several forced or explicit cases. `sdk/space/execution/goals.py:141–199` iterates units and caches completed work. `execution/batch.py:185–216` iterates children. These mechanisms do not guarantee that a table and two products will share extraction.

Use the existing bounded executor for the ready dependencies of a single plan. Run independent series, issues and permitted network reads concurrently. Gate decode work on memory, archive expansion and reader safety, including work staged for the next consumer. Keep mutable publication and catalog updates under their existing owner. Parallel computation does not require competing root writers. Avoid a thread pool in each parser, a lock held during I/O or callbacks, and workers waiting synchronously for their own dependent work.

One producer can serve several consumers. A cancelled consumer releases its claim. Cancel a producer only after its last required use has gone away. Release buffered material after capture, extraction and any exact-file delivery have completed. A failed workbook may coexist with a successful register table. A required two-source product remains incomplete unless its profile explicitly allows marked gaps. Reuse an accepted table after a renderer failure. Journal before notifying, and keep notification retries separate from computation.

### 12.5 Count work as well as time

| Experiment | Expected work with compatible goals, known direct assets and no retries |
|---|---|
| B1 · Two missing sources, two tables, panel and slide values | Two publication bodies, one selected legal workbook decode, one JSON decode, two native extractions, one alignment per selected source scope, two R writes, one panel render, one ZIP. Discovery pages are counted separately. |
| B2 · Same question with verified R and no freshness check | Zero HTTP, zero original decoding, zero repeated source extraction. Read and verify each selected table once. |
| B3 · Change the display language only | Reuse the numerical selection. Resolve labels and render the affected output. |
| B4 · Change the SME alignment policy | Recompute affected SME coordinates, dependent selections and presentations. Leave legal extraction and source dates intact. |
| B5 · Request exact files after a successful ZIP | Reopen the same selection if still available. No statistical recomputation. |
| B6 · Two independently selected SME dates | Two distinct request bodies, potentially one common index. Consolidate only equivalent requests. |

Count logical goals, distinct producer executions, page requests, body requests, bytes, decoded members, rows read, values retained, blocked coordinates, queue time, peak working set and committed writes. Report completed and remaining units by source. Compare serial and bounded execution on identical frozen inputs, including cold, warm and disconnected runs. Require equal accepted facts and outcomes before interpreting elapsed-time differences. The budgets are proposed test expectations. Actual improvements require runtime measurements.

## 13. Wiki and Universe

### 13.1 Wiki specifies the question and layout

A product declares its requested metrics or concepts with dimension predicates, dates, territory selection, eligible origins, coverage threshold, display order and output formats. The common planner supplies qualified observations. A renderer receives the validated selection, localized names, units, display axes and visible qualifications. It should have no need to identify an FNS ZIP, interpret an XLS sheet or understand a counter token.

| View | Configurable data selection | Presentation responsibility |
|---|---|---|
| W1 · Two-sheet workbook | Y2 for all legal forms and M04 for legal entities, by region | One sheet per selection, common boundaries or closing column labels, explicit gaps |
| W2 · Tula dashboard card | Y1, Y2 and M02 for the latest permitted paired boundary | Three values, source-date annotations and a derived marker where required |
| W3 · Slide input | Selected regional rankings or two time series under the same comparison rules | Short labels, unit, period caption, source and limitations |
| W4 · Statistical export | An ordered slice with native and aligned dates | Long table or pivot with named dimensions and status |
| W5 · Native observation view | Registered counts on the actual source date | Preserve the tenth for the existing source-oriented product. |
| W6 · Existing regional books | Current three legal and twelve register measures plus independent other domains | Maintain existing worksheet order and closing conventions, deriving labels and dates from the shared selection. |

These are possible product definitions, with no corresponding new scenarios. The formulas and territory decisions behind a slide and a workbook must be identical for equal requests. Allow the renderer to hide most dates in a caption while preserving the original values and facts behind every displayed result.

### 13.2 Keep integration a separate decision

Stratbox already has model operations for integration, slicing and derivation. `sdk/space/universe.py:148–172` currently verifies retained members and reviewed model inputs, with a strict check for partial coverage. `tests/integration/space/test_universe.py:207–228` demonstrates that installing dictionaries alone can still leave an FNS observation unmapped. That is a useful outcome. An unreviewed match should remain visible.

Define a model adapter over the same aligned observations and references. For each contribution retain its source identity, actual date, perimeter, definition, value origin and any unresolved restriction. Resolve agreement or conflicts under declared model rules. A slice for a product must expose the same fields as a direct aligned selection, plus the snapshot and model decision. A slice already aligned to a boundary must bypass repeated date translation.

The future transient R → U path needs an admissible evidence basis independent of a durable R file. Specify which qualified values, contributor identities and supporting proofs must survive in the snapshot. If the model requires replayable inputs unavailable under a no-retention policy, reject that combination at preflight. Leave remote databases, SQL selection and model deployment outside the FNS implementation. A direct R → Wiki result has no dependency on that work.

## 14. Operating environments

### 14.1 Tabularium

The existing public publication monitor already handles the two sources separately. It schedules five checks per day. Its present operating rules recheck the newest two SME issues plus missing dates among the latest eight, and the newest three 1-YUR issues plus missing dates among the latest nine. Manual backfills are bounded to 15 selected releases per invocation. These are host policies, independent of the FNS statistical definitions.

The current FNS archive keeps one source-derived CSV per official date and retains evidence of the original acquisition without mirroring the raw FNS responses. Preserve this direct E → R route. A generic host can retain originals when requested. Turning on that option in the existing FNS archive would change its preservation policy. Other sources can follow their own rules.

| Step | Host decision | Shared Stratbox responsibility |
|---|---|---|
| H1 | Supply an authorized scheduled or manual selection, network policy and working directory. | Inspect the known issues and archived coverage. Report gaps separately for each source. |
| H2 | Choose the recheck window and historical bounds. | Fetch only eligible releases, verify the issue, construct the agreed statistical projection and compare with accepted content. |
| H3 | Require the archival profile and reject unexpected changes. | Return validated bytes and evidence, including format, observed issue, source and field identities, control results, additions and corrections. |
| H4 | Keep one publishing owner per series. | Support a read-only comparison against the existing writer before switching ownership. A no-change run creates no duplicate file. |
| H5 | Publish the approved records and their evidence under the existing path restrictions. | Confirm the accepted dates and immutable input selection for downstream products. |
| H6 | Build Wiki separately from confirmed records when product inputs or definitions change. | Select only affected views. A failed view leaves valid source data intact. Retry projection without redownloading the source. |
| H7 | Notify through the host's confirmed publication mechanism. | Expose journaled outcomes. A notification retry must never trigger another statistical capture. |

The archive publication guard permits the relevant dated CSV files and their journal together. A future Wiki output needs its own publication scope. A single logical request can still coordinate separate commits. Pin the accepted pair for a combined product so that the later of two independently updated inputs cannot silently replace the earlier selection during rendering. Preserve historical evidence and translate obsolete storage names only when resolving existing references.

The safe handover is to compare candidate outputs in memory, then designate one writer. Compare header order, row order, code strings, numeric values, expected omissions and archive-specific byte conventions. A new analytical projection must never silently shrink a historical archive. A later addition of directly reported SME subtotals to the archival schema would require a distinct decision. The present design works with the existing seven value fields.

### 14.2 Connected and disconnected hosts

| Host conditions | Required behavior |
|---|---|
| H10 · Offline with O | Detect the exact directory and issue, verify input and reader availability, extract and build the requested results with zero HTTP calls. |
| H11 · Offline with R only | Reconstruct the verified statistical selection from the available profile. Missing originals and unavailable archive readers are irrelevant to this path. |
| H12 · Authorized network | Permit registered source access explicitly. `sdk/space/session.py:158–185,350–355` defaults to CBR network access. FNS requires an eligible provider and registered access. Offline and rebuild modes block HTTP. |
| H13 · Restricted data root | The host supplies the approved root, write permissions, scratch policy, resource limits and destinations. Reuse the same domain definitions and relative source hierarchy. |
| H14 · Missing dependency | Report the exact unsupported operation. An unavailable RAR decoder can block one historical extraction while leaving original delivery, JSON counts and verified R reuse available. |
| H15 · Shared storage and interrupted publication | Verify a stable complete input before reading it. Serialize conflicting writes under the storage owner. Verify the committed result before reporting publication. Reconcile uncertain effects before repeating them. |

The same statistical request should be expressible in a notebook, an application or a scheduled client. Restrict the client to goals, scope, policies and destinations. No host should define a private translation of an FNS field, calendar or territorial rule. Host connectivity and installation readiness require separate verification.

## 15. Implementation and acceptance

### 15.1 Start with an offline vertical slice

Use **M04 from the 10 November 2026 register** as the first executable result. It has a direct counter, an unambiguous legal population, a real wide-file equivalent, a geographic reference and a nontrivial date change. From either a reviewed JSON fixture or the archived R row, the same request must obtain 13,169 for Tula on the 1 December axis. Repeat with M02 to force the distinction between declared and derived evidence. Add Y2 from 1 December as the second source. These three requests expose the main design risks before any scheduled publication or new report family is considered.

| Order | Change and primary owner | Completion gate |
|---|---|---|
| I1 | Freeze source-specific fixtures and expected facts in the FNS tests. Add an independent expected dictionary for selected cases. | The expected 243, 13,169 and 14,930 have explicit source coordinates and distinct origins. |
| I2 | Add statistical types and dated declarations under shared types and FNS common data. Expose read-only discovery. | Both languages, units, populations, selectors, applicable dates, controls and restrictions resolve before acquisition. Ambiguous names cannot select silently. |
| I3 | Implement the narrow SME profile, inverse R reader and qualified alignment through the existing series. | Native and archived inputs agree on their common reported observations. Both source and aligned dates survive. |
| I4 | Implement the historical 1-YUR selection plan, one-pass extraction and inverse alias interpretation. | Each layout, sparse edition, shifted column, scope restriction and ambiguous geography has a passing case and a negative control. |
| I5 | Separate value production, local availability, retention and delivery in the standard action contracts and managed planner. | Every eligible route in Section 11 can be requested directly. A forbidden write is absent in the catalog, managed data and durable payload caches. |
| I6 | Complete the two publication discovery methods and qualified freshness checks. | January card selection, distinct POST dates, same-link corrections, duplicate evidence and no-network operation are tested with controlled inputs. |
| I7 | Move regional interpretation into the common path. Bind the existing product selectors to the same dictionary as direct queries. | Preserve tested worksheet names, closing dates and checked values. A second non-workbook projection uses the same cells without a duplicate mapping. |
| I8 | Share work across compatible goals and execute independent units under common budgets. | Trace counts meet B1–B6. No duplicate receipts, excess memory, partial group visibility or cross-policy reuse. |
| I9 | Compare the archival writer and restricted-host reader on frozen inputs. | Byte comparison where the archival contract requires it, statistical equivalence elsewhere, explicit evidence limits and one authoritative writer. |
| Later | Bind qualified facts to an approved Universe model and transient admission policy. | Verify direct and snapshot projections on the same supported scope. No dependency on this step for I1–I9. |

### 15.2 Regression cases with decisive outcomes

| ID | Input or fault | Required result |
|---|---|---|
| X01 | Select only one FNS series. Repeat for the other. | No request, parser, directory creation or product dependency for the unselected series. |
| X02 | Select Y2 and M04 for boundary 2026-12-01. | Tula values 243 and 13,169. A same-month join to 2026-12-10 would produce 13,127 and must fail this test. |
| X03 | Select all register subjects, legal entities only and all microenterprises separately. | Tula 55,964, 14,930 and 53,908 respectively. Distinct selectors and origins. |
| X04 | Request 2021-01-01 proceedings, then 2021-02-01. | Unavailable by layout on the first date. Tula 244 on the second. |
| X05 | Move from 2023-01-01 to 2023-02-01. | The selector moves from 09 to 08. Methodological comparability is assessed independently. |
| X06 | Select the 2019-06-01 legal release. | Tula 31,620 and 1,748. No proceedings value or fabricated legal kinds. Repeating the sparse pattern at another date does not inherit the exception. |
| X07 | Request 2015-07-01 from the reviewed archive. | Explicit gap. Do not select the next month. |
| X08 | Code 50 in April 2013, or 29 and 72 without perimeter decisions. | Preserve separate rows. No arbitrary first match and no double assignment. |
| X09 | Release lists one ZIP but bytes indicate RAR. Then remove the reader. | Preserve the evidence of the discrepancy. Accept only within an explicitly supported rule. Report the unavailable reader independently of numeric data availability elsewhere. |
| X10 | Mix SME dates, replace a count by a Boolean, duplicate a region or break V04. | Reject the affected result before publication, preserving the previous accepted edition. |
| X11 | Remove a published subtotal, then suppress a component. | An allowed complete sum has derived status. A protected component cannot be reconstructed. |
| X12 | Reopen R without O, change the last row after preflight or truncate the file. | A valid detached table passes. Changed or truncated evidence fails before returning even the first page. |
| X13 | Pass an aligned value twice or reuse it after changing the reference edition. | No second calendar shift or second alias conversion. Re-evaluate only from a valid native basis. |
| X14 | Use a monthly, quarterly and annual display over the same source. | One native input per issue and the exact closing stock for each frequency. No stock accumulation. |
| X15 | Request a Wiki product with both intermediate writes forbidden. | No durable O or R. Product evidence reports both transient parents and replay limitations. |
| X16 | Request original and records delivery as files and ZIP. | Identical member names and bytes after extraction of the outer transfer package. An original publisher archive remains intact. |
| X17 | Recheck a link with modified bytes and unchanged visible data, then with one corrected cell. | Distinct receipt for changed material. The actual correction invalidates the dependent coordinates only. |
| X18 | Cancel one of two consumers while a shared decode runs. Fail the renderer after successful R publication. | The remaining consumer completes. Retry rendering from accepted input with no duplicate source execution. |
| X19 | An old and a new release compete for one boundary. | Explicit pin, declared selection rule or unresolved conflict. Never silently prefer filesystem order. |
| X20 | No model mappings or incomplete strict model input. | Explain the restriction. Preserve usable direct evidence without declaring an accepted common fact. |

Extend the existing tests in `tests/domains_target/fns/test_static_domain.py` and `tests/integration/space/test_series.py`. Include the native and wide cases in `tests/integration/standard_routes/test_regional_economy.py` and `test_regional_register_checks.py`. Keep `tests/integration/space/test_regional_manual.py` as a check on the three workbooks, and `test_transition_readers.py` for controlled round trips. Test archive delivery, goal selection and model admission separately. A direct helper call does not prove a managed end-to-end route.

### 15.3 Decisions left open and safe initial choices

| Question | Initial design choice | What would change it |
|---|---|---|
| G1 · Which legal forms and SME groups should users see by default? | All-forms Y1–Y3 and corporate M02, M04–M06 as separate selectable measures. Preserve the full authorized archival scope. | An explicit user selection or product profile |
| G2 · How should the first SME issue be placed? | Keep 2016-08-01 as native only with an unresolved common date. | A reviewed exception for that specific issue |
| G3 · Which histories can support comparisons? | Keep layout, definition and comparability separate. Restrict unreviewed crossings and Y3 arithmetic. | Reviewed methodology intervals with supporting tests |
| G4 · Which physical inputs can be omitted from long-lived storage? | Respect each request's retention policy and keep sufficient evidence for the promised use. | A stronger reproducibility obligation or host restriction |
| G5 · What is outside the first implementation? | New scenarios and cascades, database deployment, unrelated source migrations and environment repair | Separate product work |

## 16. Applying the method to other publishers

### 16.1 Bank of Russia lending workbooks

`domains/cbr/methods/tables/corporate_lending/debt/schema.py:11–65` already declares six named sheet roles for 01_05_A. The dimensions are debt versus overdue debt and rubles versus foreign currency and precious metals versus total. Preserve the precise currency scope, even when a short sheet caption mentions only foreign currency. The existing selection layer also narrows industries. Reuse these definitions when compiling a field plan.

A request for overdue ruble debt selects the reviewed sheet role, row dimensions, unit and date, plus the required checks. A request for total debt reads the published total when available. It cannot automatically substitute the sum of components. Select the corresponding published areas early. A reader that must physically open the whole workbook can still avoid constructing observations for every unrelated sheet.

### 16.2 Rosstat KEP2

`domains/rosstat/common/kep2.py` already declares named indicators, accepted titles, parent relationships and measure roles. `domains/rosstat/methods/interpretation/kep2.py:170–255` uses header checks, period geometry, section context and unit evidence. Keep these controls. Add a reviewed area plan for each supported layout, identifying section, parent, permissible row band, anchor cells, value columns, scale, frequency, basis and approved meaning.

For example, one retail block can contain the overall series and a food subseries. A percentage relative to the prior year and a percentage relative to the prior period occupy different statistical coordinates. The author fixes the names and dimensions in advance. The parser checks whether the expected area still represents them. A repeated title, moved parent or changed unit triggers a targeted review. Fixed row numbers without guards could silently bind a valid number to the wrong indicator.

### 16.3 Entry checklist for each future file family

| ID | Before admitting a new family, establish |
|---|---|
| N1 | Publication channel, issue identity, supported carriers, member selection, revision evidence and local input rules |
| N2 | Required statistical measures, excluded areas, control-only reads, layout periods and supported subsets |
| N3 | Native grain, public table profiles, value states, retention options and inverse reader |
| N4 | Bilingual names, units, scale, populations, territorial and time mappings, inverse date selection and breaks in comparability |
| N5 | Reported versus derived values, dependencies, permitted aggregation and integration restrictions |
| N6 | Independent calls, offline and transient routes, shared execution keys, product selectors, delivery and retry behavior |
| N7 | Real positive and negative examples with known values, expected omissions, observable work counts and cross-route equivalence |

The reusable unit is a declared source table with a qualified path to an observation. Once that path is sound, a new product can request the same information by meaning. A new source contributes its own scientific rules while the action hierarchy, storage choices and transfer mechanisms stay common.

## 17. External evidence

| ID | Publication | Specific support and limitation |
|---|---|---|
| E01 | [FNS, Form 1-YUR, annual card for 2025](https://www.nalog.gov.ru/rn77/related_activities/statistics_and_analytics/forms/15764462/) | The list includes the issue dated 1 January 2026. A calendar-year filter on the card title would miss that observation. |
| E02 | [FNS, Form 1-YUR, annual card for 2026](https://www.nalog.gov.ru/rn77/related_activities/statistics_and_analytics/forms/16601803/) | The card lists the issue of 1 December 2026 and shows publication on 8 December. It supports separating observation and publication dates. |
| E03 | [FNS, Unified SME register statistics](https://rmsp.nalog.ru/statistics.html) | The public table distinguishes the full register, legal entities, entrepreneurs and enterprise-size classes. The dynamic page alone cannot establish historic counters. |
| E04 | [FNS, questions about the Unified SME register](https://rmsp.nalog.ru/qa.html) | The publisher explains monthly posting on the tenth. The following-first boundary is a Stratbox analytical policy. |
| E05 | [FNS order for 2022, Annex 20, Form 1-YUR instructions, reproduced by Garant](https://base.garant.ru/402876405/62ca3c9a93aac147338fa0b3dccb5683/) | The instructions associate the proceedings measure in column 9 with status codes 114–117. |
| E06 | [FNS order for 2026, Annex 27, Form 1-YUR instructions, reproduced by Garant](https://base.garant.ru/413959664/61b0841bc4ac96155aed535a7baa62f9/) | The Part I instructions describe the population in columns 1–8, associate proceedings in column 8 with codes 113–117, and explain cessation through bankruptcy in column 12. They do not establish an uninterrupted comparable interval for every historic release. |
