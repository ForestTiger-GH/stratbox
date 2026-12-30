# Selecting reported and calculated indicators from records and Universe

**RESE-027 · 31 December 2026 · Strategy Box**
Source parsers, statistical selection, selective harmonisation, fiscal releases, calendar comparisons, evidence and notifications

**Recommendation for review.** Let a reader save one statistical question and attach it to a publication event. Run the existing table parser once per compatible input, reuse verified records when available and evaluate the question over typed observations. The same selection can return a reported number, feed a registered calculation or read an admitted Universe fact. Keep the final projection in memory by default. Support both **one exact answer** and **a complete set of results**. For a table-wide monthly comparison, return every requested series with a value or a reason. Tabularius chooses what deserves attention.

**Verified scope.** Four budget workbooks, their compact records and three register captures exposed three different ways a plausible answer can go wrong. A federal deficit of **4,721.1 billion roubles since January** coexisted with a **466.3 billion surplus in November**. Monthly expenditure fell **5.31%** while its cumulative total rose **8.68%**. Removing a preliminary marker changed the workbook and left the complete compact CSV byte-identical. Local runs established specific behaviour and tested a proposed common selector. The design below remains research. No live subscription, production adapter or unattended publication was installed.

## Contents

1. **One release, three answers.** Follow the exact fiscal observations through to a short message.
2. **Where the existing routes meet.** Identify the capabilities that can be reused and their actual limits.
3. **Which work belongs to the parser.** Compare alternatives and separate a new question from a new source rule.
4. **One point or a whole table.** Request all monthly changes for one common period, with an explicit result type.
5. **How a query reaches its evidence.** Plan controls, projections and harmonisation without multiplying parsers.
6. **A shared selection over three kinds of data.** Compare direct records, transient harmonisation and pinned Universe reads.
7. **Calculations as selectable outputs.** Work through monthly changes, rates, shares and edge cases.
8. **Publication events and corrections.** Distinguish a changed file, a changed answer and a delivery attempt.
9. **What Tabularius receives.** Specify a small consumable answer with enough context to verify it.
10. **Experimental evidence.** Report the tests, counterexamples and limits of the results.
11. **How to reproduce the decisive checks.** Provide a runnable local calculation and independent test instructions.
12. **Acceptance criteria and open decisions.** Define the smallest coherent result and conditions that would change the design.
13. **External references.** Identify the limited precedents for dimensions and time filters.

## 1. One release, three answers

### 1.1 What should appear beside “file saved”?

An analyst follows the monthly federal budget execution workbook. One subscription fixes the indicators in advance. Another asks for every monthly change in the table so that a reader or an agent can make an editorial choice. On successful installation of a new edition the analyst wants the reported balance, the result for the latest month alone and the percentage change in spending relative to the preceding month. The first is a reported observation. The second requires a transformation of a cumulative series. The third uses two results of that transformation. All three are useful in a single notification.

A short notice can carry the three answers together.

> **Federal budget · preliminary November 2026 data**
> The deficit for January through November was **RUB 4,721.1 billion**. November alone recorded a **RUB 466.3 billion surplus**. Expenditure in November was **5.31% lower than in October**.
> The cumulative balance was reported by the Ministry of Finance. The monthly balance and the change in expenditure were calculated from the same workbook. Open the source and calculation details.

The date attached to this capture in the corpus is 23 December 2026. That date describes local availability. November is the reference month. A publisher release date needs its own evidence. The message illustrates a possible rendering of this particular capture and makes no claim about the latest data now available.

### 1.2 What the source actually says

The federal monthly execution table is Annex 3.3. It reports amounts in billions of roubles accumulated from the beginning of the year. Line 3 is a signed balance, deficit negative and surplus positive. In the verified workbook the November balance is at worksheet row 35, column 193. In the compact export it is at CSV line 30, column 193. These are evidence locators for one capture. A subscription using either address would break when the layout changed.

| ID | Cumulative measure, RUB billion | Through September | Through October | Through November |
|---|---|---:|---:|---:|
| F1 | Revenue | 29665.2895889313 | 33202.663682300103 | 37000.252981622594 |
| F2 | Expenditure | 34872.049327065899 | 38390.068650834502 | 41721.371448673046 |
| F3 | Reported balance | −5206.7597381345986 | −5187.4049685343998 | −4721.1184670504517 |

The stored numeric tokens carry more digits than the displayed table. Preserve those tokens as evidence. Round only when rendering. Extra digits in the workbook cache do not establish greater measurement accuracy.

| ID | Requested result | Evidence and operation | Result before presentation rounding |
|---|---|---|---:|
| A1 | Balance through November | F3 at November, as published | −4721.1184670504517 |
| A2 | November balance | November F3 less October F3 | +466.2865014839481 |
| A3 | October expenditure | October F2 less September F2 | 3518.019323768603 |
| A4 | November expenditure | November F2 less October F2 | 3331.302797838544 |
| A5 | November expenditure growth | 100 × (A4 / A3 − 1) | −5.30743321017…% |
| A6 | Growth in the accumulated expenditure total | 100 × (November F2 / October F2 − 1) | +8.67751195794…% |

A6 answers a different question from A5. Both can pass a numerical division check. A correct request has to distinguish reporting frequency, accumulation basis, the measured interval and the comparison method.

### 1.3 One discipline for the three answers

Preserve the signed balance internally. Render a negative value as a deficit of its magnitude, a positive value as a surplus and a reported zero as balance. If a reader explicitly asks for a deficit-only magnitude, give that transformation its own output definition and surplus policy. An unconditional absolute value would turn a surplus into a deficit.

Use the published line for A1. Revenue less expenditure is a control. In the November data the stored balance differs from that subtraction by **0.0000000000003** billion roubles. The existing native check classified the residual as compatible with rounding. At the display precision the identity held exactly. A recalculation would silently change the source value and its provenance.

## 2. Where the existing routes meet

### 2.1 Reusable implementation

The following observations describe Stratbox code examined for the 31 December study. Names in this table identify existing Python concepts and operations. Later examples explicitly marked as proposals describe a possible interface.

| ID | Existing capability | What it establishes | Boundary for this task |
|---|---|---|---|
| C1 | `StrategyBox.metrics.search`, `resolve` and `explain` | Discover a catalogued member, bind an exact choice and ask which source fields and checks apply | A match by title can have several meanings. A measurement date alone cannot identify a capture of a rolling table. |
| C2 | `IndicatorSpec`, `MemberSpec`, `FieldBinding`, `StatisticalSelection` | Describe a concept, a dimension combination, a native role and finite statistical requirements | A declaration still needs a compatible reader, evidence and an executable route. |
| C3 | `Goal`, `Request`, `Ref` and the data space planner | Share input work, request records or aligned output, pass a result to another operation and choose retention separately | Accepted options differ by table profile. A projected matrix cannot be retained as a complete source matrix. |
| C4 | `operation.series.extract_any` and `operation.series.extract_workbook` | Dispatch source-specific workbook interpretation and validation | The fiscal path identifies a reviewed sheet and its layout. Selecting one output does not promise a single-cell physical read. |
| C5 | Fiscal `records.decode`, `select` and `align` | Reconstruct observation semantics, restrict fiscal lines and periods, attach reviewed bindings | The domain selector accepts line codes, native metrics and bound IDs. Other families have different representations. |
| C6 | `ObservationQuery` and `command.observations.select` | Restrict a dataset by fields, metrics, subjects, periods and expected membership | Field names and equality values still depend on the input. A complete empty subset can satisfy an unconstrained coverage check. |
| C7 | `StatisticalTable` and harmonisation properties | Retain native values and add only required correspondences, including indicator, dimensions or aligned date | Different properties carry different evidence. One successful correspondence cannot qualify all downstream uses. |
| C8 | `calculate_flow`, `calculate_change`, `calculate_ratio` and authored calculation specifications | Apply calendar, arithmetic, semantic and operand checks | The registered fiscal change is an absolute change with a twelve-month calendar lag. Ordinary monthly percentage growth requires a separate valid method configuration. |
| C9 | `UniversePin`, `SliceQuery`, `slice`, `iter_slice` and `evidence` | Read a particular integrated result with a selected projection, scope, dates and conflict policy | A source row, contribution, admitted fact and derived value have different meanings. The compact fiscal matrix has a specific admission limit. |
| C10 | `collect_originals` and fiscal headline production | Stage verified source bytes, identify new or revised material and render national fiscal measures from records | Budget acquisition is an explicit family choice. Installation, economic interpretation, release approval and notification have separate outcomes. |

### 2.2 The identifiers already differ

The monthly federal balance resolves to the statistical ID `minfin.fedbud.annex3.monthly.balance`. The source series is `minfin.fedbud.annex3.monthly`. Its native row uses `budget.balance` and the physical role is `3`. The national presentation groups it under `minfin.fedbud.annex3.budget.balance` with the frequency supplied separately. An integrated model can assign another measure identifier.

Using the right string in the wrong field is enough to get zero rows. The compact fiscal selector recognises the statistical ID. The generic observation selector compares `metrics` with the row's native `metric`. A catalogue binding must translate the choice once. Concatenating name fragments or passing every possible alias to every reader would make the meaning dependent on implementation accidents.

### 2.3 What can already be run together

An offline request with the actual workbook bytes contained three goals. Two requested the November balance under the same statistical ID, one as records and one aligned. The third requested revenue. The bound plan contained one original input, one workbook extraction, two projections, one validation of the selected input and one alignment. All three goals succeeded. The aligned output was an `IntegratedDataset` with the same signed value and a balance binding. No originals, records or wiki members were retained, and no Universe SQLite file was created. The temporary data space could still maintain execution state.

A second run started from the detached CSV with the same resolved member choices. It opened the matrix once and shared the balance projection between two goals. A further alias trial used separate native and catalogue names for the balance and planned three projections from the same single decode. The records goals succeeded. The aligned goal failed with `source.qualified_use_required`. Direct fiscal decoding and the lower-level alignment helper could reconstruct the binding, but the bytes provided no qualified source use for that goal. The distinction matters for publication. A successful local reconstruction cannot stand in for the missing link to the original.

### 2.4 The remaining task

An economic question should survive a change of entrance. The evidence needed to answer it may differ. The missing common behaviour is resolution from one economic choice to the appropriate typed predicates, required controls, transformation inputs, expected result and publication conditions. Adding another fiscal extractor would leave every one of those issues open.

## 3. Which work belongs to the parser

### 3.1 Four alternatives tested against the same questions

| ID | Approach | Adding an already described indicator | Main advantage | Decisive limitation |
|---|---|---|---|---|
| P1 | Dedicated getter per number or notification | Add code, layout assumptions and tests per answer | Very little work for the first cell | Duplicates interpretation, misses changes and diverges across applications. A request for all indicators multiplies the problem. |
| P2 | Filter arbitrary CSV fields after download | Write a predicate per representation | Useful for manual inspection | Fiscal periods run across columns. A register may encode dimensions in headers. Strings cannot establish an economic definition. |
| P3 | Write every input to Universe before selecting | Reuse a single integrated reader | Strong reuse for repeatedly compared sources with approved mappings | Makes an early source question depend on the admission of the entire input, a repository and an edition policy. Some valid records lack such a route. |
| P4 | Resolve one typed question over the standard parser, native records or integrated evidence | Choose a member or scope and an optional method | Reuses the existing interpretation and can delay persistence | Requires explicit capability checks, common selection semantics and tests against each supported representation. |

**Prefer P4.** Use P3 when the question concerns the state of an integrated collection. A compact precomputed public selection can accelerate frequent queries under P4. Its contents should be reproducible by the same selection and calculation used interactively.

### 3.2 Source knowledge stays close to the source

| ID | Change requested | Place for the change |
|---|---|---|
| R1 | Select expenditure instead of balance from a known table | Saved member selection |
| R2 | Select all eligible lines of the current table | Scope and method in the same request |
| R3 | Correct a shifted header, new merged cells, row meanings or a unit note | Existing source layout, parser or binding, with a replay case |
| R4 | Interpret another category already represented by a reviewed field | Extend the domain catalogue if the member is absent. Reuse its parser. |
| R5 | Compare monthly flows, compute a share or derive a year-on-year change | Common calculation with typed inputs, method eligibility and declared dependencies |
| R6 | Decide which change is newsworthy, compose a headline or select an audience | Consumer or publisher policy outside the statistical core |
| R7 | Link an already known physical representation to the common selector | One reader for that representation and its typed column or row bindings |

A CSV decoder must still know which bytes represent a period, which cells encode a unit, which label is a heading and what an empty token can mean. Reusing the existing reviewed decoder is the desired form of specialisation. A source-specific function for “give me November's deficit for this notification” has no enduring responsibility.

A useful review test is to remove every named consumer from the requirement. Identifying a genuine federal budget measure, handling tax register dates and validating a matrix still have a purpose. Choosing the most interesting line for a particular news feed does not survive that test.

### 3.3 A question with no parser changes

A user first selects revenue, then revenue and expenditure, then every line. All requests can share the input, source interpretation and applicable controls. What changes is the declared member set. A caller requesting an approved method changes the dependency plan. Adding a chart changes the display. Adding an audience changes publication. Each should have one place to vary.

## 4. One point or a whole table

### 4.1 Make the result shape explicit

Use **one selection model and two cardinality contracts**. A scalar request expects one specified coordinate and one specified output. A set request expects a collection of named coordinates and outputs. A set containing a single row remains a set. An exact request with two distinct eligible answers remains ambiguous even if both values happen to be equal.

| ID | Request shape | Example | Enforced result |
|---|---|---|---|
| S1 | One member, one period, one output | Federal balance through November | One typed value or a specific reason |
| S2 | Several named members or outputs | Balance, monthly balance and spending growth | Labelled results, each with its own method, unit and status |
| S3 | Every member in an evidenced table scope | All month-on-month changes at the table's latest monthly period | One outcome per expected series and requested output, including unavailable and inapplicable cases |
| S4 | A bounded set of periods | Twenty-four months of an indicator, or a panel for charting | The same long-form result over a larger explicit set of periods |

The following minimal type sketch describes a common result. It is a design constraint for existing interfaces, with no requirement to persist any of the types.

```text
Members   = Exact(Member) | Named(NonEmptySet[Member]) | All(TableScope)
Time      = At(Period) | LatestIn(TableScope, Frequency) | Range(First, Last)
Output    = Reported | Calculate(Method, Inputs, Parameters)
Request   = One(Member, PointTime, Output) | Set(Members, Time, NonEmptySet[Output])
Outcome   = Value(Decimal, Unit, Scale, Origin, Evidence)
          | Unavailable(Reason, Evidence)
          | Ambiguous(CandidateKeys)
          | Ineligible(Reason, Evidence)
          | Failed(Reason)
Answer    = OneResult(Key, Outcome) | ResultSet(Header, Rows[Key, Outcome], Continuation)
```

Here `Member` carries a confirmed indicator and its typed dimensions. `PointTime` admits only a single resolved period. A key combines member, population, actual period and the named output, including any comparison basis. A point request with an unresolved time or member returns a resolution problem before evaluation. Set membership can use the native structural address for a blocked row, preserving an unresolved identity without merging it with other rows. A reason such as `prior_zero` belongs to the affected output. An invalid request or unreadable shared input is a failure of the request or input group. Multiple warnings can accompany one terminal outcome.

The application can expose just **One** and **Set**. S2 through S4 are forms of Set. A table, row of cards, chart or notification can consume the result without imposing its display shape on the calculation.

### 4.2 Author the short question, resolve the long one

The following notation illustrates a proposal. It is independent of the transport, carries no executable expressions and does not introduce a new file convention. The input supplied by the caller is bound separately to verified bytes, records or a snapshot.

```python
balance = one(
    member="minfin.fedbud.annex3.monthly.balance",
    period=table_latest("monthly"),
    output=reported()
)

changes = result_set(
    members=all_members(table="budget", scope="this_release"),
    period=table_latest("monthly"),
    outputs=[month_on_month(on="monthly_amount", unit="percent")]
)

answers = evaluate(bound_release, [balance, changes])
```

An analyst who wants a mixed set can instead name three outputs. Take the published balance, apply `period_flow` to the same member, and apply `percent_change` with one calendar month of lag to the period flows of expenditure. A method can be selected independently of the indicator whenever its declared input conditions hold. The input carries the source series and occurrence, so the exact table can be resolved without a repository search.

| ID | Decision in the request | Safe default or requirement |
|---|---|---|
| Q1 | Input scope | Exactly the installed release supplied by the event, or one explicitly pinned records collection or Universe edition. No implicit global search. |
| Q2 | Members | One resolved member, an explicit list, or all bound members in the named table and declared population. Carry dimensions, unit and reference requirements from their definitions. |
| Q3 | Time | Exact interval or date, bounded range, or a defined relative rule resolved once. The result always includes actual dates. |
| Q4 | Output | Reported observation by default for a direct read. Otherwise an allowed method with output type, operands, lag, calendar and adjustment policy. |
| Q5 | Cardinality | One or set, explicit before execution. The caller can require completeness for a downstream action. |
| Q6 | Evidence required | Reading a source, comparing harmonised observations, or citing an admitted fact. Keep the requested level even if a different route is faster. |

The binding step expands defaults and records the actual answers to Q1–Q6. A short authoring form prevents repetition. A fully resolved form prevents an update from silently changing the meaning. Two entry points may pass different capabilities to the same logical evaluator.

### 4.3 What “all indicators in the latest period” means

**First bind the table. Then choose one period. Then enumerate the series.** For the monthly federal matrix the tested closing period was November 2026. Preserve it for all rows, even when a row ends in October or several years earlier. The preceding period is October 2026 under the monthly calendar.

Use the reviewed period axis of the bound publication. An empty future template column, a forecast column or a planned total does not establish a new actual reporting period. If a valid released period has empty cells, retain it and report gaps. If a single closing period cannot be established, return an unresolved time scope. A mixed monthly and quarterly workbook needs a selected monthly table or separate groups. A regional register with one date per file requires a separately authorised prior capture.

| ID | Membership policy | Behaviour on a new release |
|---|---|---|
| M1 | Explicit set | Keep exactly the requested members. A withdrawn member has a reason. |
| M2 | All members in this table | Expand the reviewed table structure for the chosen edition, including valid rows with missing values. Report additions, omissions, unresolved headings and coverage. |
| M3 | Fixed cohort | Keep a previously resolved member list for comparable runs. Report newly available members separately. |
| M4 | Latest per series | Resolve dates separately and show them per row. This is a different query, useful for inventory and stale-data checks. |

For M2 the natural unit is a **series coordinate**, including all material dimensions and the applicable perimeter. One economic concept can correspond to hundreds of such series. A table-wide result must say whether it covers national totals, every territorial breakdown, every category, or a declared subset. Preserve totals and components as distinct members. Never add them together merely because they occur in one table.

Enumerate expected series from the edition's table definition, active bindings and observed structural members **before** filtering numeric cells. An inactive historical line can be labelled outside scope under the effective rules. An unexpected numeric row has an unresolved identity until reviewed. A missing row that the active definition requires is a gap. Do not invent all combinations of dimensional codes. Many combinations have no published meaning.

### 4.4 What a complete set contains

The minimal object is a shared header and a bounded collection of typed rows. A transport may put common values in the header or a dictionary. These are transient results. The compact source CSV can stay exactly as supplied.

| ID | Shared or row-level content | Required meaning |
|---|---|---|
| H1 | Header | Bound input, table, population, resolved period and baseline, method choices, member scope, evidence level and enumeration status |
| H2 | Coverage | Expected coordinates if known, evaluated count, usable count, reasons by count, outstanding pages and unresolved source members |
| H3 | Row key | Series or admitted measure, member dimensions, entity and perimeter, measured interval, output ID and comparison interval when relevant |
| H4 | Row payload | Typed value or explicit absence, unit, scale, result state, reported or derived origin, qualifications and evidence reference |
| H5 | Context for comparisons | Baseline and current quantities with their own units and dates, method and adjustment basis. Permit details to be fetched by stable reference. |
| H6 | Continuation | A cursor tied to the same selection, order, edition and method. A page may be partial even when the underlying evaluation is complete. |

Use a stable order such as reviewed table order followed by dimension keys and output ID. Give explicit projections for “all outcomes” and “values only”. The latter still exposes coverage and access to reasons. A page limit is a transport bound. It must never turn a truncated set into a successful request for all members.

**For closed membership** every expected (series, requested period, output) has exactly one terminal state. The sum of the disjoint state counts equals the expected count. Keep overlapping warnings in a separate field. A set can have complete enumeration, completed evaluation and only a few usable values. If membership itself is unknown, the header must say so. If stopped early, distinguish pending work from scientific unavailability.

### 4.5 The scalar as a special case

For a fixed member and method, the scalar should agree with the corresponding row of a set at the declared numerical precision, period, status, unit, evidence and method. The equality is between answers under identical scopes. A request with a different period policy or admission rule cannot be used to prove it.

This property gives a useful implementation test. Adding an unrelated indicator, changing pagination or sorting by title should leave the existing economic answers unchanged. Section 10 shows why comparing every raw decimal digit from two differently sized calculation batches can give a false revision signal.

## 5. How a query reaches its evidence

### 5.1 Plan backwards from the requested outputs

Build the plan in terms of economic questions before choosing a storage route.

| ID | Step | Example for the budget release |
|---|---|---|
| B1 | Bind the exact event input | Verify the installed workbook or the records linked to those bytes. Pin its table contract, relevant notes and release context. |
| B2 | Resolve member and time scope | Choose the federal monthly variant, its reviewed members and the actual November closing period. |
| B3 | Expand method requirements | For a November monthly comparison request October and November amounts. For cumulative inputs include September as the base of October, plus any earlier history required by the chosen method. |
| B4 | Expand scientific and parser controls | Include source headings, time basis, line labels, unit, perimeter, controls and applicable notes. For balance retain revenue and expenditure. |
| B5 | Group compatible inputs | Share ordinary acquisition, table interpretation, verification and reusable harmonisation across the outputs. |
| B6 | Choose the least costly sufficient route | Read pinned records with adequate evidence, otherwise use their bound original when permitted. Use an admitted edition for questions requiring integrated facts. |
| B7 | Check completeness and meaning | Validate the expected population, periods, controls, ambiguity, statuses, dimensions and allowed use before numerical evaluation. |
| B8 | Evaluate and reduce | Run compatible groups, verify each result, select the requested output periods, preserve reasons and return the agreed shape. |

Keep **input dependencies**, **control evidence** and **requested outputs** separate. A single requested number can need a large input set. A large result set can share one small evidence set. An output projection is cheap to express and can still be expensive to verify.

### 5.2 The three possible entrances

1. **Installed original.** Supply the actual material to the existing series operation. Decode and validate the reviewed table. Keep the resulting records in memory unless retention was independently requested. Use the existing readable stage only when the source needs it.
2. **Ready records.** Open them through their normal verified profile. Reuse typed observations when already available. If a standalone CSV only establishes local coordinates, make the limited provenance visible. Retrieve linked evidence when authorised and necessary.
3. **Pinned Universe edition.** Bind the integrated measure and population, read the necessary candidates and their evidence, and resolve outstanding predicates. A notification about a specific file must verify that the edition includes that file's contribution under the required scope.

A notification for a newly installed original must avoid selecting the previous edition's records simply because they are the latest available CSV. Test the actual source identity and issue relationship. Two files with the same name or identical numeric exports can have different qualifications.

### 5.3 Safe work sharing

Share physical reads for the same input bytes, parser settings, reviewed layout, access conditions and compatible coverage requirements. Reuse interpreted rows under the same evidence and revision rules. Share a calculation only when its input identities, measures, calendar, method, numerical policy and operative qualifications agree. A translated title can share the value. A different seasonal adjustment run cannot.

Where a reader supports early filtering, request the union of required members, dependencies and controls across compatible questions. A requested field can be projected early only if the reader can still detect missing or conflicting candidates and execute its checks. The fiscal reader may need the whole reviewed sheet. A source that supplies a verified column map may admit a much smaller read. Both approaches should have the same externally tested meaning.

The existing fiscal planner already separates a result field from its controls. Resolving the monthly balance with an applicability date of 30 November 2026 returned field `3`, controls `1` and `2`, parser requirements `line` and `period`, and checks `layout` and `balance`. Asking for an issue from that date produced `calendar_unavailable`. That is a useful safeguard for rolling publications. Bind the actual captured material and use the measurement date to interpret the series.

### 5.4 Restrict before computation, with proof

A safe optimisation test compares a full qualified read followed by selection with an early restricted read followed by the same checks. Require agreement on candidate multiplicity, rejected candidates that affect the answer, status, definitions, values, evidence and coverage. An optimisation that deletes a conflicting duplicate before selecting a scalar fails this test even when the displayed number is unchanged.

A targeted selection can reduce **outputs** immediately. It can reduce **input work** only where supported. For a table-wide query, group rows by compatible scientific treatment and read the shared release once. Avoid invoking the full planner for every cell. A long result can be streamed or paged from the fixed computation. If the reader can validate the table only at the end, withhold publication until those checks finish.

## 6. A shared selection over three kinds of data

### 6.1 What “Universe format in memory” can safely mean

Use the same economic definitions, types and applicable harmonisation rules on transient rows and persisted facts. A physical database or an extra directory is unnecessary for that operation. Keep the strength of the resulting claim explicit.

| ID | Level | What the answer supports | Example |
|---|---|---|---|
| L1 | Qualified source observation | A statement made by a specified source, in its actual units and reporting convention | The signed balance printed for January through November |
| L2 | Harmonised observation in memory | An explicit correspondence for the properties actually established, with a record of unresolved ones | A known measure, geography, interval, unit and scale usable by a named calculation |
| L3 | Admitted integrated fact | An answer under a selected edition's mapping, conflict, revision and admission policies | The balance series recognised in an approved multi-source edition |

A calculation can consume any permitted level. Its output remains derived and records the level and identities of its inputs. Persistence is independent. A saved CSV can remain L1. An in-memory L2 result can support a comparison. Fully harmonise and admit data before treating it as a Universe fact.

An optional transient integrated evaluation would be appropriate if a question requires reconciliation over several inputs without retention. It must apply the same defined scope, mappings, conflict checks and coverage tests as the corresponding integrated decision. A single aligned row alone cannot establish the absence of competing evidence elsewhere.

### 6.2 A common predicate can have several execution plans

Use a finite vocabulary of equality, membership, exact interval, interval containment, explicit overlap and bounded calendar comparisons. Validate each field against the resolved profile. The evaluator should be able to explain which constraints the reader applied and which it checked after reading.

| ID | Logical requirement | Native or aligned evidence | Universe evidence |
|---|---|---|---|
| T1 | Member | Resolve the indicator and dimensions to its role, metric or typed member | Bind a measure and the correct semantic qualifications |
| T2 | Population | Subject namespace, entity, breakdown and perimeter under their valid references | Mapped entity, perimeter and full dimensions, with evidence of the mapping |
| T3 | Interval | Resolve the native period ID, start, end, basis and frequency | Use bounded date filters, then require exact endpoints, basis and frequency where material |
| T4 | Origin | Source occurrence, observation status, input identity, qualifiers and controls | Choose facts or contributions, inspect supporting evidence and conflict status |
| T5 | Uniqueness | Count eligible candidates at the full requested coordinate before limiting output | Check complete pinned results, including later pages and unresolved alternatives |

For a native fiscal dataset, `period_id="2026-11"` is an index into a cumulative interval. The corresponding `period` is the pair `("2026-01-01", "2026-11-30")`. Setting a November-only containment window correctly excludes this cumulative record. Overlap can retrieve it along with other intervals. A November-only flow still requires a calculation.

In the integrated reader, a search from January through November admits both the January–October and January–November cumulative facts. Apply exact interval equality after bounded retrieval. If a physical reader cannot express a required predicate, retrieve a safe superset and verify the remainder. If the missing qualification cannot be recovered, report that limitation. Dropping a filter silently changes the question.

### 6.3 Translating existing profile types

A fiscal `SourceDataset` offers numeric rows and a mapping from metric to meaning. An aligned `IntegratedDataset` can add bindings. The FNS path returns a `StatisticalTable` with native rows and parallel additions such as `indicator`, `dimensions` and `aligned_date`. The Universe reader exposes facts, contributions and evidence. These forms need a common logical view, with a reader per genuinely distinct representation. They can retain their efficient physical layouts.

The view must carry both the source coordinate and the resolved statistical coordinate when they differ. For example, the fiscal row provides `value_basis`. The reviewed integration model can qualify `basis`. Copying names blindly can lose this distinction. Translate it through the reviewed mapping and reject conflicting values. Likewise, an unbound territorial reference is not a shared territory called “unknown”.

A bound member with a known value can still lack qualifications for a particular operation. In the compact matrix reader the tested `statistical.matrix` profile with the `compact_matrix` writer refused the Universe use with `records.profile_required`. Publishing a general integration reader for that profile requires a separate admission decision. Re-tagging an existing file would undermine the meaning of that check.

### 6.4 When one means one

An expectation of one is a statement about the **complete eligible set**. Zero matches return an absent or unresolved reason. One candidate must still pass unit, scale, definition, time, status and evidence checks. Multiple distinct candidates require a more specific selection or an authorised reconciliation. Equal amounts from two publications remain two contributions. They can support one integrated fact only when the selected model establishes equivalence.

A result limit of one cannot certify uniqueness. A permissive empty query can return a complete selection of zero rows. The caller needs an expected coordinate or explicit cardinality test. Likewise, verify requested member-period pairs directly. Finding every requested member somewhere and every requested period somewhere is insufficient to prove their intersection.

## 7. Calculations as selectable outputs

### 7.1 Let the method declare its needs

A method accepts a resolved observation set or a previous method's typed output. It declares its input kinds, time basis, comparisons, calendar, minimum evidence, result unit, permitted transformations and failure reasons. A selection can refer to an output by its method and inputs. It does not need a permanent new register entry for every combination of member, parameter and period.

| ID | Requested result | Evidence to retrieve | Result type or restriction |
|---|---|---|---|
| K1 | Reported amount | One qualified coordinate in its actual release | Native quantity with the published sign, unit and basis |
| K2 | Monthly flow from year-to-date observations | Consecutive cumulative endpoints or a confirmed first period, plus the history required by the implementation | Derived amount for one month |
| K3 | Month-on-month growth | Comparable monthly observations in t and t−1, often two outputs of K2 | Percent change with the reference month and denominator |
| K4 | Month-on-month index | Same pair as K3 | Index with prior month equal to 100. Keep its distinction from percent growth. |
| K5 | Absolute change in a balance | Signed amounts on compatible windows | Difference in currency units, with both signs preserved |
| K6 | Change in a quoted rate | Comparable rates in the same convention | Percentage points, or basis points by explicit conversion |
| K7 | Share of a total | Part and whole with an approved relationship, matching window, perimeter, definition and units | Percentage of the denominator, plus its identity |
| K8 | Year-on-year change | Previous year's comparable calendar period and matching accumulation basis | Percent or absolute change as requested |
| K9 | Growth after seasonal adjustment | Approved method, qualified history and both values from one consistent adjustment run | Separately identified adjusted result and run evidence |

Methods can produce multiple named outputs. Share operands across requests for monthly values, absolute moves and percentage changes. Apply a bound on the permitted methods, dependency depth and output cardinality. A consumer requesting all members for one calculation should not trigger every registered calculation or every pair of members.

### 7.2 Calendar arithmetic precedes the final filter

For monthly cumulative expenditure `C` and monthly amount `F` within one reporting year,

```text
F(t)       = C(t) − C(t−1)
growth(t)  = 100 × (F(t) / F(t−1) − 1)
index(t)   = 100 × F(t) / F(t−1)
```

For November the mathematical minimum for growth is September, October and November cumulative values. The actual cumulative-flow implementation tested here requires a continuous sequence starting at the first period of the reporting year. October and November alone produced `calculation.preceding_ytd_required`. January and November alone produced `calculation.ytd_period_gap`. The January–November sequence succeeded. A planner must distinguish the algebraic minimum from the verified input contract of the selected implementation.

At the calendar reset the first monthly flow equals the first year-to-date value when a January start is established. For January growth, December's own flow needs the previous year's evidence. Subtracting the previous December cumulative amount from January would cross a reset. February growth can use January directly as the prior amount. A gap requires an explicit unavailable result. The preceding non-empty observation can be several months old.

For a stock measured at a point in time, use the comparable snapshots directly. For a table already reporting single-month amounts, skip cumulative conversion. A quarterly cumulative closing figure cannot support a monthly change by itself. A rate moving from 10% to 11% rose **one percentage point**, **100 basis points** or **10% relative to its prior level**. These are three possible explicit outputs. No generic percent sign disambiguates them.

### 7.3 Why a calculation needs an applicability policy

The verified common change function supports percentage mode with a one-month calendar lag when configured in the local trial. With the same settings it also accepted cumulative values for October and November. The method returned +8.68% for those inputs and −5.31% for monthly spending. Requiring `measure_kind=flow` alone did not prevent that substitution. A named monthly growth operation has to require actual monthly windows as well as a monthly reporting cadence.

| ID | Input or condition | Observed arithmetic behaviour or problem | Proposed ordinary growth policy |
|---|---|---|---|
| G1 | 100 to 110 | +10% | Return +10%, or 110 only for a prior-period index |
| G2 | 100 to 0 | −100% | Accept a reported current zero |
| G3 | 0 to 10 or 0 to 0 | Undefined with `prior_zero` | Preserve both amounts, omit the percentage |
| G4 | −100 to +30 | Undefined with `sign_change` | Offer a separately requested absolute difference |
| G5 | −100 to −80 | −20% labelled comparable by the low-level operation | Exclude from ordinary positive-base growth. An explicit signed method needs its own interpretation. |
| G6 | +19.35 to +466.29 in a signed balance series | A numerical increase of about 2,309% is possible | Prefer the absolute move, +446.93 billion in this example. The signed nature of the series matters even when both observations are positive. |
| G7 | Prior amount small relative to declared reporting precision | A very large percentage may be arithmetically possible | Carry baseline, scale and precision. Mark unstable comparisons only under a defined numerical criterion. |
| G8 | Missing, suppressed, unresolved, inapplicable or conflicting input | A calculation can have no defensible numeric result | Preserve the actual reason. Never manufacture a zero, reused value or denominator. |

An ordinary percentage output can require a suitable positive-base quantity, prior value greater than zero and a nonnegative current value. The caller may explicitly choose another reviewed method. The method catalogue owns the scientific conditions. The reader decides whether an admissible result is interesting.

One attempted ratio of the two derived fiscal flow series was rejected by the current scientific ratio path with `qualification.methodology_identity_mismatch`. The test did not establish a general revenue-to-expenditure ratio. A permitted relationship must be declared and demonstrated before emitting it. A share also requires an actual part-to-whole relationship. Division of two available amounts is insufficient.

### 7.4 Batch calculation with failures confined to the affected outputs

1. Establish the eligible population and build one result slot per expected coordinate and method.
2. Resolve the common month and the preceding calendar month. Expand each method's operands, controls and applicable history.
3. Validate shared inputs first. A misidentified workbook can invalidate an entire group. Missing detail on one line has a narrower effect.
4. Partition by compatible method, basis, calendar, definition and evidence. Mark ineligible members and missing dependencies explicitly.
5. Run the existing calculation on each eligible group. Check the planned and returned coordinates for omissions and duplicates. Attach results to their original slots.
6. Reconcile all slots, page in a stable order and return coverage. When an unexpected group failure occurs, label the affected outputs as failed or retry a bounded subdivision using the identical method. Never reinterpret an exception as an economic absence.

The experiment in section 10 failed when all 517 year-to-date cells were passed unconditionally to the strict calculation. Eligibility checks followed by one grouped calculation produced a useful set. A uniform interface can preserve strict numerical checks and provide partial analytical coverage at the same time.

### 7.5 Returning several methods per indicator

For a panel with 47 requested series and three requested outputs, the expected shape has 141 logical slots when every method is requested for every series. Inapplicable combinations have explicit dispositions. More useful requests can define a method-specific cohort in advance, such as percentage changes for amounts and percentage-point changes for rates. Declare that choice in the header so the expected population is reproducible.

Keep a derived result available for another calculation through a typed reference. A user can request a series of monthly amounts and its percentage changes together. An intermediate monthly series need not be written to disk. A request to publish a reusable derived series separately introduces its own retention, lineage and revision requirements.

## 8. Publication events and corrections

### 8.1 Define the moment that triggers evaluation

A subscription pairs a release condition with a saved question. For the example the condition is successful installation of a new or revised monthly federal workbook. Evaluation can also be requested manually against already supplied records. Both entrances invoke the same statistical work.

| ID | Event or decision | What becomes known | Permitted action |
|---|---|---|---|
| E1 | Index entry changed | A possible new publication exists | Inspect the candidate, without inferring a number |
| E2 | Bytes staged and verified | A candidate file passed physical checks | Prepare work if useful. Keep it tied to those bytes. |
| E3 | Installation confirmed | The retained input has an occurrence identity, location and content digest | Emit the file event, resolve the saved selection and look for reusable records |
| E4 | Records and controls qualified | The available observations and restrictions are known | Compute the requested outputs and record unresolved members |
| E5 | Publication approved | A bounded answer is available to the intended audience | Make the answer accessible to the consumer |
| E6 | Notification attempted | Delivery now has a separate status | Retry or reconcile delivery against the same approved answer |

The originals collector reports new or revised material in staging and preserves the previous hash. It leaves installation to the host. A file-saved notice should follow installation. A delayed or failed calculation need not erase the file event. A successful file save alone cannot certify the economic result.

If records processing is separate, the host may wait for a matching completion or request in-memory processing of the bound workbook. Coordinate both paths so they can share the verified output. Never make a broad periodic scan of unrelated inputs necessary for a single-file event.

### 8.2 A revision can change an answer without changing the last cell

| ID | Observed or simulated change | Impact on the selected question |
|---|---|---|
| V1 | Same occurrence retried | Reuse the evaluation if the evidence and chosen method still match. Check delivery separately. |
| V2 | New bytes, same selected values and qualifications | Register the new source evidence. Suppress a repeated numerical claim under a changed-answer policy. |
| V3 | October cumulative expenditure increased by 100 billion in a controlled input | November cumulative expenditure stayed fixed. October's monthly amount increased, November's fell and November growth moved from −5.31% to −10.69%. |
| V4 | September cumulative expenditure increased by 100 billion | November's current monthly amount stayed fixed. The October base changed and November growth moved to −2.54%. |
| V5 | All three cumulative points shifted equally | Both monthly differences and growth stayed fixed. Link revised inputs without claiming a changed growth rate. |
| V6 | Preliminary marker changed with all figures held fixed | Reassess the publication wording and evidence. Numeric equality alone cannot resolve the release status. |
| V7 | Latest period advances | Open a new common reporting window and expand dependencies again. |
| V8 | New or withdrawn member in a dynamic set | Recompute membership and coverage. A newly eligible row can matter even if every previously selected number is unchanged. |
| V9 | Earlier input is unavailable or a control becomes untestable | Return a qualification change or gap. Keep the prior result as a dated historical answer only. |

Use the old and new **resolved questions** to decide what changed. The evidence includes operands, domain controls, relevant annotations, mapping decisions, expected members, method and cutoffs. If exact dependency coverage is unavailable, reevaluate the bounded table. An optimisation that follows only yesterday's winning indicator misses new candidates.

### 8.3 Reproducible updates without a new data layer

Keep question identity separate from evaluation identity. A relative request such as “latest month” persists while its actual dates change. A fixed evaluation binds input occurrence, approved source evidence, resolved periods, members, methods, precision and scope. Consumers can reopen the fixed result or update the question explicitly.

Keep notification identity separate again. A repeated event should not multiply the same publication for one destination. A lost delivery response should enter reconciliation. Avoid promising exactly-once delivery without evidence from the receiving side. A later evaluation that finishes first must not be overwritten by a delayed earlier result. Where source ordering cannot be established, retain both candidates for resolution.

No additional permanent layer is necessary for routine values. A host may retain the minimal evaluation reference or an approved answer if it needs later verification. A durable reference to an answer requires retained source evidence or an independently readable result. A pointer to expired in-memory state will not reopen yesterday's message.

## 9. What Tabularius receives

### 9.1 The statistical and editorial responsibilities

| ID | Participant | Responsibility |
|---|---|---|
| O1 | Stratbox | Identify the source, parse or reopen records, establish applicable meaning, select, calculate, check and explain the full requested result |
| O2 | Tabularium | Choose the material to retain and distribute, bind publication and source evidence, provide stable public access and enforce publication conditions |
| O3 | Tabularius | Request a point or set, compare the eligible results, decide which finding is interesting, compose a message and choose what supporting context to show |

A consumer might highlight a large movement, a surprising reversal, a particularly important total or a previously missing series. The statistical core can return levels, denominators, prior values, precision, coverage, provisional status, source links and explicit analytical methods. It has no need for a newsworthiness score, hidden shortlist or editorial threshold.

Requesting a set should be as ordinary as requesting a value. A notebook can operate on its rows, an application can present them as a table or chart, and an external analytical reader can choose one or several. Ranking happens after the consumer can inspect the agreed population. If access is paged, a claim about the full population requires all pertinent pages or an independently verified equivalent computation.

### 9.2 Example of a small machine-readable answer

This is illustrative JSON for the **narrow ordinary-growth policy** tested in section 10. Only three of the 47 outcome rows are shown. Short evidence labels and the continuation token are illustrative local references. An actual publication must resolve them under the selected release and audience. Decimal amounts are encoded as strings. Repeated context is carried once.

```json
{
  "scope": {
    "input": "capture-A",
    "series": "minfin.fedbud.annex3.monthly",
    "members": "all_reviewed_table_members",
    "anchor": "table_latest",
    "current": ["2026-11-01", "2026-11-30"],
    "previous": ["2026-10-01", "2026-10-31"],
    "method": "ordinary_monthly_flow_percent_change",
    "adjustment": "none_applied",
    "source_qualification": "preliminary",
    "amount_unit": "RUB",
    "amount_scale": "1000000000",
    "result_unit": "percent",
    "result_decimal_places": 6
  },
  "coverage": {
    "enumeration": "closed",
    "evaluated": 47,
    "expected": 47,
    "ok": 14,
    "no_current": 28,
    "signed_scope": 5
  },
  "rows": [
    {
      "member": "minfin.fedbud.annex3.monthly.revenue",
      "previous": "3537.374093368803",
      "current": "3797.589299322491",
      "value": "7.356169",
      "state": "ok",
      "origin": "derived",
      "evidence": "revenue-three-endpoints"
    },
    {
      "member": "minfin.fedbud.annex3.monthly.expenditure",
      "previous": "3518.019323768603",
      "current": "3331.302797838544",
      "value": "-5.307433",
      "state": "ok",
      "origin": "derived",
      "evidence": "expenditure-three-endpoints"
    },
    {
      "member": "minfin.fedbud.annex3.monthly.balance",
      "previous": "19.3547696001988",
      "current": "466.2865014839481",
      "value": null,
      "state": "signed_scope",
      "evidence": "balance-three-endpoints"
    }
  ],
  "next": "same-evaluation-page-2"
}
```

This excerpt uses an explicit order with the three headline members first. The binding for a series with additional dimensions would include its member dimensions and territorial identity. Each derived row must resolve to the original operands, relevant controls, exact intervals, procedure, precision and applicable notes. The reference for the expenditure row leads to three cumulative endpoints plus the method's wider checked history.

For a direct source reading, return the native coordinate, reported value, basis, source issue or capture and evidence reference. A direct balance of `-4721.1184670504517` and a missing percentage for the signed balance can coexist in the same response because their output IDs and meanings differ.

### 9.3 Keep the payload useful for selection

The reader needs to distinguish an actual zero from an undefined percentage and a small change from an unreliable comparison. Expose both current and reference levels for relative changes. Carry source titles or a resolvable dictionary, enough dimension labels to distinguish totals from components, and a concise reason for each non-value. Preserve applicable source notes separately from methodology attached to the calculation. A percentage chosen for a message should reopen the same row of the same evaluation.

A copy of the workbook is unnecessary in the notification. A bounded read-only result can be produced ahead of time, computed on demand or passed directly in the current process. The transport must preserve meaning and avoid leaking local file locations or internal diagnostics. When an answer was computed from an input that cannot be disclosed, allow only the approved result and permitted evidence.

## 10. Experimental evidence

### 10.1 Workbook and records parity

Local Python 3.12 runs used the Stratbox source tree verified against commit `9d8b1b4d5a46227ee515cd5e92c1bf4520562796`. The tested economic captures included all three federal budget frequencies and the monthly aggregate of regional budgets. Workbook and CSV hashes were checked against the paired source-to-table entries. The workbook runs used the standard extraction operation. Compact replay used the existing fiscal decoder. Each original extraction encoded to the archived CSV byte for byte, and each decoded CSV re-encoded to those same bytes.

| ID | Capture | Coordinates | Reported values | Missing in workbook, blank on CSV replay | Assessment |
|---|---|---:|---:|---:|---|
| X1 | Federal monthly | 8,977 | 7,986 | 990 | Complete |
| X2 | Federal quarterly | 2,961 | 2,647 | 314 | Complete |
| X3 | Federal annual | 1,020 | 852 | 93 | Partial |
| X4 | Regional budgets monthly | 6,303 | 5,461 | 842 | Complete |

The paired results agreed on the complete sets of metric and period keys and on value, interval or date, basis, frequency, unit, scale, perimeter, subject, period kind, measure kind and definition identity at every key. The status differences were exclusively `missing` becoming `blank`. The federal monthly workbook already had one blank. The annual workbook also contained 75 inapplicable observations. Exact CSV replay therefore establishes a narrower property than complete preservation of source evidence.

The monthly and quarterly releases both gave a federal balance of −5206.7597381345986 billion for January–September 2026. Other periods show why automatic substitution is unsafe. Comparing the three headline measures on common fiscal intervals found five monthly-versus-quarterly differences after rounding to tenths, two monthly-versus-annual differences and one quarterly-versus-annual difference. At the end of 2022 the three signed balances round to −3294.5, −3294.6 and −3295.0 billion respectively.

The annual matrix contained a 2022 balance control residual of −0.3927883969414 billion, inconsistent under the tested native and display checks. The 2025 displayed identity was exact, yet selecting that final year preserved the partial parent assessment. A policy that can isolate a local exception must state why it is irrelevant to a particular answer. The source remains partial until the underlying issue is resolved.

### 10.2 Why source annotations belong in release evidence

The tested November header contained two note markers. One indicates preliminary data. The other concerns the treatment of tax amounts credited under a unified tax account mechanism. The normalised CSV header is simply `2026-11`.

A local experiment removed only the preliminary marker from the November shared string in a copy of the workbook. The source bytes and retained header changed. The standard extraction still completed, the signed balance was identical and the compact CSV was byte-identical. This controlled edit demonstrates a possible loss of information. It does not assert that the publisher issued a correction or that absence of a marker proves finality.

For a preliminary or final claim, obtain the applicable annotation through the existing source interpretation and release evidence. If that meaning cannot be established from the records alone, reopen the linked evidence or return unknown. A CSV digest alone cannot detect this change. A second parser dedicated to a news feed would repeat precisely the source knowledge that belongs in the shared interpretation.

### 10.3 Exact selection and control failures

The local fiscal trials combined the goal planner, generic observation query, lower-level fiscal projection and deliberately modified small matrices. The generic query tested the monthly table with no independently declared expected member set.

| ID | Trial | Observed outcome | Consequence |
|---|---|---|---|
| X5 | Catalogue ID used as a native metric | Zero rows, assessment complete | Resolve the identifier first |
| X6 | `2026-11` compared to the default interval field | Zero rows, assessment complete | Bind the correct period representation |
| X7 | Native metric and explicit `period_id` | One row, assessment complete | Verify identity and expected cardinality |
| X8 | November-only containment, then overlap | Zero, then one in this capture | Overlap found a cumulative row. It did not turn the row into a monthly amount. |
| X9 | Change revenue by +2 billion and leave the balance fixed | Both controls inconsistent, assessment partial | Retain controls outside the output projection |
| X10 | Remove a mandatory control row, duplicate the balance or alter its label | Layout rejection | A fiscal getter returning the apparently valid cell would miss the problem |
| X11 | Blank or dash in the balance position | Complete structural assessment with a nonnumeric status | Per-cell eligibility must be checked |
| X12 | Blank or dash in the required revenue control | Complete structural assessment, balance still numeric, native control `not_testable` | Require positive evidence for a mandatory check |
| X13 | Revenue equals expenditure and reported balance is zero | Exact checks and a usable numeric zero | Preserve zero |

The first selector prototype accepted X12 because it tested structural completeness, value and identity. **That acceptance was wrong for a notification promising a checked balance.** Require the relevant control outcome explicitly, for example exact or compatible with declared rounding. An untestable check may still allow a narrowly labelled transcription if the policy permits it. The result must never imply that the check passed.

A small common equality and cardinality prototype passed 18 controlled cases, including conflicting values, duplicates, blank, dash, missing, zero, wrong issue, scale, perimeter and basis. In 120 orderings of a target and four distractors it returned the same amount. These checks cover identity and reduction only. The counterexample in X12 limits any stronger interpretation.

### 10.4 A full November budget set

The monthly fiscal table contained 47 reviewed series with 191 periods each. In the 2026 slice there were 517 input cells. Applying the strict flow operation indiscriminately to that slice stopped at `calculation.semantic_mismatch` with reason `qualification.numeric_status_required`.

A second run held the month fixed and partitioned on evidence. Nineteen series had all eleven reported values for 2026 through November. The common flow operation processed 209 inputs into 209 monthly flows. The change operation produced 190 consecutive comparisons, including 19 for November. The other 28 lines remained in the expected population.

| ID | State in the illustrative ordinary-growth set | Lines | Explanation |
|---|---|---:|---|
| W1 | Eligible ordinary growth | 14 | Thirteen revenue lines and total expenditure met the experiment's amount and sign policy |
| W2 | Signed group excluded from ordinary growth | 5 | Balance, non-oil balance and three financing lines had numerical comparisons but fell outside the tested ordinary-growth policy |
| W3 | No current quantity | 28 | Fourteen lines last had a reported value in October 2026 and fourteen in December 2021 |
| W4 | Total accounted for | 47 | Every requested series received a disposition |

The five exclusions are a **research policy**, independent of the existing arithmetic implementation. The low-level change call returned `comparable` for all 19 November pairs. A deliberately different approved method could return absolute changes for signed series. The test identified groups from the reviewed fiscal line families. A production method should obtain applicability from the catalogue and reviewed economic roles. Calling code must never need the line-number convention.

The scope of W1 is numerical eligibility under this experiment. Issuance still requires release evidence and approval. No scoring was used. The result gives Tabularius a set from which it may choose.

### 10.5 Two differently shaped register tables

A second trial used a December small-business register capture with 89 territories and seven members per territory and a legal-entity register with 10,767 observations. Source readers reconstructed native rows. The same prototype reduced candidates after the relevant indicators and dimensions were supplied.

| ID | Scope | Without member dimensions | With the reviewed dimensions |
|---|---|---|---|
| D1 | Small-business register | 623 rows collapsed to 89 ambiguous keys | 623 distinct source coordinates using entity class and size |
| D2 | Legal-entity register | 10,767 rows collapsed to 291 ambiguous keys | 10,767 distinct source coordinates using legal kind |

These are uniqueness results at the native scope. The small-business total uses explicit “all” members for both axes. Omitting both predicates would admit all seven categories in one territory. Total and wildcard are distinct requests.

For the 10 November and 10 December 2026 small-business captures, the existing selective alignment associated 1 December 2026 and 1 January 2027 respectively. Those are comparison coordinates. They cannot establish knowledge of a later release. The evidence dates remain the native observations.

A local panel check joined the two snapshots by resolved territory, level, perimeter, indicator, complete member dimensions, unit and scale. Where territory was unresolved, it preserved the native row identities solely to list the blocked positions. Treating every unresolved territory as the same null key had already caused a duplicate in the first attempt. The test respected the comparability flags before computing decimal percentage changes.

| ID | Monthly register comparison | Count |
|---|---|---:|
| D3 | Positive, negative and unchanged results | 240, 185 and 174 |
| D4 | Usable percentages | 599 |
| D5 | Prior value zero | 10 |
| D6 | Unresolved territorial correspondence, two territories with seven members each | 14 |
| D7 | Expected outcomes | 623 |

The 599 numeric results use a local comparison over the qualified pairs. This separate experiment did not invoke a deployed batch API. Splitting the ordered results at page sizes 1, 32, 89, 500 and 700 preserved all 623 keys exactly once. It tested in-memory partitioning, without transport retries or remote cursor validation.

### 10.6 Integrated reads and numerical stability

The compact fiscal reader refused the direct Universe use described in section 6. A separate local experiment took two decoded fiscal endpoints and expressed them in a controlled long-form input accepted by the integration engine. It supplied a test geography, measure, unit, scale, frequency and accumulation basis. It explicitly copied the fiscal basis to the integration qualifier. This fixture tests the semantics of the reader. The production reader still requires an authorised input profile.

| ID | Test | Result |
|---|---|---|
| U1 | October and November cumulative balances plus a second identical November contribution | Three contributions, two facts and no conflict |
| U2 | January–November limits followed by exact November closing date | Two November contributions supporting one November fact |
| U3 | November-only containment | Zero cumulative facts and zero contributions in the window |
| U4 | Add a synthetic conflicting November value | Four contributions, one remaining accepted fact, one conflict involving three contributions |
| U5 | Reject conflicts with a page size of one | Both contribution and fact reads raised `universe.slice_conflict`. Reopening the earlier pin still returned two facts. |

A separate scalar-versus-set check compared November growth for revenue, spending and the signed balance before ordinary-growth exclusions. All three agreed to six decimal places. All three differed at the far end of their raw decimals. The single-series results carried 130 significant digits and the grouped results 136. The calculation context takes its precision from the entire input batch. The largest observed absolute difference was below `5 × 10⁻¹²⁷` percentage points.

For deterministic revision tests, define a numerical comparison contract per output. A defensible choice is exact decimal operands and a specified result precision and rounding rule, independent of unrelated batch members. Use raw source precision where the question concerns literal source changes. Keep display rounding separate. Six decimals illustrate the comparison in this experiment only.

### 10.7 Revision and failure scope

A local differential check exercised 16 cases for one expenditure comparison. It covered a repeat, three independently revised endpoints, a change below display precision, missing current or prior observations, zero and negative bases, a genuine current zero, negative current amount, a common shift, an advanced window, an untestable control, changed qualification and restored availability. The rule classified all 16 as expected under the chosen policy. This is a deterministic calculation exercise. The delivery service, live publisher timing and recovery after an external acknowledgement were outside the trial.

## 11. How to reproduce the decisive checks

### 11.1 Prepare a bounded local replay

Use the tested Stratbox source in a Python environment, the reviewed monthly federal budget workbook and the paired compact matrix. The following SHA-256 digests distinguish the exact inputs of the November experiment from a later rolling release.

| ID | Input to verify | SHA-256 |
|---|---|---|
| I1 | Federal Annex 3.3 workbook | `1ad0807233c68c96107b8bcebcbd1d1834fb821e66892c203f64522dcefa6425` |
| I2 | Paired monthly federal matrix | `13d761bf3af3bb8a6a867e0efda07d0ca80dd9958a7f7e030e49208a65118825` |

For the workbook replay, give `operation.series.extract_any` the identified XLSX material and monthly target. Leave the publisher issue unspecified for this rolling input. Check the dataset and its assessment. Require 47 lines × 191 months. Encoding it through the fiscal records service should reproduce I2. The paired CSV has a local capture stamp, which the example uses to reopen the matrix.

The first Python block is an executed research example using the existing lower-level calculation functions. It assumes that I2 has already been checked and is available under the filename produced by the fiscal service in the working directory. It computes a number locally. No publication or source-use authorisation follows from the script.

```python
from pathlib import Path
from stratbox.domains.russia.minfin import records
from stratbox.domains.russia.minfin.calculations.budget.period_flows import BUDGET_PERIOD_FLOWS
from stratbox.shared.data.datasets.calculations import calculate_change, calculate_flow

target = "minfin.fedbud.annex3.monthly"
stamp = "2026-12-23"
data = Path(records.filename(target, stamp)).read_bytes()
parent = records.decode(target, data, issue=stamp)
assert parent.assessment.status == "complete"
months = tuple(f"2026-{n:02}" for n in range(1, 12))
expenses = records.select(parent, metrics=(target + ".expenditure",), periods=months)
flows = calculate_flow({"observations": expenses}, BUDGET_PERIOD_FLOWS.settings, {})["dataset"]
settings = dict(semantic_profile="scientific", mode="percent",
                required_measure_kind="flow", calendar_lag_months=1)
changed = calculate_change({"observations": flows}, settings, {})["dataset"]
row, = (r for r in changed.rows if r["period"] == ("2026-11-01", "2026-11-30"))
assert row["comparison_period"] == ("2026-10-01", "2026-10-31")
assert row["comparison_status"] == "comparable" and row["unit"] == "percent"
print(f'{row["value"]:.4f}%')
```

The observed result was `-5.3074%`. The settings exercise the common change implementation under an explicit monthly configuration. They do not register or alter a product method.

### 11.2 Reproduce the full-table trial

Continue in the same process. This experiment uses the fiscal metric as a key only because the verified input has one perimeter, one subject and one row per metric and period. The controlled classification of line groups 3 and 4 is specific to the trial. It stands in for reviewed method eligibility in section 7. A general selector uses the declared economic properties and full member dimensions.

```python
from collections import Counter, defaultdict

groups = defaultdict(dict)
for r in parent.rows:
    key = r["metric"]
    assert r["period_id"] not in groups[key]
    groups[key][r["period_id"]] = r

outcomes, eligible = {}, []
for key, series in groups.items():
    if series[months[-1]]["value_status"] != "reported":
        outcomes[key] = ("no_current", None)
    elif any(series[p]["value_status"] != "reported" for p in months):
        outcomes[key] = ("chain_gap", None)
    else:
        eligible.append(key)

subset = records.select(parent, metrics=tuple(eligible), periods=months)
monthly = calculate_flow({"observations": subset}, BUDGET_PERIOD_FLOWS.settings, {})["dataset"]
batch = calculate_change({"observations": monthly}, settings, {})["dataset"]
by_line = {r["source_code"]: r["metric"] for r in subset.rows}
for r in batch.rows:
    if r["period_end"] != "2026-11-30":
        continue
    line = r["source_code"]
    key = by_line[line]
    assert key not in outcomes
    if line.split(".")[0] in {"3", "4"}:
        outcomes[key] = ("signed_scope", None)
    elif r["comparison_status"] == "comparable" and r["baseline_value"] > 0 and r["value"] is not None and r["value"] >= -100:
        outcomes[key] = ("ok", r["value"])
    else:
        outcomes[key] = ("ineligible", None)

assert outcomes.keys() == groups.keys()
print(Counter(state for state, value in outcomes.values()))
```

The executed count was 28 without current values, 14 eligible results and five signed exclusions. This short replay assumes the tested complete period axis and at least one eligible member. A production evaluator also needs to handle an empty eligible set, inactive and absent members, qualification failures and missing controls. Return the fully accounted set even when it contains zero usable values.

### 11.3 Independent checks on the two entrances

1. Open a temporary offline data space. Create a request with the monthly target, supplied workbook bytes, the explicit local test stamp and `periods=("2026-11",)`. Use the same input identity on every goal.
2. Select the fully resolved balance ID for two goals with `result="records"` and `result="aligned"`. Select `budget.revenue` for a third records goal. Request no retention. Inspect the bound plan for shared extraction and check each goal's outcome before reading any output.
3. Repeat from a detached copy of I2 at the recognised records address. Restrict reads to records. Keep the same catalogue ID on both balance goals. Check the returned diagnostic on the aligned goal. Then change only that goal to the native balance metric. Both detached variants failed the same qualified-use check.
4. Repeat the generic selection with the exact native metric, explicit `period_id` and month. Compare it to use of the catalogue ID directly, then to containment of the full interval within November only. Assert exact cardinality independently of assessment status.
5. Introduce a blank required control, a duplicated line and an altered note in separate local copies. Verify the different effects on validation, qualification and what can be said publicly. Keep each variant separate from the original capture.

### 11.4 Limits of the evidence

The experiments establish behaviour for these reviewed representations and selected local operations. The FNS panel, common reduction, event comparisons, edited workbook and integrated fixture were bounded research exercises. They do not establish that all publisher profiles can use one existing command today. The broader design requires qualification for further formats, clocks, languages, fiscal calendars and source-specific missing-value conventions.

No full production ingestion, historical release reconstruction, public site integration, live notification, cross-process load test or remote pagination was exercised. The study makes no estimate of production latency. The counts apply to the stated captures and explicit policies.

## 12. Acceptance criteria and open decisions

### 12.1 A small coherent target

Make one typed selection usable from a notebook, an application, a release handler and a machine client. Bind a source or edition separately. Permit one or many members, a period rule and a bounded list of registered outputs. Reuse the current catalogue, planner, parser, records readers, harmonisation procedures and calculations. Add the common query interpretation and completeness checks at their shared boundary.

| ID | Acceptance case | Required result |
|---|---|---|
| A01 | Switch from balance to another covered line | Change the member binding without creating a parser, getter or notification handler |
| A02 | Ask for reported balance, monthly surplus and spending growth together | One compatible workbook interpretation, three labelled answers and separately inspectable dependencies |
| A03 | Query an existing verified record set | Use the records reader without automatic redownload, duplicate parsing or forced Universe storage |
| A04 | Ask for a stronger claim than the detached table permits | State the missing evidence and preserve usable lower-level results under their own labels |
| A05 | Read the same question from an integrated edition | Verify mapping, scope, qualification, projection and exact period. Compare the result at the promised evidence level. |
| A06 | Ask for every monthly change in the latest table period | Resolve one reporting month, return all expected outcomes and prevent stale rows from masquerading as current |
| A07 | Add an unrelated series or change page size | Preserve the selected member's answer at declared numerical precision, period and evidence |
| A08 | Encounter a zero base, unresolved mapping or unavailable input | Preserve the member and return a typed reason, with independent series still usable |
| A09 | Change an earlier endpoint while holding the final cumulative value fixed | Recalculate affected monthly rates and expose any revision |
| A10 | Change only the source note | Reassess qualifications even when the numeric CSV is unchanged |
| A11 | Retry a notice after a delivery failure | Reuse the bound answer or reconcile the attempt without reacquiring a new release |
| A12 | Change which result is interesting | Consumer policy changes without altering statistical selection or arithmetic |
| A13 | Ask for multiple calculations over the same cohort | Produce one outcome per requested combination, share compatible inputs and expose the method and baseline for every result |
| A14 | Request all values when no current member is eligible | Return the expected set with dispositions. Distinguish an empty population, unknown scope and zero usable values. |

### 12.2 Decisions that remain open

| ID | Decision | Recommended starting position | Evidence that could justify a different choice |
|---|---|---|---|
| D01 | Public API placement | One small selection facade over existing goal and observation abstractions | Extending an existing request directly is preferable if it expresses every tested case without implicit field-name rules |
| D02 | Default scope for a broad release request | All reviewed members of the bound table at one established period | A repeated analytical panel may instead require a fixed cohort or explicitly selected totals |
| D03 | Applicability of growth to signed amounts | Require an identified economic role and ordinary positive-base semantics. Offer a separate absolute method. | A reviewed domain method can explain another interpretation and define sign transitions |
| D04 | Partial parent with local controls passing | Preserve the restriction until dependence on the affected scope has been evaluated | A tested scope-local rule can allow explicitly bounded output |
| D05 | Precomputation | Compute at the event or on demand, retaining only what the publisher needs to reopen or distribute | Measured repeated cost, evidence lifetime or offline access may justify a materialised serving subset |
| D06 | Precision and notification materiality | Fix numerical equivalence by method and leave editorial materiality to the consumer | A particular publisher may define an authoritative display or revision precision |
| D07 | Source notes | Preserve relevant typed qualifications and references through the existing interpretation | A source with no structured note binding may need a reviewed interpretation extension before automatic issuance |

**The decisive test is a change of question.** A user should be able to move from “what is the deficit?” to “show all monthly changes in this release” by changing selection and method. The system should be able to explain every result, including why some members have none. The consumer remains free to decide which result to mention.

## 13. External references

| ID | Specific precedent | Limit of the analogy |
|---|---|---|
| E01 | The W3C [RDF Data Cube Vocabulary, integrity constraint IC-12](https://www.w3.org/TR/vocab-data-cube/) defines uniqueness for observations that share the complete dimension values within one dataset. This supports checking a full dimensional coordinate when reducing a set to one observation. | A release boundary, revision policy and the choice between contributions and reconciled facts still need explicit treatment in Strategy Box. |
| E02 | The SDMX Technical Working Group [REST data query reference](https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/095d5356c727cd5da554a78b678650dad4b8c388/doc/rest_cheat_sheet.pdf#page=1) distinguishes time-period bounds, update filtering, last observations and history. These controls illustrate why “updated since” and “most recent measurement” are separate questions. | A common closing period for a whole table, the economics of a percentage and editorial selection are additional application choices. |
