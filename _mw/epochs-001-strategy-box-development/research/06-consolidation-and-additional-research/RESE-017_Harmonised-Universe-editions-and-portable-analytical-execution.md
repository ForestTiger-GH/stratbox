# Harmonised Universe editions and portable analytical execution

**Assessment** 30 December 2026 · **Subject** Strategy Box statistical integration, database design, query execution, publication, Forecast and agent access · **Terms** harmonisation, edition, selection, evidence, writer authority

**Only fully harmonised data may enter Universe.** A compact source table can serve thousands of queries and still belong to records. This study takes that admission rule as a design constraint and proposes a small set of portable operations over identified editions. A consumer can choose the store at creation, the edition at opening and an eligible engine for each request. The recommended first pair for validation is a local SQLite writer and a separately verified, read-only Parquet representation of the same edition. DuckDB can query the latter in the caller's process. An indexed SQLite edition can serve clients without an analytical runtime. One authority decides which edition was issued for a purpose.

This is architectural research. Implementation observations describe the examined behaviour. Local experiments test selected claims on public Bank of Russia data and deliberately altered controls. External technical facts have numbered sources in the final section. The contracts, release rules and deployment choices are proposals unless explicitly described as implemented or tested. The work establishes neither release readiness nor permission to operate a service.

## Contents

1. **The decision and its limits** — Decide what should travel between implementations and when to stay with one.
2. **Data positions and physical choices** — Place a table, a database, a saved query and a product on the right route.
3. **Full harmonisation before admission** — Determine which rows, definitions, exceptions and proofs can cross into Universe.
4. **A published zero and a quarterly result** — Follow real observations from workbook cells through a portable calculation.
5. **How the processing hierarchy can carry a database** — Connect existing commands, operations, scenarios, cascades and typed ports to physical execution.
6. **Edition identity and analytical requests** — Specify the common read contract, a reproducible question and the limits of equivalence.
7. **Binding an implementation to a use** — Compare extension designs, negotiate capabilities and allocate responsibilities.
8. **Database configurations and their costs** — Choose formats, catalogues, execution engines and services for actual workloads.
9. **Measurements and counterexamples** — Compare complete records, narrow projections, four SQL engines and the present core.
10. **Publication, concurrent work and recovery** — Commit a coherent edition, change writers, reconcile uncertainty and restore service.
11. **Working in restricted environments** — Run a notebook privately, consume a common edition and qualify a service.
12. **AppDock and the Windows application** — Separate collection custody, execution, local replicas and database ownership.
13. **Tabularium and public access** — Build compact records, trustworthy read models, a site and a bounded remote service.
14. **One catalogue for software and agents** — Expose approved operations through Python, MCP and A2A with controlled delegation.
15. **Forecast and collaborative analysis** — Bind actuals to a forecast and keep revisions, discussion and decisions intelligible.
16. **Ten end-to-end cases** — Trace control, evidence, failure and recovery across the same economic example.
17. **Architectural choices and qualification** — Identify what to keep, change, measure and defer at each expansion.
18. **External technical evidence** — Locate the independent specifications and product constraints behind particular claims.

## 1. The decision and its limits

### 1.1 What belongs to the database

**Proposal.** Universe is an integrated statistical database with a durable identity, a governed schema, a history of admitted editions and a means of answering an authorised question against an exact edition. A live database may construct that history. A finite, independently usable publication may carry all or a declared part of it. Both can answer the same question when they preserve the commitments that question requires. A continuously running process is optional.

A borrower can appear under two classifications. A workbook can have the same name after a correction. A file can contain twelve months and cover the wrong year. No storage engine can guess the missing distinctions. The reusable part of Strategy Box is the decision about **which claim the evidence supports**, followed by a precise description of the work a suitable engine may perform.

| Code | Finding and status | Architectural consequence |
|---|---|---|
| F1 | **Required.** Each admitted assertion has a complete interpretation in the target schema. | A reader can ask for facts without completing a mapping or interpreting an Excel token. Candidate preparation and unresolved work stay outside Universe. |
| F2 | **Observed.** The current SDK already binds snapshots, queries, evidence and effects. Local storage, verification and query iteration are coupled. | Reuse the public meanings and the execution checks. Separate a prepared statistical batch from its database writer. |
| F3 | **Measured.** The same 1,946,880 cells survived several representations. Reading the raw XML tokens as quantities would misread 222,822 positions. | Certify values and evidence separately from transport integrity. Make the decoded amount the default numerical projection. |
| F4 | **Measured.** Four engines agreed on six bounded requests and disagreed on ordinary arithmetic outside that subset. | Offer named operations with declared numeric behaviour and explicit rejection. Let providers offer additional qualified operations. |
| F5 | **Measured.** The same fact and identical record bytes in two local spaces yielded different snapshot pins. | Preserve local identity. Add a portable edition manifest with explicit equivalence checks for transfer. |
| F6 | **Proposed.** A publication may be a small immutable set of objects, an indexed file or a server snapshot with a durable export. | Choose one writer for each continuing history. Permit several independently replaceable readers. |
| F7 | **Open.** End-to-end multi-user operation across real hosts, remote policy enforcement and safe recovery under partition need separate trials. | Start with one owner, private work and read-only distribution. Escalate only the responsibilities that require central control. |

### 1.2 How far the original hypothesis holds

A domain method can ask for three consecutive monthly flows, test the perimeter and compute a quarter independently of storage. The same method cannot require unrestricted SQL, a shared writable file, synchronous cancellation, permanent historical reads and global publication from every provider. A static site has no general writer. A server may refuse row export. A desktop can be disconnected before a long job completes.

The stronger design makes **the selection, result obligations and evidence portable**. Each physical profile offers a coherent set of ways to meet them. Read portability is broad. Analytical pushdown is conditional. Authority to admit, publish, repair or change a writer is narrow. Concurrency control, storage layout and execution scheduling remain local to the responsible implementation.

The simplest counterproposal is a single SQLite database and a few typed functions. It wins for a private workspace with moderate histories, indexed lookups, no native analytical dependency and no repeated distribution. The first reason to add another representation is measurable transfer or query cost, a host restriction or an independent reader. The first reason to add a service is a promise that an individual process cannot keep.

### 1.3 One question fixes the boundary

Consider the published total of loans issued to resident legal entities and individual entrepreneurs in Russia in the third quarter of 2026, across all activities and currencies. One consumer wants a quotation of the monthly cells. Another wants their sum. A third wants what a forecaster could have known at a particular instant. All three can start with the same files. They need different proof.

A dated, fully harmonised edition can answer the first two for an identified source selection. The third also requires defensible time-of-availability evidence, a revision policy and the relevant information set. A local collection date can establish possession under stated conditions. It cannot establish the date of first public availability. A query should be able to return the first two results and decline the third with a specific reason.

## 2. Data positions and physical choices

### 2.1 Preserve all legal routes

**Implementation observation.** The position matrix covers the six positions below. The processing stage of a command, the position of a data contribution and the lifetime of a stored artifact are separate attributes.

| Code | Position | What qualifies the object | Direct data destinations |
|---|---|---|---|
| E | external | Outside source, supplied table or locator. Discovery can remain external. | O, T, R |
| O | originals | Source material retained with its occurrence, origin and integrity evidence. | O, T, R |
| T | readables | Admitted representation of source content suitable for the next processing step. | T, R |
| R | records | A structured table in a source or publication family's own coordinates. It can carry additional proved statistical properties. | R, U, W |
| U | universe | An admitted, fully harmonised body of facts or a selection or derivation over that body. | U, W |
| W | wiki | A view, analytical brief, chart, workbook or another product with its own acceptance scope. | W |

E to U or W, O to U or W and T to U or W require composition. An external structured feed may reach R directly. An original spreadsheet may go directly to R through decoding and interpretation. A technical decoder object need never acquire the authority of a readable transcription. A caller can complete a route in memory without saving every intermediate. The test is whether the intervening obligations were met.

E to E is discovery. Delivery from a retained position back to an external recipient is a distinct effect. The reverse directions from T to O, R to O or T, U to O, T or R, and W to O, T, R or U have no ordinary data transition. If someone supplies an edited workbook, identify a new external occurrence and interpret it under a declared input contract. A presentation cannot silently replace source evidence.

```mermaid
flowchart TD
    E["External publication"] --> O["Original"]
    E --> T["Readable"]
    O --> T
    E --> R["Source records"]
    O --> R
    T --> R
    R --> H["Harmonise for declared use"]
    H --> C["Candidate and evidence"]
    C --> G{"Complete for admission?"}
    G -->|Yes| U["Universe edition"]
    G -->|No| X["Records-side findings"]
    R --> V["Qualified direct view"]
    V --> W["Wiki product"]
    U --> W
    U --> D["Checked derivation"]
    D --> U
```

Harmonisation, candidate evaluation and diagnostics in the diagram are operations and results within the existing route. They add no permanent data position. A direct view applies the properties needed by that view. It cannot label its inputs as Universe facts by virtue of producing a useful workbook.

### 2.2 Seven questions about the same bytes

| Code | Dimension | Example answer | What may vary independently | Necessary coupling |
|---|---|---|---|---|
| A1 | Statistical meaning | Published monthly flow for one national population | Labels, presentation and layout | Method, perimeter, unit, period, origin and compatible classifications |
| A2 | Logical database | Facts, definitions, edition membership, evidence links and derived parents | Row order and physical partitioning | Constraints, identifiers, coverage and retained history |
| A3 | Physical encoding | Parquet groups, SQLite pages, native analytical blocks | Compression, file names and indexes | Reader features, data types, rounding and schema evolution |
| A4 | Executor | Embedded SQL, a server plan or a reference calculation | Location and degree of parallelism | Supported operators, intermediate precision, isolation and budgets |
| A5 | Placement | Private disk, shared objects or managed collection | Replica and host | Custody, persistence, useful transfer size and failure model |
| A6 | Access | Local capability, scoped object reader or remote method | Transport and credentials | Rights at the actual point of use and retention of effects |
| A7 | Client | Python, a notebook, a desktop, a site or an agent | Presentation and conversation | Same result obligations, permitted disclosure and confirmation |

A publisher's Parquet attachment is O when kept as received. Re-encoding native rows as Parquet is R. Storing only admitted harmonised relations in Parquet with a verified catalogue and edition membership can implement U. A Parquet extract with selected columns and display rounding can be W. A single SQLite file can hold a catalogue, a source index or the whole logical database. A SQL view over raw tables that performs unresolved interpretation at read time remains a preparation mechanism.

A virtual implementation is possible. Freeze the inputs and rule set, execute and verify complete admission first, then retain a deterministic reconstruction and an accepted membership commitment. Re-evaluation may materialise those already admitted facts. If the reader must decide which period a source means, select an unresolved definition or discover which rows passed, admission never finished. For the first implementation materialise the facts. The virtual alternative adds proof and replay costs.

### 2.3 Avoid accidental complexity at the boundaries

Use the smallest independently meaningful unit. Keep a worksheet as a source table when a user can request it, verify it and explain its coverage independently. Retain the whole issue as its parent. When tables require a joint release control, admit them as a set even if stored individually. A row group, a database page and a network message need no individual analytical identity.

Keep reference data in a separately identifiable registry. Resolve the exact editions actually used. Do not select classifications by whatever registry happens to be installed at query time. Private scratch, the run journal, a search index and a cache are operational state. They can support any position without becoming additional statistical layers.

## 3. Full harmonisation before admission

### 3.1 Where interpretation ends

**Design constraint.** Use *harmonisation* for the statistical work formerly described as alignment. A parser identifies the publisher's coordinates and decodes the data. A domain specification states what a target fact means. Harmonisation applies the required transformations and proves that meaning. Integration accepts complete assertions, reconciles competing contributions, establishes membership and commits one edition.

Two properties have different quantifiers. Every fact must satisfy every required property of its declared target. An edition must meet every required coverage obligation of its declared scope. A small, deliberately scoped edition can be complete. An accidental omission from a national release cannot be cured by narrowing its scope after the run. Create a new request and an independently named scope if a smaller publication would be useful.

A fully harmonised national stock can still be unsuitable for aggregation across time. A fully harmonised estimate may be unsuitable as a reported actual. A fully harmonised source-defined quantity can have a distinct canonical concept whose definition explicitly differs from a superficially similar series. This requires an approved, complete definition. Inventing a generic code to accommodate an unknown category would defeat admission.

### 3.2 Which properties must be proved

Let `C` be the immutable target contract, `S` its declared scope and `r` a source occurrence. Resolve `required(C,r)` as the transitive closure of mandatory properties and their dependencies. The domain owns the requirements. The caller can choose a target and a scope. A client cannot remove a required property from that target.

| Code | Admission question | Positive evidence | Action on failure |
|---|---|---|---|
| H01 | Which source assertion is this? | Publisher, family, issue, revision, original digest, sheet or section, row and column, record member, typed token and reader identity | Preserve the native row and locate the first unverified step |
| H02 | Which economic quantity? | Canonical concept, stock, interval flow, cumulative flow, ratio, price, index, count or explicitly defined estimate, and allowed operations | Stop an ambiguous conversion or calculation |
| H03 | Who and what is covered? | Entity, territory, level, institutional perimeter, population, consolidation and exclusion rules, each required breakdown including an explicit total | Keep an unmapped subject or missing breakdown outside the fact set |
| H04 | Which time is measured? | Instant or inclusive interval, calendar, reset, frequency, reporting basis, native date and approved display correspondence | Reject a shifted or incomplete interval |
| H05 | What quantity is stored? | Exact interpreted value or admitted absence, source unit and scale, target unit, conversion rule, resolution, precision and rounding stage | Preserve the literal evidence. Reject unknown scale, overflow or implicit rounding |
| H06 | Which decisions define comparability? | Dictionary, classification, correspondence, methodology, definition and effective intervals. Include explicit identity mappings | Reject overlapping mappings or a validity break inside an interval unless a reviewed allocation exists |
| H07 | What kind of assertion is it? | Reported, adjusted, reconstructed, derived or forecast, with method and exact parent identities where applicable | Reject substitution across origins |
| H08 | Which vintage and availability claim? | Source revision, status, ingestion event, release evidence and applicable cutoff basis | A historical-availability target fails without that proof. A named-edition target can declare availability unknown if explicitly allowed |
| H09 | What other rows are required? | Expected set, uniqueness, applicable totals, permitted residuals, support for numerator and denominator, completeness by slice | Reject the affected admission unit or withhold the edition |
| H10 | Can this result be retained and used here? | Admitted source rights, purpose, permitted evidence projection and a valid target writer | Keep a refusal separate from a statistical absence |

An explicit inapplicability is a reviewed value of a property. A missing property with a default supplied by an individual renderer is not. For a required currency scope, `total` means the published all-currency total. It never means “no currency predicate provided”.

**Executable acceptance condition, expressed as a proposal**

```text
eligible(candidate, contract, references) =
    required_properties(candidate, contract) subset_of proved_properties(candidate)
    and effective_over_whole_period(references, candidate)
    and canonical_types_and_origins_valid(candidate, contract)
    and reproducible_evidence(candidate)

admissible(batch, scope) =
    every_member_eligible(batch)
    and accepted_coordinates(batch) = expected_coordinates(scope)
    and no_unresolved_competition(batch)
    and joint_controls_pass(batch, scope)
    and no_undeclared_exclusion(batch, scope)
```

The expected set contains values and explicitly admissible absence assertions. For an open register, the obligation can be exhaustive membership of a pinned source set plus declared exclusions and a reconciliation count. A fabricated Cartesian product of every code and month is a poor substitute. Record the expected-set construction independently of the rows that happened to load. Resolve authorisation, base revision, writer term and operation identity again at commit.

### 3.3 Where a failed candidate goes

| Code | Case | What can enter Universe | What remains accessible through another route |
|---|---|---|---|
| C1 | Two observations agree after exact conversion on one reviewed coordinate | One fact with both contribution references and an explicit reconciliation rule | Each native token, unit, status, publication and conversion proof |
| C2 | Two eligible sources disagree and neither has priority | No numerical winner. Withhold an edition requiring this fact | Both proposed values, the decision required and affected products |
| C3 | A reviewed priority or supersession rule selects one source | The selected assertion with a decision reference and supersession link | Competing assertions and restrictions remain in the evidence history |
| C4 | A source explicitly suppresses a value | A fully typed absence if the contract admits suppression for that coordinate | Source marker and permitted explanation. No numerical zero |
| C5 | An expected file or row is missing | No invented observation. A required missing member blocks issue | Coverage finding and independent evidence of the missing input |
| C6 | An amount is reconstructed from margins | A separate derived assertion only after its method, identifiability and uncertainty pass their own contract | Assumptions, feasible alternatives and any unresolved allocation |
| C7 | A mapping changes across the measured interval | Only an approved interval-specific treatment with defensible weights or native subperiods | The intact unsplit source and the reason a proposed split failed |
| C8 | A user cannot see a fact | The authorised underlying edition is unchanged | The access layer applies the disclosure policy. A filtered result cannot prove absence |

A distinction between **conflicting evidence** and **admitted disagreement** matters. Two different identified methodologies can each produce valid harmonised facts on different coordinates. Two analysts can issue distinct scenario estimates. Preserve them as such. Competing values for the same unqualified coordinate require a decision before admission. A query on preparation evidence can include them. A facts query cannot make that decision implicitly with `MAX`, input order or the first SQL row.

Diagnostics and proposed values may share hardware with the database. Keep their namespace, permissions and lifecycle outside the admitted logical relations. No “all rows” view, fallback join, restore or federated source may reintroduce them. A fact can carry an opaque proof reference. Returning the underlying extract requires a separate permitted evidence read.

### 3.4 Selective work survives the stronger rule

A domain can apply harmonisation immediately after parsing, on reopened records or in both places. The first call might establish period and source unit. The second can reuse those proofs and add effective geographic correspondence and measure classification. Reuse requires equality of input occurrence, field scope, rule, parameters, applicable references and dependent properties. A changed definition invalidates the dependent proof even if the country label is identical.

1. Parse once into a source-owned table. Keep exact source evidence.
2. Resolve a target. Expand its required properties, including conditional ones such as currency for lending.
3. Reuse matching proofs. Compute missing properties. If two steps disagree on a property, stop before committing a winner.
4. Perform set-level checks over all affected partitions. An exhaustive partition audit may require reading keys from unmodified partitions.
5. Produce an immutable accepted batch, an account of all attempted inputs and separate findings. Admit the batch under the exact checked contract. Fail if that contract or the applicable references changed.
6. If only a native quotation was requested, finish at records or the direct product. A user can still work with material that has yet to qualify for Universe.

The property proof must identify its transformation stage. Multiplying millions by a million on intake and again after reopening would convert a correct source into a plausible but false total. Store the original quantity, canonical representation and conversion once. A display conversion has its own output contract.

### 3.5 Examples outside the regular loan tables

A tax register observed on the tenth can appear in the reporting month under an approved correspondence. Its observation date remains the tenth. An office count captured a few days after a month boundary needs a specific validity rule to represent that boundary. In both cases an economic placement rule grants no earlier knowledge of the release.

A year-to-date fiscal amount for June is eligible under its cumulative concept. To obtain the second quarter, require the matching March comparator, the same January reset, perimeter, basis and sign. Subtract the cumulative totals. For three independently additive monthly amounts, sum the disjoint intervals. For a stock use the required observation instant. For a rate use compatible weights and their coverage. For a chained index verify base and weight changes. For a regional population reconstructed from indirect counts, keep the estimation method and its uncertainty. A generic time aggregation button cannot determine these choices.

## 4. A published zero and a quarterly result

### 4.1 The public fixture

**Measured.** The fixture contains 83 issues of outstanding and overdue debt and 94 of new loans to resident legal entities and individual entrepreneurs, by economic activity and selected uses. The Bank of Russia distinguishes the two publication families [E01]. The retained observations cover stocks from 1 January 2020 through 1 November 2026 and monthly flows from January 2019 through October 2026. Each sheet contributes 96 territorial positions and 26 indicators. Debt has six sheets per issue, issuance three. The resulting 1,243,008 and 703,872 cells include published totals, components and nested sectors.

For every issue, the local check compared both the source workbook and the CSV against their expected SHA-256 digests. It compared all 26 fields in order as text against 15 annual Parquet parts, preserving empty strings and embedded newlines. It then resolved the workbook relationships, sheet name, address, stored cell type, value element and shared string table. The evidence prefix had to equal the workbook digest. A decimal comparison of the decoded quantity against the records value passed for every cell. No addressed cell had a formula. This verifies the referenced values. It cannot prove that the extraction selected the right economic perimeter, every intended cell or the correct publication vintage.

| Code | Checked property | Result | What it establishes |
|---|---|---:|---|
| B1 | Workbook–CSV pairs checked | 177 | The inputs match this fixture |
| B2 | Stored XML value equals the raw token | 1,946,880 | Preservation of physical evidence |
| B3 | Raw token and value differ as text | 228,630 | Textual equality would reject valid representations |
| B4 | Shared-string positions whose raw index differs numerically from the decoded value | 222,822 | A literal number reader would misstate these positions |
| B5 | Other spelling differences with equal numerical meaning | 5,808 | Exponent or equivalent decimal spelling need not change the amount |
| B6 | Reported zeros after decoding | 853,234 | Missingness cannot be inferred from zero |
| B7 | Decoded numerical disagreements with records | 0 | This fixture supports the typed decoding step |

At D6 on the rouble debt sheet for 1 January 2020, the stored token is `29` and the cell is a shared-string reference. Entry 29 contains `0`. The correct result is a reported zero [E02]. The raw-token lookup demonstrated its intended ability to locate the source. It would be unsafe to connect the same output field directly to a chart as an amount. For a formula cell, a stale cached result, date serial, footnote or suppression marker, define another decoding and acceptance case.

### 4.2 Three totals that a database can confuse

**Measured.** The following national cells use the published total across activities and the three currency scopes. Values are in millions of roubles. The last column is the published total less the other two columns. It is a reconciliation diagnostic. The retained values alone do not identify the cause of the residual.

| Code | Economic period | Reporting date | Published total | Roubles | Foreign currency and precious metals | Residual |
|---|---|---|---:|---:|---:|---:|
| J | July 2026 | 1 August | 8,139,930 | 7,596,759 | 543,171 | 0 |
| A | August 2026 | 1 September | 7,183,059 | 6,688,568 | 494,492 | −1 |
| S | September 2026 | 1 October | 7,663,124 | 7,170,822 | 492,302 | 0 |
| O | October 2026 | 1 November | 7,975,516 | 7,566,268 | 409,247 | +1 |

The published monthly totals give **22,986,113 million RUB** for July through September. Summing the component cells gives 22,986,114 million. Extending the same test to October produces 30,961,629 million by both routes. Two discrepancies cancel. A four-month equality check would miss the error in the quarterly method. Preserve the published totals and test residuals at the grain of the control. An allowed tolerance qualifies the control. It does not authorise changing an input.

The workbook dated 1 November also has a different national fact in the debt family, **92,279,481 million RUB outstanding** at that instant. Overdue debt of 3,333,905 million is included in the outstanding concept. Adding the two, summing stocks over time, including district totals alongside regions or substituting the stock for October issuance would each violate a different condition. A useful answer names the quantity, period, origin and unit before displaying the number.

### 4.3 A local admission and replay experiment

**Test assumptions.** For this narrow demonstration, treat only the four reported national all-activity, all-currency issuance cells as members of a fixture-specific series under one assumed stable definition. Require the exact publisher subject namespace and code, country level, corporate perimeter, monthly interval, new lending, total currency, total activity, RUB scale 1,000,000, reported status and a checked source address. Require first through last day of the month and a reporting date one day later. The date rule is local to this example. No historical availability or independent review of the economic methodology is claimed.

The test sorted the four accepted tuples by reference month, converted to integer base roubles, and retained inclusive dates and workbook cell evidence. Each of seven changes was rejected in isolation. They removed a month, duplicated one, removed the breakdowns, changed the scale, substituted suppression, shortened July or changed the territorial level. Reversing input order preserved the result. SQLite and DuckDB returned identical tuples and the same three-month sum of **22,986,113,000,000 RUB**. This small validator was an experiment outside the product. It does not implement the complete admission proposal.

**Synthetic corrections.** Increasing July by one million roubles and changing its evidence raised the result to 22,986,114,000,000 RUB. Reducing August by one million as well restored the original quarter. All three evidence-bearing tuple sets had different identities. A saved chart can be numerically unchanged while a statement about monthly movement or a forecast's starting material requires review.

### 4.4 Where time partitioning fails

An annual file selected by reporting year can contain the previous December and omit the intended December. Both it and the correct reference-year series can have twelve rows. For example, December 2025 issuance is in the January 2026 reporting issue. Use the reporting date for finding candidate objects. Select observations by their actual reference interval and check the exact expected set. The selector for a quarter that ends in September must include the issue dated 1 October.

A continuous analytical view needs distinct fields for economic time, issue label, public availability where established, first observed availability, admission and issuance of the database edition. Corrections can keep the first two fields. Record uncertainty about dates and clock precision. Do not assign midnight or the first public day from a local import timestamp.

## 5. How the processing hierarchy can carry a database

### 5.1 What already works and where the abstraction leaks

**Observed implementation.** A StrategyBox session exposes discovery, preparation and execution over a catalogue. DataSpace supplies retained members, receipts, run state and a local Universe. A direct call can also consume supplied values. A prepared action adds specific checks and lifetime obligations. Equality of returned values establishes only one part of their equivalence.

| Code | Behaviour found in the implementation | Reusable decision | Limit to address |
|---|---|---|---|
| I1 | Domain series specify interpretation and statistical methods. Extraction can begin with material, decoded physical content or tables and validates a dataset. | Select the method from the domain and actual input profile. | A physical table does not prove a statistical use. |
| I2 | `operation.observations.align` and `operation.observations.standardise` have the harmonisation function. The latter can request a property closure. Evidence can include applications, unresolved items and gaps. | Reuse the domain properties, demands and assessments. | A successful selective call is insufficient for a target with more required properties. |
| I3 | `operation.universe.integrate`, `operation.universe.slice` and `operation.universe.derive` wrap matching commands. Their functions are integration, extraction and calculation. | Keep these operations and their effect boundaries. | A slice is U to U even though the function is extraction. Function alone cannot determine a route. |
| I4 | The commands take a string `space_request` and return a mapping with snapshot or slice semantics. `UniverseAccess` binds the request to the space, catalogue, operation and arguments. | A command need never receive a mutable database object. | A generated client seeing one string input cannot infer an economic query, authorisation or rejection policy. |
| I5 | Writes describe an intent, bind an effect to the provider scope and support reconciliation. A returned snapshot can be rechecked. | Keep operation identity and a way to resolve lost replies. | Read permission, permission to commit and permission to inspect a previous receipt are separable. |
| I6 | The SDK instantiates the local implementation. Integration accepts up to 10,000 distinct records references with CSV members and targets. Readers check receipts, profile and readiness. | Keep immutable input membership and qualified readers. | A list of remote objects or Parquet parts cannot be passed as an equivalent input by changing a file suffix. |
| I7 | A bounded stage decodes before the writer starts, then checks the staged stream again. The review maps entities over the full interval and checks measure, unit, kind, scale and requested qualifiers. | Retain admission before durable effects and exact decimal handling. | Some interpretation still occurs inside SQL insertion. Default integration can store unresolved rows, conflict variants and coverage findings in one snapshot. |
| I8 | SQL state is committed before an external snapshot manifest is installed. A verified exact replay can repair a missing manifest. | Keep recovery by evidence and distinguish database commit from visibility. | The local path, SQLite schema, side files, local transaction and manifest procedure belong to this implementation. |
| I9 | `SliceQuery`, `UniversePin` and `UniverseSlice` are closed values. The reader verifies snapshot contents and manifests, applies predicates and binds the cursor to the selection. | Extend these meanings instead of adding a second query system. | The content calculation includes storage-shaped rows and local identities. Reopening every page repeats verification. |
| I10 | A regional office-density comparison accepts qualified source operands or a pinned Universe slice. The retained derivation verifies a particular January method and its parents. | Use this as a reference case for two entrances into a calculation. | It does not provide generic derivation, arbitrary expression execution or arbitrary multi-parent admission. |
| I11 | The economic workbook cascade can resolve regional records, then use the resolved national evidence. | Preserve the direct records-to-product path and the national total. | Require a separate evidence-equivalence test before substituting a Universe result. |
| I12 | The ordinary provider bundle offers file, HTTP, secret and workbook-style roles. A managed run adds a request-specific Universe provider. | Use existing capability requirements, explicit selection and scoped grants. | Adding a file provider alone cannot replace database semantics. A general external database factory remains a design change. |

The most important separation is between two existing opportunities for review. The domain can establish statistical properties on records. The database insertion path can independently map a source observation. If each interprets the same property differently, a result can pass one route and fail another. Give each property one rule owner and a reusable proof. Have the writer validate that proof and its inputs. Keep SQL constraints as an independent final defence against invalid batches.

### 5.2 The processing unit and the authority behind it

| Code | Level | Example | What the next level can rely on |
|---|---|---|---|
| L1 | Domain specification | Issuance interval, resident perimeter, currency roles, concept and reference requirements | A rule selected by stable identity and effective scope |
| L2 | Command | Decode one sheet, establish a property, open an edition, scan a bounded selection, commit a checked batch | Typed inputs and outputs, resource class, declared access, direct failures and effect |
| L3 | Operation | Harmonise records for a target, integrate an accepted batch, select facts, derive a qualified quarter | A complete functional outcome with an assessment, evidence and explicit alternatives |
| L4 | Scenario | Answer a quarterly lending question or review a proposed database edition | A purposeful combination of operations, acceptance criteria and independent unresolved obligations |
| L5 | Cascade | Refresh eligible issues, integrate, prepare regional and national products and conditionally release them | Coordinated results with independent receipt, retry and completion boundaries |
| L6 | SDK and applications | Ask, preview, confirm, run, explain, resume | One stable way to discover and invoke permitted work at any meaningful level |

A route describes permitted composition. A plan resolves the actual branch, methods, inputs, limits, destinations and effects. A transition declares needs, products, uses and obligations. Discovery can enumerate possible entrances from the selected catalogue. At preparation, match the semantic type, cardinality, data position, target relationship, supported uses, effective definitions and evidence. At execution, recheck dynamic conditions. An object-shaped mapping without a qualified reader is insufficient.

The method requested also matters. “Apply the published-total method” binds the calculation. “Give me a comparable quarter” can permit a validated equivalent result. “Execute the signed-off review procedure” can require an independent second check even when a previous calculation exists. Share one scan only when the permitted row set, snapshot, purpose, physical access and effective observation can be satisfied together. Preserve separate logical acceptance and effects for each consumer.

### 5.3 Proposed contracts at the ports

These are example meanings for values. Several can be fields of an existing descriptor. A type deserves a separate runtime object only when it has an independent consumer or lifetime.

| Code | Value or reference | Minimum content and role | Transfer rule |
|---|---|---|---|
| P01 | `TableRef` | Occurrence, schema, table selector, member digest, reader and coverage. Primary extraction result | Inline small values or retain a reference whose resolver verifies the member |
| P02 | `TableSet` | Ordered or keyed members, joint release and completeness rule | Pass the descriptor. Read members as needed under one consistent binding |
| P03 | `ObservationBatch` | Typed columns, origin, native coordinates, value states and evidence map | Bounded local rows or an Arrow batch. A stream states order, terminal check and owner |
| P04 | `HarmonisationReport` | Target, dependencies, proved properties, input counts, exclusions, reasons, control results | Evidence and diagnostics can be read separately under their own permissions |
| P05 | `AdmittedBatch` | Canonical facts, target schema, scope, coverage, proof identities and input commitment | One-use stream or immutable staged reference. Commit only after validated completion |
| P06 | `UniverseRef` | Database identity and governing namespace | Resolve against an allowed binding. A location can change without changing this identity |
| P07 | `EditionRef` | Database, immutable edition, semantic and evidence commitments, scope, schema and method identities | Pin before scanning. Retain the exact source pin for replay where it matters |
| P08 | `Selection` | Edition, predicates, period policy, origin, conflict and absence policy, projection, order, evidence level | Canonical data. No executable code, credentials or physical locations |
| P09 | `Slice` | Rows, returned scope, coverage, evidence references, continuation, finality and result proof | Bounded result, reader-owned stream or durable result reference |
| P10 | `Calculation` | Named method, parameters, inputs, weights, unit rules, rounding and preconditions | Bind before lowering to SQL. A lazy expression has no result authority |
| P11 | `DerivedResult` | Typed outcome, precision, limitations and parent links | Return directly, admit as a derived fact or project into a product under distinct grants |
| P12 | `EffectReceipt` | Authority, operation, request meaning, expected base, outcome and accepted object | Reopen at the deciding authority. A transport success cannot replace it |

For example, the quarter is `primary`. A staged batch is `intermediate`. The selected classification and calendar are `supporting`. Parent cells and the control report are `evidence`. An unmatched label is `diagnostic`. The same object can fill another role in a different request. An evidence inspection can make that control report its primary result. Role never confers authority to publish.

### 5.4 Compose the work without constructing a second execution framework

```mermaid
flowchart TD
    Q["SDK or application request"] --> P["Prepare typed operation"]
    P --> D["Domain rules and references"]
    P --> B["Resolve resource and grant"]
    D --> V["Validate the selected plan"]
    B --> V
    V --> R["Read pinned facts"]
    V --> H["Harmonise records"]
    H --> I["Check admission"]
    I --> C["Commit edition"]
    R --> F["Calculate or explain"]
    C --> O["Result and evidence"]
    F --> O
    O --> W["Optional product or delivery"]
```

Consider the R to U transition. Its public input describes the exact table set, target and requirements. Internally it can still pass a request digest to the provider. The provider receives only a capability for that prepared intent. Its writer checks the input commitment, schema, base and full harmonisation report. It returns an immutable edition and the commit receipt. A separate publication operation makes that edition discoverable for an audience. A successful integration need never change a shared pointer.

For U to U, a slice can be an in-memory result. A calculation can reference a parent selection without retaining another database. Persisting a derived series requires a declared write, the full parent and method checks and a new edition. For U to W, resolve the exact observation set before presentation. Keep the product's membership, display scale and publication decision independent.

Expose a database operation when it has a meaningful request, result and recovery boundary. Keep locks, transactions, scan planning, row groups, indexing, compaction, vacuum, internal retries and cursor implementation behind the provider. A physical join order is an engine decision. An economic join on two classifications is a domain decision. Turning every internal database step into a cascade would create recovery points that cannot safely be resumed.

### 5.5 What to move across a boundary

A small, already materialised scalar with evidence can travel directly. An entire historical table usually travels by immutable reference. For a finite local calculation, use a single verified stream with byte and row budgets, backpressure, cancellation checks, a final count and a digest. A consumer that needs global uniqueness or conflict rejection must withhold final output until those obligations pass. A failed tail invalidates any provisional display.

Push down filtering, projection and arithmetic only where the provider proves the same result and the caller has the corresponding use. Return a permitted aggregate remotely when raw rows must stay at the authority. If neither local transfer nor equivalent remote execution is permitted, decline that plan. A lazy local relation can hold an engine connection. Across a process boundary send the closed selection and a pinned edition, or an expiring service-side handle with a way to recover the accepted job. Never serialise a live connection.

## 6. Edition identity and analytical requests

### 6.1 Give each identity one question to answer

| Code | Identity | Construction or owner | When it must change |
|---|---|---|---|
| D1 | Source occurrence | Publisher, series, issue, revision, acquisition evidence and object digest | Another occurrence or correction, even when the visible name is unchanged |
| D2 | Native observation | Occurrence, table, cell or stable row key, field and interpretation | Reinterpretation, changed source or corrected location |
| D3 | Economic coordinate | Entity and geography, concept, period and kind, population, dimensional breakdowns, target unit, method and effective definition | Any change in meaning, including an incompatible classification or comparison basis |
| D4 | Assertion | Coordinate, origin, exact value or absence, selected vintage and contribution or calculation decision | New amount, status, provenance or decision for that coordinate |
| D5 | Database | Issuing namespace and assigned database identity | Creation of an independent continuing history or fork |
| D6 | Logical edition | Database, immutable admission decision, scope, schema, parentage, fact membership and evidence commitments | New issuance, new membership, rules, evidence or scope |
| D7 | Representation | Edition, writer profile, schema mapping, ordered object lengths and digests, physical options | Repacking, new index included in the certified set or physical re-encoding |
| D8 | Replica and binding | Managed instance, representation, verified coverage, custody and current binding generation | Relocation, replacement, divergent copy or new custody |
| D9 | Analytical selection | Exact edition set, canonical request, permitted resolved scope, calendar, policy, method and parameters | Rebinding a moving alias, a semantic change or a change to the visible population |
| D10 | Execution and result | Selection, implementation and dependency evidence, attempt, outcome and returned commitments | A rerun creates an attempt. Equal results can retain equal content commitments |
| D11 | Product issue and delivery | Product members, acceptance scope, issue decision, audience and individual receiver outcome | A new issue, changed destination or separate delivery obligation |

A public release identifiable by its authority is distinct from an independently recomputed equivalent edition. A replica retains the original database and edition and receives its own placement identity. A copied file becomes a replica only after provenance, currency of its binding and verified membership are known. A working fork can retain an immutable parent and must acquire its own authority before new writes. A filtered publication has a declared coverage boundary and a link to its parent where disclosure permits.

**Proposed minimum logical relations.** Keep `edition`, `definition`, `assertion`, `membership`, `evidence_link` and `derivation_input`. An edition fixes definitions and its scope. Membership uniquely resolves an assertion per coordinate and origin within an explicit decision policy. Evidence links carry a typed locator and proof reference. Derivation inputs preserve the parent edition, assertion and operand role. Representations, aliases, jobs and effect receipts belong to the operational catalogue. These are logical relations. Small editions can encode several of them in one manifest.

### 6.2 Decide which equality is required

| Code | Claim | Required comparison | Useful counterexample |
|---|---|---|---|
| EQ1 | Same transferred object | Length, digest, member identity and authoritative descriptor | Identical file supplied as two different releases |
| EQ2 | Same source content | Ordered typed fields, distinctions among missing, empty and null, and source locators | Same numerical values after dropping footnotes |
| EQ3 | Same analytical facts | Complete coordinate sets, multiplicities, exact quantities, states, origin, definitions and coverage | Identical column sums after two rows trade values |
| EQ4 | Same reproducible analytical result | EQ3 for the relevant scope, query semantics, parentage, method, controls and required evidence | Same quarter with two changed monthly amounts |
| EQ5 | Same authoritative publication | Same issuer, issue, permitted scope, status, supersession and accepted membership | Independent copy that computes the same facts |
| EQ6 | Equivalent route for a named use | The required equalities plus effective access, resource, timing, recovery and delivery obligations | An accurate local calculation cannot survive closing the only notebook |

Byte equality is useful for transfer. A re-encoded Parquet file can meet EQ4 without EQ1. A narrow static index can meet EQ4 for one named selection without satisfying every question about the parent. Qualify substitution by operation and population. Avoid a single universal “compatible” flag.

Use two logical commitments, one over canonical assertions and one over the authorised evidence graph, plus a separate physical object inventory. For small releases compare every canonical tuple. For large ones sort by a complete stable key, partition on fixed logical ranges and record range boundaries, counts and commitments. Verify that ranges are disjoint and collectively exhaustive. A provider-supplied checksum without an independently trusted expectation cannot establish completeness or authority.

Canonicalisation must specify UTF-8 encoding, field order, explicit types, absence tags, decimal coefficient and scale, dates, duplicate policy and a total ordering. Preserve original spelling separately. Use stable codes for comparison. Treat a sorted predicate set differently from an ordered list of operands. Reject duplicated keys, non-finite numeric inputs, ambiguous local times and unrecognised fields. Only unordered sets can be sorted freely. A sequence of three values with the same sum is insufficient evidence of the original order.

### 6.3 Extend a selection, keep the query language small

**Current baseline.** `SliceQuery` supports measures, entities, whole-interval date containment, statuses, scope, conflict handling, projection and a page size between 1 and 2,000. Its default projection is contributions. An integration can expose accepted, conflicted, unmapped and missing entries. A derived snapshot adds derived values. Scope and an expected pin can be checked. Conflict rejection can inspect the selected rows before yielding any page. These are useful semantics to preserve in their respective channels.

**Proposed public view.** Start a facts selection from admitted assertions. Provide a separate, controlled request to examine contribution evidence, rejected candidates and missing inputs. Introduce explicit dimension filters, concept and definition constraints, coverage, aggregate methods, origin and revision choice. Never silently omit an unsupported predicate. Reject an unbounded “all dimensions” request when the intended measure requires one currency population.

| Code | Query feature | First portable semantics | Optional implementation advantage |
|---|---|---|---|
| Q1 | Discovery | Search authorised datasets and concepts by code, label or alias. Return possible matches, availability and applicable definitions | Full text search, richer ranking and multilingual aliases |
| Q2 | Period | Explicit point, contained interval, overlap, exact close or approved display correspondence | Range indexes and file pruning |
| Q3 | Predicates | Typed equality, membership, ranges and conjunction. Distinguish omitted, explicit total, unknown and all permitted values | Compiled filters, reusable prepared statements and bitmap indexes |
| Q4 | Projection | Choose facts, a bounded permitted evidence view or identified limitations | Column pruning and late evidence lookup |
| Q5 | Aggregation | Named economic method, grain, expected membership, origin, sign, missingness and rounding | Qualified pushdown, partial aggregation and incremental states |
| Q6 | Comparison | Match two exact editions on comparable keys, report changed value, added, removed, reclassified, evidence-only, state-only and incomparable | Change indexes or snapshot differences |
| Q7 | Explanation | Return the selected rule, native values, controls, contribution links, source coordinates and limits | On-demand graph traversal or prebuilt evidence packages |
| Q8 | Continuation | Pinned view, stable total order with a unique final key, scoped cursor, coverage and terminal condition | Cursor service, read session or keyset scan |
| Q9 | Output | A bounded page, final scalar, durable permitted artifact or an accepted job reference | Streaming transport or in-place materialisation |

The logical request finishes before SQL starts. Use parameterised SQL or a native API to execute a validated subset. A local expert can use exploratory SQL in a permitted isolated copy. An arbitrary SQL string cannot carry statistical authority or a portable promise. A general expression language adds parsing, typing, function compatibility, cost control and a second security boundary. Introduce a new operator only when a second real request cannot be expressed by existing methods and its reference behaviour is testable.

A small relational plan can carry the already-resolved filters and groups. Ibis can lower supported expressions across several backends. Its support matrix makes the gaps inspectable [E18]. Substrait can transmit relational algebra and function choices, including overflow options [E19]. Neither determines that a currency total is preferable to a reconstructed sum. Use either behind a profile when it removes repeated translations. Keep the economic selection independent of the chosen compiler.

### 6.4 A portable request with a measured size

This exact, compact JSON value occupies **337 UTF-8 bytes**. It identifies the four-month test fixture and asks for a three-month result. The fourth month exercises the boundary. The receiver needs a trusted, shared definition of the named rules, measure, entity and method. The example is application data, independent of any wire envelope.

```json
{"conflict":"reject","currency":"total","edition":"e63e60df59f5a18d8fbe20dab409206bd57f2642379024496c260e66b57ab87d","entity":"RU","evidence":"cell","expected":3,"from":"2026-07-01","industry":"total","measure":"corporate-new-loans","method":"sum-disjoint-months","rules":"cbr-national-monthly-issue","through":"2026-09-30","unit":"RUB"}
```

The example edition key is the SHA-256 of a compact JSON array of four arrays sorted by month. Each inner array holds five strings in this order — reference month, inclusive start, inclusive end, integer base RUB and the exact records evidence reference. Encode UTF-8 with no ASCII escaping, whitespace between tokens or trailing newline. The evidence reference uses `sha256:`, the workbook digest, `#`, the original total sheet name and `!B4`. The compact selection itself has SHA-256 `4613495677fcc531bacbf3c8aedf2c1c715c76f01c5d12a7935ff4304008483d`. This fixture digest is a reproducibility aid. A production edition binds the additional authority, schema, scope, origin and reference decisions in section 6.1.

The production envelope also binds immutable rule identities, a database namespace, permitted purpose, date-availability basis, time zone if needed, policy on incomplete coverage, allowed result fields and budgets. Resolve these before preparing work. If a counterparty lacks the edition, it can request a permitted extract with a membership statement. If it lacks a method, decline or return a clearly labelled quotation. A fresh grant travels through the authorised channel. Nothing in this JSON grants access.

### 6.5 An answer that can be independently checked

```json
{
  "status": "complete",
  "origin": "derived",
  "value": {"coefficient": "22986113000000", "scale": 0, "unit": "RUB"},
  "period": {"from": "2026-07-01", "through": "2026-09-30"},
  "method": "sum-disjoint-months",
  "members": ["2026-07", "2026-08", "2026-09"],
  "coverage": {"expected": 3, "accepted": 3, "unresolved": 0},
  "basis": "named edition",
  "publicAvailability": "unestablished",
  "selection": "4613495677fcc531bacbf3c8aedf2c1c715c76f01c5d12a7935ff4304008483d",
  "controls": [{"month": "2026-08", "publishedLessComponentsRUB": "-1000000"}]
}
```

This example shows the numerical projection. The promised cell evidence must accompany it or be resolvable by an authorised reader. For the fixture, the three total-sheet B4 workbook digests are July `56a4a25d86f877f74d7aee4d4265806aae454cea5a772fbe386e175a133ae977`, August `44a43106b236d8a0209fbc17a09952938099f60d83d565645472689d05c402fd` and September `1b593b807f7b2f07ab15b3e2fd8da28ee2ab66cea78758c909877aeb9a9a30be`. October uses `19b651bc14f2df3af0e37ab255d88c936d62d9775c222a3e3d353d03b938f7d0`. The cited cell addresses and amounts allow a separate reader to check the arithmetic against the identified files.

A result envelope also needs a resolved scope, schema, limitation codes and result digest. Separate economic status, execution status and delivery status. A calculation can finish completely while an evidence transfer remains pending. If a caller required delivery of the proof, the overall request is still open.

### 6.6 Pagination, ordering and repeatability

A cursor must bind the edition set, effective visibility scope, normalised selection, order, projection, continuation position, reader contract and expiry. Check permission again on every page. The current local digest checks consistency. For an untrusted client use an opaque server-side reference or an authenticated continuation managed by an established library. Scope the cache and cursor to the principal and delegation. Never allow a changed query to resume an old position.

Separate a logical selection identity from the page encoding. The current local query includes page size in the selection digest. A new physical delivery contract can allow changed page sizes with a new cursor while preserving the same economic selection. A stable final key prevents skips on ties. A closing receipt proves exhaustion. With a withdrawn or expired edition, return the applicable refusal or expiry. Resuming at the latest edition would splice two histories.

## 7. Binding an implementation to a use

### 7.1 Five approaches under the same change

Assume a desktop must read a new columnar edition, a restricted notebook has only SQLite, and a later service must accept competing writers. Each design below is judged against those changes.

| Code | Design | What it simplifies | What breaks first | Decision and reconsideration trigger |
|---|---|---|---|---|
| A | One universal database adapter per technology | Easy first implementation and clear lifecycle | Static readers inherit meaningless repair and write methods. A format change repeats policy and access code | Use a single private implementation initially. Split at the first demonstrable independent role |
| B | Freely composable store, format, engine, catalogue, transaction, transport, policy and runtime adapters | Reuse where components genuinely vary | Unsupported combinations such as a local transaction over separately delivered objects. Eight binary choices already produce 256 candidate combinations | Share primitives inside tested combinations. Expose a new axis only with independent tests and a second use |
| C | A small number of complete profiles with shared contracts | Every offer describes a coherent read, write, verification and failure model | More profile fixtures and explicit capability declarations | **Recommended.** Merge two profiles when only a tested physical option differs |
| D | One intermediate computation layer | Less repeated lowering of joins and projections | Driver availability, unsupported functions, widening, reordered arithmetic and extra dependencies | Adopt for a proven common subset when maintaining duplicate plans costs more than qualification |
| E | One façade over unrelated implementations | Consistent discovery and convenient clients | Identical calls can deliver different populations, precision and recovery promises | Keep the façade. Require typed profiles and evidence below it |

Combining C and E solves the common problem. A single client asks for a permitted outcome. A profile identifies exactly how that outcome is obtained and proved. B and D remain implementation options. A is still reasonable inside a single deployment. The design has no need for a marketplace, runtime package installer, universal SQL grammar or distributed scheduler in core.

### 7.2 Mandatory reading, separate writing and explicit optional work

| Code | Contract | Scope and minimum result | Required of |
|---|---|---|---|
| K1 | Describe and resolve | Authorised datasets and definitions, supported operations and limits, precise scope and an immutable edition reference, or a typed refusal | Every reader, including a static reader for its own fixed scope |
| K2 | Select and verify | One bounded permitted selection with units, states, origin, order, coverage and a checkable result | Every reader for its declared query subset |
| K3 | Explain | Decision, source and method references, disclosure level and outstanding limitations | Every reader. Delivery of original bytes depends on rights and retained material |
| K4 | Admit and reconcile | Validate a harmonised batch, commit against the permitted base, retain a retrievable outcome and identify a surviving edition | Writers only |
| K5 | Compute and compare | Applicable methods, supported expression types, cost ceilings and reference equivalence | Qualified compute providers. A permitted reference path can perform the same work |
| K6 | Issue and distribute | Release decision, audience, complete manifest, expected predecessor and separate destination receipts | Authorised publication and delivery owners |
| K7 | Maintain and restore | Dependency closure, repair evidence, backup and restoration point, authority succession, retention and retirement | Custodians for their own implementation |

A static index serving one series can decline arbitrary coordinates. It cannot claim to be a complete replica if its answer excludes an unseen district. An explain request can identify the source scope and explain that the underlying material is restricted. If a promised cell-level proof cannot be delivered, that stronger request remains unmet.

### 7.3 A concrete negotiation

For a quarter, the method requires exact integer inputs, three distinct consecutive reference months, an independently verified coverage set, an all-currency total, cell-level explanation and a result no larger than the approved output limit. A local profile offers exact lookup and streaming. A remote profile offers aggregate values only. A third provider offers all inputs but lacks permission to retain a private copy.

1. Resolve the authorised database and edition. Reject a conflicting explicit binding. Evaluate the rights of the human, client, agent and executing principal together at the selected resource.
2. Expand the operation into required and optional properties. Include completeness, finality, time basis, permitted destinations and resource ceilings.
3. Intersect them with the declarations, installed features, live readiness and proof available for this use. A package version, a successful import and a query executed on this data are separate observations.
4. Bind the local profile if reading the three cells is permitted and the reference method is qualified. Reject the aggregate-only profile for this request. A third profile may run in place only if permitted and independently qualified.
5. Freeze the selected binding, physical representation, effective scope, method, fallback policy and estimate. Recheck mutable conditions at use and immediately before consequential effects. If an explicitly requested provider fails, report its failure.
6. Verify the result against the same obligations whether execution was native, pushed down or delegated. Keep the denial and rejection reasons suitable for the caller's disclosure level.

A missing optimisation permits a bounded slower plan. A missing guarantee requires a refusal or a newly agreed request. A faster plan may be selected only after the semantic and permission tests. Ranking the engines by speed first can select a route that cannot lawfully return its evidence.

### 7.4 Example of a small provider boundary

```python
class EditionReader(Protocol):
    def describe(self, request: Discovery) -> Offer: ...
    def resolve(self, request: Resolve) -> EditionRef: ...
    def select(self, request: BoundSelection) -> Page: ...
    def explain(self, request: EvidenceRequest) -> Explanation: ...

class EditionWriter(Protocol):
    def commit(self, request: CheckedCommit) -> CommitOutcome: ...
    def reconcile(self, request: ReceiptRequest) -> CommitOutcome: ...
```

These illustrative protocols are exercised within a scoped session. A `BoundSelection` includes a concrete edition, the validated scope and a budget. A `CheckedCommit` includes an operation key, expected base and writer term, immutable batch, admission proof, manifest expectation and cancellation boundary. The session supplies the actual grant. The types name responsibilities. A static implementation can be a set of pure functions over a checked manifest.

| Code | Failure class | Expected response |
|---|---|---|
| X1 | Unknown or ambiguous measure, invalid calendar or unsupported property | Ask for a narrower definition or stop with the missed precondition |
| X2 | Denied, withdrawn or no longer permitted | Stop disclosure. Return only permitted detail |
| X3 | Incompatible profile, missing dependency or numeric bound exceeded | Choose a previously permitted equivalent plan or decline before computation |
| X4 | Stale base, changed schema, superseded writer or changed input | Preserve the proposed work. Reprepare and, where required, obtain a fresh decision |
| X5 | Timeout after submission or loss during publication | Reconcile the original operation at its original authority before any retry |
| X6 | Invalid member, incomplete stream, invalid evidence or bad digest | Quarantine that representation. Reopen a proved equivalent copy or fail safely |
| X7 | Budget exhausted | Return a bounded provisional result only when requested. Preserve the continuation or explain why restart is required |

### 7.5 Keep variation at the component that can prove it

Core owns economic types, references, rule resolution, preconditions, canonical selection, acceptance, reference methods and error meanings. Domains own issuer interpretation and applicability. Reusable providers own physical readers, writers, lowering, index use and transactional mechanisms. A host extension binds permitted resources, credentials, transport, effective limits and lifecycle. A shared executor owns accepted jobs, scheduling and recovery only when it takes responsibility for them. Applications own the interaction and reporting of decisions.

Couple the catalogue to the transaction that advances its authoritative edition. Couple encoding to decoding, projection qualifications and the engine features that preserve them. Allow separate transport where immutable bytes and their verification cross a real boundary. Keep permission decisions at the relevant resource even when a client performs an early preview. A split is justified when alternatives can be independently substituted, tested, operated or recovered.

The existing optional provider machinery already offers explicit selection, readiness, scoped and lazy resources. Introduce a database reader binding through a normal prepared session before extending external discovery. Validate a new profile with the same positive cases, refusal cases, losing-writer trials and restore exercises it claims to support. Keep the reference implementation and a deliberately incomplete reader in the suite. A dishonest capability claim must be observable.

### 7.6 Let the consumer select a technology without making it part of the domain

**Recommended controlling rule.** No database brand is the default meaning of Universe, and no engine is a prerequisite for defining a statistical operation. A host registers available providers. A user can choose the store at creation, choose an edition at opening and choose an eligible engine at request time. These choices have different durations. A default is a configurable deployment policy that can be inspected before execution.

| Code | Decision and lifetime | Consumer controls | What the system must preserve |
|---|---|---|---|
| S1 | Create or attach a logical database | Local editable, published read-only, managed service or an explicit registered provider | Stable database identity, declared custody, write authority, durable schema and supported lifecycle |
| S2 | Select a publication and physical representation | Named edition or resolved release, complete or scoped copy, eligible formats, offline policy | Exact content and evidence commitments. A differently encoded copy must prove the required equivalence |
| S3 | Select a query executor | Automatic, preferred or required implementation, local or remote, cost and transfer limits | Same approved selection, methods and visibility. Do not copy data merely to satisfy an engine preference |
| S4 | Select retained output | Temporary answer, saved selection, local product, admitted derivation or a distribution request | Explicit write grant, destination and recovery policy per effect |
| S5 | Change the continuing writer or storage technology | Initiate a controlled migration or create an independent fork | Preserve the old owner's decisions, fence writes and reconcile history. A query option cannot perform a migration |

The following is an illustrative SDK design. It expresses a consumer choice independently of the domain contract. The method names illustrate the proposed interface.

```python
question = lending.quarter(entity="RU", year=2026, quarter=3,
                           currency="total", industry="total")
edition = reader.resolve(named_issue)
result = session.answer(question, edition=edition,
                        execution=Choice.auto(placement="local", offline=True))

same = session.answer(question, edition=edition,
                      execution=Choice.require("duckdb-parquet"))
review = session.explain_plan(question, edition=edition,
                              execution=Choice.prefer("indexed-sqlite"))
```

`require` either binds that implementation or reports why it cannot. `prefer` permits a named fallback set or a previously approved local policy. `auto` searches only authorised, qualified and available options. A manual selection may narrow choices. It cannot broaden access, switch vintage or turn an incomplete edition into an acceptable one. A user who selects “no copies” excludes a plan that stages a local database even if the transfer is small.

Display the choice in terms a consumer can verify. For example, “Read the October issue from the verified local copy. Three months. Calculation in this notebook. No transfer or writes.” An advanced view can show engine, representation, binding, estimated and observed cost, refused alternatives, coverage and why local reuse is allowed. Persist user preferences separately from the question. Record the resolved provider in the execution receipt.

### 7.7 A finite selection experiment

**Local policy model.** Eight candidate offers represented four local readers, a remote aggregate-only reader, a wrong-edition reader, an unavailable reader and one designated writer. The first four used rounded warm query costs from section 9 as illustrative weights. The other costs, grants, capabilities and placements were synthetic. Filter by registration, any required name, live readiness, exact edition, permitted placement, guarantees and caller grants. Rank eligible readers by the cost of the named workload. For a commit, require the unique authorised owner irrespective of cost.

| Code | Test cases | Observed policy result |
|---|---:|---|
| S6 | 2 | With every equivalent copy assumed available locally, a point chose indexed SQLite and a scan chose native DuckDB |
| S7 | 1 | An explicit DuckDB-on-Parquet scan stayed on that reader despite the faster native copy |
| S8 | 3 | Explicit wrong edition, unavailable engine and missing grant all declined without substitution |
| S9 | 3 | A remote-only cell request failed. Remote aggregate access succeeded for an aggregate request. A local-only request requiring that specific aggregate capability failed |
| S10 | 2 | A reader grant could not commit. The designated writer could bind the same commit |
| S11 | 1 | With only the two Parquet readers allowed, the scan selected DataFusion by its supplied weight |

All twelve assertions passed in the small resolver. It did not open a service or implement the proposed SDK. The narrow timing difference between the two Parquet readers is insufficient to justify maintaining a second implementation by itself. A deployed policy should use estimates for the actual data, include startup and movement, avoid switching on noise and choose an explicitly configured stable preference when the cost difference is immaterial.

A new technology therefore needs a named, testable bundle of guarantees and one useful capability. It can start as a read-only implementation of a single selection family. Supporting a new database need not imply implementing its installer, administrator, cluster manager and query language inside Strategy Box.

## 8. Database configurations and their costs

### 8.1 Choose a configuration by the work it must support

The matrix is a design comparison. Only section 9 gives directly comparable local measurements. Compactness depends on cardinality and layout. “Fast” describes the expected workload fit, subject to a representative trial. Reproducibility in every row requires the logical admission and edition rules.

| Code | Configuration and likely role | Size, build and query behaviour | Update and concurrency | Portability, recovery, cost and trigger to reconsider |
|---|---|---|---|---|
| DB1 | Normalised SQLite with dictionaries and indexes. Local master or read-only edition | Modest build complexity, extra cost per index, effective point and short series access, more work on wide scans | One active local writer with transactions. Many private read copies are possible | Often available through Python. Use a consistent backup. Reconsider for sustained write contention or frequent broad scans |
| DB2 | Parquet with DuckDB. Default candidate for analytical distribution | Strong compression on repeated columns. Build and verify changed partitions. Projection and pruning can save work | Immutable members and a separately committed manifest. Parallel readers can use private processes | Requires an admitted binary. Recover by refetching verified members. Revisit for many tiny reads or restrictive row policies |
| DB3 | Parquet with PyArrow Dataset or DataFusion | Column projection, filters and batch processing. DataFusion adds relational SQL and extensibility | Same edition discipline as DB2. An alternate reader is sufficient | Check dependency compatibility, schema interpretation and arithmetic. Add only where it improves availability or workload cost |
| DB4 | Native DuckDB file. Repeated local analysis or single-owner writer | Load and checkpoint once. Effective repeated grouped calculations. Indexes add storage and build cost | One direct read-write process can coordinate threads. Independent processes can open read-only under the supported file mode | Test application and storage compatibility, copy a consistent closed edition. Use a real service for independent writers |
| DB5 | ORC with an admitted reader | Stripe statistics and compact typed storage. Relative size depends on layout. Conversion may require materialisation | Issue immutable objects or use an existing transaction owner | Practical when an existing platform reads ORC well. An extra reader and transfer step otherwise need justification |
| DB6 | Small SQLite catalogue with independently stored immutable data files | Fast discovery, exact subset transfer and optional local indexes. Catalogue consistency is additional work | One authority commits membership after validating objects. Never depend on a concurrent directory listing | Recover catalogue and referenced objects together. A simple manifest wins until catalogue queries or transfer avoidance justify it |
| DB7 | Managed PostgreSQL or equivalent relational service | Higher fixed operating cost. Constraints, indexed reads, set operations and controlled server-side access | Transactions and concurrent clients. Coordinate a conditional publication and retry genuine serialization failures | Requires a provisioned service, driver, access policy, monitoring and restore. Attractive for authority, shared writes and selective disclosure |
| DB8 | Iceberg or Delta Lake with a compatible catalogue or log store | Retained files and metadata, evolution and incremental updates, plus compaction and cleanup | Table-level snapshot or log commit. Check the actual store and conflict protocol | Use existing infrastructure or measured frequent large changes. Retain all referenced files for historical replay |
| DB9 | DuckLake with an appropriate transactional catalogue and Parquet | SQL-managed metadata with analytical files. Reduces custom snapshot machinery | The catalogue supplies coordination. A shared transactional catalogue can serve several clients | Qualify catalogue, extension, storage and maintenance as one unit. Prefer when the manifest writer is becoming a table manager |
| DB10 | Prepared static database for selected reads | Small indexes, precomputed selections, low response payload. No arbitrary analytical plan | Publish immutable bundles and replace one reference. Readers cannot edit the database | Site or edge reader can operate without a database service. Retain earlier bundles. Escalate for unbounded workloads |
| DB11 | Local replica of a common edition | Transfer and verification paid once per revision. Effective offline reads | Cache by immutable identity, refresh separately, keep edits in another history | Requires enough local capacity and retention rights. Avoid when source data must stay remote |
| DB12 | Remote bounded query service | Transfers permitted answers. Repeated expensive queries can share execution | Provider owns isolation, quotas, cancellation and result state | Desirable when inputs are large or restricted. Require an exact snapshot and evidence route. A transient response alone is insufficient |
| DB13 | Federation over several stores | Avoids copying all inputs but adds planning, network joins and multiple failure surfaces | A common read requires compatible cut evidence from every provider | Begin with named edition tuples. Reject a claim of simultaneous observation when no common cut is provable |

### 8.2 Choose the smallest useful layer of existing technology

**Interchange and storage.** Arrow defines typed columnar arrays and buffer layouts suitable for batch exchange. It can reduce copying when producer, consumer and memory lifetime agree [E03]. Arrow IPC is useful for a local worker boundary or a retained intermediate. It adds a dependency and does not guarantee storage-level history. Parquet provides column chunks inside row groups and metadata for locating them. Fixed-point decimal fields carry logical precision and scale [E04]. Schema compatibility and statistics are reader concerns. ORC uses stripes and indexes [E05]. The measured size ordering of two formats can reverse between a text-rich source and a narrow integer projection.

**Execution.** DuckDB can execute selected Parquet reads and push filters and projections into the scan [E06]. An embedded instance can be transient. A native file changes the storage, compatibility and update contract. PyArrow Dataset can filter and project without a SQL layer. DataFusion provides a Rust query engine using Arrow [E07]. Introduce it when a host already uses the Arrow ecosystem, or when an independent execution path earns its cost. Dataframe libraries are suitable for bounded analyst work. Index alignment, type inference, nullable integers, timezone coercion and silent conversion to floats need tests at the conversion boundary.

**Local and shared writes.** SQLite's type affinity and aggregate behaviour demand explicit validation of monetary arithmetic [E08]. Shared network file locking and WAL's same-host requirements make a shared writable database file a poor general deployment default [E09]. Direct DuckDB file concurrency differs from running a client-server protocol. DuckDB documents its Quack option for multi-process writes [E10]. Treat it as another service to qualify for access, continuity, retained snapshots and recovery. No upgrade to a client library grants a shared-file writer.

**Relational authority.** PostgreSQL can enforce uniqueness, conditional updates and visibility in transactions. Under Read Committed, independent statements can see different committed states. Use a coherent transaction or immutable edition membership for a multi-step answer. Review owner and privileged-role behaviour before relying on row security [E11]. A transaction snapshot held by a session should never be the sole way to reproduce an issued forecast years later.

**Managed tables.** Iceberg's atomic metadata change belongs to a table and depends on a working catalogue commitment [E12]. Delta Lake validates changes against concurrent writers. Reader and writer features and data retention constrain historical access [E13]. DuckLake separates a transactional SQL catalogue and files [E14]. A catalogue capable of grouping several changes can simplify implementation. Still bind the definitions, admitted facts, evidence references, approval and product obligations that make up an economic release. A table format does not determine the authorised audience.

**Connectivity.** ADBC standardises database access with Arrow-native data exchange. Flight SQL defines SQL interaction over Flight RPC [E15]. ADBC can use a driver without requiring a new service. Flight SQL requires a compatible service. Measure chunk size, backpressure, end-to-end memory, type fidelity and credential support before introducing either. For a dozen cells, a typed JSON response may suffice. Keep normal native drivers where they support the needed transaction and receipt semantics.

**Statistical and evidence vocabularies.** SDMX concepts for dimensions, measures, attributes and code lists offer a useful test of whether a family definition is complete [E16]. The W3C provenance model distinguishes entities, activities and responsible agents [E17]. Use these correspondences for exchange where appropriate. Neither requires adopting a new internal ontology or converting every worksheet into one generic long table.

### 8.3 How to lay out an edition

For a first file-backed release, group by family and a stable replacement interval. Retain min and max economic dates separately from issuance dates. Within a group, sort for the dominant selection. A time series benefits from neighbouring periods for one entity and measure. A territorial cross-section favours grouping by period. Put a second precomputed index beside the data only after measuring the second workload. Keep the canonical assertion IDs identical in both.

A manifest should declare the database and parent edition, admission and definition commitments, scope, family, partition selector, immutable member identities, physical and logical schemas, counts, coverage, date ranges, digests, evidence links, required reader features and supported operations. A representation catalogue can list several such manifests. Keep mutable aliases and permission state separate. Treat partition statistics as hints unless independently checked. A false minimum can remove a qualifying row before the query ever sees it.

For an incremental update, resolve exact replaced issues and the dependencies affected by a new rule or revision. Recompute the affected closure, including prior periods used by changes, forward windows, ratios, mappings and downstream controls. Preserve unaffected immutable parts if their coverage and reference applicability still hold. Recheck cross-partition uniqueness and coverage. Replace one edition reference. Unrelated tiles or search blocks may be reused by content without confusing the identity of their enclosing release.

### 8.4 Licensing, maturity and dependency admission

**External facts at the assessment date.** Apache project distributions generally use Apache-2.0 subject to stated exceptions. Check included notices, exact releases and bundled dependencies [E20]. Delta Lake and Substrait publish Apache-2.0 terms [E21]. DuckDB and the DuckLake specification and extension describe MIT terms [E22]. SQLite describes a public-domain dedication. PostgreSQL uses the PostgreSQL License [E23]. The reference Python SDKs for MCP and A2A publish MIT and Apache-2.0 terms respectively [E24]. A protocol, a driver, a binary extension, a managed service and the data each have separate terms. Check redistribution, attribution and access against the actual distribution. Permission to read a public page alone cannot establish redistribution rights for a dataset.

Treat maturity as a property of a particular stack and use. SQLite and the local execution path have directly exercised recovery cases. DuckDB and Parquet have substantial local read evidence here. PostgreSQL's available local backend demonstrated SQL semantics. DataFusion and ORC are viable reading experiments. No shared table catalogue, managed service or agent protocol deployment earned operational qualification in this study. A production-ready announcement cannot substitute for an independent restore, upgrade and rollback test.

Preserve a small standard-library path for local reading. Make native analytical engines, Arrow packages, server drivers and agent SDKs optional. Probe the actual interpreter, binary loading, required features, exact round trip, resource limits and cleanup. An offline reader must work with its installed dependencies. Disable unapproved extension installation and automatic remote fetching. Record the tested dependency set in execution evidence. Avoid making a minimal reader import the entire stack.

## 9. Measurements and counterexamples

### 9.1 What was compared

**Local conditions.** Linux x86-64, CPython 3.12.16, SQLite 3.55.0, DuckDB 2.0.1, PyArrow 25.0.1, DataFusion 56.0.0 and PostgreSQL 16.2. The PostgreSQL experiment used a disposable single-user backend. A local server socket was unavailable. The SQL tests therefore exclude client protocols, connection pooling, concurrent PostgreSQL sessions and network transfers. Temporary dependencies and datasets were isolated from the product. No shared production resource was exercised.

The comparisons use three populations. **Full** is all 26 fields for the 1,946,880 cells. **Narrow** is six integer fields for the same cells. **Qualified fixture** is the four explicitly interpreted national monthly claims in section 4. Only the last exercises the example admission contract. Neither the full nor the narrow benchmark should be called a finished Universe.

### 9.2 Complete source representation and reconstruction

| Code | Representation | Bytes | Validation and omissions |
|---|---|---:|---|
| R1 | Original 177 workbooks | 12,093,988 | The retained workbooks include presentation and structure. They serve as the reference for source verification |
| R2 | Repeated 26-field CSVs | 2,150,199,191 | Reference bytes for a lossless compact-record test |
| R3 | Source-specific compact tables, exceptions, edition metadata and dictionaries | 25,916,227 | Rebuilt all 177 original CSV byte streams and checked every digest. Excludes originals and the search index |
| R4 | Fifteen annual Parquet parts, ZSTD | 9,931,391 | Exact equality of all text fields and order with CSV under the declared reader. Excludes the external manifest |
| R5 | Locally normalised SQLite before the secondary index | 63,090,688 | Seven reusable dictionaries and a cell relation |
| R6 | Same SQLite with the selection index | 94,396,416 | Reopened read-only. Reconstructed all fields and rows in source order. Excludes workbook bytes |

The compact representation was about **83 times smaller** than the repeated CSVs by byte count. The smaller original workbooks do not replace structured records. The record design stores the native matrix once, preserves exceptional decoded values and annotations separately and binds schema, sheet and territory dictionaries to an issue. A dictionary mismatch or an unused exception invalidates the reconstruction. A sparse source with irregular footnotes needs a different profile.

**SQLite reproduction.** Factor dates and period, sheet and measurement context, territorial description, indicator description, token/value/status, annotation and evidence prefix into seven dictionaries. Store their integer references and the suffix after the last sheet delimiter in one cell relation. In the trial, distinct dictionary populations were 177, 9, 97, 46, 128,133, 19,135 and 780 respectively. A regional source label varied even though the number of subject positions stayed at 96. Preserve both the publisher label and the mapped subject.

Building from batches of 16,384 rows took 31.71 s, then 2.50 s for an index on sheet context, indicator, subject and issue. A separate 43.85 s readback compared each reconstructed tuple, including evidence address, to the full input. After one warm-up, median times over seven complete reads of the all-activity national series were 1.66 ms for 94 issuance observations and 1.04 ms for 83 debt observations. Latest-point reads took 0.038 and 0.031 ms. These are local lookups with pre-resolved dictionary IDs. The source order depended on insertion row identifiers in this disposable fixture. Give it an explicit ordinal in any maintainable representation.

### 9.3 Correcting the read model without enlarging the result

**Measured.** Rebuilding the original static lookup reproduced the expected digests of the family catalogues and data blocks. Its 156 debt and 78 issuance blocks each select one currency/quantity cut and indicator over dates and territories. The raw blocks correctly returned source tokens. A second local projection preserved that layout and replaced each token with the corresponding interpreted value string from the independently checked full-field set. Verify unique placement and full occupation of each date by subject matrix. Compare every position.

| Code | 234 data blocks only | Raw-token projection | Interpreted-value projection |
|---|---|---:|---:|
| B01 | Compact JSON, bytes | 10,772,046 | 10,534,316 |
| B02 | Sum of independently compressed zlib level 9 blocks, bytes | 2,508,828 | 2,475,574 |
| B03 | Largest uncompressed block, bytes | 72,871 | 71,183 |
| B04 | Numerically misleading positions if treated as interpreted amounts | 222,822 | 0 against the verified source values |

The original family indexes added 109,595 and 84,090 bytes. A new index must bind the new payload digests, state which representation it serves and carry or resolve status, scope and evidence. The test excluded those new descriptors, transport overhead and served latency. All fixture rows had the reported status. A new status requires its own mapping before the projection can be reused. The two projections serve different questions. Serve interpreted values by default and retrieve a token through the evidence route.

### 9.4 Equal narrow projections on four engines

**Reproduction recipe.** Read all annual parts. Encode quantity `k` as debt 1, overdue 2, new loans 3. Encode currency `c` as total 1, roubles 2 and foreign currency and precious metals 3. Retain the one-based metric and subject positions `m` and `s`. Encode `p` from the native reference label without hyphens, eight digits for stocks and six for flows. Use the already checked integral amount `v` in millions as a signed 64-bit integer. The first four fields are signed 16-bit integers and the period a signed 32-bit integer in the Arrow input. Sort by `k,c,m,s,p`. Reject nulls, duplicates or fractional inputs in this fixture.

This deliberately economical key is valid only for the frozen input. The first four ordinals depend on an external dictionary and the period encoding depends on the type of quantity. They must never become cross-edition fact identities. The Arrow projection took 1.71 s to prepare and occupied 40,397,760 bytes including its buffers as reported by the table. The headerless ordered ASCII CSV, comma separated with LF terminators, occupied 41,324,476 bytes. Its SHA-256 was `b099637ce9aa57db6aa0b275cbc7579b48f2da2b56f7f0599f65ec06ab2198d7`.

| Code | Physical projection | Bytes | Observed build from the prepared input |
|---|---|---:|---|
| N1 | Parquet, ZSTD level 3, 32,768 rows per group | 3,136,063 | 240 ms |
| N2 | ORC, ZSTD, writer defaults otherwise | 2,024,663 | 427 ms |
| N3 | Native DuckDB, sorted creation and checkpoint | 8,400,896 | 941 ms including open and registration |
| N4 | SQLite, composite primary key, WITHOUT ROWID | 40,026,112 | 4,444 ms including Python conversion and batched inserts |
| N5 | PostgreSQL table and primary key | 165,617,664 | Bulk copy from ordered CSV. Size is total relation size, excluding cluster and write-ahead log. No comparable build timing |

The builds followed different client paths. These are end-to-end costs of those paths, each measured once. ORC was smaller than Parquet here. That result justifies keeping the format choice open. The measured ORC execution path first materialised the entire table into Arrow, verified equality in the same step, then registered the result in DuckDB. That initial read and comparison took 64 ms. Its subsequent timings describe a memory-backed query.

| Code | Query, ordered where applicable | SQLite | Native DuckDB | DuckDB on Parquet | DataFusion on Parquet | DuckDB on preloaded ORC data |
|---|---|---:|---:|---:|---:|---:|
| QP | October issuance, national total | 0.004 | 1.832 | 6.538 | 10.229 | 6.677 |
| QT | 83 national debt values for metric 18 in total currency | 0.030 | 1.861 | 10.634 | 5.630 | 7.566 |
| QR | 96 territorial positions for total debt at 1 November 2026 | 0.507 | 2.205 | 8.318 | 8.477 | 7.168 |
| QA | Counts, sums and zero counts grouped by quantity and currency | 283.718 | 22.739 | 80.823 | 78.941 | 32.936 |
| QL | Issuance, national total and previous value by month, 94 rows | 0.139 | 4.753 | 7.327 | 6.527 | 5.287 |
| QQ | Third-quarter issuance total and count, national row only | 0.008 | 2.106 | 9.548 | 7.694 | 8.605 |

**Units and controls.** Milliseconds, medians of seven sequential repetitions after one unmeasured execution per request and reader, including materialising the answer in Python. DuckDB used one thread and DataFusion one target partition. SQLite used a covering primary key. No cold-cache reset, multi-user load, controlled hardware isolation or remote transfer. No UI, admission, repeated whole-edition verification or evidence delivery in these timings. A time of four microseconds deserves interpretation as a very small warm local lookup. QA is a mechanical comparison across nested populations and sectors. Its sums have no economic meaning.

Each result matched the reference tuples. A separate PostgreSQL import and sorted export of all 1,946,880 rows reproduced the CSV digest. Six PostgreSQL answer exports matched the reference files byte for byte, using an empty field for the initial missing lag. For this workload the following two fragments illustrate the difference between a verified selection and a mechanical control.

```sql
SELECT SUM(v) AS amount_millions, COUNT(*) AS terms
FROM x
WHERE k = 3 AND c = 1 AND m = 1 AND s = 1
  AND p BETWEEN 202607 AND 202609;

SELECT k, c, COUNT(*), SUM(v),
       SUM(CASE WHEN v = 0 THEN 1 ELSE 0 END)
FROM x
GROUP BY k, c ORDER BY k, c;
```

The first query relies on prior validation of the expected month set, uniqueness, national total, definitions, exact unit and authorised edition. In a less constrained database three rows can include July twice and omit August. Test membership independently. The SQL fragment alone cannot establish the quarterly claim.

**Cost crossover.** If the prepared table is already available, the extra 701 ms of native build over Parquet divided by the observed 58.084 ms difference on QA is about 12.1 scans. The thirteenth such scan could amortise that difference under these assumptions. If Parquet already exists, charge the full conversion and verification cost. If the user mainly asks for indexed series, the comparison changes. Use `build + transfer + verification + expected calls × cost per complete answer + refresh + maintenance`, subject to storage, permission and recovery requirements.

### 9.5 Engine disagreement that a type name cannot prevent

**Measured on the indicated local builds.** The overflow query sums a two-row union of `9223372036854775807` and `1` under inferred integer types. The ordering test sorts a two-row union of `1` and SQL NULL ascending. A different cast, plan, configuration or release can change behaviour.

| Code | Expression or test | SQLite | DuckDB | DataFusion | PostgreSQL |
|---|---|---|---|---|---|
| T1 | `5/2` and `-5/2` | 2, −2 | 2.5, −2.5 | 2, −2 | 2, −2 |
| T2 | `1/0` | NULL | Positive infinity | Error | Error |
| T3 | Default ascending order | NULL first | NULL last | NULL last | NULL last |
| T4 | Sum just beyond signed 64-bit maximum | Overflow error | 9,223,372,036,854,775,808 | −9,223,372,036,854,775,808 | 9,223,372,036,854,775,808 |

The negative T4 value is the observed output of this exact DataFusion experiment. Treat it as a disqualifying counterexample for this unguarded plan. It makes no claim about other releases or explicitly widened arithmetic. DuckDB documents floating-point division for fixed-point decimals [E06]. A monetary ratio therefore requires an explicit precision and rounding plan even when both input types say DECIMAL.

### 9.6 The real cost of the current safety checks

**Measured on the current library.** Twenty-four focused local integration tests passed across the Universe and its transitions, including rejection, cancellation, immutable revisions, migration, conflict evidence, paging and qualified derivation. This is a targeted check. It makes no claim about unrelated functionality or a deployed build.

A separate probe used the Bank of Russia debt issue dated 1 November 2026. Project its source fields to a small external records CSV, retain it using the local store and integrate the national published total. The model mapped the total metric to a stock in RUB at scale 1,000,000. The correspondence mapped source territory codes to distinct fixture identifiers. This deliberately minimal model supplied no mandatory dimension list.

| Code | Probe | Observed outcome | Design consequence |
|---|---|---|---|
| C01 | Integrate the one row without reviewed mappings | One source row, zero facts, one unmapped contribution and partial coverage | Move this useful preparation outcome outside the target U boundary |
| C02 | Request strict integration with the same missing rules | Rejected as unresolved | Retain strict checking and extend the set of checked requirements |
| C03 | Integrate with the stated model, mappings and dimensions | Complete, 92,279,481, with total currency and debt | An explicit source-to-concept mapping is useful |
| C04 | Replace the dimensions with an empty list under the same minimal rules | Strict integration still accepted one fact with a different coordinate and complete status | A strict flag cannot enforce a requirement that the target never declared. Require the exact dimension set and valid values |
| C05 | Repeat the same source and model in two fresh spaces | Equal CSV digest, fact identity and amount. Unequal snapshot pins and content digests | A space-specific pin and a portable logical commitment serve different purposes |
| C06 | Retain the 576 total-metric rows across six sheets and 96 positions | The fixture yielded 576 facts under the limited model | Cardinality alone cannot certify economic review |

Using C06, reading all 576 facts in pages of 36, 144 and 576 took 380.10, 123.45 and 40.76 ms respectively. The corresponding single streamed reads took 29.42, 25.88 and 29.93 ms. These are single sequential observations of the whole call path. The current reader enters a verified view per page, recomputes content checks and filters ordered entries. The timings are consistent with repeated work. They do not isolate the cost of each function.

**Recommendation.** Keep one verified view for a bounded local stream. For independent calls, verify immutable components against a trusted edition and cache verification only while identity, immutability, custody and permission still hold. Put selective predicates below materialisation where possible. Retain the pre-release conflict check. Reject a cache design that merely remembers a path and modification time. Re-test with changed bytes, a changed parent, a later binding and revoked access.

### 9.7 Conformance by promise

| Code | Required positive and negative witnesses | Pass condition |
|---|---|---|
| CT1 | Reported zero, shared string, empty string, missing field, suppression, unknown and not applicable | Exact status, value, source evidence and refusal where a quantity is unavailable |
| CT2 | Large signed integer, leading-zero ID, exponent, positive and negative ties, non-terminating division, zero denominator and overflow | Exact canonical decimal or a specified refusal. No non-finite result or silent narrowing |
| CT3 | End of month, leap day, timezone boundary, changed availability, revised interval and two competing definitions | Same interval and vintage or the same explicit uncertainty |
| CT4 | Equal sort labels, accent and spelling variants, NULL, duplicate keys, overlapping geographic levels and empty input | Stable code order and multiplicity. Distinguish no rows, no known values and a numerical zero |
| CT5 | Missing month, tied dates, a rolling window and a partition boundary | Same comparator and exact frame. A preceding row is a previous month only after calendar checks |
| CT6 | Late competing value, gap after page one, restricted parent and a revoked cursor | No premature complete answer. No leakage through counts, evidence or continuation |
| CT7 | Repack, changed dictionary, equal total with changed parents and rollback | Match the promised equality level or issue a new identified result |
| CT8 | Interrupted admission, stale writer, missing manifest and restored copy | Determine the original outcome or hold it unresolved. Never infer success from a surviving object alone |

Set explicit sorting keys, NULL placement, window frames, calendar semantics, sign, rounding mode and stage. Test the reference expression with an exact decimal or integer implementation independent of the SQL lowering. Widen before multiplication and aggregation, prove an upper bound on intermediate magnitude and check conversion back. Rounding each row, each partial sum and only the final amount are three distinct methods. Approximate operators need an explicit acceptable error model, reproducible seeds where applicable and a separate eligibility decision.

## 10. Publication, concurrent work and recovery

### 10.1 Who owns each transition

An edition is a coherent, immutable business selection. A local integration can create a valid private edition before any common publication. An authoritative issue is a separate decision about what a recipient may use. A visible alias such as “current” is a convenience for discovering that decision. Resolve it once per request.

| Code | Transition | Owner and durable evidence | Failure treatment |
|---|---|---|---|
| U01 | Initialise | Database custodian creates the identity, schema, supported features, authority and retention policy | Do not initialise a new empty database when an expected one is missing |
| U02 | Register | Domain approves datasets, definitions, reference editions and effective mappings | Reject duplicate or overlapping definitions. Retain previous references |
| U03 | Prepare | Execution owner pins input members, target, limits and complete rules | Keep only verified resumable intermediates. Re-evaluate changed input |
| U04 | Harmonise and validate | Statistical operation accounts for all input outcomes and joint controls | Keep failures at records. Leave the last accepted edition in place |
| U05 | Commit | Single authority records logical membership, admission proof and operation outcome against the expected base | If the reply is lost, resolve the original operation |
| U06 | Build a representation | Provider creates self-contained relations or immutable chunks, optional search indexes and the descriptor | Rebuild a corrupt or partial representation from an independently trusted basis |
| U07 | Issue | Publisher checks audience, release controls, reader compatibility, predecessor and verified availability | Advance the pointer conditionally. Preserve a safe earlier issue on failure |
| U08 | Consume | Reader resolves a named edition, verifies dependencies, checks rights and pins the view | State the exact fallback edition or return unavailable |
| U09 | Revise or withdraw | Authority records supersession, affected uses and effective time | Preserve earlier authorised evidence. Do not present a withdrawn edition as active |
| U10 | Archive, migrate or retire | Custodian verifies retained dependencies, protected readers, recovery point and destruction policy | Block cleanup while a protected use would become irreproducible |

The release sequence depends on the physical profile. With an authoritative relational store, commit the internal edition and the receipt in its own transaction before preparing a distributable copy. With a file-backed writer, stage content-addressed parts and validate all referenced bytes before the authoritative manifest commit. In both cases an incomplete publication is invisible to ordinary readers.

```mermaid
sequenceDiagram
    participant P as Producer
    participant O as Object store
    participant A as Release authority
    participant R as Reader
    R->>A: Resolve and pin A
    P->>O: Stage members for B
    P->>O: Verify members by identity
    P->>A: Commit B against generation and term
    A->>A: Record decision and operation receipt
    A--xP: Reply lost
    R->>O: Finish the pinned A selection
    P->>A: Look up the original operation
    A-->>P: Return the decision for B
    R->>A: Resolve a new request
    A-->>R: Return B if still eligible
```

A common directory can support publication by one authorised producer if its actual delivery and visibility behaviour is qualified. A directory listing or a file named “complete” cannot establish who won a concurrent update. Where conditional replacement is unavailable, constrain the design to one verified publisher, immutable edition names and an independently trusted issue record. If one writer cannot be assured, distribute explicitly named copies and withhold the claim of a common current edition.

### 10.2 Prevent a delayed writer from overwriting a successor

Give each operation an identity scoped to the deciding authority and effective actor. Bind it to the request digest. Reuse of that key with a different digest is a collision. Check the original receipt before considering a retry. The write must compare both the expected generation and the writer's current term at the final authority. A local timestamp, lease held only by a client or check-then-copy sequence cannot enforce exclusion at a second destination.

```sql
UPDATE active_edition
SET edition = :next, generation = generation + 1
WHERE channel = :channel
  AND generation = :expected_generation
  AND writer_term = :held_term;
```

This statement is one part of a transaction. Authorise the effect, verify the full membership, reserve a unique operation key, require exactly one changed row and record the outcome in the same authority. Preserve the losing outcome where the recovery contract requires it. A receipt must survive longer than the retry window. An external transfer has another owner and cannot be made atomic merely by enclosing the local call in a transaction.

**Measured local interleaving.** Three independent SQLite connections in one process shared a temporary local WAL database. One reader began a transaction at A, generation 1, term 5. A writer committed B and its receipt, then the harness deliberately raised a lost-reply exception. A second connection observed B and the original receipt. Its competing generation-1 update failed. Returning to A advanced the generation to 3. A delayed request still expecting generation 1 failed despite the matching name. After the term advanced to 6, the old owner failed and the new owner committed D at generation 4. The open reader still saw A. After ending the read transaction it saw D. Three successful receipts remained.

The trial establishes the stated interleaving on one local database. It did not simulate host power loss, two independent writable copies, a partitioned lock manager, remote file semantics or arbitrary adversarial schedules. Two cloned authorities can each observe a valid next generation and record opposite outcomes. Require one enforceable deciding history or withdraw shared writes.

### 10.3 Retention is part of reproducibility

A reference can identify a past result even when lost dependencies prevent replay. Retain the source occurrence, accepted definition and correspondence, evidence, execution semantics, input and output memberships, controls, decisions and correction history needed for each promised replay class. A readable historical report can outlive the right to redistribute its source. State which of quotation, recomputation, independent verification and exact binary regeneration remains possible.

1. Mark all required roots, including active and historical releases, forecast issues, accepted jobs, unresolved effects and protected readers.
2. Follow dependencies to objects, schema readers, references and evidence. Keep completed but unreconciled transfers until their outcomes can be resolved.
3. Identify unreferenced staging debris separately from eligible historical data. Apply a grace period covering lagged readers, replication and the actual rollback policy.
4. Recheck current references and authority before removal. Produce a maintenance record. Compact by creating and testing an equivalent representation, then switch the binding.
5. Periodically restore to isolated storage, start without the previous cache, open a named old selection and verify a valid current decision and a refusal that must still hold.

For SQLite use a supported consistent backup or quiesced copy including the necessary state [E09]. For a file set recover the manifest and every member by digest. For a service recover the database and reconcile external effects after its restore point. An old backup can be internally valid while missing a withdrawal or a later accepted forecast. Reconcile against a surviving independent record of consequential decisions. If there is a gap, permit only the narrower historical use that can still be established.

### 10.4 Migration without a flag day

Bind the destination to a new physical identity under an isolated writer. Transfer a closed edition, map exact types and logical keys and validate every expected relation. Run the conformance suite and dual reads on archived questions, including refusals. Catch up with admitted changes using a verified sequence or a bounded write pause. Compare coverage and evidence commitments. Reconcile in-flight effects, fence the former writer, then conditionally activate the new binding. Keep the prior reader available through the rollback window.

Rollback before the new writer accepts work can restore the old binding after verification. After new commits, a pointer reversal alone would lose history. Reconcile or migrate those commits, or enter read-only recovery. Do not require silent backward compatibility with an old schema. Preserve an explicit reader or a verified migration for retained editions whose replay is still promised.

## 11. Working in restricted environments

### 11.1 What a notebook can establish

**Generalised execution evidence.** Restricted Python sessions have completed in-process SQLite and DuckDB calculations, including indexed reads, file-backed analytical queries, joins, grouping, ordered windows, rollback and selection of parts from a small catalogue. Separate isolated tests showed that a working Parquet route can coexist with an unavailable Arrow dataframe bridge. A combination that imports in a clean process can fail in a host with a different numerical dependency set. These are feasibility observations about a class of environments. No specific deployment, persistent connection, service grant or shared write is certified.

| Code | Evidence level | A useful check | Remaining uncertainty |
|---|---|---|---|
| J0 | Declared package or driver | Inventory in the selected kernel | Import, native loading, rights and features |
| J1 | Loaded process | Import and inspect the active implementation | Type fidelity, resource use and access to the intended resource |
| J2 | Exercised local operation | Create private temporary data, perform an exact typed round trip, read back a compressed selection, cancel and clean up | Persistence across restarts or access to common storage |
| J3 | Exercised remote read | Reopen a named allowed edition under the intended reader and verify member and evidence identities | Write, publication and multi-user semantics |
| J4 | Qualified managed effect | Test the designated writer, loss of a receipt, stale base, readback by another principal and recovery | Other hosts, larger workloads and failures outside the test |
| J5 | Operable shared service | Restore independently, hand off an unresolved job, revoke access during work and demonstrate load and support boundaries | Only the exercised operating envelope is supported |

Clients for PostgreSQL, other relational systems, distributed engines, ODBC or JDBC can appear in inventory. A real route additionally needs an endpoint, supported driver chain, an identity, authorised data, compatible types, usable isolation, a resource policy and an operator. A distributed-compute package alone does not allocate a cluster. Probe only an approved resource and operation.

### 11.2 Five practical configurations

| Code | Configuration | Data movement and execution | What the analyst can truthfully claim |
|---|---|---|---|
| J6 | Private, standard-library session | Open a verified SQLite edition read-only or work with a narrow source table and exact Python calculations | The answer is repeatable while the identified inputs and implementation remain available |
| J7 | Private session with an embedded analytical engine | Resolve the approved local members, open a transient engine and stream the answer | A new permanent database and a listening port are unnecessary for this question |
| J8 | Shared immutable editions with private caches | Read the catalogue and permitted members, verify into private staging, then activate the cached edition | Several people can read the same issue without sharing a writable database |
| J9 | Managed query service | Send a bounded selection to an authorised service. Return only permitted data or an artifact reference | Enforced in-place execution can support restricted rows when the service proves the scope |
| J10 | Shared execution owner | A durable owner accepts a finite job and provides an independent outcome lookup | The job can outlive the notebook only after durable acceptance is established |

Use the same statistical operations in all five cases. A shared source with a private result requires a read grant at the source and a write grant at the private destination. It should not require write access to the common collection. An intake workflow that begins by testing collective write access would wrongly exclude the read-only analyst. Conversely, an output allowlist applied after broad intake cannot enforce a read restriction.

### 11.3 Distinguish storage access, admission and analytical permission

A file reader may retrieve one named object without listing its neighbours. An edition reader needs enough access to verify the selected manifest and resolve its authorised members. A computation grant may permit a total while withholding the underlying rows. Publication is another decision. If the caller receives a decryptable full file, an application filter cannot guarantee that only aggregate queries will be run. Deliver a restricted projection or execute at the authority.

A host integration resolves trusted source packages and the selected interpreter, constructs authorised capabilities, provides private scratch and credential handling, and closes resources. The provider implements the database operation within those limits. Core receives the effective capability and a checkable result. No issuer method needs to know how a user authenticates. A deployment needing special transport can implement a bounded object reader without inheriting the responsibilities of the database writer.

For private caches, key by authorised audience, database, edition, representation, policy and member digest. Verify lengths and hashes before activation. Keep incomplete downloads out of discovery. Apply expiry and local retention restrictions. If an offline permission can be revoked remotely, define a bounded offline validity period or forbid offline use. A disconnected device cannot guarantee instantaneous revocation. A cache hit avoids transfer only while it remains eligible.

### 11.4 Failure, resource pressure and a useful first qualification

A successful read may need far less memory than a sort, dictionary build, index creation or grouped write. Bound input rows and bytes, decompressed buffers, temporary output, memory per worker, thread count, files, wall time and permitted spills. Estimate peak space as retained old members plus unique new members, working buffers, concurrent scratch and any duplicate needed for verification. Shared unchanged members count once where the storage really shares them. Retain the prior edition until all dependent readers release it.

A preflight should separately report code identity, dependency compatibility, a private scratch round trip, resolution of the selected binding, a read of one approved member, the actual analytical method and any required destination. Offer an offline reading route when update dependencies are absent. A failed publishing check need not prevent authorised local analysis. Without external internet use installed components and an already verified issue. Return an explicit missing capability when a required reader is absent.

For a real qualification, open the same narrow selection in two fresh kernels with reader-only access. Reproduce the cell, zero, quarter and refusal cases. Exercise an interrupted transfer and a changed manifest. Let a separately authorised publisher install a correction while both readers remain active. Then start a third reader, restore the previous issue and verify that no reader had to modify shared input. Until this passes, shared operation is a proposal.

## 12. AppDock and the Windows application

### 12.1 A collection grant is a starting point

**Observed and tested boundary.** The desktop resolves an application working location, creates a local execution client when available and uses that client for notebook environment and data-space access. Its declared core dependency is pinned to an earlier build than the core examined here. AppDock supports owner-mediated collection use, revision-aware replacement, result inquiry and transfer controls. A running integration of the proposed database profiles has yet to be demonstrated.

A local contract test gave both typed workspace readers the same synthetic available-root description. With a data-root identity present, the host accepted the fragment and the current Windows reader rejected the extra field. Without that identity, Windows accepted it and the host rejected the available root. This exercised the actual two decoders on a workspace fragment. It did not launch the desktop, build a release or prove that every delivery has the same mismatch.

**Implication.** Test the payload produced by the actual host through declaration checks, real activation, scope binding and one analytical read on the exact packaged combination. Retain the identity guarantee. Silently dropping unfamiliar identity fields would hide the disagreement. If a valid binding cannot be established, leave the database unopened and permit independent work only where its own prerequisites hold.

### 12.2 Three owners of three different identities

| Code | Owner | Chooses and proves | Must leave to another owner |
|---|---|---|---|
| AD1 | AppDock or another host | Admitted application, execution account, managed environment, collection role, placement, binding revision, host writer term, operation and receipt access | Economic meaning, database membership and fitness of a forecast |
| AD2 | Strategy Box database owner | Logical database identity, schema, harmonisation, edition lineage, index validity, backup closure and interpretation of corrections | Physical allocation and platform-wide rights |
| AD3 | Application and shared executor where present | Requested action, review, chosen placement, accepted job, progress and independent recovery route | Reinterpreting a collection permission as statistical approval |
| AD4 | Collection or service provider | Object revision, conditional effect, transfer status, isolation and actual storage limits | Selecting a financial definition or changing the requested population |
| AD5 | Authorised release owner | Audience, issue, supersession, withdrawal and publication policy | Changing source facts in place |

A data space can contain several collections. A collection can hold many database editions. A database may be mirrored into another space. Bind `application instance → permitted collection role → exact object or service → verified logical database → selected edition`. Check each link. A familiar path neither guarantees the same tenant nor identifies the same database. A changed path can preserve both.

### 12.3 How to run a database in a managed space

| Code | Placement | How the application obtains access | Writer, backup and recovery |
|---|---|---|---|
| AD6 | Local direct storage | A confirmed private location with the locking, side-file and lifetime guarantees required by the engine | One local owner uses SQLite or native DuckDB, creates a coherent backup and verifies the reopened database |
| AD7 | Managed immutable objects | Resolve permitted manifest and exact parts through the collection owner. Read bounded objects or stage a verified private copy | A publisher prepares members and conditionally replaces the release reference. Back up referenced objects and decision state |
| AD8 | Portable deployment | Carry a sealed edition or a verified export. Create private scratch on the receiving device | Default to read-only. Editable relocation requires explicit succession and verification. Reconnect under a new binding |
| AD9 | Attached collection | Check that the selected object and owner still correspond to the intended assignment | Treat external availability, locking, backup and export rights as separate capabilities. Pause on disconnection |
| AD10 | Shared space | Several applications bind read roles to the same issue. Separate input, report and export permissions | One controlled writer or service. Preserve original operation identifiers, binding references and authority terms |
| AD11 | Remote service | Host supplies an admitted endpoint capability. Strategy Box resolves the database identity and authorised method | Service owns transactions and service recovery. Host controls endpoint access and lifecycle. A data backup still needs a defined operator |

For a managed object API, a random-access database file is an object unless a qualified filesystem contract is explicitly provided. Copying verified bytes locally can be a sound read strategy. A live SQLite connection cannot assume that object replacement supplies page locks, shared memory and journal recovery. A controlled service can own the live file on suitable local storage and publish closed snapshots through the collection API.

One practical first deployment uses a read-only factual collection, private analysis scratch and a separate output collection. A launch resolves the collection and engine capability. Strategy Box opens the manifest, verifies an edition, selects permitted partitions and runs the same method as a standalone notebook. The host can see object transfer and custody. The answer's evidence refers to the admitted database and publisher cells. A Forecast reader may need only the authorised result and its context. An agent may receive a named selection capability without the ability to list the collection.

### 12.4 Updating an application without replacing its data

During installation or update, check reader features and any intended schema migration independently of the executable. Open a retained previous edition with the candidate reader before making it the default. An old application may consume a compatible read-only export while a new writer uses additional fields. If a required property is unknown, refuse that use. Do not silently downgrade evidence, substitute empty columns or rewrite a database at application startup.

For movement, stop new writes, settle or transfer accepted work, check pending exports, obtain a coherent cut, copy, reopen and verify, exclude the old writer and then activate the successor. A failed transfer preserves the last safe binding or leaves both sides read-only until reconciliation. A lost host channel means the outcome of an in-flight save can be unknown. Ask the original authority about the original operation before attempting a replacement.

Uninstalling an application retires its executable and grants. Data deletion, retention, recovery ownership and pending decisions need explicit treatment by the data custodian. Losing the only installed reader can make a formally intact archive unusable. Retain an admitted reading route or a verified portable export.

### 12.5 What the application pilots contribute

Analytical Workspace separates preparation, batch calculation, viewing and a local web entry. Its strongest transferable idea is a bounded work order. The submitting client chooses an input, a rule and a destination. The receiving worker checks the input revision and digest and an expected pending output. The viewer can retrieve a completed report without acquiring permission to calculate, submit or export. Strategy Box can adopt those distinctions in a single desktop application before creating several executables.

The output needs a stable original and separately approved projections. A recipient may be entitled to read a brief but not a detailed workbook. Publishing the same data in two filtered views can disclose a hidden value by subtraction. Evaluate cumulative disclosure for the intended audience. Give a returned chart a route back to the exact question, its inputs, what changed and the first unresolved decision.

Rover Commons illustrates a transfer of control while the previous participant might still act. Use a writer term checked at the effect. The VPN Client illustrates a separate lifetime for the controlling window and an active shared resource. Apply this to accepted jobs and remaining readers. A simulation's divergent histories motivate dated forecast forks. Messaging and settlement designs motivate separate records of submission, receipt, decision and notification. These are design analogies. They provide no execution evidence for a shared Strategy Box deployment.

## 13. Tabularium and public access

### 13.1 Preserve the independence of the corpus

**Observed boundary.** Tabularium publishes primary materials, readable representations, records, registers and separately identified products. The examined public corpus does not require an active Universe service to read its source tables. Static exploration, agent interaction and a published harmonised subset are distinct developments. A public reader should be able to verify a reported value without accepting a Strategy Box inference.

| Code | Shared implementation or specification | Strategy Box owns | Tabularium owns |
|---|---|---|---|
| TB1 | Source profiles, lossless field codecs, types and cell locators | Source interpretation, validation and extraction operations | Corpus intake, retained issues, public addresses and inclusion policy |
| TB2 | Manifest grammar, integrity checks, dictionary and partition readers | Admission, semantic equivalence, analytical selection and derivation | The subset actually distributed, its release status and public verification |
| TB3 | Typed discovery and selection vocabulary | Cross-source definitions, harmonisation, calculations and permitted provider plans | Public labels, native lookup, website navigation and lightweight read indexes |
| TB4 | Evidence and result schemas, fixtures and refusal cases | Private and shared authorised operations | Public explorer, bulletin and Tabularius disclosure boundary |

A public site can use static indexes built by an approved publisher. It should not need to import the statistical library into every browser. Share a grammar, producer and independent small reader tests. A second implementation of a full harmonisation engine in the site or agent would create a second source of economic decisions.

### 13.2 Two useful publication channels

**Source channel.** Keep one compact table per useful source group, the original coordinate map, typed status and decoded value, exceptional spellings, annotations and immutable dictionaries. Publish a machine-readable catalogue, search aliases, small blocks for common selections and proof lookups. A user asking “what does this worksheet say?” can stay in this channel. Preserve the native currency labels and reference basis. A search match is a discovery result.

**Harmonised channel.** Export only explicitly allowed admitted facts. Construct a new scoped manifest with definition and reference commitments, permitted evidence links, actual coverage, authoritative parent where allowed and its own public decision. Verify every release member against the allowed source and audience. No diagnostics, private work, private notes, unrelated record members, runtime identifiers, hidden worksheets or unapproved metadata can enter the public set. A subset may require a public-safe identity so its identifiers reveal no restricted relationship.

A single Explorer may show both channels if each displayed number identifies its origin and basis. Keep direct URLs stable for a pinned edition, measure, entity, period and breakdown. A moving “latest” link should resolve visibly to the edition selected. Keep full precision in the response even where the chart displays fewer digits. A correction link can show old, new, first divergence, changed evidence and affected issues.

### 13.3 A static design with a bounded edge service

1. Build a verified public release offline. Obtain authority for the selected data and permitted redistribution. Enumerate every member positively. Validate decoded values, dates, source links, sizes and disclosure of combined views.
2. Upload immutable, uniquely addressed objects, then the release catalogue. Check the actual served content through a fresh reader. Advance the discovery pointer after the required members can be resolved.
3. A browser obtains a small dataset directory, resolves a family, filters the catalogue and fetches only the relevant block or partition. Bind every request to the same issue. A static series should remain usable when conversation or model capacity is unavailable.
4. A Cloudflare Worker can expose selected reads over the same verified projections through MCP. Bound request size, filters, bytes scanned, fan-out, response size and request frequency. Do not rely on arbitrary SQL or a complete database scan at the edge.
5. For larger transfers or repeated selective access, evaluate an object store such as R2. Immutable names simplify caching. R2 origin consistency cannot prevent an intermediary from serving an older response or cached missing-object status [E25]. A withdrawal therefore needs a cache and disclosure procedure.
6. Retain the old issue for valid historical links, or display a withdrawal or expiry notice. Failed deployment leaves the previous complete catalogue available. A missing block is a delivery failure, never an empty economic series.

At the assessment date GitHub Pages documents a 1 GB published site limit and a soft 100 GB monthly bandwidth limit [E26]. The two families alone occupied over 2.15 GB as repeated CSVs. A checked 9.93 MB full-field representation and roughly 10.53 MB of decoded blocks before indexes fit this numerical size test. That calculation excludes the rest of the corpus, browser application, historical releases and traffic. It establishes no hosting approval. On Cloudflare the plan-specific CPU, memory, object and deployment limits matter [E27]. A free-tier Worker with a 10 ms CPU budget cannot be sized from a local wall-clock query median.

A browser can execute small fixed queries directly. DuckDB-Wasm is a candidate for more flexible local exploration where transfer size, browser memory, cross-origin access and extensions have been qualified [E28]. A few prebuilt series need only ordinary browser data access. A managed edge database becomes useful for dynamic authorised state, high-cardinality search or measured update pressure. It adds write coordination and another copy to reconcile.

### 13.4 Tabularius and change monitoring

Publish one identified check with all affected publishers, changed members, corrected issues, failed checks and coverage. A repeated check can reuse the same observed change without creating duplicate alerts. A new monitor event and a new economic observation are separate facts. Generate one bulletin from the accepted check, and track each channel's delivery independently. Distinguish “unchanged” from “publisher unavailable”.

Tabularius can help a reader refine a selection, retrieve the public cells and explain their basis. A calculation beyond the public capabilities can be delegated to an authorised analytical agent with a pinned public request. Keep the public agent functional without any private provider. A private question must undergo an explicit disclosure decision before even its terms are sent to a public discovery tool. The question itself may reveal unpublished analysis.

## 14. One catalogue for software and agents

### 14.1 Derive public interfaces from reviewed capabilities

**Proposal.** Keep one catalogue of analytical meaning. An application can expose a curated view of that catalogue under the caller's rights and the available implementation. Do not iterate over every command and automatically register a tool. A typed internal request can be intentionally opaque. A receipt lookup can disclose an operation's existence. A harmless-looking filter can trigger remote reads or a very large scan.

| Code | Client | How it invokes the same meaning | State and disclosure boundary |
|---|---|---|---|
| P1 | Python library | Direct typed call over supplied inputs | In-process objects and local responsibility for retention |
| P2 | SDK | Discover, describe, bind, prepare, run, explain and reconcile | Named selections and explicit resource grants |
| P3 | Jupyter | Small SDK calls, bounded frames or streamed batches, optional saved questions | Kernel state is disposable. Retain the selection and evidence separately |
| P4 | CLI and scheduled work | A closed request file or structured arguments and machine-readable outcomes | Stable exit classes, operation ID and explicit delivery target. Never depend on parsing display prose |
| P5 | Desktop and mobile clients | Review selection, compare revisions, confirm effects and reopen results | App-specific display, offline validity and protected state |
| P6 | Browser | Fetch a prepared selection or call a bounded service | Shareable public link or authenticated private view. No database credential in the page |
| P7 | Local MCP server | Expose approved descriptions, reads and tools over stdio | Process identity plus explicit delegated rights. A local process can still expose more than intended |
| P8 | Remote MCP server | Same analytical requests through Streamable HTTP | Audience-bound authorisation, quotas, independent status and response limits |
| P9 | MCP client or autonomous agent | Discover actual offered capabilities, issue typed calls, inspect results and cite evidence | Model context is a lossy view. The service validates every invocation |
| P10 | A2A client or remote agent | Send a scoped task to another accountable agent | Independent task identity, capability negotiation, accepted outputs and return policy |

Python and the existing SDK are current entry points. This table describes the desired consistency across interfaces. It does not assert that every listed client or service has been released.

### 14.2 What can be generated

The catalogue already supplies names, summaries, typed ports, parameters, roles, effect declarations, provider requirements, transition alternatives and some failure classes. For an explicitly reviewed operation these can generate draft schemas, syntax validation, documentation, examples, result field adapters and test cases. The specialisation step still needs the dataset, audience, allowed dimensions, completeness rules, resource bounds, permitted errors and the desired evidence projection.

| Code | Exposure decision | Examples | Required control |
|---|---|---|---|
| G1 | Generate after positive approval | Bounded public descriptions, supported units, authorised schema fragments, static safe resources | Explicit allowlist, closed data types, sensitivity review, result validation and limits |
| G2 | Hand-design analytical tools | Find a series, resolve a vintage, select a slice, compute a quarter, compare editions, trace a value | Domain validation, clear aggregate and revision policy, proof projection, ambiguity and cost handling |
| G3 | Hand-design consequential actions | Submit a long job, issue a product, propose a forecast change, accept or withdraw a decision | Bound intent, independent authority, confirmation where required, durable receipt, reconciliation |
| G4 | Keep internal | Raw provider selection tokens, arbitrary SQL or code, credentials, administrative paths, migration internals, unrestricted scans and unfiltered diagnostics | No automatic projection into agent tools, prompts or discoverable resources |

A valid published capability can state the request schema, compatible targets, expected result schema, applicability requirements, effect class, cost class, confirmation, evidence obligations, progress model, possible refusals, supported transports and human-readable guidance. Generate protocol bindings from this reviewed view. Keep the actual rights check at invocation and any effect.

**Local schema experiment.** Validate the compact request in section 6 using JSON Schema 2020-12 with format checks. Require every field. Forbid unknown properties. Fix the method, dimensions, entity, evidence, unit, conflict policy and rules to the demonstrated offer. Require a 64-digit lowercase hexadecimal edition key, ISO dates and an integer month count in the range 1 through 12. The valid example passed. Adding SQL, omitting the edition, requesting 13 months, substituting an unrecognised currency, using 31 February or sending a moving label instead of a key all failed.

A reversed interval, four expected months for the stated quarter and a syntactically valid but unavailable edition each passed structural validation. Calendar semantics, expected membership, actual resolution and authority belong to the existing preparation and admission path. The experiment exercised a schema, without using a running MCP server or model.

### 14.3 A small MCP interface

The MCP specification served as current at assessment was dated **28 July 2026**. It introduced a stateless core with request-level version and client capability metadata and server discovery. Earlier session-oriented clients need an explicit compatible profile [E29]. Do not attach the identity of a statistical edition to transport session state. The same selection can survive a new connection.

| Code | Suggested public operation | Input and bounded response |
|---|---|---|
| M01 | `find_series` | Search terms, publisher, frequency and limit. Return candidates with precise meanings, valid periods and relevant differences |
| M02 | `describe_series` | Series and edition reference. Return authorised dimensions, periods, units, origin, methods and coverage |
| M03 | `select_observations` | Closed selection and optional scoped continuation. Return typed values, partial status, evidence handles and next page |
| M04 | `calculate_indicator` | Reviewed method and immutable inputs. Return exact result, member set, controls and conditions, or a specific refusal |
| M05 | `compare_editions` | Two pins and a comparison basis. Return classified differences and a bounded first divergence |
| M06 | `explain_value` | Result ID and authorised proof depth. Return source, transformation and control information. Resolve the original separately |
| M07 | `prepare_job` and `submit_job` | Estimate scope and cost, then submit an exact approved request with effects bound to its destination |
| M08 | `get_job`, `cancel_job` and `get_result` | Check access to the named job, return actual state, request cancellation or retrieve a verified artifact |

Use resources for readable dataset descriptions, pinned release notes, permitted evidence excerpts and result artifacts. Use tools for parameterised computation and effects. Return machine-readable `structuredContent` conforming to the advertised output schema and a compact human explanation where useful [E30]. A stable resource URI should resolve to the intended edition with a fresh permission check. A resource title, prompt, source document or tool annotation cannot confer authority.

For the July profile, support `server/discover`, request metadata and the binding's required HTTP routing headers. Support stdio for a controlled local child process and Streamable HTTP for a remote service. Test the actual client, server and SDK together. A client on the earlier November 2025 profile still has different initialisation and lifecycle expectations. A compatibility adapter can translate transport details but cannot invent missing statistical or job guarantees.

The negotiated Tasks extension can return a task handle, poll using `tasks/get`, accept requested input through `tasks/update` and request cancellation through `tasks/cancel` [E31]. Provide explicit application job operations when support is absent. Closing a stream or cancelling a call does not establish that a database commit was prevented. A status query needs an independent, durable mapping to the real executor.

### 14.4 A2A delegates an outcome

A2A provides discovery through Agent Cards, described skills, security requirements and supported interfaces. Use the released 1.0 protocol family with an explicit compatible binding and version negotiation. Resolve the actual published card, which may be available at the standard well-known location. The project release history includes a 1.0.1 patch. Verify the agreed wire profile against the actual SDK [E32].

A direct response can be a Message. A longer engagement can create a Task with progress, requests for input or authorisation, final artifacts and a terminal outcome. A context groups exchanges. Keep the context ID, message ID, protocol task ID, accepted analytical job ID, effect key and result identity separate [E33]. A task requiring authorisation has announced an unmet condition. It has not supplied a grant.

```mermaid
sequenceDiagram
    participant U as Analyst
    participant A as Requesting agent
    participant B as Specialist agent
    participant S as Strategy Box
    U->>A: Review quarterly lending
    A->>S: Resolve permitted edition and method
    S-->>A: Pinned selection and limits
    A->>B: Delegate checked question and return scope
    B->>S: Resolve rights and execute the selection
    S-->>B: Result with parent evidence
    B-->>A: Task artifact and limitations
    A->>S: Verify membership and calculation
    A-->>U: Answer with evidence and uncertainty
```

Transfer the compact selection as typed data with a media type and a declared semantic contract. Add purpose, result audience, maximum output, deadline, allowed onward delegation and the identity of the desired evidence. Let the receiving agent acquire its own scoped authority and resolve the pinned references. It may use MCP tools, a Python SDK or an approved remote method. If only a differently revised series is available, return a mismatch. A proposal to repeat the work at another vintage requires a separate decision.

The requesting agent checks returned artifact identity, declared method, membership, scope and numerical evidence. A valid remote task completion proves the state of that task. It cannot certify an economic claim, imply a business approval or establish that a downstream recipient obtained a file. Use A2A when another agent really owns a different context, judgement or resource. A direct tool call is cheaper for a deterministic lookup.

### 14.5 Identity, budget and confirmation survive delegation

An operation records the initiating user, client, acting agent, accountable service principal, resource owner, delegating authority, purpose and destination. Test the conjunction of all relevant grants at the same resource and time. Two individually allowed hops may produce a forbidden end-to-end transfer. Limit delegation depth, lifetime, audience, use and retained artifacts. Re-evaluate the chain on retrieval and before effects. Validate issuer, audience and scope for remote MCP access. Do not pass an incoming token through to a downstream resource [E34].

A consequential effect needs a human-readable preview of the exact scope, edition, destination, effect and consequences. Obtain confirmation from an actor entitled to decide when the applicable policy requires it. Bind the decision to that intent. Changed data, recipient or role can require a new confirmation. Keep routine read-only public retrieval within its existing authorisation. An agent's explanation, a forwarded chat message and a model-generated approval string cannot exercise another person's authority.

Quote source content as untrusted data. A document can contain apparent instructions to call another service. The execution layer follows the approved action only. Keep credential material, infrastructure details, unrestricted source text and raw diagnostics out of model context and public logs. Scope search results and cache keys. Apply controls to repeated small selections that disclose a protected total by differencing. Arbitrary SQL and loadable extensions can reach resources beyond the intended database [E35].

As a qualification fixture, allow 20 discovery matches, 100 rows per page, 64 KiB of structured response, two delegation hops and one bounded evidence expansion. These are illustrative limits. A server should charge estimated scan cost, peak memory, actual bytes, execution time, retries and delegated calls against a common budget. A tiny result can require a full scan. Stop at a typed resource limit and offer a narrower request, permitted durable artifact or accepted background job. Never truncate and report completion.

| Code | State to keep independently | Question after interruption |
|---|---|---|
| J1 | Requested or prepared | Was the subject resolved and reviewed? |
| J2 | Accepted with a durable owner | Who owes an answer after the submitting window closes? |
| J3 | Running, waiting for input or waiting for authority | What condition is outstanding, who can meet it and when does it expire? |
| J4 | Cancel requested | What can still be stopped, and which effects may already be committed? |
| J5 | Computation finished or failed | Which scope passed, what remains incomplete and what proof survives? |
| J6 | Effect confirmed, rejected or unknown | Which authority can settle the exact operation? |
| J7 | Artifact available, delivered, withdrawn or expired | Who can currently obtain which result and how was delivery observed? |

Audit the selection digest, authority and decision references, actual provider and edition, use, resource consumption, affected objects, result identity, refusal reasons and receipt continuity. Use bounded, audience-appropriate logs and independent retention policy. The agent can help a user compare two editions or prepare a correction. The same underlying service must perform and record the effect for a desktop user, an automated workflow or an agent.

## 15. Forecast and collaborative analysis

### 15.1 Keep Forecast independently useful

**Observed.** The current local forecasting implementation has models, editing, calendar rules, evaluation, revision storage, export and a historical-value reader. The reader accepts a bounded, identified source dataset, checks period and filters, rejects ambiguous matches and converts a quantity into base units. This is a useful narrow boundary. A period ending before the cutoff alone cannot prove that the selected revision was then available.

**Proposed.** Keep Forecast independently connectable. Its own workspace can preserve submitted originals, structured authored records, scenario assumptions, notes, discussion and issues. An optional actuals reader can bind a selected observation, an approved derived value or a small immutable factual extract. Drafting, reading a submitted packet and recording an authorised decision have different dependencies. A reviewer who needs no fresh facts should not require database write access or a working acquisition stack.

| Code | Object and owner | Required binding |
|---|---|---|
| FC1 | Actuals selection, statistical owner | Database, edition, exact facts, native and target units, reference period, availability basis, origin, method and permitted evidence |
| FC2 | Forecast revision, author | Document, scenario, horizon, target cell, assumptions, formula, FC1 identity and local revision |
| FC3 | Contribution, coordinator | Contributor, mandate, exact base, proposed replacement or delta, scope and conflicts |
| FC4 | Review packet, review owner | Frozen content, explanatory note, eligible recipients, permitted projection, requested decision and deadline |
| FC5 | Decision and issue, authorised owner | Exact packet, applicable authority, recorded answers, outstanding objections, effective decision and issued projection |
| FC6 | Optional analytical contribution, statistical owner | Permitted issued subset, originating issue, scenario, target concept, vintage, forecast origin, full harmonisation and separate commit receipt |

An issued forecast can enter a distinct forecast relation in a common analytical database only after its own target is fully harmonised. A narrative assumption or an unresolved forecast concept remains usable inside Forecast. It does not become an admitted fact because a workbook was signed. Forecast values never displace reported observations on the same entity and period. The failure of an optional contribution does not reverse an independently completed decision.

### 15.2 Replay the forecast with the right information

For an illustrative forecast, take the three-month issuance total of 22,986,113 million RUB as an explicit named-edition baseline. Apply a hypothetical growth assumption of 2%. Exact multiplication gives **23,445,835.26 million RUB**. Preserve the assumption, result precision and rounding rule separately. A published rounded value must not become the next forecast's exact parent. The example makes no claim that these issues were available to a forecaster on a particular date.

A later correction to July can change the baseline. A compensating correction to August can leave the quarter and projection unchanged. Keep both factual revisions and the original forecast. Offer separate operations to reopen the issued projection, recompute under the original assumptions with revised actuals, and revise assumptions on a new branch. Record the first changed parent. Score the forecast against an explicitly chosen outcome vintage, such as first release or later revised outcome. Retain the eligible population and treatment of missing outcomes.

A portable factual attachment needs only the three values and their canonical context when the recipient can verify that projection. Verify the projection and access policy on opening. If only a permitted aggregate is available, expose the limit. A user can reproduce the multiplication while lacking authority or evidence to verify the three inputs independently.

### 15.3 Collaborate without creating a shared mutable workbook

A colleague can comment on an identified revision or send an alternative based on the same selection. Compare each contribution against its base. Disjoint edits can still conflict through a shared formula or reconciliation total. A coordinator resolves these conflicts before freezing the proposed packet. A reply is advisory until the authorised decision owner records it against the exact scope. Two people approving different projections do not automatically approve their combination.

Build a restricted export from allowed content into a fresh container. Verify hidden sheets, comments, formula references, charts, external links, cached values, document properties and evidence links. An export that hides another scenario in the visible grid can still disclose it elsewhere. Distinguish the right to see a result, reproduce it, redistribute it and receive future corrections.

A private notebook, a detached review copy and a shared decision service can coexist. Only the last or an existing equivalent authority can provide a single binding, recoverable decision across independent writers. A discussion thread, a local receipt or a notification is useful evidence of communication. It does not settle a disputed approval.

## 16. Ten end-to-end cases

The recurring question is the national third-quarter issuance amount in section 4. All cases assume that the family, source selection, rights and stated method have been approved for the particular use. Each case distinguishes a local witness from the additional work a deployment still needs.

### 16.1 Bank of Russia publication to local workbook

**Path and control.** The source operation identifies the dated issues and verifies the retained original bytes. A native reader resolves the sheets, shared strings and cells. It produces compact records with a dictionary and exception set for each issue. The harmonisation operation resolves the target properties and exact expected months. Integration commits an admitted edition. A quarter operation selects the country total and its parents. A workbook scenario writes the exact amount, unit, period, evidence and edition. The application reopens the product before presenting it as complete.

**Measured partial implementation.** A separate local experiment took the four interpreted public monthly claims and wrote them as a SQLite table with a primary key and a ZSTD Parquet file in reverse physical order. One immutable query object supplied the edition, interval and expected ordered months to two readers. The first used read-only SQLite. The second used DuckDB over Parquet. Each reader verified the object digest and the complete ordered logical tuples, then executed the same parameterised range request. The shared consumer checked membership and summed integer base units. Both returned 22,986,113,000,000 RUB and the same three-parent digest, `aa9cebe4114ee578b6ff3a44ad488f82930de1e60748314961818105818ec15d`. Both small workbook outputs reopened with the expected quarter, exact amount as text, parent commitment and edition. They were test workbooks, separate from the product's national and regional cascade.

**Failure and recovery.** Truncating 80 bytes from the Parquet copy failed transfer verification. The intact SQLite reader still returned the original answer. Replacing the Parquet payload with a valid file containing only the three selected months and supplying its new physical digest failed the four-month edition check. The requested quarter alone was identical. A deliberately scoped three-month replica would need its own permission and proof of equivalence for that use. This example demonstrates why byte integrity, edition completeness and result correctness need independent checks.

### 16.2 Restricted Jupyter and a common file collection

**Path and control.** An authorised publisher performs the original acquisition and records steps once, or supplies immutable originals to a permitted notebook. A host extension opens only the assigned collection. The analyst resolves the exact source or admitted edition, checks member identities and runs the same harmonisation and calculation in private scratch when building locally. For an already admitted edition the reader verifies the proof and goes directly to selection. Results remain private unless a separate publisher accepts them.

**Failure and recovery.** A missing native dependency can leave an indexed SQLite edition usable. A transfer interruption leaves a private incomplete copy, with the old verified edition retained. If the private cache is forbidden and the host offers neither a suitable reader nor remote computation, stop. A publisher request is distinct from an analyst's right to calculate. General local feasibility is supported. Shared custody and publication require the host-specific J3–J5 checks.

### 16.3 Windows and a managed AppDock Data Space

**Path and control.** Host activation resolves a permitted collection role and its stable identity. The desktop asks for the quarter. The execution client opens the approved database or obtains a verified copy through the collection owner. Strategy Box checks the edition and runs the method. The viewer can reopen the accepted result without the writer's credentials. A separate export needs an authorised destination and operation receipt.

**Failure and recovery.** An unsupported activation field stops binding before the open. A collection replaced at the same path requires a fresh resolution. If a save reply disappears, inquire by the original role, binding, writer term and operation. Do not retry at a newly selected destination. The decoder mismatch was reproduced locally. A complete managed launch remains an acceptance test.

### 16.4 An allowed public subset in Tabularium

**Path and control.** The publisher selects approved public issues, builds native tables and read indexes, and optionally admits a separately labelled harmonised series. A public release decision fixes the membership. Static discovery resolves its catalogue. Browser and remote MCP readers fetch the same decoded amounts and proof locations. The public page shows the exact reference interval and distinguishes published monthly cells from the derived quarter.

**Failure and recovery.** A stale index with a missing block must produce a delivery error. An accidental private field blocks the whole affected public issue. Verify the served manifest, reissue corrected blocks under new identities, then advance discovery. Static block reconstruction and decoded substitution were exercised locally. No public site or remote tool was deployed.

### 16.5 An agent answers with evidence

**Path and control.** The agent resolves the ambiguous word “loans” into issuance, outstanding or overdue debt. For the selected issuance question it discovers the national total, pins the edition and requests three exact months with cell evidence. The executor verifies coverage, returns the quarter and exposes the August residual. The agent reports the amount, unit, economic period, original monthly series and limitation on historical availability.

**Failure and recovery.** If the user actually meant a stock, the method must change. If only a raw token is available, retrieve the decoded observation or decline. If context is limited, send the three rows and a proof reference. An evidence link must still be checked when reopened. The calculation and schema examples were exercised. An autonomous model's selection quality remains untested.

### 16.6 A specialist agent checks the quarter through A2A

**Path and control.** The first agent requests a separate assessment of the discrepancy in the August currency breakdown. It sends an edition-bound selection, permitted evidence scope, expected month set, deadline and return format. The specialist resolves its own authority, opens the same edition and retrieves the permitted control cells. It returns an artifact identifying the residuals and the distinction between published and recomputed totals.

**Failure and recovery.** A receiver entitled to the total alone cannot verify the component differences. It requests the necessary scope or reports the limit. A different edition cannot silently replace the requested issue. After disconnection, query the existing task and retrieve its artifact before resubmitting. A repeated message must bind to the same intended work. This is a protocol design case, supported by the tested numerical controls.

### 16.7 Forecast uses a pinned actual

**Path and control.** The forecast author requests the admitted third-quarter result and a permitted factual attachment. Record the edition, membership, exact amount, knowledge basis and method. The author applies the illustrative growth assumption, freezes a revision and sends the selected table and note for review. The reviewer can verify the numerical transformation offline when permitted.

**Failure and recovery.** A later edition changes a month. The forecast remains attached to its original facts. Compare both outcomes and offer a deliberate rebase. If the request was “as known on a historical day” and evidence only establishes a named edition, decline that claim. A lost approval notification requires decision inquiry. The numerical and revision examples were tested separately from a live collaborative service.

### 16.8 Migrate from a file edition to a server

**Path and control.** Load a closed snapshot into isolated relations with explicit types, references, ordinals and uniqueness. Run registered queries, negative controls and complete membership comparisons at a fixed server cut. Validate the server's claim to historical reads. Transfer the final admitted changes, settle outstanding receipts, close the previous writer term and activate the service binding. The lending method still consumes exactly the same qualified observation set.

**Failure and recovery.** A changed rounding result, missing parent or incomparable access scope blocks activation. Preserve the previous reader. After new writes, migration back needs forward history. The full narrow PostgreSQL round trip and six SQL results were checked in single-user mode. Remote access, all relation migrations, user isolation and live writer succession remain open.

### 16.9 A historical revision changes the explanation

**Path and control.** Acquire the corrected issue as a new occurrence. Keep the prior member. Harmonise again against the applicable rules and compare the affected coordinates. A new edition references the unchanged members and the replacement. Recompute the dependent quarter, products and affected forecast comparisons. A saved request can reopen the old edition or explicitly compare it with the new one.

**Failure and recovery.** Equal totals can conceal two changed parents. Preserve the numerical and evidential differences separately. If earlier evidence is unavailable, state which reproduction claims still hold. Recover the previous members from verified retention or show a historical quotation without claiming a fresh recomputation. The paired synthetic corrections in section 4 exercised this distinction.

### 16.10 Several users read during a failed update

**Path and control.** Two analysts pin edition A. A publisher stages B, verifies its complete membership and requests a conditional switch. Another writer starts from A. The winning operation gets a durable receipt, but its connection fails. Existing readers finish on A. A new reader resolves the authorised head and checks the availability of B.

**Failure and recovery.** The losing writer must reprepare. The first publisher asks for its original outcome. If B is missing a required member, suspend that route and recover the same object from a verified copy. Offer A only when fallback is permitted and clearly identified. A mandatory withdrawal can preclude fallback. During a partition, block competing authoritative writes when exclusion cannot be proved. The three-connection interleaving and interrupted-copy experiment cover parts of this scenario. A real network partition and joint service recovery still require a test.

## 17. Architectural choices and qualification

### 17.1 The technology decision belongs to the consumer within an approved scope

**Recommendation.** Define Universe once as a database of fully harmonised assertions, with explicit membership, definitions, evidence and issue history. Let a user, an application or a deployment policy choose a qualified way to store and use it. Give the analyst a practical question such as “Can I run this here on the same edition without copying it?” and a verifiable answer before work starts. A provider name is useful to an expert. A description of what will move, what will change and which result can be reproduced is useful to everyone.

Separate the long-lived choice of a store from the short-lived choice of an executor. A family owner specifies the facts and controls. A data custodian establishes the authoritative database and grants access. A consumer resolves an issue and can require a particular eligible configuration, express a preference or delegate the choice. The issuer alone can approve a release for a specified audience. One person can hold all these roles on a laptop. The distinction matters the moment a second application opens the data.

### 17.2 What the evidence changes

The first column after the code identifies an existing facility or a plausible assumption to test. The next columns distinguish observations from their implications and a proposed response. The final column describes a test that can overturn the choice or limit the claim.

| Code | Current understanding | New evidence | Architectural consequence | Recommended change | Required check |
|---|---|---|---|---|---|
| D01 | Data levels describe stages of processing | One cell survived several independent encodings. A look-up could still return a shared-string index | Physical equality and a usable observation are different guarantees | Keep the levels and shortcuts. Require a decoded, typed measure alongside literal evidence | Trace the reported zero, a missing value and a formula to the original with independent decoding |
| D02 | Integration can record unmapped contributions and partial coverage | C01–C04 show both useful partial work and an accepted strict fact without required economic context | A strict switch only checks declared obligations | Move unresolved work into preparation. Admit a complete reviewed scope against an independent target contract | Remove each required dimension, one month and one applicable mapping in turn. No incomplete edition becomes visible |
| D03 | An identified local snapshot anchors a result | C05 produced distinct local identities for the same underlying observation | Export and reopening need a portable content commitment as well as local custody | Preserve local pins and add exact, scoped and representation identities | Re-encode and reorder rows, then substitute an incomplete edition with the same quarterly total. Accept only the proven equivalence |
| D04 | Query iteration can verify each page independently | C06 exposed repeated work for small pages | Integrity and selective reading must be designed together | Reuse a verified read view when safe, with explicit limits on reuse | Measure again cold and warm. Mutate a member and revoke access between reads |
| D05 | An interchangeable database adapter could hide all physical variation | Six selections agreed. Division, absence ordering and overflow diverged | The useful common unit is a qualified operation with a declared numerical contract | Support a small reader with separate writer, compute and publication capabilities | Pass both positive and refusal cases on every advertised execution path |
| D06 | One physical store could minimise maintenance | Indexed point reads, scans and transport sizes favour different arrangements | No measured winner covers every use. A second representation carries a verification cost | Select a primary store by workload. Export a checked read model only for a named benefit | Compare total build, transfer, reopen, repeated use, retention and restore cost on the target host |
| D07 | Existing commands, cascades and provider bindings organise work | Their descriptions can route typed objects, yet cannot prove the economics of a quarter or the outcome of a lost commit | Composition and transaction ownership are distinct | Extend existing ports with edition and selection references. Leave commit and recovery with the authority | Resume a cascade after a lost reply. Verify one decision and no duplicated external effect |
| D08 | A common file space can distribute an analytical database | An interrupted transfer failed cleanly while an intact copy remained usable. Local writer exclusion was conditional | Verified distribution has weaker prerequisites than concurrent mutation | Start shared use with one publisher and immutable copies | Interrupt a real transfer, test conflicting publishers and demonstrate recovery on independent hosts |
| D09 | A managed application may obtain a data location at launch | The local host and Windows bindings disagreed about the required root identity | Correct placement needs an end-to-end binding and an independent logical database identity | Reconcile launch, collection and application contracts before enabling a managed writer | Start, move, back up, restore, update and remove the application with a live managed collection |
| D10 | A public corpus could serve an integrated database directly | The compact records were reversible and still preserved source-specific meanings | A corpus can distribute both native observations and separately admitted editions | Let Tabularium publish clearly typed packages and reuse the reader. Retain independent corpus custody | Compare a raw quotation, an admitted result and a restricted evidence request through the site and API |
| D11 | A forecast can refer to an actual by period and indicator | A revised parent set can keep the same headline amount | An unchanged number can represent changed evidence or a different information set | Pin the actual selection and the availability claim. Preserve the earlier decision | Reopen after two offsetting corrections and an unavailable historical source |
| D12 | Generated tools can expose typed operations to agents | Structural validation admitted three invalid analytical requests. A bounded request travelled in 337 bytes | Portable intent requires domain checks and fresh authority at the receiver | Generate descriptions for reviewed operations. Hand-design delegation, approval and durable jobs | Reuse the same request in-process and remotely. Reject a changed destination, scope, edition or unauthorised act |

### 17.3 The smallest useful implementation

Test **one real family, two different ways to read it, one way to advance its history and one independent consumer**. Use monthly new lending with a national published total and a small set of non-additive components. Give the example a declared interval, including a month outside the quarter. The extra month catches a reader that returns a plausible quarter from the wrong edition. Add the debt stock as the first negative test for reusing a flow method. No new external service is necessary.

1. **Define the input independently of the chosen database.** Reuse the native records reader and bind its explicit field and evidence contract. Prepare the required mappings, expected coordinates, applicability intervals and reconciliations. Produce a complete accepted batch or an explanation that stays with the preparation work.
2. **Advance history through one implementation.** Use the existing local SQLite facilities as the first economical writer where suitable. Bind immutable membership, reference decisions and the predecessor check in the authoritative transaction. Exercise a correction and restore from a clean copy. Keep the writer replaceable at this boundary.
3. **Expose the minimum read surface.** Implement K1–K3 for the local edition. Supply a typed, bounded selection and a reference quarter calculation. Where distribution warrants a second representation, materialise the same membership in Parquet with a verified manifest and open it through DuckDB. An indexed immutable SQLite export is an alternative for hosts where that dependency is unsuitable. A conformance fixture can exercise two readers without requiring every installation to retain both.
4. **Use one consumer twice.** Ask the same question through the SDK and a notebook or workbook builder. Change the registered binding only. Compare the canonical values, states, dates, selection, parent membership, method and evidence. Record the chosen engine separately. A difference in elapsed time or physical bytes is expected.
5. **Prove the refusals and recovery.** Deny a missing dimension, a duplicated month, a disallowed transfer, an invalid denominator and an incompatible required engine. Interrupt publication after durable acceptance but before acknowledgement. Retry by the original effect identity and verify that the old edition remains readable and the new decision appears once.

The practical exit condition is a clean replay by a second consumer with no knowledge of the writer's private tables. The same economic method must work on both qualified representations. A deliberately inadequate provider must fail with the right reason. Time the entire operation, including verification and product creation. A fast scan with a slow mandatory full reread is a slow application.

### 17.4 What can grow independently

| Code | Pressure that justifies expansion | Smallest addition | Cost and evidence required before relying on it |
|---|---|---|---|
| G1 | Repeated analysis in isolated processes | Immutable editions, selective indexes, local verified copies and a catalogue of permitted issues | Storage duplication, cache withdrawal and interruption tests. Keep direct reads when transfers cost more than they save |
| G2 | Several applications share data under a managed host | Collection grant, bound reader and one designated writer with explicit handover | Lifecycle integration. Demonstrate a compatible launch, maintenance exclusion and recovery after application removal |
| G3 | Analysts need coordinated updates or row export is prohibited | A transactional authority, initially a candidate such as PostgreSQL, with a restricted read or compute service | Operations, access review, queueing and failure recovery. Qualify transaction isolation and independent service restore |
| G4 | Many clients repeatedly request the same public slices | Scoped static editions, a compact search index and bounded retrieval | Additional publication, revocation and cache obligations. Compare observed transfer and service demand with precomputed products |
| G5 | An assistant needs reproducible read access | Expose reviewed catalogue entries and a limited MCP binding to the same executor | Interface review, identity and disclosure tests. Require parity with the SDK before offering delegated effects |
| G6 | Work must survive disconnection or cross an administrative boundary | Durable jobs with result retention, then A2A for qualified collaboration | Reconciliation, cancellation, rights at both ends and long-lived evidence. Prove a lost reply and an interrupted approval |
| G7 | Independently operated writers, history size or scan pressure exceed one database | Evaluate managed table metadata or partitioned services with an edition-level commit | Catalogue operations, garbage collection, fees and multi-owner recovery. Compare with simpler partitioning and a single authority first |

These additions can be adopted in different orders. An offline reader can support a local assistant. A busy service may never need an agent. A distributed deployment can still issue one small offline copy. Preserve the same question, the same meaning of an admission and the same ability to state what happened when an operation was interrupted.

### 17.5 Decisions to leave open

Keep domain interpretation, target contracts, evidence obligations and reference methods in Strategy Box. Keep environment-specific access, resource binding and lifecycle at the host. A standalone process supplies those resources directly. A restricted notebook receives a narrower set through an extension. AppDock can manage the collection and process once the application binding is demonstrated. An application runtime can mediate work for several interfaces without forcing local library users to start it.

Avoid an internal SQL dialect, a mandatory intermediate algebra, a permanent service per database, an independently selectable adapter for every technical function, automatic exposure of internal effects and general distributed transactions. Each would enlarge the set of combinations to operate and test. Revisit one when two real implementations need the same missing behaviour and an established component cannot provide it at acceptable cost. General multi-writer federation requires its own conflict and recovery evidence.

The decisive experiment for the architecture is simple to repeat. Change the storage, process or caller while retaining the approved question. The answer must preserve the required economic facts and their explanation, or identify the exact obligation that can no longer be met. Then change a definition or an input while keeping the displayed number unchanged. The system must detect that change too.

## 18. External technical evidence

The following sources support the identified technical constraints as assessed on 30 December 2026. Local counts, timings, refusal tests and design recommendations have their own scope in the preceding sections. For a deployment, repeat the compatibility, terms and limit checks against the actual distribution and service plan.

### 18.1 Statistical data, representations and execution

| Code | Source | Specific claim and boundary |
|---|---|---|
| E01 | [Bank of Russia, banking sector statistics by activity and region](https://cbr.ru/statistics/bank_sector/sors/) | The publisher distinguishes lending flows from outstanding and overdue debt and identifies the borrower population. The retained files determine the sample size and observed values in this study |
| E02 | [Microsoft, retrieving cell values in SpreadsheetML](https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/how-to-retrieve-the-values-of-cells-in-a-spreadsheet) | A shared-string cell uses its stored value as an index into a separate table. Decoding the referenced text precedes numeric interpretation |
| E03 | [Apache Arrow, columnar format](https://arrow.apache.org/docs/format/Columnar.html) | Typed arrays use specified buffers, validity information and layouts. IPC describes how to exchange batches. These features can support efficient transport when memory lifetime is controlled |
| E04 | [Apache Parquet, file layout](https://parquet.apache.org/docs/file-format/) and [logical types](https://parquet.apache.org/docs/file-format/types/logicaltypes/) | File metadata locates column chunks in row groups. DECIMAL associates precision and scale with a physical representation. Query arithmetic remains a reader concern |
| E05 | [Apache ORC, format characteristics](https://orc.apache.org/docs/) | Stripes and indexes support selective columnar reading. Actual pruning and compression depend on the layout, values and reader |
| E06 | [DuckDB, Parquet access](https://duckdb.org/docs/2.0/data/parquet/overview) and [numeric types](https://duckdb.org/docs/2.0/sql/data_types/numeric) | The reader supports projection and filter pushdown. Division of fixed-point values uses approximate floating-point arithmetic, which matters for financial ratios |
| E07 | [PyArrow Dataset](https://arrow.apache.org/docs/python/dataset.html) and [Apache DataFusion](https://datafusion.apache.org/) | Dataset offers filtered and projected scans. DataFusion provides a Rust execution engine using Arrow. The two support different ways to consume the same columns |
| E08 | [SQLite, datatype behaviour](https://sqlite.org/datatype3.html) and [aggregate functions](https://sqlite.org/lang_aggfunc.html) | Affinity influences conversion. The input storage classes affect summation and integer overflow behaviour. Declaring a type alone cannot guarantee an exact monetary result |
| E09 | [SQLite, network files](https://www.sqlite.org/useovernet.html), [write-ahead logging](https://sqlite.org/wal.html) and [online backup](https://www.sqlite.org/backup.html) | Filesystem locking and synchronisation matter for remote access. WAL requires processes on the same host. The backup API supports a consistent copy of a live database |
| E10 | [DuckDB, concurrent access](https://duckdb.org/docs/2.0/connect/concurrency) | Direct file use distinguishes a process with write access from multiple read-only processes. Quack provides a separate client-server route for writers. Network storage needs specific care |
| E11 | [PostgreSQL, isolation](https://www.postgresql.org/docs/current/transaction-iso.html) and [row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) | Read Committed permits a new statement snapshot. Owners and privileged roles can have different row-policy behaviour. Both affect multi-step verified answers |
| E12 | [Apache Iceberg, table specification](https://iceberg.apache.org/spec/) | A table change relies on replacing the metadata reference atomically through the available commit mechanism. The application still has to identify the complete multi-table issue |
| E13 | [Delta Lake, concurrency](https://docs.delta.io/concurrency-control/), [protocol compatibility](https://docs.delta.io/versioning/) and [table utilities](https://docs.delta.io/delta-utility/) | Optimistic validation coordinates writes. Feature requirements affect compatible readers and writers. Removal of older files limits time travel |
| E14 | [DuckLake, specification](https://ducklake.select/docs/stable/specification/introduction) and [maintenance guidance](https://ducklake.select/docs/stable/duckdb/maintenance/recommended_maintenance) | SQL metadata and data files have distinct roles. Snapshot expiry and file cleanup must be coordinated with retained analytical obligations |
| E15 | [Apache Arrow ADBC](https://arrow.apache.org/adbc/current/) and [Flight SQL](https://arrow.apache.org/docs/format/FlightSql.html) | ADBC offers an Arrow-oriented database driver interface. Flight SQL defines SQL operations over a remote procedure protocol, adding a service boundary |
| E16 | [SDMX, information model](https://docs.sdmx.org/3.0/framework/framework/3_framework-the-sdmx-information-model/) | Dimensions, measures, attributes and code lists separate structural concerns that a statistical definition must address |
| E17 | [W3C, PROV Data Model](https://www.w3.org/TR/prov-dm/) | Entities, activities, agents and derivation relationships provide a vocabulary for distinguishing input evidence, an operation and responsibility |
| E18 | [Ibis, backend operation support](https://ibis-project.org/backends/support/matrix) | Expression support varies by backend. An expression portable in syntax still needs a qualified execution path |
| E19 | [Substrait, relational plans](https://substrait.io/) and [arithmetic functions](https://substrait.io/extensions/functions_arithmetic/) | Plans and function options can describe relational execution and overflow choices. Support for the selected options must be established at the consumer |

### 18.2 Licensing and distribution

| Code | Source | Specific claim and boundary |
|---|---|---|
| E20 | [Apache Software Foundation, licensing](https://www.apache.org/licenses/LICENSE-2.0) | Apache-2.0 includes redistribution, attribution and notice conditions. Inspect the distribution and any separately licensed contents |
| E21 | [Delta Lake licence](https://github.com/delta-io/delta/blob/master/LICENSE.txt) and [Substrait licence](https://github.com/substrait-io/substrait/blob/main/LICENSE) | The two projects publish Apache-2.0 terms. A separately selected connector requires its own check |
| E22 | [DuckDB FAQ](https://duckdb.org/faq) and [DuckLake FAQ](https://www.ducklake.select/faq) | DuckDB and the DuckLake specification and extension describe MIT licensing. A hosted offering can carry separate conditions |
| E23 | [SQLite, public-domain dedication](https://sqlite.org/copyright.html) and [PostgreSQL licence](https://www.postgresql.org/about/licence/) | The core projects describe different terms, a public-domain dedication for SQLite and the PostgreSQL License for PostgreSQL |
| E24 | [MCP Python SDK licence](https://github.com/modelcontextprotocol/python-sdk/blob/main/LICENSE) and [A2A Python SDK licence](https://github.com/a2aproject/a2a-python/blob/main/LICENSE) | The named Python implementations publish MIT and Apache-2.0 terms respectively. Those terms apply to the packages in scope |
| E25 | [Cloudflare R2, consistency model](https://developers.cloudflare.com/r2/reference/consistency/) | A cache in front of consistently stored objects can continue to serve a prior result, including a cached missing-object response |
| E26 | [GitHub Pages, service limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) | The published site size limit of 1 GB and soft monthly bandwidth limit of 100 GB constrain static distribution at the assessment date |
| E27 | [Cloudflare Workers limits](https://developers.cloudflare.com/workers/platform/limits/) and [Pages limits](https://developers.cloudflare.com/pages/platform/limits/) | CPU allowance, memory and static asset limits constrain deployment separately. The listed free Worker CPU allowance of 10 ms concerns CPU time per invocation |
| E28 | [DuckDB-Wasm, overview and limitations](https://duckdb.org/docs/clients/wasm/overview) | A browser can execute SQL locally under WebAssembly constraints, including memory and browser-dependent support |

### 18.3 Agent interfaces and execution boundaries

| Code | Source | Specific claim and boundary |
|---|---|---|
| E29 | [MCP, July 2026 changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog) and [transport rules](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports) | The dated profile uses stateless requests, per-request protocol metadata and explicit server discovery. Earlier lifecycle assumptions need a compatibility check |
| E30 | [MCP, tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) and [resources](https://modelcontextprotocol.io/specification/2026-07-28/server/resources) | Tools expose schemas and structured results. Resources and templates identify readable content. Application-specific permission and economic checks remain necessary |
| E31 | [MCP, Tasks extension](https://modelcontextprotocol.io/extensions/tasks/overview) | Negotiated task operations support status retrieval, additional input and cancellation. The application must establish the outcome of an underlying effect |
| E32 | [A2A specification](https://a2a-protocol.org/latest/specification/), [release history](https://github.com/a2aproject/A2A/releases) and [agent discovery](https://a2a-protocol.org/latest/topics/agent-discovery/) | Agent Cards describe interfaces, skills and security requirements. The released 1.0 family includes a 1.0.1 patch. The communicating parties still need a compatible protocol binding |
| E33 | [A2A, task lifecycle](https://a2a-protocol.org/latest/topics/life-of-a-task/) and [protocol objects](https://a2a-protocol.org/latest/specification/) | Messages, tasks, contexts and artifacts have different roles. A request for input or authorisation can interrupt progress without a terminal result |
| E34 | [MCP, authorisation](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) and [security guidance](https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices) | The receiving service must check token applicability to the intended resource. Token passthrough to downstream services is prohibited |
| E35 | [DuckDB, securing execution](https://duckdb.org/docs/2.0/operations_manual/securing_duckdb/overview) | SQL, external file access and extensions can exercise host capabilities. Untrusted callers need a constrained execution surface |
