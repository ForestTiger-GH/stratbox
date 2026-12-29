# The Stratbox functional model and the cost of complexity

**RESE-007 · 29 December 2026 · Research · Statistical use, method selection, shared work, reproducible releases**

**Recommendation for review.** Keep one set of rules for what a result means and what it permits. Let the caller bind a method, delegate the choice of a route to a stated result, or require an approved procedure. A typed calculation over two supplied observations should need only its inputs, rule and checks. Add route selection when there is a real choice, persistence when a future reader needs evidence, and a release decision when someone assumes responsibility for a product. These are proposed obligations. This study changes no behavior.

**Observed locally at `ba7a6cb61e414ef0af582e3748e113497bcb5bf5` on `main`.** Three checks exposed different limits of a successful calculation. A June 29 total became a full second quarter, a change of population written only in a note escaped comparison, and two datasets with unknown coverage produced a complete request summary. Conversely, three worksheet requests could safely share one read under matching conditions. The experiments use controlled fixtures, including an artificial investment series and a separate four-workbook product. They establish neither a live-source result nor end-to-end support for adding that series to the product.

## Contents

1. **Where the choice belongs.** Compare four ways to answer the same instruction and measure a small call.
2. **The minimum distinctions.** Follow a request to its reader and remove one distinction at a time.
3. **Positions and methods.** Separate the meaning of a table from its form, location and permitted transitions.
4. **From a published total to a quarterly result.** Predict each investment case and locate the first disagreements in execution.
5. **What has to survive a handover.** Test removal of evidence with a second process.
6. **Independent goals and shared work.** Measure savings, cancellation, damaged input and offline reuse.
7. **Reusing a calculated series.** Compare three density routes and put their outputs into a second model.
8. **Choosing history before calculating.** Separate a historical forecast, a restatement and an exact replay.
9. **What counts as a complete product.** Compare three definitions of membership against actual workbook cells.
10. **Publication, delivery and recovery.** Distinguish a written set, an accepted release and an acknowledged transfer.
11. **Obligations by task and removable complexity.** Specify the minimum evidence, the cost of an omission and the decisions still open.
12. **Local verification.** Reproduce the central probes and account for the selected test outcomes.
13. **Findings for review.** Separate scientific rules, observed behavior and product choices.
14. **External sources.** Locate the precise public concepts used in the argument.

## 1. Where the choice belongs

### 1.1. Three instructions with different correct answers

A reader wants investment in the second quarter. The two offered totals are 100 for January through March and 260 for January through June, both in thousands of rubles. The intended answer is 160 **if** the first three months in the second total contribute exactly the comparable 100. Hold the observations, requested precision and checks constant. Vary only the instruction.

| Code | Instruction | Permitted freedom | A result of 160 can still be wrong when… |
|---|---|---|---|
| M | Apply a named difference method with a specified qualification profile to these inputs | Choose physical execution within those semantics | A cached estimate replaces the requested computation, or a default weakens the profile |
| O | Give a comparable Q2 value on a specified basis | Reopen a proved equivalent quarter, use a qualified discrete observation or compute it, within the allowed sources and effects | An older population, an unknown issue or a rounded intermediate is silently substituted |
| P | Run an approved review procedure for a candidate release | Optimize only where the procedure permits equivalent evidence and order | A previous successful calculation bypasses a required check or a fresh decision |

An approved procedure may delegate one of its steps to O or require M. Explicitly deciding the allowed substitutions is the important extra information. A scenario name alone says nothing about approval. If M requires a *fresh execution*, even a byte-identical result from the correct method is insufficient. If it requires only the method of derivation, verified reuse may be acceptable. A person looking at the source total need not choose between any of these routes.

### 1.2. Four candidate models under equal obligations

| Code | Candidate | How it handles M, O and P | Price at the first new requirement | When to choose it |
|---|---|---|---|---|
| S | Prescribed procedures everywhere | Encode M as one step, P as a full sequence and each O choice as a branch or another procedure | Adding offline reuse and mixed retention to three outputs spreads policy across procedures unless they delegate selection | A small stable set of mandatory products with no caller discretion |
| G | Search for every result | Encode M as a hard constraint and P as ordered mandatory evidence in the search state | Even supplied operands need an authority for equivalence. Leaving out a constraint silently enlarges the answer set | Many interchangeable sources with proved equivalence and genuinely variable costs, if exact instructions can be represented losslessly |
| H | Direct binding and delegated outcomes under the same checks, including callable procedures | M binds the method, O opens only the permitted choices, P binds its obligations and explicitly delegates any free steps | Must reconcile several entry points at the first consumer, including summaries and evidence. Sections 4 and 8 expose the cost of missing that reconciliation | Recommended for the mixture actually exercised here |
| F | Typed functions and explicit composition by the caller | M is a function, P is a function of functions. O is either a caller decision or a small prescribed fallback | The second independent client must duplicate selection, sharing and recovery unless the library supplies them | Best sufficient implementation for one deterministic calculation with known inputs and no delegated choice |

For the simple case, H should reduce to F. If a team fully fixes all inputs and procedures, O may disappear from its user surface. If a finite collection of functions can pass the independence, substitution and recovery tests below **without** duplicating policy, retain that simpler implementation. Conversely, an optimizer that reproduces every bound method and mandatory check while reducing measured work on the same fixtures would strengthen G. No universal planner follows from the existence of multiple data positions.

### 1.3. Can the engine distinguish cheaper from incompatible?

In `actions/preparation/solver.py` the choice vocabulary separates facts, rejection, work and limits. Binding ranks by priority, then the combined cost of distinct work keys (effects, requests, size, decodes and writes in that order), then steps. At the best priority it also checks whether the alternatives agree on declared facts. A controlled call gives both alternatives equal priority and supplies the facts explicitly. Run `solve("q", {"q": (direct, reopen)}, limits=Limits())`. Use `Choice("direct", facts=(("basis","A"),), work=(Work("derive", decodes=2),))` and the parallel choice `"reopen"` with work `Work("read", decodes=1)` and the same fact. Change one item at a time.

| Code | Change | Observed status and joins | Consequence |
|---|---|---|---|
| SV1 | None | `ready`, 4, reopen | Work can break a tie among matching claims |
| SV2 | Give reopen basis B | `conflict`, 4 | A cheaper path cannot settle a disagreement between claims |
| SV3 | Restore A and set `rejection="policy_blocked"` on reopen | `ready`, 3, direct | A binding requirement removes an option before cost can help |
| SV4 | Restore both choices, use `Limits(alternatives=1)` | `budget_exhausted`, 0 | Search failed to decide. No absence of data was proved |

This is a test of discrimination given a fact, with synthetic costs. It cannot show that every caller supplies the population, history or precision fact that matters. In particular SV2 cannot protect the caller against an unclassified footnote. An equivalent route needs a positive account of the basis for the **requested use**.

### 1.4. What a small call costs today

Using the two rows in section 12.1, construct the input once, open one client and one empty offline space outside the timer, warm each path once, then rotate the six paths by one place over six rounds. Time with `perf_counter_ns` through last value and assessment access, including closing the individual result context. Require 160 and `complete`. The numbers are milliseconds on a shared Linux worker, with six timed observations per path.

| Code | Call for one result | Median | Range | Dataset identity prefix |
|---|---|---:|---:|---|
| T1 | `calculate_flow(args, {}, {})["dataset"]` | 2.30 | 1.49–4.10 | `0ea025262a` |
| T2 | Same internal function, scientific profile | 1.80 | 1.00–2.78 | `3a5514408f` |
| T3 | `StrategyBox.invoke`, command | 49.47 | 43.11–77.44 | `1af79e7f5d` |
| T4 | Same client, operation | 73.28 | 51.69–156.18 | `1af79e7f5d` |
| T5 | Same client, preparation scenario | 85.17 | 83.19–158.04 | `1af79e7f5d` |
| T6 | `DataSpace.run`, one named operation goal | 156.10 | 117.51–316.23 | `1af79e7f5d` |

Here `args={"observations":data(a,b)}`. T3–T5 use the calls in section 4.4. T6 retains only the operation goal from section 12.1 in the request, with no storage requested. The direct function omits public binding and result management. Even T1 and T3 have different output identities. T3–T6 returned the same dataset identity, with different control over work and lifetime. The offline store listed zero retained entries afterwards. The small sample supports keeping a low-overhead path available. It cannot price a specific layer, prove that stricter checks save time, predict a large workbook or justify bypassing validation. No timing advantage compensates for accepting a different quarter.


## 2. The minimum distinctions from instruction to reader

### 2.1. Which distinctions must survive simplification?

The minimum public conversation has three parts. What is required, on what evidence and under what limits? What was obtained and for which uses is it supported? What changed outside the computation? The following terms refine those questions only where removing a distinction changes an action.

| Code | Term and responsibility | Pair that becomes indistinguishable if removed | Visibility proposed |
|---|---|---|---|
| CT | Client task, a convenient bundle of intent and defaults | Open the last accepted workbook vs commission a new one from the same screen. Only the latter may start work | Task label may stay local. Expose its effective intent |
| GL | Goal, one independently accountable obligation with selected outputs | Debt succeeds while arrears fail vs both fail. The first still supplies debt | Public when outcomes may diverge |
| RQ | Request, one or more keyed goals plus dependencies and common limits | Two independent goals may retain separately vs a single request forbids retention for both. The conflict belongs before work | One goal can imply a request |
| CM | Command, executable leaf with concrete inputs, outputs and effects | Execute a decoder vs choose among decoders. Only the former is already bound to that leaf | Internal unless exact invocation is requested |
| OP | Operation, a reusable transformation with a purpose and a method contract | Decode a workbook vs deliver a checked worksheet with evidence. Completing the decoder discharges only part of the second obligation | Public when the method matters |
| SC | Scenario, a task procedure coordinating operations and their checks | Produce Q2 alone vs run preparation with additional required checks. A saved number satisfies only the former on its own | Selectable when procedure or approvals matter |
| CA | Cascade, coordination of dependent procedures with a joint outcome | The macro workbook is ready vs the coordinated four-member set is ready. Only the latter can replace the set | Expose set obligations. Nesting may be internal |
| PL | Plan, proposed bindings, choices, constraints and effects on an observed inventory | An old plan selected an available input vs a new inventory withdrew it. Revalidate before spending authority | Internal for a pure call, inspectable for significant choices or effects |
| AT | Attempt, one execution of a bound instruction with its own progress and possible writes | No dispatch vs dispatch with a lost reply. Only the second requires checking the destination first | Durable when restart or uncertainty matters |
| RS | Result, scoped accepted outputs, evidence, restrictions and remaining gaps | Verified share table with one unavailable cell vs a complete share table. Only one satisfies all requested coordinates | Always accessible in proportion to the claim |
| EF | External effect, an observable change under a separate authority | Bytes produced in memory vs bytes already installed despite a timeout. Repeatability differs | Explicit before and after the action |
| RL | Release, a decision about a specific coherent product for a use and audience | Identical workbook bytes awaiting review vs approved for replacement. Only the latter can become current | Public to the decision maker and recipient |

Each row identifies a **distinction** that can survive inside a shared implementation. Several distinctions can use the same stored object, service or public class. A composite with one child and no additional promise can collapse into that child for execution. A named command and an operation may even produce identical datasets (T3 and T4). The ability to bind the leaf, substitute an implementation within a contract, or insist on a procedure must survive that collapse.

### 2.2. What currently carries those distinctions

**Declarations.** Paths below are relative to `src/stratbox/` unless marked as tests. In `actions/model/definitions.py` the shared action description carries ports, implementation or composition and policy. Catalog validation and compilation in `actions/catalog/validation.py` and `actions/preparation/compilation.py` limit command leaves, operations over commands or operations, scenarios over operations or scenarios, and cascades over scenarios. Counting `catalog_snapshot().actions.list()` by kind yielded 108 commands, 66 operations, 9 scenarios and 3 cascades. The operations span 13 functions. These are counts of definitions, with no inference about the number of tasks users need to learn.

**Sufficiency.** In `actions/model/fulfillment.py` a `FulfillmentRule` compares a named witness port with an independent expectation at a phase. Reporting and controlling ports are separate choices. Among the definitions counted, only `command.coverage.observe`, `scenario.regional_mart.pilot` and `scenario.kep2.render` declared nonempty `fulfillment` tuples (3, 1 and 1 rules). Other paths do have domain and product checks. Inferring a universal product guarantee from the existence of this type would be incorrect.

**Binding.** The following sequence identifies where a promise can first change. It also indicates which objects may remain invisible on a successful one-value read.

| Code | Entry or boundary | Behavior at the studied commit | What to verify before relying on it |
|---|---|---|---|
| B1 | `sdk/client.py`, `StrategyBox.invoke` | Submits an action and returns its execution result. Preparation binds catalog information and settings | Inspect effective settings, inputs and selected implementation if exactness is required. T1 and T3 even differ in `derivation_settings_identity` and derived definition and methodology identities |
| B2 | `actions/preparation/goals.py`, `Goal` and `Request` | An action or a result is mandatory and exclusive. Ordered goals can refer to named ports through `Ref`. Request defaults are materialized into goals, limits and retention conflicts checked, dependencies ordered | A reused normalized goal can carry yesterday's wider read policy. A time supplied as `known_at` requires a time zone. Its presence alone proves no domain publication test |
| B3 | `sdk/space/api.py` and `sdk/space/planning/named.py` | Preparation dispatches tasks and named intent. `actions/preparation/selection.py` closes supported alternatives. Special builds and universe access also have their own entry points | Demand for an unavailable route must remain unresolved. Matrix permission alone cannot bind a method |
| B4 | Planning, preflight and lowering | Choice and sharing consider available work. Lowering constructs steps and consumers including writes. A reviewed inventory witness is checked for execution | Bind the accepted plan to relevant assumptions. A changed input can invalidate review even when the displayed plan looks the same |
| B5 | `sdk/space/execution/named.py` | Execution records failed steps, dependencies and withdrawals. Completion aggregates goal rows | Preserve the first cause, the affected goals, reusable independent outputs and uncertain effects |
| B6 | `sdk/space/results/leases.py` | `goal_row` records accepted port identities. `GoalResult.output` checks identity and access lifetime. `uses` can outlive the value | A surviving proof that an output was used does not reconstruct the output. Compare the summary with the dataset while it is accessible |

The current result vocabulary includes `originals`, `readables`, `records`, `aligned`, `standardised` and `wiki`. The aligned and standardised views express qualification of observations without adding storage positions. A request can contain explicit actions only where authority is bound. For example, the investment operation and preparation scenario ran as explicit goals. Attempting to use `operation.timeseries.aggregate` or `cascade.marts.build` the same way hit `goals.explicit_action_requires_bound_authority` in the tested setup. A synthetic investment target returned `catalog.target_unknown`. The distinction between an available direct method and an available delegated result is observable.

### 2.3. Which facts a successful return can establish

1. **Observation.** A statement about a measure at a defined grain, with subject, perimeter, time, unit and scale, value or explicit value state, and a trace to its source assertion. A local quote may use the issue already in hand. A claim about historical availability additionally needs dated evidence. Dimensions that identify observations and attributes that qualify them are distinct in the Data Cube model [S1].
2. **Computation.** A declared rule applied to identified operands with applicable definitions, intervals, references, conversions, numerical policy and checks. Each result inherits its parents and any material limitations. A calculation can add a justified fact, detect an incompatibility or leave a question unresolved. The provenance distinction between an entity, an activity and the agent responsible for it supports this separation [S2].
3. **Release.** An identified candidate, its expected membership and observation boundary, findings, allowed use, accountable decision, and where applicable its relationship to an earlier release. A separate delivery record binds destination and exact members. An acknowledgement is necessary to claim confirmed receipt at the agreed boundary. It is unnecessary merely to calculate or approve.

These are escalating claims. A reader may answer “what did the page say?” after a calculation fails. A failed transfer can leave a valid approved release. Treating every outcome as a single boolean destroys both capabilities.


## 3. Positions govern meaning. Methods govern what can run

### 3.1. Six independent questions about the same bytes

| Code | Axis | Question and examples | Invalid inference if omitted |
|---|---|---|---|
| FN | Function | Did the step extract, validate, harmonise, calculate, integrate, render or deliver? | Saving a table qualifies it for comparison |
| PS | Logical position | Is the object external (E), original (O), readable (T), records (R), integrated (U) or a product (W)? | Every intermediate must pass through every directory |
| FM | Representation | Which schema, precision, encoding and format describe this instance? | A CSV extension proves statistical grain |
| OR | Output role | Is the port primary, intermediate, supporting, evidence or diagnostic for this use? | A count of rejected rows is another economic observation |
| LT | Lifetime | Is the value leased for a call, retained for reuse, or frozen with a release? | A surviving reference means its referent can still be opened |
| TR | Transfer | Was it passed by value, reopened by exact reference, copied as a bundle or written to a destination? | Export grants approval or changes the origin of a fact |

The output roles are a proposed vocabulary for reasoning across calls. No universal enforcement of those five labels is assumed. The distinction between intermediate and supporting matters when a reusable table feeds two results while a dictionary exists only to interpret one. Evidence explains why a check passed. A diagnostic can explain failure even when no primary result exists.

| Code | Object offered to the next reader | What can be claimed | What the reader must still check |
|---|---|---|---|
| X1 | Qualified debt table in memory | Its assessed debt cells may be used within scope during access | Period, use and continued access, including any restrictions |
| X2 | The same table encoded and reopened with its evidence on disk | Same statistical use if grain, values, evidence and meaning survive | Read-back equality, authenticity as required, permission and fitness for the new use |
| X3 | A CSV of decoder row numbers and errors | Diagnostic counts and trace to input locations | No metric, populations or statistical values follow from the file shape |
| X4 | A statistical CSV plus schema, issue, units, row states and trace | Reconstruct the stated observations after checking the binding | Whether a reference, a history or a derivation is needed for the proposed comparison |
| X5 | A CSV exported from a snapshot for display | Reproduce that projection at the recorded precision | Any lost precision, parent links or snapshot selection before downstream computation |

### 3.2. A permitted edge is only the first test

The 36 ordered pairs in `shared/data/space/positions.py` partition as follows. T denotes `readables` to distinguish it from R. Pair letters give input then output.

| Code | Relation | Pairs | Interpretation |
|---|---|---|---|
| P1 | Direct | EO ET ER OO OT OR TT TR RR RU RW UU UW WW | One declared method may perform this change if it exists and the input qualifies |
| P2 | Composed | EU EW OU OW TU TW | Account for intervening interpretation or integration even when nothing is saved between steps |
| P3 | Discovery | EE | Describe what is available externally |
| P4 | Delivery | OE TE RE UE WE | Crossing a destination boundary adds an effect |
| P5 | Forbidden | TO RO RT UO UT UR WO WT WR WU | Keep source evidence distinct from a later interpretation or rendering |

At this commit, count `catalog_snapshot().transitions.find(input_role=left, output_role=right)` using `Position` members. Count again with `availability="applicable"`. The second count expands entries by applicability. It does not count distinct algorithms or successful executions.

| Code | Pair | Entries / expanded | What can be located this way |
|---|---|---:|---|
| I1 | OT | 1 / 138 | `operation.publication.transcribe` |
| I2 | TT | 2 / 276 | `operation.readables.open` and `operation.readables.retain` |
| I3 | TR | 0 / 0 | No registered interpreter on this edge |
| I4 | OR | 9 / 216 | Workbook and other direct extraction routes |
| I5 | RR | 11 / 1,095 | Includes calculation, alignment, validation, history and retention |
| I6 | UW | 0 / 0 | A separate snapshot projection is reachable through the SDK in section 7 |
| I7 | UR | 0 / 0 | The matrix also forbids this direct edge |

A synthetic `Transition("probe", (Need("first","value",Position.READABLES),), (Produces("last","value",Position.RECORDS),))` constructs successfully. That construction validates a possibility. It creates no parser. To advertise TR require an anchored input with accepted interpretation, a domain method mapping cells to observations and their evidence, and a tested public binding ending in a usable table. A shortcut OR should remain available when a structured original already suffices.

### 3.3. Reading a reviewed rendition is itself a separate test

Use `tests.integration.space.test_anchored_readables` with `LocalFixture()` as the transcription provider. In an empty offline space call `transcribe(TARGET, "2026-04-01", profile=PROFILE, material=form_archive(), filename="101-20260401.zip")`. Bind review to `publication.identity.sha256`, reviewer `fixture` and decision `accepted`. Keep publication, claim and review fixed.

1. `open_rendition` accepted the review. Unbound `command.readables.open` and `operation.readables.open` both succeeded through `StrategyBox.invoke`.
2. With `target=TARGET` (`cbr.reporting_forms.f101`), the command failed with `parameter.unknown`. The operation also reported missing coherent outputs. Binding adds `source_id` where the command's parameter schema admits `use`. Normalizing the extra parameter in isolation reproduced the first error. This is a more specific explanation than a missing file or failed transcription.
3. `space.build` with the same target, issue, publication, claim and review, `output="readables"` and `retain=("readables",)` failed with missing coherent outputs, zero retained entries and no accepted group. The higher-level report alone does not establish every intervening cause. A second experiment isolated the binding.

**Diagnostic intervention.** In a separate process wrap `bind_command` at binding, compilation and verification. For `command.readables.open` only, when the bound parameters include `source_id` outside the parameter contracts, return a dataclass copy omitting that one parameter while retaining the target and all input checks. Call the two failing fixture tests independently on fresh roots. Both reached their later assertions and passed, including reopening without the provider. This supports a common cause for these two fixtures. It does not settle whether the target should be represented solely by binding or explicitly contracted as a parameter. A production decision must also retain foreign-source rejection.

A reviewed rendition may establish that the text corresponds to a source. The financial meaning of a column, the meaning of a blank and the perimeter of a footnote still need a separate decision. Adding a parser cannot by itself repair the managed opening failure.

### 3.4. Recommendation for calculated records

1. **Keep source assertions immutable in role.** Rewriting an exported integrated row as if it were the original publisher's row would erase revisions, integration choices and possible transformations. Reject that use.
2. **Admit derived records with a distinct identity and grain.** An RR calculation may consume qualified observations and produce a series containing the rule, order of parents, input selections, reference editions, numerical precision and restrictions. It may read those parents via an integrated snapshot. Name the snapshot and the actual observations it selects. A calculation that requires integrated-only facts should be described as a derivation over that snapshot with a declared projection. At present this requires reconciling the special build with the generic matrix.
3. **Keep projection separate.** A faithful U slice retains its snapshot and nature as a view. Distribution can be UE and a rendered view UW. A CSV export does not license a UR inversion. If a standalone statistical projection from U becomes a first-class requirement, specify an explicit typed derived output, preserve lineage and test the generic and SDK paths together before adding a rule. A blanket permission for UR would also admit the counterfeit source in item 1.
4. **Use U on demand.** Select it for integrated identity, shared revisions, immutable multi-source selection or repeated use of those capabilities. Direct R inputs with equivalent checks suffice for one calculation. A product can require a frozen selection without mandating one database technology.


## 4. G — what justifies turning a published half-year into Q2?

### 4.1. Make four predictions before executing

In this synthetic series, a source reports investment accumulated from January 1. Its unit is RUB. A stored amount of 100 at scale 1,000 means 100,000 RUB. Assume the author has classified the phenomenon as an additive flow over time, the periods are calendar quarters and the two observations refer to the same measurement basis unless a variation says otherwise. These assumptions define the fixture. A live publication would require evidence for each.

| Code | First demand | Newly necessary | Work that can be skipped | If the note changes the firms covered |
|---|---|---|---|---|
| G1 | Show the published H1 | Resolve the intended issue or identify the supplied observation, title, source anchor, interval, unit, value state, population and relevant note | No Q1 lookup, subtraction, history search for a supplied issue, retention or product | Show 260 for the stated H1 population, or show the literal with a scope warning if the note is unresolved |
| G2 | Calculate one Q2 | Identify Q1 and H1 together, check exact adjacent ends and common start, additivity, definition, method, population, reference compatibility, scale and revision consistency. Bind the rule | No mandatory database, named planner, workbook or durable execution history | Show both source totals with their scopes. Withhold a comparable quarter until a bridge or compatible pair exists |
| G3 | Give a series another calculation can reuse | Give coordinates stable meanings, retain or resolve exact parents, conversion and rule, precision, coverage, revisions and breaks. Define update and retention policy | No compulsory rendering, public approval or transmission | Preserve both native totals. Mark a break and the unsupported quarter. Unaffected segments remain usable |
| G4 | Issue a product to another person | Freeze the selected inputs and checks or immutable references to them, expected coverage, product members, method and rendering, decision and recipient scope. Require transfer evidence if delivery was promised | No new extraction when the frozen basis is available. No resend on an ambiguous reply before reconciliation | Required Q2 blocks an unqualified complete release. An explicitly authorized limited product may show the two totals and the gap |

**Timing of the obligations.** Identification of the actual input starts at G1. The computation first needs two fixed operands and a formula at G2. Evidence must survive the session by G3 if reuse is promised across sessions. Approval first arises at G4 in this sequence. A request for “what was known on date D” moves history selection to the **first** step even for G1. A supplied pair may suffice at G2 without a historical archive when the claim is explicitly conditional on that pair. An exact replay requires retained choices even for a single number.

### 4.2. The arithmetic and the missing variable

Let H(B) be the H1 total over population B. Let Q1(A) be the published first quarter over A. The expression actually calculated across a break is

`H(B) − Q1(A) = Q2(B) + [Q1(B) − Q1(A)]`.

The bracket may include revision effects even when the population names match. With H(B) = 260 and Q1(A) = 100, Q1(B) could be 100 or 130. The comparable Q2 could be 160 or 130. Both worlds satisfy the supplied numbers. An official recast Q1, a verified overlap decomposition or another justified bridge can supply the missing term. A free-text assurance or equal magnitude alone cannot. Recording a break due to changed populations or methods follows the comparability concern in [S3].

For a common basis, the independent oracle is `(260 × 1,000 − 100 × 1,000) / 1,000 = 160`. A republished H1 of 0.26 million yields the same answer because `0.26 × 1,000,000 = 260,000`. Preserve both native tokens and the applied conversion. Normalize before grouping, compare before subtracting and round only at the declared presentation boundary. If the published scales imply different rounding uncertainty, equal converted central values do not prove equal precision. The experiment treats them as exact.

### 4.3. What the row calculation actually checks

Use `a`, `b`, `data` and `strict` from section 12.1. Apply each change separately. The observations carry explicit start and end dates, reported states and a synthetic evidence reference. `strict` names the scientific setting of the internal function in this experiment. It makes no claim that every rule below is implemented. In the table, a changed field means creating a copy of the input dictionary with only the stated substitution.

| Code | Change from the common pair | Observed scientific row path | Interpretation and required answer |
|---|---|---|---|
| GX1 | None | 160, April 1 through June 30, pass, complete, two basis operands | Admit the conditional quarter |
| GX2 | Only `b["footnote"]` becomes `firms-B` | 160, pass, complete, changed dataset identity | Identity detects changed content. The comparator cannot interpret an unclassified change of scope. Hold the comparable value |
| GX3 | Only typed `b["perimeter"]` becomes `firms-B` | `calculation.preceding_ytd_required` | Separate groups leave no matching Q1 for B. Explain the scope mismatch even when Q1 for A is present |
| GX4 | Change method, reference identity, or H1 start to February 1, separately | `calculation.semantic_mismatch` with methodology, reference or accumulation-start reasons respectively | Preserve the common-date labels, withhold the deduction until the specific conflict is resolved |
| GX5 | Remove only `b["reference_identity"]` | `calculation.applicability_unproven` | Insufficient evidence differs from known incompatibility |
| GX6 | Supply H1 alone | `calculation.preceding_ytd_required` | The same outward code as GX3 now calls for finding an operand |
| GX7 | H1 is `Decimal("0.26")` at scale 1,000,000 | `calculation.preceding_ytd_required` on the mixed pair. Converting first returned 160 and the baseline normalized identity | Normalize an equivalent measure and preserve the original source separately |
| GX8 | Correct Q1 to 105 with a new evidence reference, hold H1 fixed | 155 | Correct only if 105 is the Q1 contribution in that H1 basis. Otherwise this is a sensitivity calculation |
| GX9 | H1 equals 100 | 0, pass and complete | A genuine zero survives |
| GX10 | H1 ends June 29 | 160 with June 30 as the output end, pass and complete | The supplied interval cannot establish a full Q2 |

In `shared/data/datasets/calculations.py`, `calculate_flow` groups by the effective grain before testing adjacent cumulative rows. The perimeter and scale changes split the group. In the paired group the operand assessment checks such facts as common start and methodology. The local `end` function reduces a dated end to year and month. It checks frequency and month spacing, then builds an output ending on the last day of the month. That is the earliest loss of the supplied day for the cadence decision. A complete assessment supplied by the fixture cannot prove the missing day.

**New boundary experiment.** Keeping the two amounts and all other fields fixed, try June 1 through June 30. The independent acceptance set contains only June 30. The scientific row route returned a complete 160 ending June 30 in **30 of 30** cases. With the same dates, `convert_series` and `PeriodConversion("quarterly","difference")` accepted June 30 and rejected the other **29** as `timeseries.invalid_periods`. The explicit-day route in `shared/data/period_conversion.py` validates the endpoint. The public time-series operation returned the less specific `internal.error` for June 29. This experiment covers explicit calendar dates, without generalizing to fiscal or intentionally incomplete periods. Such a product needs its own declared calendar and a different label.

The simpler time-series function is useful **after** qualification. With a single asserted unit and `flow_ytd` it produced (100, 160). Missing Q1 produced two missing values and partial coverage. A stock was rejected. Deliberately labelling both 100 and 0.26 as thousands produced a complete −99.74. The last case is a false input assertion. The converter has no second row-specific unit to challenge. Choosing the time-series function alone would solve the day check and lose an opportunity to detect mixed scales.

### 4.4. The first consumer can overstate what the calculation proved

Invoke `command.calculate.flow` and `operation.calculate.flow` with `inputs={"observations": source}`. Invoke `scenario.analysis.prepare` with `inputs={"dataset": source}` and `parameters={"calculation":"operation.calculate.flow"}`. Under their defaults all three reported the `unqualified` applicability profile. Each produced the same dataset identity as the others within each case. The note change and June 29 still yielded 160 and complete. Without the second reference they returned 160 with **unknown** assessment.

Now submit the operation and scenario as two goals in one offline request. The latter case yielded two live datasets assessed `unknown`. The manifest reported `execution=succeeded`, `expected=2`, `verified=2`, `restricted=0` and `coverage=complete`. This discrepancy is independent of the endpoint defect.

1. In `goal_row`, the initial assessment comes from a separate accepted `assessment` port. Special handling covers declared calculation demands, codec tables and `StatisticalTable`. Here both explicit actions returned a derived dataset without an applicable summary fallback.
2. `GoalResult.assessment` can fall back to the dataset while live. The summary row can therefore lack a status that its own consumer can read.
3. In `execution/named.py`, `complete` excludes both a missing status and `complete` from the restricted count. With all goals verified this produces the observed summary.

**Proposed invariant.** For every statistical goal requiring assessment, resolve the evidence once from the accepted result and bind it to the output identity before closing the lease. A missing required assessment is unknown. A deliberately inapplicable assessment, such as for a file listing, needs a distinct reason. A disagreement between sources of assessment calls for a conflict report. Keep delivery of the requested objects separate from their statistical coverage. If a summary intentionally measures execution alone, label it accordingly and put the two unknown restrictions alongside it. The regression test must compare live, manifest and reopened evidence on this exact pair.


## 5. What must survive when another reader takes over

### 5.1. A two-process experiment with G

**Experimental design, outside the product.** One process wrote small JSON objects to a temporary directory. A fresh interpreter with the same code and no live result handle opened each object. This tests how little information is sufficient for the stated questions under a shared implementation. It does not establish a public interchange format, a trusted signer or the availability of the latest issue.

Use the definitions in section 12.1. For this fixture only, treat the note as an authoritative population token. Require the exact two intervals, each note equal to its row's perimeter, equal perimeters and both reference identities present. Convert each amount using `D(convert(value,"RUB",scale,"RUB",1000))` with scale set to `D(1000)`. Call `strict(data(left_normalized, right_normalized))`. The guard held back the changed perimeter, changed note alone, June 29 and missing reference. A real source requires a domain interpretation of consequential notes. Token equality is solely the synthetic oracle.

Serialize a dictionary with these four entries using `json.dumps(document, sort_keys=True, separators=(",",":")).encode()`. Use `canonical_tree` from `shared.data.codecs.canonical` on the computed dataset and raw two-row dataset. Restore them with `restore_tree` from `shared.data.codecs.portable`. The fixed review marker is deliberately simulated.

| Code | Entry | Content |
|---|---|---|
| HX1 | `result` | Canonical computed dataset including its own derivation metadata |
| HX2 | `sources` | Canonical `data(a,b)` before unit conversion |
| HX3 | `formula` | Explicit expected rule `"H1-Q1"` |
| HX4 | `release` | `dict(scope="one-quarter", audience="reviewer", decision="accept-for-review")` |

Pass the expected SHA-256 digest separately to the child. Compare bytes first. With the sources present, require the explicit expected rule, check scope and intervals, calculate the independent amount directly in base units, then rerun the guarded derivation and compare full result identities. An absent review marker leaves a candidate. The child checks the presence of that marker for this controlled example. Authorization, revocation and independent validation of a real decision are outside this experiment.

| Code | Packet or mutation | Bytes | Observed reader outcome and limit |
|---|---|---:|---|
| HX5 | All four entries | 6,543 | 160, accepted for review under the simulation. A later reread with the same pin yielded the same answer |
| HX6 | Only the computed dataset | 4,859 | View 160. Some derivation information survives. The independent raw-input check is unavailable |
| HX7 | Remove only the external formula | 6,525 | The reader declined its explicit rule check. It still had an internal derivation label |
| HX8 | Remove the release marker | 6,456 | Recalculated 160, candidate only |
| HX9 | H1 restated as 0.26 million | 6,547 | 160.00. Normalized result equal, source object different |
| HX10 | Correct Q1 to 105 with `evidence_ref="a2"` | 6,547 | 155 on the stipulated compatible basis. An old expected digest rejected substitution |
| HX11 | Old result and corrected sources, digest recomputed for the mixture | 6,544 | Byte check passed against the new digest. The independent arithmetic check already rejected the mixture |

The 18-byte difference in HX7 measures a field in this encoding. The field is removable if the receiving system can independently resolve and verify the full expected method from the existing derivation. A name without its governing rule cannot distinguish a valid difference, an estimate that happens to equal 160 and an accidental constant. Similarly, a digest supplied by the same producer through an untrusted channel proves no authority. The experiment isolates accidental mixing and loss of context. It makes no claim of resistance to a malicious producer.

### 5.2. Graduated retention under partial history

| Code | Question tomorrow | Smallest defensible surviving basis under the stated assumptions | Loss when the basis is removed |
|---|---|---|---|
| K1 | What did the reader receive? | Frozen bytes or an accessible immutable copy tied to an expected identity and transfer record | A receipt alone cannot display lost bytes. Local bytes alone do not prove receipt |
| K2 | Why did the cell say 160? | Cell-to-result mapping, selected input assertions, scopes and units, rule, applied conversions and relevant qualifications | The cell can still be quoted, with no reliable causal explanation |
| K3 | Can I recompute that value? | Recoverable typed inputs, exact relevant rule and arithmetic settings, resolvable references | A formula and two rounded cells may explain approximately while failing precise reproduction |
| K4 | Can I repeat that execution? | K3 plus frozen selection decisions, required code and environment, dependency and ordering choices that affect the outcome, original inputs at the replay boundary | Recalculation may agree while differing in parser, reference or rendering |
| K5 | Is this the most recent eligible result? | A defined history boundary, evidence of closure or explicit limitations, and the authority for selection and replacement | Even a perfectly preserved original answers only the earlier question |

Store references in place of copies where their lifetime, immutability and reader access cover the promise. In a temporary session, a path into the disappearing session cannot meet K3. If retaining originals is forbidden, replay may begin at accepted records. State that boundary before promising replay. A second operator can inspect an identified old release without acquiring the right to publish its replacement.

### 5.3. Where the artificial series stops in the current product

A separate negative control wrote `q.csv` containing header `period,value` and one row `2026-Q2,160` under a temporary records root. Call `sdk.economic_marts.pin_records` with target `fixture.investment`, issue `2026-07`, availability `2026-07-12`, through `2026-06` and as of `2026-08-03`. The member was refused. In `actions/products/economic_marts/snapshot.py`, `validate` checks target membership alongside member and digest checks. The artificial target is outside `TARGETS`. The generic error alone does not distinguish these conditions. The minimal CSV also lacks a production statistical contract.

The finite selection logic also matters. In `actions/preparation/selection.py`, a branch enumerates five fiscal calculation targets that can satisfy named records requests, with checks for their input ports and reopening. The working flow example in section 6.5 therefore cannot be generalized to any new dataset merely by naming it.

The shortest defensible route to a real product requires a supported source definition, a mapping from publication to anchored rows including note semantics, a revision and scale rule, the verified calculation, and an explicit product decision on grain and inclusion. A national quarterly series can enter the macro product without populating regions. If a promise covers regional investment, a national number cannot satisfy it. Do not copy a quarter into each month or distribute it across regions without a separately authorized method. A four-book edition may carry three unchanged regional members only if that is allowed and their identities and joint basis are rechecked. Sections 9 and 10 test the real product mechanism using a supported fixture. They do not turn HX5 into an issued workbook.


## 6. Shared work must preserve independent goals

### 6.1. B — one workbook, three obligations

Use `tests.integration.standard_routes.test_cbr_worksheet_goals` as `c`. Generate `payload=c.workbook()` once. Construct `base=c.books.request(c.CORP, tables=(*c.PAIR,"overdue_share.rub"), material=payload)`. For each separate request use `dataclasses.replace(base, goals=(g,))`. Use a fresh offline root for every run. Wrap `core.formats.spreadsheets.cells.read_workbook_cells_stream` with a counter that calls the real reader once, counts returned sheets and sums `len(sheet.cells)`. Count planned steps from the manifest. Compare each goal's dataset identity, rows and coverage before its context closes.

The national amounts are 1,250.5 and 125.05 million. Independent division gives 0.1. For the other row the denominator and numerator are both zero. Its share is unavailable. The expected debt and overdue amounts remain valid. One valid national cell does not establish a complete share table.

| Code | Run | Reader calls / sheets / cells | Planned steps | Observed goal result |
|---|---|---|---:|---|
| B01 | Debt alone | 1 / 1 / 7 | 3 | Complete |
| B02 | Overdue alone | 1 / 2 / 14 | 3 | Complete, including the principal control |
| B03 | Share alone | 1 / 2 / 14 | 3 | Partial coverage |
| B04 | Sum of B01–B03 | 3 / 5 / 35 | 9 | Three executed goals |
| B05 | All three together | 1 / 2 / 14 | 5 | All three equal their separate results, three verified, one restricted |
| B06 | Only share restricts `read_from` to `("external",)`, same literal | 2 / 4 / 28 | 7 | All three still equal. The request creates two work groups |
| B07 | Only share reads `("records",)`, its `inputs={}` | 1 / 2 / 14 | 5 | Debt and overdue succeed, share fails with `goals.missing` |
| B08 | Same restriction as B07, restore the supplied share material | 2 / 4 / 28 | 7 | All succeed with the same restrictions as B05 |

B05 saves two reader calls and 21 returned cells over B04. B06 gives back half the saved calls despite using identical bytes. These counts measure admitted decoding work at the selected boundary, without estimating physical disk reads, elapsed time or peak memory. Reading a union of thousands of sheets could reverse the advantage for the first answer.

In `actions/preparation/selection.py`, `close` includes input and read policy in the partition identity. In `actions/preparation/sharing.py`, `choose` removes infeasible roots, solves compatible choices per partition and unions fields and controls by selected identity and checks. `Entrance.choice` describes work and pending checks without the synthetic basis fact from SV2. In `sdk/space/planning/named.py`, `_observe` handles explicitly supplied material before ordinary inventory lookup in B08. Separate historical checks can reject supplied inputs for rolling or table requests with `known_at`. B08 demonstrates the difference between constraining lookup and constraining which **inputs** may participate. It shows no unauthorized file read. If a user means “use only previously qualified records”, the contract must cover supplied literals as well. If a user means “do not search any other store”, an explicit literal may be legitimate. Reveal which meaning was applied. A more permissive neighbor must never supply an otherwise forbidden value through a shared step.

### 6.2. Damage, cancellation and writes

1. **One write.** Override only the debt goal with `retain=("originals",)`. One decode and one original were observed, with an accepted group for debt alone. The table identities and coverage remained the same. A separate request with global `forbid=("originals",)` saved no original and preserved the results. Requiring and forbidding that write together gave `space.retention_conflict` during construction. A shared physical original may contain other sheets. Permission to save the **whole object** is necessary even if only one goal wants it.
2. **Damaged input.** Reopen the fixture in memory with openpyxl, append another row with the existing second territory label and amount 1 to worksheet index 2, then save to a new byte buffer. The reader returned two sheets and 16 cells once. Debt succeeded with its prior numeric content and a different source-bound identity. Overdue and share failed with `records.table_rejected.cbr.observation_duplicate`. With records retention requested only the debt record survived. Deduplicating all failures by goal count would obscure their shared cause.
3. **Withdrawal.** At `ManagedRun.begin_prepared` obtain the real extraction ticket, signal an event and wait for release before returning the ticket to the caller. Submit the joint request, call `cancel_goal` for share, then release the event. In a separate run cancel debt instead. Each run had one read, two projections and two surviving goals. Withdrawing debt as an answer left the principal computation available to share. Withdrawing share removed its coverage restriction from the surviving values. Neither experiment promises rollback after a committed write.
4. **Lease.** Immediately after B05 closed, reading the share dataset through its old goal raised `goals.expired_lease`. One `uses("dataset")` proof remained. To support a later reader, retain a retrievable value or sufficient inputs. Counting proof rows is insufficient.

### 6.3. Reopening the workbook records exposes a deeper distinction

Repeat `c._run(space,payload)`, package its two references with `c.books.portable_zip`, import with `c.books.import_zip` into a fresh offline space. Request share as `records` and debt as `aligned`, both from records only. The original test expects the combined request to succeed. The reopened tables matched the originals, and the share remained 0.1, yet the alignment goal failed with `source.qualified_use_required`. The combined result was partial.

The first incompatible representations are visible before alignment. `domains/cbr/methods/records/workbooks.py` constructs and checks `origin="sha256:"+edition`. `StatisticalTable.source_uses` in `shared/data/datasets/statistical.py` accepts a native table origin only as a bare 64-character lower-case hexadecimal digest. The tested debt table therefore produced an empty tuple. A source requirement can no longer establish its qualified use.

**Controlled discrimination.** In an isolated interpreter modify only the property for this fixture's source, for non-derived tables whose origin exactly matches the prefix and valid edition. Construct the usual `SourceCoordinate` with the original series, issue and native identity, and `SourceUse` with qualification `identified` and the bare edition as evidence reference. Leave every other case on the original property. The previously failing cold-route test passed through its final equality checks. This supports a representation mismatch. It does not justify accepting arbitrary labels or treating a derived table as a source. A production change needs one validated representation and hostile or malformed input tests.

### 6.4. A — keep the two native dates when sharing comparison work

Use `tests.integration.space.fns.test_goal_matrix` as `f` with its fixture publisher. Run `f.request(retain_legal=True)` in a fresh registered fixture space. Reopen offline and run `f.request(warm=True)` from the saved records. Apply `f.check_result` in both and compare its output plus the micro and legal datasets.

| Code | Question | Observed | Required interpretation |
|---|---|---|---|
| A1 | Which dates belong to the source? | SME issue 2026-11-10, legal register issue 2026-12-01 | Retain both. Neither date alone proves when the issue became available |
| A2 | Which date permits comparison? | Both alignment columns give 2026-12-01. The `next_month_start` reporting convention labels November 30 | Compare on the common boundary. The presentation date is a separate choice |
| A3 | Which work can be omitted? | First run admitted two fetches and two extractions. Offline run opened two records and admitted no fetch, original step or extraction. Both still aligned twice | All three comparisons matched. Each request verified five goals with three restrictions and partial coverage |
| A4 | What if the reference edition changes? | In a scoped in-memory patch set `shared.reference.geography._regional_data.registry_digest` to 64 copies of `f`. Re-evaluate each table through `domains.fns.methods.alignment.evaluate` | Native rows, native identity and additions stayed equal. Both tables changed full identity and their `territory` and `comparable` receipts |

For A2 apply `shared.time.reporting_dates.reporting_date` to the aligned date with `"next_month_start"`. A4 changes the edition evidence only. It tests revalidation, without claiming that a remapped territory kept its value. Section 7 changes a mapping itself. These experiments support a split between extraction, native assertions, reusable domain alignment and a product label. Domain conversions and reference rules belong to the uses they qualify. Product-specific month labels belong to the rendering contract.

A separate test for three individual goals versus their union failed **before** its comparison. It reused normalized goals containing a wider `read_from` inside an external-only request. The constructor raised `goals.read_outside_policy`. In a separate process, hold `fixtures.archive()` bytes constant and use `replace` to narrow each reused goal to `("external",)` before passing it to the same test. The equality checks passed with one extraction per separate goal and two combined. Freezing the bytes controls archive timestamps. The original failure is evidence about request composition. It says nothing about a failure of the extraction optimization.

### 6.5. General sharing rule and a different family

For each candidate shared step, first check identity or admissible equivalence of inputs, method and effective parameters, knowledge boundary, qualifications, permitted access, and scope of any side effects. Then require that each output can be projected and checked independently. Union compatible masks, retain dependencies until the last consumer withdraws, and authorize writes per obligation. Keep a narrower path when union work or disclosure violates a limit. For a common failure preserve the cause once and identify all affected outputs. For an independent failure preserve the unaffected outputs.

The fiscal fixture `test_share_matrix_retain_only_flow_then_reopen` supplies a useful counterexample to compulsory staging. One workbook with January and February 2011 headers feeds a reported matrix. A `Ref` passes it to a period-flow goal and both feed an overview. Original and wiki retention are forbidden. Six period-flow rows are produced, only the flow is saved and its values reopen offline. The separate detached-matrix test obtains expenditure 11 for February from a records file without originals. These tests support calculated records and ephemeral views. They establish value recovery within that domain, with no assertion of byte-exact reconstruction of the original workbook.


## 7. C — a density that looks unchanged can reverse another model

### 7.1. Make three routes answer the same question

Recreate the input procedure in `tests/integration/space/test_universe_transitions.py`, function `test_qualified_regional_density_both_routes_and_immutable_derivations`. Use the same three categories of stationary offices, ten of each for one territory on January 1, 2024. The numerator is 30. In the synthetic `january(2024)` population workbook vary just the population of the first matching region as an economic input, keeping its totals consistent.

1. In sheet index 2 use the label at A15. Set B15 to N, C15 to N − 201, leaving the rural component 201. In sheet index 0 match the same label in B and update C and D analogously. In sheet index 2 set B6 to 84 × 501 + N and C6 to 84 × 300 + N − 201. Use N = 1,000,000 then N = 1,000,001. Save each as a new in-memory workbook.
2. Run the population refresh and take `pair.table("regions")`. Use the first region's identifier and perimeter with the common date as the sole coordinate. Keep the same office reference. Compare the direct and integrated `proof["scope_identity"]` per N.
3. For each value feed the **unrounded** result to a second, deliberately simple decision rule, `int(Decimal(value) >= Decimal(3))`. The independent oracle uses integer arithmetic, `3_000_000 >= 3*N`, equivalent to comparing the exact fraction with 3. Repeat with `round(value,2)` instead.

| Code | Route and first reader | Confirmation within each N | Evidence that differs |
|---|---|---|---|
| C1 | `stationary_offices_per_100k(space,scope=scope,offices=offices,population=pop)`, read dataset row | Same numeric input to the second model as C2 and C3 | Direct reference basis |
| C2 | `space.build("regional.stationary_offices_per_100k",output="records",scope=scope,offices=offices,population=pop)`, take primary reference, `open_records` | Reopened value equal after decimal parsing. Direct and saved-reference wiki tables were byte-equal | Persisted member with basis evidence and lifetime independent of a live dataset |
| C3 | `u.integrate([offices,pop],**density_model(space,offices=offices,population=pop))`, calculate with `snapshot=primary`, `u.derive(primary.pin,dataset,gaps=gaps,strict=True)` and `u.slice` | Scope proof matched C1. Four parents on the derived fact. No raw observations added to the derived snapshot | Derived snapshot and parent links. Wiki projection also contained `fact_id` and `snapshot_id` |
| C4 | Repeat C2 with `snapshot=primary` in place of separate inputs | Equal records CSV bytes | Different storage keys. The integrated path carries `basis_snapshot` |

The fourth control explains why route equivalence depends on the consumer. C1–C3 agree on the calculation. The direct and integrated wiki representations are observably different. C4 produces equal CSV content while the required provenance for reopening it differs.

### 7.2. Compare the number, the derivation and the explanation

| Code | Population | Density from 30 × 100,000 / N | Display | Exact decision | Decision from display |
|---|---:|---:|---:|---:|---:|
| C5 | 1,000,000 | 3 | 3.00 | 1 | 1 |
| C6 | 1,000,001 | 2.999997000002999997… | 3.00 | 0 | 1 |

All three calculations matched the independent decision for both N. The earlier saved record still opened as 3.00000 after the change. Supplying the old `scope_identity` as `expected_basis` with the new population was refused, with `acceptance.coherent_outputs_missing` at the caller. A clearer cause would improve recovery. The old explanation still applies to C5. Reusing it for C6 would assign the wrong denominator to the new decision.

The integrated derived `fact_id` was the same in C5 and C6, with different snapshot identifiers. In `core/storage/universe/derivations.py`, `retain` constructs this identity from subject, metric, period, perimeter and dimensions. Parent values are checked against the parent snapshot. The threshold model here is an independent downstream computation over the retrieved values. In an additional control, submitting the already derived snapshot's pin to `u.derive` as the parent with the same projected dataset failed with `universe.parent_changed`. The storage contract requires an integration parent. The successful numerical reuse demonstrates no general ability to chain stored universe derivations. A coordinate can therefore identify **where** to look in both snapshots. It cannot alone identify **which value** was used.

If only presentation at two decimals matters, the old formatted string may be reused after establishing equal display. If the second model explicitly operates on published rounded numbers, its correct answer would indeed remain 1. That is a different declared model. For the unrounded rule a safe shortcut would require an error bound lying wholly on one side of the threshold. The interval compatible with 3.00 straddles the boundary.

### 7.3. Break one territorial relationship at a time

1. Set the sole requested perimeter to `"changed"`. Both direct and integrated calculations returned zero rows and failed coverage. All three office categories and total population were missing at the demanded coordinate. A zero density would be a false answer.
2. Keep the request intact. Copy the first density mapping edition, change its edition label and only the perimeter of entities in `cbr.published_territory`. Supply it as `correspondence`. The result again had zero rows. The missing list now held only the three office categories. The population remained eligible.
3. Supplying the same office reference twice failed with `comparison.member_invalid`. Supplying the saved density in place of source office counts failed with `comparison.territorial_records_required`. These guards prevent the tested substitutions. They establish no universal duplicate detector for independently recoded overlapping sources.

**Reuse rule.** Reuse the calculation logic when its specification still applies. Reuse a computed value for another model only with sufficient precision and compatible identity, scope, timing and parent evidence. Reuse an explanation only for the basis it actually describes. When stacking derived indicators, inspect parent overlap at the grain of the requested operation. A shared denominator can be valid in two ratios. Adding two counts with overlapping contributors can double count. A blanket ban on shared parents would reject valid ratios.

## 8. E — the history choice belongs before operand selection

### 8.1. One cutoff label can conceal two forecasts

An observation period answers when the economic event occurred. A publication date answers when a publisher made an assertion available. A knowledge boundary answers what a particular closed history had recorded. The selected revision and the subsequent execution have still other identities. The distinction between an observation period and the information available at a real-time date has a public analogue in [S4].

**Repeated control.** Construct two complete `SourceDataset` objects for 2025, issue `"2025"`, with reported RUB corporate and retail values. Early has 100 and 50, published January 8, 2026, sequence 5, order 1. Late has 120 and 50, published February 20, sequence 15, order 2. Bind `PublicationRevision` with `RevisionChronology` and `KnowledgeCut("stream",sequence,0)`. Set a fact cutoff of January 15, 2026.

1. Resolve the pair through `command.observations.resolve_revisions` with `RevisionPolicy(mode="as_published_at",publication_cutoff=as_of)`. Vary only `as_of` between January 15 and February 25.
2. Pass `accepted_use("dataset")` and the same January cutoff to `ForecastWorkspace.load_facts` with one `FactSelection` per metric for 2025. Create one 2026 base scenario with `lending_forecast`. Set both growth cells to decimal 0.10 using `ForecastPatch`, seal at expected version 1 and reopen the workspace.
3. Evaluate the sealed revision, export it and reopen the workbook with openpyxl in data-only mode. Check the fact cutoff in `Basis` and the actual corporate row in `Forecast`. Independent expectations are 100 × 1.10 = 110 and 120 × 1.10 = 132. The retail control is 55 in both.

Both exports showed **January 15** as the fact cutoff. One contained 110 and the other 132. `forecasting/facts.py:load_facts` checks selection period ends against the cutoff, verifies the accepted dataset identity and rejects ambiguous or missing matches. The 2025 period satisfies that test in both cases. The earlier revision resolution had already determined what could enter the calculation. The later value is valid for a restatement. Calling it a forecast made with only information available on January 15 would be unsupported.

### 8.2. New controls on incomplete history and identical amounts

Use `shared.data.history.revisions.resolve_revisions` on the same fixtures, then the accepted public route. Compare selected rows, `fingerprint` of the revision decision, the accepted reference's `value_identity` and the loaded observation identity.

| Code | One change | Observed result | What survives |
|---|---|---|---|
| E1 | Late publication time unknown, select January by publication | `history.publication_time_unproven` | A frozen numerical sensitivity remains possible. Publication-time eligibility is unresolved |
| E2 | Late amount also 100 | Same loaded observation values and observation identity in both selections. Different accepted dataset identities and decision fingerprints | Arithmetic may be reused under identical numerical rules. The selected revision must still be recorded |
| E3 | Supply only early while selecting February | Selected 100 with complete dataset assessment | Complete within supplied evidence. No proof that the history contains the latest eligible revision |
| E4 | Supply only late while selecting January | Partial with zero rows. Loading the requested facts failed with `forecast.facts_invalid` | No historical operand. A later issue cannot fill the historical gap by default |
| E5 | `mode="as_known_at"`, closed history at `KnowledgeCut("stream",10,0)` | 100, both with known and unknown late publication time | The sequence answers a bounded knowledge question under the supplied closure assumption |

**Decision.** Put the history question in the request before discovering, ranking or reusing candidates. Carry the resulting decision with the operand. At the forecast boundary require compatibility with the declared use. At export show the observation horizon and the relevant publication or knowledge boundary. Merely adding a timestamp to the final workbook cannot restore a revision discarded during selection.

| Code | Requested use | Minimum choice and preservation | Consequence of a correction |
|---|---|---|---|
| E6 | Historical estimate as of January 15 | Eligible issue set and relevant closure evidence, selected early revision, method and assumptions | Preserve 110. A newly discovered earlier eligible issue warrants a separately identified historical reconstruction |
| E7 | Restate the same historical periods with February knowledge | Explicit new selection date and revision, same formula if still applicable | Produce 132 with a new explanation |
| E8 | Repeat the original run | Pinned accepted inputs and decision, model and edits, implementation and execution conditions needed for the promised precision | Do not resolve “latest” again. Reopening the sealed model verifies evaluation in this environment. It does not prove a byte-identical independent rebuild |

The minimum safe default when intent is ambiguous is a statement conditional on the supplied data. If a historical claim is mandatory, ask for the missing boundary or refuse just that claim. Rejecting every historical row because its latest revision lacks a timestamp would unnecessarily discard K1 and K2 uses of an existing release.


## 9. D — what counts as a complete product?

### 9.1. The denominator must come from the promise

A product needs more than a count of successful writers. Define the required coordinates before checking values. A coordinate may include the member, indicator, geography, period, frequency, basis and applicable publication deadline. Separate the list of expected coordinates, evidence that the observation window is closed, and the states of the observed cells. Then ask which cells meet the agreed use.

| Code | Membership policy | Suitable claim | Error or cost on the same incoming rows |
|---|---|---|---|
| D1 | Dynamic, include series with visible numeric observations | Discovery or “what can I display from this selection?” | A series can vanish entirely while coverage of the survivors is complete |
| D2 | Fixed list by applicable dates and roles | Stable, precisely specified return where additions need approval | A useful new series can be unexpected. An undated list can demand a value before the series exists |
| D3 | Required core plus declared additions, with a policy for changes | Recurring product with a dependable minimum and evolving sources | The owner must maintain the core, eligibility calendar and rules for promoting or retiring additions |

Use D1 for discovery, D2 where exact membership is itself contractual, and D3 for a regular broad statistical product subject to owner approval. For D3 distinguish an optional row from a row already promised for this edition. A prior optional row disappearing should be visible in the change report even if the core remains complete. Automatic promotion of every newly observed row would make a temporary experiment a permanent obligation.

### 9.2. A real four-workbook build on a small synthetic selection

Use `sdk.economic_marts.pin_records`, `build_marts` and the `WIDE` schema in `actions.products.economic_marts.snapshot`. In a temporary direct `records` directory write UTF-8 files `reg1.csv` and, for the two-period case, `reg2.csv`. This exact reconstruction uses escapes solely to encode the public source labels in an English example. Take X and Y from the table below. Supply Y as the empty string for a blank.

```python
header = ("region_code,region_name,le_not_ceased__all,"
          "le_bankruptcy_proceedings__all,le_ceased_bankruptcy_liquidation__all,"
          "le_not_ceased__commercial\n")
country = ("\u0420\u043e\u0441\u0441\u0438\u0439\u0441\u043a\u0430\u044f "
           "\u0424\u0435\u0434\u0435\u0440\u0430\u0446\u0438\u044f")
region = ("\u0411\u0435\u043b\u0433\u043e\u0440\u043e\u0434\u0441\u043a\u0430\u044f "
          "\u043e\u0431\u043b\u0430\u0441\u0442\u044c")
def sample(x, y):
    return header + f",{country},{x},,{y},401\n31,{region},20,,1,12\n"
```

Set target `fns.1yur`, issue January 1, 2020 and availability January 2. For the second file use February 1 and 2. The horizons are `2019-12` for one file and `2020-01` for two, as of March 1, 2020. Pin the selection, remove the loose input files and build both the cascade and `build_marts(cut,scenario="macro")`. Compare the entire returned macro objects. Independently reopen workbook bytes with openpyxl, including data sheets after the contents sheet. Compare rows 8 and 9 from column E with the expected converted calendar. Inventory the regional books separately.

| Code | First X, Y and optional second X, Y | Observed national rows | Macro satisfied / required, summing frequency cells | Macro complete |
|---|---|---|---:|---|
| D4 | 500, 4 | 500 and 4 across applicable tabs | 6 / 6 | Yes |
| D5 | 500, 0 | 500 and a numeric zero on all three tabs | 6 / 6 | Yes |
| D6 | 500, blank | Only the first series survives | 3 / 3 | Yes |
| D7 | 501, 0 | Corrected first row, zero retained | 6 / 6 | Yes |
| D8 | 500, 4 then 502, blank | Monthly rows (500, 502) and (4, blank). The closed quarter and year retain 500 and 4 | 7 / 8 | No |
| D9 | 500, 4 then 502, 0 | Same earlier cells, latest monthly cell is zero | 8 / 8 | Yes |

All six macro objects matched between standalone and cascade runs. In `actions/products/economic_marts/runtime.py` the standalone path can have the regional renderer produce the country evidence with `include_books=False`. The cascade can supply the checked regional evidence directly. Equality here therefore tests composition and selection. This compares the data, audits and generated bytes within the tested environment. Only one subnational region was supplied. The regional result was incomplete in every case. The four files existed as build outputs. No positive assertion of a complete four-book release follows.

**First divergence.** In `actions/products/economic_marts/country.py`, `project` measures each candidate. When no frequency has a latest numeric observation it records exclusion and omits the series from the selected coverage. A numeric zero has a latest observation. The national `_merge` takes selected keys from monthly coverage and `catalogue` includes those country additions alongside eligible native families. D6 therefore changes the denominator before final completeness is computed. D8 retains an earlier observation, so the gap remains measurable. This explains a specific family of country additions. It would be inaccurate to describe every native macro row as dynamically selected.

**Absence experiments.** Remove the country row while keeping the region. The regional scenario still returned an incomplete result. A joint build failed at the national merge because there were no national records in scope, surfaced as `internal.error`. Separately, pinning a listed file after deletion raised `FileNotFoundError`. Already pinned bytes remained sufficient for an offline build. “No eligible country observation”, “no access to this source” and “a zero” require different actions.

### 9.3. Can the existing expectation mechanism express the difference?

A second, independent experiment used `shared.data.expectations`. Build A, B and C via `member_key("coordinate","macro",k)`. For each policy call `evaluate_coverage(ExpectationSet("macro","policy",required,optional,closed=True), observed, phase="accepted", observation_closed=closed)`. A and B represent the two series in D. C represents a new approved addition. The result is a check of the available primitive, separate from the workbook builder.

| Code | Observed keys and observation boundary | Require A,B only | Require A, allow B,C | Require A,B, allow C |
|---|---|---|---|---|
| D10 | A,B closed | Complete | Complete | Complete |
| D11 | A closed | Partial, one missing | Complete | Partial, one missing |
| D12 | A open | Unknown | Unknown | Unknown |
| D13 | A,B,C closed | Partial, one unexpected | Complete | Complete |
| D14 | A,A closed | Conflicted | Conflicted | Conflicted |
| D15 | Empty, closed | Partial, two missing | Partial, one missing | Partial, two missing |

D11 and D12 make the product decision explicit. With B required, a closed search proves a gap. An open search cannot tell whether B is missing or still unobserved. D13 supplies a substantive reason for optional membership. For a required, qualified Q2 in G, finding a raw H1 value cannot satisfy the Q2 coordinate. A quality gate must test the actual required state, with a separate owner decision on whether a disclosed unavailable state discharges any *reporting* duty.

### 9.4. First release, replacement and the smallest justified recomputation

| Code | Event | Minimum work in the proposed model | Required decision |
|---|---|---|---|
| D16 | First edition without a predecessor | Freeze scope, applicable periods, acceptable cell states and evidence of closure. Validate selected inputs and all required members | Establish the baseline independently of which rows happened to arrive. Permit a limited draft if appropriate |
| D17 | Correct X from 500 to 501 | Re-evaluate the selected revision, dependent values, affected coverage, affected rendering and set evidence | The tested rebuild changed bytes of all three regional books and the macro book. Do not copy in just one member |
| D18 | Change only title color | Re-render and check layout, workbook identity and edition binding. Reuse unchanged statistical evidence | Decide whether visual change warrants a new edition. Do not report a statistical revision |
| D19 | B vanishes or loses its latest due value | Compare with required scope and previous edition. Classify retirement, exclusion, gap or a still-open window | Hold an unqualified replacement when a core obligation is unresolved. Preserve the prior accepted edition |
| D20 | Source unavailable | Try an allowed exact pin. If unavailable, mark the source unobserved. A previous value may be shown with its original issue and age if allowed | No newly verified current value follows. A known-invalid older publication may itself require withdrawal |

For D18, wrap `national.styles` for a single build, call the original, set only `formats["title"].set_font_color("#FAFAFA")` and return the formats. On D5 all worksheet cell values, snapshot identity and coverage matched while macro workbook bytes differed. This isolates representation identity from the statistical selection. D17 establishes the observed range of byte changes. It does not prove that every changed workbook had a different numeric cell or that every full rebuild is necessary.

A practical replacement test compares the candidate with a named predecessor and the policy in force for the new period. Require a coherent selection, permitted revisions, independently expected members, qualified core coverage or an explicitly authorized exception, visible losses, and a fresh check that the predecessor has not changed. A higher percentage after dropping a row cannot authorize replacement. If no approved predecessor exists, the product owner must define the initial scope. If concurrent replacement is possible, the committing authority must reject stale decisions.

## 10. F — recovery after the writer loses the reply

### 10.1. What a second process can prove

Use D5 for the draft and D7 for the correction. `sdk/economic_marts.py:publish_marts` expects both outputs at a new destination below `wiki`. It checks identities, book membership, regional evidence, layout and workbook digests, writes a staging directory, reads back its files and renames the directory. This helper refuses an existing edition. The separate managed product lifecycle has additional operations. Keep those claims separate.

1. With the default policy, D5 was refused for incomplete regional coverage and the destination remained absent. A mixture of the D7 macro output with D5 regional output failed even with `allow_partial=True` because the evidence differed.
2. Build the expected map independently of the destination by merging the four filename-to-digest entries from the two D5 audits before dispatch. For the remaining tests authorize a **local partial draft** with `allow_partial=True`. Wrap `Path.rename` in that process to perform the real rename and then raise `TimeoutError` only when the target is the test destination.
3. Start a fresh interpreter in another working directory. Supply the destination, the previously captured map and macro filename separately. Compute a digest for every file and compare the entire map, including names. Reopen the macro workbook with openpyxl and read E8 and E9 on sheet index 1. The child found four exact members and values 500 and 0 despite the writer's lost reply. Calling the helper again on that path was refused.
4. Publish the draft normally to a second fresh destination, then raise a simulated notification failure. The child again found the four expected members and 500 and 0. Replace only the draft macro file in this disposable copy with the D7 bytes. Four names remained, the digest map failed and E8 became 501. Counting files would have missed the mixture.

The expected map tests equality to the candidate. The cell expectations come independently from the fixture. The child confirms visibility on this local filesystem at that time. A surviving acknowledgement from a different destination, receipt by a person, approval for normal use and durability after power loss are separate claims.

### 10.2. Allocate authority before repeating work

| Code | State and authority | What the recipient may rely on | Safest next step |
|---|---|---|---|
| F1 | Builder produced checked bytes, release decision absent | Candidate within its stated limits | Submit the same evidence for review if allowed |
| F2 | Publisher accepted an exact edition, no transfer requested | Accepted scope and decision, no assertion about another location | Stop unless delivery is independently commissioned |
| F3 | Sender lost a reply after dispatch | Outcome unknown from the sender alone | Ask the destination or authoritative journal for the exact operation, member set and identities |
| F4 | Destination confirms matching bytes | Presence at that boundary, subject to release limitations | Record reconciliation. If recipient acknowledgement is required, seek it separately |
| F5 | Authoritative absence of the effect, with no pending competing operation | No confirmed transfer | Retry only with continuing authorization, the same intended effect and appropriate duplicate protection |
| F6 | Conflicting or partial destination | No coherent received set | Isolate the candidate and reconcile the discrepancy before repair or replacement |
| F7 | Transfer confirmed, notice failed | Transfer remains confirmed | Retry or resolve the notice alone under its own duplicate policy |
| F8 | Only partial logs survive and the destination cannot be checked | A local candidate may still be inspected by authorized readers | Keep transfer unknown. Do not infer success, failure or authority to send anew |

A delivery request needs a destination, exact selection, effective authority, durable correlation when replies can be lost, and a definition of completion. Reading data, commissioning recalculation, accepting a release and sending it to someone else are independent permissions. One person may hold all four. Keeping them separate prevents an offline viewer or a replacement operator from accidentally authorizing distribution.

The managed tests `test_unknown_publication_reconciles_exact_commit_without_republishing` and `test_product_delivery_and_external_manifest_remain_confirmed_when_notification_fails` also passed on their own fixtures. They support separate recovery and notification outcomes. They do not add those facilities to `publish_marts`. The caution about repeating an effect has an analogue in HTTP retry semantics [S5]. Filesystem behavior here was established by the local experiment alone.


## 11. The functional decision and its cost

### 11.1. How to decide what is necessary

Start with the exact sentence the next reader wants to be able to assert. Identify two plausible situations in which that sentence has different truth values. If the proposed input cannot distinguish them, collect the smallest missing evidence, narrow the claim or decline it. Adding more execution stages cannot restore a distinction already lost in interpretation.

| Code | Task | Mandatory information | Additional condition that activates work | Permitted answer | Consequence of refusal |
|---|---|---|---|---|---|
| U1 | Quote a supplied H1 | Actual source assertion, issue, exact interval, unit, value state, scope and note | A date-specific or latest claim activates selection and closure evidence | 260 thousand, a native 0.26 million, or a scoped literal with limitations | If only recency is unknown, the identified old quote survives |
| U2 | Produce comparable Q2 | U1 for both operands, additive basis, comparable contribution of Q1, period ends, rule and conversion | Changed population or a revised base requires a bridge. A custom algorithm binds the method | 160, a justified revised amount, or two native assertions with the missing condition | No qualified Q2 may feed the next model until supported |
| U3 | Keep a reusable statistical series | Grain, parent identities and access, method, reference, precision, coverage and scope | Future replay requires durable input selection. Integrated facts require the snapshot | Derived records with explicit breaks, or a verified reference to that series | An ephemeral result can be used now within its limits. A later replay remains unpromised |
| U4 | Obtain several related tables | Distinct goals and per-goal outputs, dependencies and controls | Shared admissible basis enables joint work. Retention and cancellation apply per obligation | Valid subset with explicit failed or withdrawn goals | Independent debt survives an overdue failure. A dependent ratio cannot |
| U5 | Use a derived indicator in another model | Meaning and precision of the consumed quantity, population, actual basis and allowed use | Threshold sensitivity or overlapping parents requires an additional check | A decision at the correct precision, an interval or a justified abstention | Old display and old explanation remain valid only for their earlier basis |
| U6 | Run a historical forecast | Period, information boundary and question, eligible revisions, selected facts and model | Exact replay adds saved edits, model and execution basis | Historical forecast, separately labelled restatement or an explicitly conditional calculation | Missing publication evidence prevents the historical claim even if arithmetic succeeds |
| U7 | Issue or replace a set | Independent obligations, allowed exceptions, coherent members, qualified inputs, evidence and decision authority | A replacement adds predecessor and change checks. Delivery adds U8 | Approved edition, authorized limited candidate, or hold with precise gaps | Preserve valid previous selection or explicitly withdraw it. A draft cannot silently take its place |
| U8 | Transfer to another person | Authorized selection, destination, member identities and completion criterion | A lost response requires reconciliation. Human acknowledgement or notice adds its own evidence | Confirmed, absent, conflicting or unknown transfer, separate notice outcome | No confirmation claim or blind repeat. The release decision stands unless separately revoked |

An implementable minimum for H is a typed input and a checked transformation, an obligation that selects the allowed use of the output, and a result carrying its scope and evidence. A caller may state one obligation directly. Several obligations add keys, ordering only where there is a dependency, and common authority limits. A required procedure adds checks and evidence at specified points. A durable effect adds identity, authorization and a means of determining its outcome. Everything else should justify itself against the following deletion tests.

### 11.2. Remove a mechanism and name the first lost capability

| Code | Simplification worth keeping when possible | Activation condition for the omitted work | First loss if omitted past that point |
|---|---|---|---|
| L1 | Use a single typed call, no search | Multiple admissible routes with differences in cost, evidence or authority | Cannot exploit a verified offline copy or explain an unsatisfied alternative |
| L2 | Collapse pass-through command and operation layers internally | Different method selection, source checks or effect policies | A leaf can bypass a required operation-level check |
| L3 | Avoid ceremony for a one-step procedure | A prescribed review order, independent evidence or a coordinated set | Completion of one step can masquerade as completion of a release procedure |
| L4 | Compute separately, without sharing state | Measurable repeated work with equivalent admissible inputs | Three decodes in B instead of one. Conversely, premature sharing can violate B07 |
| L5 | Avoid persistent plans and attempts for pure, cheap reads | Asynchronous cancellation, costly reviewed work, restart or uncertain dispatch | Cannot distinguish no work from a lost reply or revalidate changed selections |
| L6 | Avoid compulsory O, T and U materialization | Source inspection, reviewed interpretation or integrated selection is part of the promised use | Cannot go back earlier than the retained boundary, recheck anchors or identify a shared snapshot |
| L7 | Keep only native records and recompute alignment | Stable reproducible comparison across reference changes | Without the previous reference edition, the old territorial decision cannot be justified even if values still match |
| L8 | Retain a selected pair without the full history | A claim of historical availability, latest eligibility or exact selection replay | E3 can silently stand in for the missing correction |
| L9 | Use a resolvable canonical rule once | External reader lacks the same meaning, settings or unit interpretation | HX7 cannot independently validate the intended calculation. A formula label alone cannot repair missing semantics |
| L10 | Show dynamic coverage | Stable or approved output membership | D6 silently shrinks from six to three applicable cells |
| L11 | Omit durable approval for an exploratory calculation | Another party will rely on a release or replace a predecessor | The same bytes cannot distinguish draft from approved use |
| L12 | Skip notices and remote receipts for local calculation | Delivery, confirmed receipt or notification is a separate commission | Cannot prove the requested external state or isolate the outstanding action in F |

The clearest economies come from removing mandatory traversal, redundant persistence and rule duplication. Moving a hidden obligation to another client merely transfers its cost. Date boundaries in two calculation families and assessment propagation at two consumption points are immediate candidates for one explicit rule with multiple implementations verified against the same examples.

### 11.3. Addition and invalidation budget for a new series

This proposed allocation counts **independent decisions** under the assumption that existing generic computation, typed records and client primitives can be reused. Measuring files and edits requires an implementation trial.

| Code | New decision for G | Responsible role | What must change if that decision changes |
|---|---|---|---|
| N1 | Identify source assertions, cells, issues, footnotes and evidence | Source maintainer | Reinterpret affected anchors. Retain the prior interpretation for old releases |
| N2 | Define populations, units, grain, calendar, cumulative basis and breaks | Statistical domain owner | Requalify affected pairs and their descendants, including old and new sides of a break |
| N3 | Define revision precedence and when knowledge is closed | History owner with the requester | Re-select affected historical views. Keep frozen original selections for exact replay |
| N4 | Choose a qualified difference and numerical policy | Method owner | Recompute affected outputs and descendants. Unchanged source extraction may stand |
| N5 | Expose a reusable result and choose its retention boundary | Service owner | Verify identity, permissions and reopening. A new client should consume this contract directly |
| N6 | Choose product roles, mandatory coordinates, due dates and display | Product owner | Re-evaluate coverage and render affected books. A purely visual change can reuse numerical evidence |
| N7 | Approve the actual set and any exceptions, authorize its intended transfer | Publisher and destination authority | Record a new decision or transfer. Changes of recipient alone need no new Q2 calculation |

For a quote from a supplied document only the relevant parts of N1 and N2 are needed. A conditional quarter adds N4 with an explicit pair. A historical quarter also needs N3. A reusable named series adds N5. A regular issued set adds N6 and N7. A new statistical method should introduce a rule and its tests once. If a new client or a second procedure must reimplement the Q2 calendar or read footnotes independently, the proposed economy has failed.

**Smallest change example.** With cumulative values at March, June and September, a correction confined to the June total affects Q2 and Q3 if March and September remain fixed and comparable. Their changes have opposite signs. Q1 is unchanged. This follows by subtraction and is a proposed invalidation test. If the correction also rebases the population, the local shortcut is no longer justified. Recheck the whole affected comparability segment. A style edit requires no such statistical recomputation.

### 11.4. What still requires a decision or a new experiment

| Code | Open question | Provisional position | Discriminating evidence and destination |
|---|---|---|---|
| O1 | Which evidence establishes a bridge for a change in firms? | Hold the quarter pending an identified comparable pair | A real release with an authoritative recast and an independently calculated comparison. Statistical domain and product owner |
| O2 | Are supplied literals covered by a records-only instruction? | Distinguish inventory lookup from input eligibility | Present B07 and B08 to the requester and require both instructions to be expressible. RESE-009 |
| O3 | Where should effective rules be defined? | One contract per statistical rule, checked on every supported route | Add G to two clients and trace independent edit points for the date, note and assessment rules. RESE-008 |
| O4 | How should a person see contradictory results? | A usable subset, the first blocker, unsupported claim and permitted next action must remain discoverable | Test an expired lease, two unknown datasets, GX3 vs GX6 and an ambiguous delivery. RESE-009 |
| O5 | Where does sharing stop saving work? | Prefer sharing only after equivalent permissions and evidence are established | Vary masks, sizes, latency, memory limits and cancellation points under the same correctness requirements. RESE-010 |
| O6 | How durable is a transfer beyond one host? | Treat local read-back as local evidence | Repeat F through a second host with permission changes, concurrent writers and restart. RESE-011 |
| O7 | Is the complete product safe to replace? | D establishes a partial draft and decision criteria | Use a full expected population, an independently checked reference workbook and mutations of the newest required row, method, identity and delivery. RESE-012 |

The membership of the required core, treatment of late or withdrawn data, permitted exceptions, evidence retention period, who may approve, and whether destination confirmation or personal acknowledgement closes delivery remain product decisions. A technical default must not silently decide them. Package boundaries and response layouts remain separate design questions.


## 12. Local verification and its boundaries

### 12.1. Reproduce the two central discrepancies

Run the following with the studied checkout's `src` on the import path and dependencies available. This is a standalone diagnostic example. The synthetic rows deliberately start with complete input assessments. They do not model an independently verified release. The comparison uses the internal scientific calculation, the explicit time-series converter and two public default action goals. Section 4.4 gives the public single-action controls.

```python
from decimal import Decimal as D
from collections import Counter

from stratbox.sdk import DataSpace, Goal, Request, StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.calculations import calculate_flow
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.harmonisation.evaluate import convert
from stratbox.shared.data.period_conversion import PeriodConversion, convert_series
from stratbox.shared.data.timeseries import TimeSeries
from tempfile import TemporaryDirectory


def row(end, amount, ref, **changes):
    values = dict(metric="investment", measure_kind="flow", basis="ytd",
                  unit="RUB", scale=D(1000), subject="RU",
                  subject_namespace="iso3166-1", perimeter="firms-A", dimensions={},
                  definition_identity="investment", methodology_identity="survey",
                  reference_identity="geo", value_status="reported",
                  frequency="quarterly", period_kind="interval",
                  period=("2026-01-01", end), value=D(amount),
                  evidence_ref=ref, footnote="firms-A")
    return dict(values, **changes)


def data(left, right):
    return SourceDataset("fixture.investment", (left, right),
                         assessment=Assessment("complete"))


def strict(source):
    return calculate_flow({"observations": source},
                          {"semantic_profile": "scientific"}, {})["dataset"]


a = row("2026-03-31", 100, "a")
b = row("2026-06-30", 260, "b")
q = PeriodConversion("quarterly", "difference")
if __name__ == "__main__":
    counts = Counter()
    for day in range(1, 31):
        end = f"2026-06-{day:02d}"
        d = strict(data(a, row(end, 260, "b")))
        assert d.rows[-1]["period_end"] == "2026-06-30"
        assert d.rows[-1]["value"] == 160
        series = TimeSeries({"metric": "investment"}, ("2026-03-31", end),
                            (100, 260), "thousand_RUB", "quarterly", "flow_ytd",
                            assessment=Assessment("complete"))
        try:
            status = convert_series(series, q)[0].assessment.status
        except Exception as exc:
            if str(exc) != "timeseries.invalid_periods":
                raise
            status = str(exc)
        counts[d.assessment.status, status] += 1
    print(counts)
    with TemporaryDirectory() as root, DataSpace.open(root, mode="offline") as space:
        for right in (b, row("2026-06-29", 260, "b"),
                      dict(b, reference_identity=None)):
            source = data(a, right)
            request = Request((
                Goal("flow", action="operation.calculate.flow",
                     inputs={"observations": source}),
                Goal("recipe", action="scenario.analysis.prepare",
                     inputs={"dataset": source},
                     parameters={"calculation": "operation.calculate.flow"}),
            ))
            with space.run(request) as run:
                print(run.manifest["outcome"])
                for key in ("flow", "recipe"):
                    goal = run.goal(key)
                    assert goal.accepted("dataset"), goal.diagnostics
                    result = goal.output("dataset")
                    print(key, result.rows[-1]["value"], result.assessment.status)
```

The observed counts on the studied commit were 29 pairs of `complete` and `timeseries.invalid_periods` and one pair of `complete` and `complete`. The three managed runs reported complete coverage. Both live assessments were complete in the first two runs and unknown in the third. The program asserts the observed permissive behavior for reproduction. A future acceptance test should invert the endpoint expectation for the first 29 dates and prevent the third summary from dropping the unknowns.

### 12.2. Test scope and disconfirming evidence

The local environment was Linux with CPython 3.12.16, pytest 9.2.0, openpyxl 3.1.5, XlsxWriter 3.3.5, xlrd 2.0.2, xlwt 1.3.0, dbfread 2.0.7 and olefile 0.47. Use an isolated environment with those dependencies. The following Bash selections reproduce the three invocations from the repository root, with the package and repository on the import path. Each invocation is independent.

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export PYTHONPATH="$PWD/src:$PWD${PYTHONPATH:+:$PYTHONPATH}"
python -m pytest -q -p no:cacheprovider --disable-warnings --tb=short -rsf \
    tests/actions_target/test_{operation_transitions,goal_compilation,named_goals}.py \
    tests/core_target/test_{fulfillment,fulfillment_storage,destination_fulfillment}.py \
    tests/integration/space/{test_goal_planning,test_transition_readers,test_universe_transitions,test_fiscal_goals,fns/test_goal_cancellation,fns/test_goal_matrix}.py \
    tests/integration/standard_routes/test_{cbr_worksheet_goals,economic_marts,product_lifecycle}.py \
    tests/forecasting

python -m pytest -q -p no:cacheprovider --disable-warnings --tb=short -rsf \
    tests/integration/space/test_anchored_readables.py \
    tests/integration/standard_routes/test_{period_conversion,numerical_grain}.py \
    tests/unit/shared/qualifications/test_relation_signatures.py \
    tests/domains_target/test_scientific_calculation_profiles.py \
    tests/integration/space/fns/test_reference_routes.py

python -m pytest -q -p no:cacheprovider --disable-warnings --tb=short -rsf \
    tests/actions_target/test_catalog_census.py \
    tests/integration/standard_routes/test_product_notifications.py \
    tests/core_target/test_{notification_actions,effect_claims_and_recovery}.py
```

| Code | Selection | Passed / failed | Boundary |
|---|---|---:|---|
| V1 | Actions, fulfillment, planning, space, worksheets, products and forecasting | 110 / 2 | Request policy and cold worksheet alignment failed |
| V2 | Anchored renditions, period conversion, grain, relations, scientific profiles and references | 42 / 2 | Two managed rendition tests failed |
| V3 | Catalog, notifications and effect recovery | 53 / 0 | Covered the selected product and effect fixtures |
| V4 | Combined baseline | 205 / 4 | 209 selected tests. Independent experiments and diagnostic variants are excluded from this total |

| Code | Failing test on unchanged code | Last confirmed behavior and first unmet expectation | Separate local intervention |
|---|---|---|---|
| V5 | `test_separate_and_joined_execution_have_identical_facts_and_less_work` | Goal construction succeeded. Narrower request construction failed before the comparison | Narrow reused goals, freeze the archive. Comparison passed, section 6.4 |
| V6 | `test_combined_and_cold_worksheet_routes` | Imported tables equal. Combined share and alignment returned partial before the final two assertions | Recognize the exact source digest representation for that fixture only. Final assertions passed, section 6.3 |
| V7 | `test_managed_review_and_provider_free_restart` | Pending draft and confidence checks passed. Expected review-required rejection gave `acceptance.coherent_outputs_missing` before the later restart | Isolate the bound parameter inconsistency. The expected rejection and the later restart passed, section 3.3 |
| V8 | `test_named_drafts_share_provider_and_review_retains_only_the_rendition` | One provider call and equal drafts. Getting `group` from the reviewed build raised `KeyError` | The same parameter intervention let retention and replay assertions pass, section 3.3 |

These interventions modified only the conditions of isolated diagnostic processes. They are evidence about the point of divergence. They do not count as fixes, as extra passing baseline tests or as approval of a particular repair.

### 12.3. Strength and limits of the evidence

1. **Repeated controls** include native and aligned dates, reopening from records, joint worksheet extraction, qualified density routes, early versus late forecast calculations, and standalone versus joint macro builds. Their figures above come from local execution at the stated commit.
2. **Additional discriminators in this study** include the full June endpoint sweep, a note-only change, checking live derived assessments against two named results, mixed per-goal policies and cancellation during extraction, a one-person denominator change consumed by another model, same-amount revisions, explicit membership alternatives, the handover ablations and independent inspection after a lost write response.
3. **Independent checks** use exact intervals, base-unit arithmetic, rational threshold comparison, input-driven cell expectations, explicit membership and prior expected file identities. Equal outputs from two routes that share a rule establish consistency only. The June sweep illustrates why the distinction matters.
4. **No live-release claim.** The inputs were controlled fixtures or synthetic variants. Actual publisher notes, a certified population bridge, historical archive closure, complete production coverage, real approval and external delivery were outside the experiment. No full-suite result, host-independent performance estimate or cross-platform durability conclusion is implied. The changes proposed here require their own verification.

## 13. Findings for review

| Code | Conclusion | Conditions | Evidence and counterexample | User consequence | Destination after review |
|---|---|---|---|---|---|
| R1 | Bind the requested method, permitted result or mandatory procedure with common checks | Different substitutions are legitimate for different tasks | Equal G outputs across calls, SV2 rejects different facts, SV3 blocks reuse. One supplied pair needs no search | A short calculation stays small and a prescribed review stays enforceable | Target WHAT and Target HOW, RESE-008 and RESE-009 |
| R2 | A quarter requires a comparable cumulative contribution and exact endpoints | Additive flow, matched coverage and revisions, correct calendar and scale | 260 − 100 = 160. Recast Q1 of 130 gives 130. June 29 cannot establish June 30 | Keep input totals when a quarter is unsupported | Science, Current HOW for tested gaps, Target WHAT |
| R3 | Carry assessment to the actual reader | A statistical output requires evidence of its suitability | Two unknown datasets yielded a complete summary. A file listing may legitimately lack statistical assessment | Successful delivery no longer implies complete statistics | Current HOW, Target HOW and RESE-009 |
| R4 | Share work only across compatible obligations | Equivalent permitted inputs and independently verifiable outputs | Three reads became one, then two under a changed constraint. Damaged arrears left valid debt | Less repeated work without losing useful independent results | Current HOW, Target HOW and RESE-010 |
| R5 | Permit derived records with declared parents. Keep integration optional | Sufficient direct evidence or a pinned integrated basis | Equal density across three routes. The same displayed 3.00 led to opposite threshold outcomes | Reuse the right value and preserve its actual explanation | Science, Target WHAT and RESE-008 |
| R6 | Resolve history before selection and preserve its basis | Historical, restated or replayed use matters | 110 and 132 shared a cutoff label. Equal amounts still had different decisions | An old result remains explainable after correction | Science, Current HOW and Target WHAT |
| R7 | Define core membership independently of observed rows | Recurring products with a stable minimum | A blank dropped a row at 3/3. With history it produced 7/8. Zero gave 8/8 | A shrinking denominator cannot silently qualify a replacement | Product owner, Target WHAT and RESE-012 |
| R8 | Separate the release, transfer and notice decisions | Another party will rely on an edition or an effect may be repeated | A lost reply left four correct files. Four files also survived a corrupt mixture | Confirm the right state and retry only what remains outstanding | Target HOW, RESE-011 and RESE-012 |

## 14. External sources and the specific claims they support

- **[S1]** [W3C, The RDF Data Cube Vocabulary, cubes and observations](https://www.w3.org/TR/vocab-data-cube/). Dimension values identify observations within the cube. Attributes such as units, multipliers and observation status qualify the data. Section 2 uses this distinction without prescribing an RDF implementation.
- **[S2]** [W3C, PROV-DM, entities, activities, derivations and agents](https://www.w3.org/TR/prov-dm/). Derivation connects a generated entity to its basis. Activities and responsibility can be represented separately. This supports separating an output, its computation and accountable use.
- **[S3]** [Eurostat, European Statistical System handbook for quality and metadata reports, comparability over time](https://ec.europa.eu/eurostat/documents/3859598/13925930/KS-GQ-21-021-EN-N.pdf#page=287). A change in the population covered or in methods may break comparability and require linking information. The two possible Q2 values in section 4 are the study's own counterexample.
- **[S4]** [FRED, Real-Time Periods](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html). The same historical observations can be viewed according to information available at different dates. Section 8 separately tests the distinction between publication time and a local sequence.
- **[S5]** [RFC 9110, section 9.2.2, Idempotent Methods](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). Automatic repetition of a non-idempotent request requires a basis for treating the operation as idempotent or knowing the earlier request was never applied. This supports the recovery question in section 10 by analogy.
