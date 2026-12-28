# From user goals to verified results in Stratbox

**RESE-002 · 28 December 2026 · Research · Invocation, route selection, execution, evidence, sharing and recovery**

**Two ways of asking for a result are equivalent only for the promises that both can prove.** A direct call, a managed task and a notebook agreed on the same bank observation. They differed in what they fixed before execution and what they left available afterward. On a six-sheet workbook, combining three requests reduced three physical workbook reads to one while preserving all three tables. One result still had a coverage restriction. In a separate experiment the system cancelled both goals after a shared write and correctly retained a file. A single status cannot answer all three questions.

This study examines the public core at Git commit `ba5fe9512f6d78f48f1302aa0f62aec7d4f9cb1c`. It distinguishes implemented rules, assertions in tests, observed local behavior, and proposals for a common execution model. Across 662 selected tests, 654 passed, six failed and two lacked publisher corpora. The controlled measurements used 36 fresh processes plus a separate check of the reproduction example. Section 13 identifies the failure boundaries and assumptions. The proposed guarantees, interfaces and changes remain research. They confer no new rights to access data, publish a result or repeat an effect.

## Contents

1. **What the experiments establish** — Decide which guarantees can already be relied on within the tested scope.
2. **How a request becomes work** — Distinguish the four action levels, goals, tasks, plans, attempts and receipts.
3. **Which entrances are equivalent** — Compare the direct and managed paths, all eight notebook tasks and a machine client.
4. **How input selection survives a change** — Follow four different reviews through replacement, revalidation and execution.
5. **How the planner chooses and shares work** — Inspect alternative routes, constraints, common inputs, cost and finite search.
6. **What survives joining the FNS registers** — Separate physical savings, statistical coverage, storage and restart.
7. **What a workbook contributes to three goals** — Count actual worksheet reads, test controls and locate the first failure.
8. **Where the notebook promise begins and ends** — Compare one observation across three entry points and test a change after review.
9. **How failure and cancellation propagate** — Trace shared demand, writer failure, resource pressure and late cancellation.
10. **When a downstream result is equivalent** — Change a territorial perimeter, a formula identity, a national zero and a release.
11. **How to measure the cost of a result** — Compare separate, joint and offline work with explicit units and controls.
12. **A proposed common model** — Specify the minimum evidence, optimization rules, ownership and recovery decisions.
13. **How to reproduce and challenge the findings** — Run the scoped checks and reconstruct each controlled intervention.
14. **What to preserve and what remains open** — Separate established guarantees from decisions that still have material consequences.
15. **External sources** — Find the independent basis for the comparison concepts and measurement conventions.

## 1. What the experiments establish

### 1.1. The most useful unit of comparison is a named output and its obligations

| ID | Finding and status | Discriminating observation | Consequence |
|---|---|---|---|
| F1 | **Observed.** The same computation can sit inside different promises. | A direct refresh returned a Form 135 observation. The managed task also retained a CSV and a workbook. The notebook adapter returned the same managed files on the same data. | Compare the statistical cell, accepted output, persistence and delivery separately. |
| F2 | **Observed.** A preview can describe a route, bind a choice, or expose a pending check. | An exact worksheet review refused a changed edition. An ordinary form task accepted a replacement after preview. A remote route remained bound while its as-yet unread body changed. | Show what was fixed and what remains to be established at execution. |
| F3 | **Observed.** The greatest reduction in repeated work in the worksheet example occurred during planning. | Three extractions became one. The underlying coordinator reported zero avoided invocations in both cases. | Measure the work removed before submission separately from work shared by the executor. |
| F4 | **Observed.** Fulfillment, coverage and persistence can move independently. | Five FNS goals succeeded with three restricted assessments. Retaining only one register supported two of the five goals offline. Retaining the second supported all five. | Make the intended replay an explicit part of the storage decision. |
| F5 | **Observed.** Cancellation withdraws demand. Evidence of an already committed write survives. | In one run two cancelled goals exposed one retained group and zero live datasets. In another, a requested ZIP kept the writer active after the source goal was withdrawn. | Explain remaining dependents and confirmed effects before offering a retry. |
| F6 | **Observed.** An input can satisfy one use and fail the next. | Three Bank of Russia worksheet cases stopped at alignment preparation. Reopening derived Form 135 records reached an XLSX verifier that declined the result. | Test the producer together with its next public consumer. Preserve the earliest diagnostic. |
| F7 | **Observed.** A finite planning budget can determine which correct answer survives. | With two independent sources and four allowed search joins, reversing the goal order exchanged the winner. Eight joins admitted both. | Expose allocation rules and unresolved work. Treat exhaustion separately from missing data. |
| F8 | **Observed.** Content agreement can cross attempts. | Regional and national results from separate calls with matching evidence passed the four-book publication check with partial publication explicitly enabled. Changing one source field broke the agreement. | Decide whether a release needs a common evidence basis, a common attempt, or both. |

### 1.2. The proposed decision for Stratbox

Keep direct actions, managed questions and notebook tasks as useful entrances. Give them a common way to describe **which output was requested, on which evidence, under which policy, with which remaining obligations**. A caller selecting a method should retain control of the method. A caller selecting an outcome should be able to inspect the choice of method. A task may impose additional selection, packaging and recovery duties. Each can reuse the same execution and acceptance mechanisms where its obligations allow.

A material distinction follows. A plan with a cheaper path to the same numerical answer can still be wrong if the caller requested an original, a specific edition, a calculation to be performed again, an independently verified workbook or a particular destination. Conversely, making every caller acquire a publication, store every intermediate and create a release would erase the main benefit of the existing design.

### 1.3. Evidence strength

**Observed** means a local run or count on the stated implementation. **Implemented** means an inspected rule, qualified by its actual entry point. **Expected** identifies a test assertion or documented example. **Proposed** identifies a design choice. **Open** means the available evidence permits materially different answers. Sections 6–11 give the controls. Section 13 identifies the runnable checks, failures and limitations.

A test can establish that two paths preserve the same answer even when they share the same underlying formula. Hand-calculated values, changed inputs, independent file readers and forced failures supply different kinds of evidence. No frequency of success in these synthetic cases estimates the probability of success on a publisher archive.

## 2. How a request becomes work

### 2.1. Definitions, requests and occurrences have different identities

| ID | Entity | What it fixes | Example and boundary |
|---|---|---|---|
| C | Command | A procedure with typed inputs, parameters, outputs and conditions. Domain binding may select a specialized method. | `command.product.verify` checks an exact representation. Decoding or rendering alone cannot satisfy that check. |
| O | Operation | A reusable functional result with one coherent alternative of calls, checks, roles and effects. | `operation.product.render` accepts a dataset or view and returns a verified representation with its assessment. Saving is separate. |
| S | Scenario | An authored purpose composed of work whose required outputs and duties are known. | `scenario.series.refresh` accepts different stages of a series. A caller supplying a dataset has already made different commitments from a caller asking for acquisition. |
| K | Cascade | An authored relationship among scenario results and their completion requirements. | `cascade.marts.build` requires both regional and macro completion and passes exact regional evidence into the macro call. |
| I | Invocation | An action chosen for this call, with target, arguments, requested outputs, constraints and selected catalogue. | An invocation can start at any supported action level. A request to compute a ratio selects an algorithm more tightly than a request for a table containing it. |
| G | Named goal | One addressable demand for a result or one admitted explicit action. | `Goal('share', result='records', table='overdue_share.rub', …)` can succeed independently of a sibling. A goal key is local to the request. |
| Q | Set of goals | Finite demands, named references, read authority, time cutoff, retention policy and limits. | A `Request` may share a source and branch. The goals can have different success and coverage states. |
| U | Managed occurrence | A concrete target, issue, output and method after a scope has been expanded. | One annual population question can produce many occurrences. One occurrence can require several companion files. |
| T | Task | A client-facing recipe with a selection, defaults, required capabilities, coverage unit, expected products and policy. | `banking_forms` selects forms, dates and banks. Its seven peers have different units of completion. |
| P | Plan or reviewed binding | A closed action plan, a normalized space request, or an observed choice of inputs, depending on type. | A `PreparedPlan`, `SpacePlan` and `SpaceReview` differ in section 4. |
| R | Run and attempt | Execution of a specific request, including child runs, logical commands and physical work. | One parent run can own many child run IDs. One handler invocation can serve multiple logical consumers. A delivery attempt has a separate identity. |
| V | Accepted use | A value admitted for a defined consumer, purpose and scope, with evidence of that decision. | A retained source can support projection. Use in a historical comparison requires a further check. |
| E | Receipt | Evidence of a specific event or outcome at a particular boundary. | A stored member, a verified edition, a consumed stream and confirmed recipient storage answer different questions. |

The distinction between reusable work and an occurrence of that work is also explicit in OpenLineage [E1]. Stratbox needs finer distinctions within one occurrence because a run may contain several goals and a goal may own several effects.

### 2.2. Execution map and boundaries of responsibility

The diagram shows the principal decisions. A managed step can call the action service, run a domain projection in the space writer, or perform a storage operation. Arrows label the movement of responsibility. They do not imply that every path visits every node.

```mermaid
flowchart TD
    A["Direct caller"] --> B["Choose action and arguments"]
    N["Notebook task"] --> T["Apply task options and access policy"]
    Q["Managed question"] --> P["Normalize goals and scope"]
    T --> P
    P --> D{"Which route?"}
    D -->|Named goals| G["Bind inventory and shared dependencies"]
    D -->|Occurrences| U["Resolve each unit and method"]
    D -->|Analytical or fixed| H["Stage task inputs or dispatch operation"]
    G --> W["Space writer checks the chosen route"]
    U --> W
    H --> W
    W -->|Action required| B
    B --> C["Prepare and validate action plan"]
    C --> X["Admit commands and execute producers"]
    X --> Y["Accept each required use and effect"]
    Y --> L["Return scoped values and diagnostics"]
    L -->|Managed consumer| J["Project, retain and verify requested members"]
    W -->|Local work or verified reuse| J
    J --> M["Record goals, coverage and durable references"]
    M --> F["Offer selected members when requested"]
    F --> Z["Reconcile recipient evidence"]
```

**Action ownership.** The standard catalogue and method bindings describe supported work. The action compiler expands a bounded composition and carries required checks, effects and output relations. Core validates the bound plan, admits work, schedules commands, handles value lifetimes and checks each logical use. Domain rules determine the true issue, fields, controls, compatible scopes and permitted calculations.

**Managed ownership.** The space knows local inventory, route placement, policy, editions, compatible receipts and writer state. The named graph is assembled before its individual action plans. The space execution loop submits those plans as their inputs become usable. Some decisions are implemented directly in managed producers. For example, projecting a native workbook table can call a domain calculation without registering another Core command for that calculation.

**Client ownership.** The notebook supplies a task, options, environment and an action to take now. Its progress display may fail while the task continues. Actual evidence comes from the action, space or destination that owns the corresponding decision. A machine client can display the same facts without reproducing the calculation or acquiring independent authority.

### 2.3. Four counts that cannot substitute for one another

The joint Bank of Russia example in section 7 had **three goals, five managed steps, two submitted actions and five invoked commands**. Five managed steps and five invoked commands happened to be equal. The managed steps were one source admission, one extraction and three projections. The submitted actions were material inspection and extraction. In contrast, the initial five-goal FNS run retaining both register inputs admitted 18 managed steps and submitted 15 actions. It executed 44 commands in the measured runs. One step can issue several actions. Another can project a table locally.

A separate hierarchy applies to effects. Producing one verified CSV might require a companion descriptor for transfer. A ZIP can hold that pair and a panel. A recipient can confirm the ZIP as one object. No single count of files, actions, goals or observations describes those four obligations.

## 3. Which entrances are equivalent

### 3.1. Compare only the obligations that the consumer needs

Let `P` be the questions a particular consumer is entitled to ask of a result. Two routes are equivalent for `P` on a given input if both are admissible, both satisfy the required checks, and their answers agree for every question in `P`. To claim interchangeability over an input class, test refusal, missing values and external effects as well as successful examples. An unsupported route is outside that class. Two missing outputs do not establish equivalence.

| ID | Question in the comparison | Minimum basis for agreement | Common false positive |
|---|---|---|---|
| A | Were the same inputs permitted and chosen? | Series, issue, edition or observation policy, availability cut, selection and authority. | Same URL or path after a correction. |
| N | Is it the same observation or calculation? | Measure, time, unit and scale, population, territory, dimensions, value or absence status, method and operands. | Two printed zeros, one of them a blank or rounded small amount. |
| Q | Is its use justified to the same degree? | Expected set, actual coverage, controls, exclusions, qualifications, references and unresolved findings. | Equal values with different territory evidence. |
| B | Is the representation interchangeable? | Required schema, order, precision, layout, companions and, where required, exact bytes. | Two workbooks with identical visible cells and different native precision. |
| S | Is the same evidence available after closing? | Member identities, descriptors, durable location, retention scope and verified reopening. | A live in-memory object and a retained table with the same rows. |
| D | Was the same effect confirmed? | Destination, member set, attempt, condition, agreed level of acknowledgement and unresolved effects. | A local ZIP and a confirmed copy at its destination. |
| X | Do changes or failures have the same consequences? | Rebinding rule, admission and cancellation scope, retry and partial-result policy. | Two routes agreeing only when nothing changes. |
| W | What did it cost? | A comparable workload, scope of accounting, time, resources and actual work. | Three logical goals interpreted as three physical reads. |

A caller may need only N and Q after establishing A. Someone reproducing a prior report may require A, N, Q, B and S. D becomes essential when there is a destination. W measures efficiency after establishing the applicable equivalence. An optimization that silently loses Q has changed the answer.

### 3.2. Equivalence matrix for the public entry points

| ID | Entrances compared | Shared promise under stated conditions | Additional or different promise | Evidence and verdict |
|---|---|---|---|---|
| M1 | `StrategyBox.invoke`, `submit(action)` and `prepare` followed by `run(plan)` | A bound action evaluated under the same catalogue, activation, effective inputs and constraints. | Caller controls the time of preparation and observation. Async submission exposes a handle. Separately prepared work has a different timing boundary. | Same preparation and submission functions. Compare accepted uses, diagnostics and effect records. New calls create new runs. |
| M2 | Direct operation and named result | N and Q when target, parameters, projected input and qualifications match. | The named route may select, project, retain and compose. A direct operation can start after those choices. | The two FNS regional facts and panel bytes agree. A direct call to a domain evaluator alone omits public admission. |
| M3 | Explicit action goal and direct call | A supported action with the authorized inputs and options can use the same action engine. | A named request restricts actions and nested recipes. Two identical explicit calculations can share one graph node. | The Ministry of Finance flow case shares one calculation. Direct publication authority cannot be inferred. |
| M4 | `space.build`, a named `Request` and a fixed operation | Selected outcomes can overlap after normalization. | Some builds imply retention of the output. Fixed execution can require the operation to run again even when retained bytes are available. | Inspect the actual task, normalized goals and policy. Repeated Form 101 selection and forced extraction give different action traces. |
| M5 | `space.run(task)` and `space.submit(plan).result()` | The same managed dispatch and writer gate for a common binding. | Admission time, observation, timeout and cancellation can differ. Inventory may change while a submission waits. | Equivalent under stable inputs and normal completion. A wait timeout alone settles no work. |
| M6 | Notebook task and managed analytical task | The ordinary adapter calls managed prepare, preflight and run or submit. | Workspace checks, options, user confirmation, progress, reopening and file presentation belong to the client or host. | Observed file equality on Form 135 in the same execution profile. No blanket equivalence for every environment. |
| M7 | Notebook primitive and full notebook task | A bounded stage can reuse the same action definition. | Inventory expansion, mandatory members, cross-period selection, output formatting and delivery remain separate. | Seven primitive invocations are a narrower test than the eight task templates. |
| M8 | Named set, `sources_batch` and authored cascade | May consume compatible evidence. | Named results have graph dependencies. Batch members have required flags and independent receipts. Cascades declare their own calls and completion rules. | A partial batch, partial named set and failed required composition can all contain useful values. Their success policies differ. |
| M9 | Direct economic cascade and standalone national scenario | One national book on the same records, horizon and country evidence. | The cascade also requires regional books. The standalone call can resolve the regional matrix without rendering them. | Identical national workbook and audit in section 10. Only a verified pair can be published by `publish_marts`. |
| M10 | Managed regional task and economic cascade | Some source facts and statistical rules can coincide. | Task profiles, input preparation, number of outputs, coverage evidence and publication contracts differ. | A regional task receipt provides no proof of national production. |
| M11 | Machine projection and in-process result | A bounded projection can expose a plan, status, evidence identifiers and permitted result metadata. | A page may omit rows, diagnostics or values. Object lifetimes and storage capabilities remain explicit. | Compare the fields and page coverage exposed by the projection. No full remote client trial is implied. |

### 3.3. The actual choice of entrance is narrower than the catalogue

A count over `catalog_snapshot().actions.definitions` found 186 standard definitions. Every one has at least one declared input and output. The name gate for an explicit `Goal(action=…)` in `actions/preparation/selection.close` accepts 21 identifiers in this catalogue before input checks. This count includes the separate sets for delivery and bounded composition.

| ID | Kind | Catalogue | Eligible names for an explicit action goal | What remains to check |
|---|---|---:|---:|---|
| C | Command | 108 | 4 | Material inspection, publication scan, issue selection, product verification. Actual types and source authority still apply. |
| O | Operation | 66 | 14 | Four calculations, three observation operations, three extraction operations, record opening, rendering and two delivery forms. |
| S | Scenario | 9 | 2 | Series refresh and analysis preparation under the restricted supplied-input rules. |
| K | Cascade | 3 | 1 | Supplied members of `cascade.sources.refresh` under finite limits. |
| All | Standard definitions | 186 | 21 | A name match is necessary only on this explicit path. Result goals can cause additional actions internally. |

For instance, `operation.series.acquire` is available as a producer selected for a result. It is absent from that explicit goal list. Conversely, `DataSpace.prepare` redirects a top-level request for `cascade.sources.refresh` toward the direct action API or a managed batch. In a named request, `composition.check_composition` can admit the same cascade name with bounded in-memory members. A member attempting to add an ambient destination, ingestion or a release procedure fails the guard. Offering a transfer directly as a space task also requires a different entrance. These distinctions are meaningful access and lifecycle choices.

### 3.4. Where a caller has already chosen the route

`StrategyBox.intent` normalizes an action identifier or an invocation against a selected snapshot. `prepare` retains the binding of the resulting plan. `_submit_prepared` hands it to the execution service. `actions/preparation/verification.validate_catalog_binding` checks the authored calls, conditions, bounds and required members against that catalogue. A matching fingerprint alone cannot authorize an arbitrary method or remove a required check.

For direct actions the caller chooses the outer operation. There can still be a recipe decision, a specialized command method and input alternatives. A named question gives the planner additional freedom to choose the starting evidence and share it. The analytical task may make other decisions before calling the same operation. Comparing these routes at their common consumer is more informative than counting how many functions they share.

## 4. How input selection survives a change

### 4.1. Four different things called a review

| ID | Object | Checks completed at this point | Check at launch | What remains open |
|---|---|---|---|---|
| PR1 | `StrategyBox.preflight` report | Preparation, resolvable methods, dependencies and capabilities within reporting bounds. Check states include ready, deferred and blocked. | Submit a plan or action. The report itself is informational. | Actual I/O, scientific acceptance, capacity at admission and effects. Inspect truncation. |
| PR2 | `SpacePlan` | Task, frozen arguments and digest, session binding, catalogue and placement. Some plans include normalized occurrence goals and policy. | `DataSpace._plan` checks these identities. The dispatcher can resolve inventory again. | The selected occurrence may change between calls. |
| PR3 | `SpaceReview` with a witness | Selected routes or occurrence signatures and their pending checks in the observed scope. | Passing the review to `run` or `submit` extracts its witness. Under the writer gate the executor resolves again and compares before performing the corresponding work. | Body verification, future remote data, scientific validity and late effects. |
| PR4 | Analytical task review without a witness | Decisions such as admit, fetch, compute, restore, conflict or reuse for the reviewed task. | Submit the plan to make a fresh decision. Passing this review as an executable object raises `space.exact_goal_review_required`. | The review alone supplies no exact choice guarantee. |

An already materialized, validated snapshot is a separate possibility. `pin_records` reads selected CSV bytes, checks the declared input conditions and returns a snapshot for the economic actions. Subsequent execution checks the supplied snapshot. This is stronger evidence about the actual CSV content than a plan mentioning a file to be acquired later. It still relies on the truth of caller-provided availability metadata.

### 4.2. How the witness is constructed

**Named goals.** `sdk/space/planning/named.intent` checks references and closes goal demands against the catalogue. `bind` reconstructs the intent, inspects permitted positions and reconciles candidate editions. `actions/preparation/lowering.lower` fingerprints the session and request binding, access digest, selected entrance identities, pending checks, rejected alternatives, masks, dependencies, owners and output indices. A local retained entrance includes its immutable key and hash. Execution builds the graph again. A mismatch raises `space.binding_changed` before `Execution.drive`.

**Occurrence goals.** `sdk/space/planning/objectives.resolve_goals` expands scope and signs each unit using its target, issue, chosen work, members, alternatives, incoming stamps and digests, validation and producer. `execution/goals.execute_goals` compares the resulting witness and raises `space.preview_changed` on a mismatch. The same file path can identify a different input. A stable path is insufficient evidence here.

**Ordinary task.** `SpaceReview.witness` requires a named or occurrence plan and one resolution. A decision list by itself has no such witness. The notebook adapter retains a review for display and submits the plan. A preview-only ordinary run closes the workspace. A subsequent run repeats preparation and review. The selected task may have additional protections for particular staged or explicitly approved files.

### 4.3. Change one item and hold the rest fixed

| ID | Intervention after review | Observed result | Interpretation |
|---|---|---|---|
| V1 | Add unrelated FNS records after reviewing the two retained native Bank of Russia tables. | Same witness. Both tables reopened successfully. | The tested binding was sensitive to the relevant choice. No global invalidation on this unrelated addition. |
| V2 | Retain a corrected edition with debt 1,252 and no overdue role. Keep the old review for both roles. | Fresh review showed one reuse and one missing. The old review raised `space.binding_changed`. | Successful review is a condition to recheck, never an inventory lock. |
| V3 | Execute the original normalized plan after V2. | The new debt was 1,252. Overdue failed with `goals.missing`. Overall execution was partial. | The reselected route avoided silently combining debt from the correction with arrears from the older edition. |
| V4 | Before V2 also review the same request pinned to the old full edition, then run that review after V2. | Witness unchanged. Both returned tables equalled the old pair. | A correction can coexist with exact replay where old references and bytes remain admissible. |
| V5 | Add a Form 101 ZIP to an initially missing technical occurrence. | The reviewed occurrence plan stopped with `space.preview_changed`. Running the plain plan converted once, yielding a primary CSV and its technical companion. | Same product principle as V2, different implementation and diagnostic. |
| V6 | Replace a 191-byte local DBF with another 191-byte DBF after a notebook task reviewed the incoming file. | Same plan digest and admission count. The task used the second file. | The notebook in this mode answers a current question. Section 8 tests the selected observation. |
| V7 | Change the still-unread SME JSON response at the same finite endpoint. | Preview was closed, had one fetch decision, one entry in `gaps` and zero requests. The reviewed run accepted valid changed bytes. A broken response failed at source admission under the same route. | Closed means no rejected route here. It cannot certify the future response. |
| V8 | Change only the FNS geography reference provider's reported identity in a controlled process after reviewing supplied native data. | The reviewed request still ran. Native rows and added values matched. The aligned identity changed through two property receipts. | A route witness does not enumerate every scientific dependency consulted later. This intervention isolates a dependency and does not simulate an actual reference release. |

### 4.4. What a user can legitimately approve

A review should say whether it covers **the request**, **the selected local occurrences**, **specific input bytes**, or **an already computed edition**. These can coexist within a single question. A queued task may have two fixed tables and one deferred acquisition. Calling that entire task “verified” loses the most important distinction.

A proposed policy is to make two launch modes explicit. *Resolve at execution* accepts a new eligible selection and reports any difference from preview. *Require reviewed selection* refuses a change to an essential witness. When the caller requires exact bytes for an unseen publication, first acquire and verify it, then bind the approved bytes. A preview of the publisher index alone cannot discharge that duty. For a dependent calculation one may also need to pin method, reference edition and scope. Section 12 gives the refusal and recovery rules.

## 5. How the planner chooses and shares work

### 5.1. Narrow the question before estimating its cost

| ID | Stage in the implementation | Decision and reason for refusal |
|---|---|---|
| S1 | `actions/preparation/goals.Request` and `ordered` | Freeze bounded arguments and references. Reject duplicate keys, invalid references, cycles, contradictory retention and reads outside the outer policy. An unspecified goal inherits the effective request policy. |
| S2 | `selection.close` | Resolve a concrete issue from the requested date, check the historical cutoff, target and input kind. Close requested fields, controls, profiles and property prerequisites. Return an explicit problem when the required member or scope is unsupported. |
| S3 | `sdk/space/planning/named._observe` | Distinguish supplied values, references to another goal, local pins, local inventory and external observations. Apply network authority, mode, requested reads and historical restrictions. An explicit supplied input is its own entrance. |
| S4 | `_joint_edition` and `_local` | Choose the relevant local edition before checking for the requested worksheet. Check scope, applicable profile, issue, source and availability. A ready or restorable file still needs byte verification. A stored projection cannot supply an original merely because its rows match. |
| S5 | `named.bind` | Reconcile sibling editions within the applicable partition. Avoid attaching a fresh unpinned download to an older local cut. When all affected members allow it and a sibling is missing, a common new observation can displace the local candidates. |
| S6 | `actions/preparation/sharing.choose` and `solver.solve` | Eliminate infeasible roots, form compatible combinations, merge equivalent work once and rank admissible alternatives. Preserve rejections and search limits. |
| S7 | `lowering.lower` | Emit producers, dependencies, independent projections and writer obligations. Bind each output to a value and zero or more writes. Preserve the requested order of results independently of the order of work. |
| S8 | `sdk/space/execution/named.Execution` | Admit ready nodes while capacity and demand remain. Prepare and submit action calls as inputs become available. Local operations can finish synchronously. Release parent values as their uses end. |
| S9 | `results/leases.goal_row` and `Execution.complete` | Check requested uses and writes, keep accepted values and durable members separately, derive goal and aggregate outcomes, record the witness and counters. |

These stages describe the named path. Occurrence planning uses a separate resolution of units, scope signatures and transition variants. Analytical tasks have their own preparation and selection. Sharing a solver does not make their candidate sets identical.

### 5.2. What the solver optimizes

The common solver works over finite alternatives. Each choice can have prerequisites, compatible facts, pending checks, priority and a list of physical work keys. Combining alternatives rejects inconsistent bindings and facts. Repeated work is counted once when its definitions agree. A cycle in one branch can leave another valid route. Truncating an unexplored frontier cannot establish a winner.

The implemented ordering in `actions/preparation/solver.Binding.rank` is lexicographic. It compares priority first, then the sums of effects, requests, bytes, decodes and writes in that order, then the selected steps. If peers at the best priority carry different fact sets, the solver can return `conflict` even if one route costs less. The controlled solver test has a cheap choice with an old boundary and a more expensive compatible alternative with the new boundary. Only the latter joins with the denominator. The two sides then pay once for the shared download.

There are three important limits.

1. **The adapter decides which facts reach the solver.** `sharing.Entrance.choice` supplies a read key, an estimated request for an external entrance, a local size where available, a possible parse and an estimated records write. It supplies no general scientific fact comparison. Dates, admissibility, version coherence and masks depend on earlier and later checks. The ambiguity guard in the generic solver cannot discover entirely omitted facts.
2. **The rank expresses an order of preference.** A size comparison precedes the decode count. A source size may be unknown. The named cost calculation cannot predict all index calls, verification overhead, final workbook writes or scratch pressure. In section 11 one selected FNS external occurrence accounts for both index and asset traffic.
3. **The optimum is local to the offered alternatives.** The occurrence path can prioritize an accepted group or a verified technical pair. The named path solves partitions. The analytical path may validate a whole previous product. There is no evidence of a single global optimizer across these choices.

`sdk/space/planning/routes.bind` illustrates why performing a requested operation and obtaining a requested outcome differ. Under an applicable reuse policy, previously accepted members can win. A fixed execution requirement preserves the computation even with an accepted output. The Form 101 test removes the supplied archive after retaining records and a technical pair. A repeated build returns the same primary references with no new actions. A required extraction runs again, reaches the same references and still cannot produce the missing original.

### 5.3. Conditions for sharing at four boundaries

| ID | Boundary | Conditions actually used | Counterexample to a broader rule |
|---|---|---|---|
| H1 | Named source partition | For ordinary series, target, resolved issue, supplied inputs including pins and format, ordered read policy, request network, cutoff and requested edition contribute to the fingerprint. | Identical workbook bytes with the second goal's read tuple reversed led to two admissions and two extractions. |
| H2 | Managed producer | Step kind, parent indices, action and context fingerprint. Required native fields and controls are unioned only within matching entrance and check groups. Projection, property, output and write contexts remain distinct. | Asking for two selected region–measure pairs gives no permission to manufacture their Cartesian product or persist a broader table. |
| H3 | Core physical invocation | Eligible reuse contract plus effective method, input and access identity, binding, invocation shape, dependencies, activation, providers and appropriate acceptance basis. | The same bytes in two different retained locations can carry different access or evidence requirements. Reusing an observation also needs a compatible freshness scope. |
| H4 | Reopening and product reuse | A verified group, exact receipt or checked task-specific reuse basis in the relevant store. | Matching a filename or task options cannot authenticate a changed manual input, a newer edition, a missing companion or an altered product. |

The separation between H2 and H3 is material. In the unbound standard catalogue **3 of 108 command definitions** declare `reuse.inflight_eligible`. Material fetch permits observation-scoped joining. JSON decode and formula calculation declare deterministic work with completion reuse. The remaining 105 base declarations lack this permission. Target specializations and mandatory runtime checks can change the effective result. This count cannot estimate a workload's reuse rate.

`core/execution/work/reuse.is_reuse_eligible` additionally checks method dependencies, limitations, provider roles, effects and applicability. `work/basis.build_key` includes the method and build, activated runtime, provider references, interpreter limits, effective parameters and acceptance context, with narrower rules for neutral physical work. A buffered acquisition's identity includes observation scope. A missing explicit observation can limit sharing to the run. An opaque identity can leave independent execution as the safe option.

At H2, a common source may be emitted just once even when the underlying workbook command has no general completion cache. A direct Core test reaches H3 instead. Two overlapping logical consumers of one 524,288-byte HTTP observation retained distinct source labels, one provider call and a single charge for the request and its wire bytes. This is stronger evidence about runtime sharing than a count of managed nodes.

### 5.4. What can be merged after parsing

A native mask includes requested fields and controls. A region constraint and a member constraint belong together. In the FNS test, one goal asks for M04 in region 71 and saves it. Another asks for M05 in region 01 in memory. The shared extraction succeeds. Each projection has one row. A subsequent records-only review reports reuse for the narrow request and missing for an unrestricted M04 question. This is a useful property to preserve across domains.

For added properties the graph orders smaller requests first. A previously requested strict subset may feed a larger set on the same projection, use and language selection. The FNS date-only computation can precede comparability because date is a prerequisite. A new geography edition affects another part of that proof. A change to a quantity rule would require its own dependency analysis.

A separate point concerns the order of `read_from`. In the controlled worksheet case, the reversed tuple caused duplicate work despite a common supplied material and the same set of positions. The inspected admission checks use membership and the source partition includes the tuple. This is a candidate efficiency issue. If order is intended as a preference, that preference must affect selection and be documented. If it denotes a set, canonicalize it once after validating authority. Collapsing unequal permissions merely because the data happen to be identical would be unsafe.

### 5.5. What the finite limits mean

The defaults for the named request are depth 32, requirements 4,096, alternatives 32 and joins 50,000. The default live-action window is 16. The allowed window is 1–256. These govern different things. A requirement limit applies to more than just the number of requested goals. It can stop graph construction before execution. The window limits outstanding managed tickets. It cannot certify memory fit, eliminate waits for a provider, or bound all worker and host activity.

The experiment in section 9 exposed order dependence across two independent partitions. An implementation which spends the remaining budget sequentially can legitimately return useful partial work. It should make the prioritization visible and distinguish a resource refusal from evidence that the source is missing.

## 6. What survives joining the FNS registers

### 6.1. Fix the statistical question before comparing plans

Two independent checks are needed. A regional wide-table case establishes concrete values. A finite publisher case exercises acquisition, selection, branching, retention and delivery. The second fixture deliberately contains geographical limitations. Treating the first example's complete panel as the expected status of the second would conflate the input populations.

| ID | Series and source observation | Requested contribution | Comparison coordinate | Period label and independent check |
|---|---|---|---|---|
| Y | `fns.1yur` on 1 December 2026 | Y2, entities in bankruptcy proceedings, using the R2 wide fixture | 1 December 2026 | November closes on 30 November. The supplied regional value is 243. |
| M | `fns.sme` on 10 November 2026 | M04, corporate microenterprises, using the R4 wide fixture | 1 December 2026 | The same November column contains 13,169. The native date remains 10 November. |

The regional parity check passes through direct alignment and rendering, a managed aligned pair and CSV panel, a ZIP offered in memory, and the period matrix. The representation agrees across the first two paths and the archive contains those panel bytes. The matrix preserves the original evidence coordinate and source date. A displayed November label establishes no date of availability. Reproducing a forecast made on 30 November would require additional information.

### 6.2. A five-goal request has two sources and different dependency types

| ID | Goal | Actual input and result | What must survive for this consumer |
|---|---|---|---|
| G1 | `legal` | Resolve the 1-YUR release, extract Y2 and align to the December boundary. | The aligned dataset for the panel. Keeping the native projection additionally enables disconnected regeneration. |
| G2 | `micro` | Extract M04 from the SME release and align it. | Its own projected and qualified dataset. The other SME goal can supply common native evidence. |
| G3 | `register` | Request the R3 table with M02, M04, M05 and M06 and the Q1 control. | Retained records group. A transient dataset alone cannot satisfy a downstream `group` reference. |
| G4 | `panel` | Consume the two aligned `dataset` ports and render a regional panel with partial output permitted. | A verified representation and the requested wiki retention. These are separate graph edges. |
| G5 | `package` | Offer a ZIP from the retained register group and the live panel representation. | CSV, corresponding descriptor and panel bytes within the lifetime of the offer. Recipient storage remains a separate request. |

The first full run with legal retention produced two source checks, two acquisitions, two extractions, three projections, two alignments and two records saves. It rendered and saved one panel and staged one ZIP. The five successful goals had **three restricted assessments** on legal, micro and panel. The register row and offer row had no separate assessment in the goal summary. The underlying R3 table in the control run had 44 rows, included Q1 and reported complete native coverage. A blank assessment field cannot be interpreted as a general certificate of statistical completeness.

### 6.3. Correct the comparison without editing the product

The unchanged test `test_separate_and_joined_execution_have_identical_facts_and_less_work` fails before the timed comparison. It reuses two goals from a normalized request whose inherited reads include records, originals and external. The new outer request permits only external. `Request.__post_init__` detects `goals.read_outside_policy`. This protects the access boundary. It gives no evidence that one execution method is faster.

The controlled comparison used the same two statistical demands, copied with an explicit external-only read tuple, and a third R3 goal with the same authority. Both separate and joined cases prohibited retaining originals, readables, records and wiki. Three sequential independent requests and one joined request produced equal series, issue, edition, rows, additions, coverage and table identities for all three goals. The counts for index requests, asset requests and extractions each fell from three to two.

The reduction was concentrated in the SME source. The large legal workbook still required one read of 64 sheets and 4,668 cells on both sides. The saved transport was 2,994 response-body bytes including the index, of which 2,919 were the duplicate SME material. The ratio of requests saved is a poor estimate of bytes or time saved.

### 6.4. Verify actual extraction of an archive member

To isolate decompression from acquisition, two legal goals requested Y1 and Y2 from the same ZIP. The controlled archive contained Part I, an intentionally unusable Part II and a text companion. Counting `ZipFile.open` only for the outer archive established which entry was opened.

| ID | Execution | Index requests | Asset requests | Part I opens | Part II opens | Projections | Alignments |
|---|---|---:|---:|---:|---:|---:|---:|
| Z1 | Two separate requests | 2 | 2 | 2 | 0 | 2 | 2 |
| Z2 | One request for both goals | 1 | 1 | 1 | 0 | 2 | 2 |

The joint mask contained `c01_1000` and `c08_1000`. Both aligned table identities matched the separate calls. An archive open counts a selected member access. It provides no general bound on compressed blocks, seeking or parser allocations. This control also shows why the failure of an irrelevant archive member need not block the selected table.

### 6.5. Persistence should be chosen from the next question

| ID | Evidence retained or altered | Observed execution of the next five-goal question | Why |
|---|---|---|---|
| R1 | Default first run retains R3 and the panel. Reopen offline from records. | 2 of 5 succeeded. Legal failed, panel and ZIP were blocked. Micro and register succeeded. | R3 covers M04. A saved panel cannot supply the missing native legal table to a request explicitly asking to recompute the panel. |
| R2 | Also retain the selected native legal records. Reopen in a fresh process, offline, using only records. | 5 of 5 succeeded. Two table openings, zero fetches, zero extractions. Coverage remained partial. | The two native bases carried the required scope. The three table identities, panel bytes and every uncompressed package member agreed with the initial run. |
| R3 | Supply an invalid legal asset with the SME source intact. | The SME dataset and register group survived. Panel and ZIP were blocked. No product reference or ZIP action was produced. | Only consumers of the lost prerequisite were blocked. |
| R4 | Retain only selected M04 for region 71 and later ask for all regions. | Narrow review yielded reuse. Broad review yielded missing. | The retained scope is part of the proof. A complete subset cannot authorize a larger population. |

For a user who wants the old panel exactly as published, reopening the verified product is a different question from R1. For a user who wants to recalculate after a reference change, R2 is more useful. For a user who wants to investigate a parsing error, even R2 may be insufficient because the original workbook was discarded. This is the practical basis for a retention policy.

### 6.6. A reference change can leave every visible value untouched

In V8 the supplied M04 wide table was unchanged. The process first executed a reviewed request normally. A controlled replacement of the alignment reference identity with 64 lowercase `b` characters then left the witness, native rows, additions and value 13,169 unchanged. The table identity changed. The differing receipts were exactly `territory` and `comparable`. The underlying property test independently expected the same two changed receipts.

This is evidence that the route and the proof of the result can age separately. It establishes neither a deployed hot-reload mechanism nor the acceptability of arbitrary reference identifiers. When a caller asks for a particular reference edition, the future contract should bind that edition explicitly or refuse exact replay. A current recomputation can instead report that the numerical result survived a change of evidence.

## 7. What a workbook contributes to three goals

### 7.1. Repeat the FNS hypothesis on a different physical structure

The controlled Bank of Russia input is one rolling publication, `cbr.corporate_lending.corp_debt_subj`. The six-sheet fixture has balances in rubles, arrears in rubles, total balances, foreign-currency balances, notes and a hidden sheet. The first caption includes a narrow no-break space. An alias collision in a separate inspection case makes selection ambiguous. These details matter because the effective input is an identified role with a layout and control obligations, even if a human could recognize a plausible sheet by eye.

For 1 July 2026 the national row gives 1,250.5 million rubles in principal and 125.05 million overdue. Moscow has zero for both. The independent arithmetic checks are `125.05 / 1250.5 = 0.1` and `1250.5 + 49.5 = 1300`. The latter uses two additional roles outside the measured query. A zero principal leaves the Moscow share unavailable. Counting unavailable as zero would change both the meaning of the indicator and the apparent coverage.

| ID | Requested table or set | Required native roles | Workbook reader calls | Sheets released to parser | Occupied cells | Projected rows |
|---|---|---|---:|---:|---:|---:|
| W1 | `debt.rub` | Principal | 1 | 1 | 7 | 2 |
| W2 | `overdue.rub` | Arrears and principal for control | 1 | 2 | 14 | 2 |
| W3 | `overdue_share.rub` | Arrears and principal for division | 1 | 2 | 14 | 2 |
| W4 | W1, W2 and W3 separately | Three invocations of the relevant masks | 3 | 5 | 35 | 6 |
| W5 | W1, W2 and W3 together | Union of two native roles | 1 | 2 | 14 | 6 |

The joint request succeeded for **three of three goals, with one restriction**. Its three per-goal identities, rows, additions and coverage matched the separate requests. An additional twelve executions crossed all six goal orders with admission windows 1 and 16. In every case the same five managed steps and table identities survived. The order of the two mask entries could change. This is a useful invariance for this partition under adequate resources. Section 9 gives a limit to its generality.

The FNS saving was three extractions to two because two publications were indispensable. Here it was **three to one** because all three goals fit one admissible extraction from one edition. The general prediction is the number of compatible groups of required reads, subject to resource and validation limits. There is no constant reduction per extra goal.

### 7.2. Where the calculation and its proof live

1. **Expand the obligation.** The workbook domain's `plan_table` adds principal for the control on overdue debt. Supplying the arrears sheet alone does not establish a checked numerator. The consumer may request a single column and still require an additional sheet.
2. **Read the union.** Extraction options identify native roles. In this example the controlled reader produced two native tables from the selected sheets. Workbook inspection, ZIP metadata access and sheet materialization are different units of work. No network request was necessary.
3. **Project and calculate.** `project_table` resolves the selected native output or invokes the arrears share calculation locally. A distinct managed projection can contain domain arithmetic without a separate submitted calculation action. The ratio has its own output identity, status and provenance.
4. **Account for each level.** The observed field `extracted_tables` was 1 even for W2 and W3. The counting path can fall back to one returned object for a tuple. The measured workload contained one extraction, two native roles and three requested tables. Counting the action alone hides that difference.

This result does not authorize the same expansion for every workbook. The industry layout can require the complete nine-role basis for a family of agricultural projections. Funding layouts have their own axes and local identities. The domain must state what can be selected independently, how omissions are qualified and when a common pass would read more than the caller permits.

### 7.3. Separate damage, correction and failed admission

| ID | Deliberate condition | Earliest material effect | Scope of the conclusion |
|---|---|---|---|
| W6 | Duplicate the Moscow subject in the arrears sheet only. | The arrears role fails while principal can still be retained. | Sharing a workbook need not create one acceptance boundary for all roles. |
| W7 | Reduce principal to 100 while keeping arrears at 125.05. | `arrears_exceed_principal` remains a pending control. A candidate and a prior accepted result can coexist. | A newer observation and a result fit for the requested use may differ. |
| W8 | Retain both native tables, close the space, reopen offline, request a share and aligned debt. | The share succeeds with a restriction. The alignment goal fails with `source.qualified_use_required`. | Native reopening and one derived use work. The managed alignment promise is broken in this case. |
| W9 | Request alignment for the budget balances and benchmark-rate structure fixtures. | Both show the same qualification refusal. Accessing the missing `dataset` port then gives `KeyError`. | Three affected parameter cases implicate a common boundary. The last exception conceals the first cause. |

In W8 the direct property evaluator had already converted 1,250.5 million to 1.2505 billion and assigned 30 June 2026 as the aligned date, preserving source rows. Both native tables reopened equal to their original values. The named ledger counted one admitted alignment step. The action trace contained only two `operation.records.open` calls. The alignment could not pass preparation. A count of admitted steps therefore overstates the number of computations that started.

There is a concrete incompatibility. Native worksheet verification requires `origin == 'sha256:' + edition`. The generic `StatisticalTable.source_uses` returns an identified use only for a non-derived table whose origin consists of exactly 64 lowercase hexadecimal characters. The prefixed native origin falls outside that predicate. The public action requires a qualified use. An isolated call to the evaluator bypasses this admission boundary.

**Proposed resolution.** Have the verified native reader provide a typed relation to the identified occurrence, including the verified edition, semantic identity and evidence reference. Validate the correspondence at the action boundary. Challenge it with a wrong issue, a mismatched edition, a copied label without backing evidence and a derived table with missing parents. Stripping prefixes globally or bypassing admission would erase distinctions needed by unrelated families.

### 7.4. Why the regional control can pass at the same time

The wider synthetic control started from 17 publications. It created 73 retained records entries without retaining originals, deleted the supplied files, reopened the space offline and selected 64 records inputs, including 55 direct roles and nine agricultural results. The workbook, in-memory and reopened routes agreed on the regional matrix, numeric values, observed, suppressed and calculated statuses, availability, methods, period rows and coverage. The test also checks the correct sibling as the origin of each selected position. Two independent anchors are agricultural issuance 174 and ruble debt 40 in the fixture.

This consumer assembles a matrix from qualified records through its own accepted path. It can succeed while W8 fails. The two observations identify the precise scope of the defect. Reopening a table proves it can be read. An authorized matrix input proves that particular use. Neither guarantees admission through every action that expects identified source evidence. The two optional publisher-corpus tests were skipped. These results cover the controlled layouts only.

## 8. Where the notebook promise begins and ends

### 8.1. Eight user tasks and their nearest comparable operations

The notebook selects a named task, supplies options and workspace settings, and presents the outcome. The task specification determines the route, expected scope, product and eligibility for whole-result reuse. The primitive examples exercise seven narrower computations. The following table compares obligations. It does not claim that every task always submits the example primitive.

| ID | Task | Bounded action or input to compare | Duty that survives outside that comparison | Whole-result reuse flag |
|---|---|---|---|---|
| T1 | `cbr_originals` | `scenario.archive.originals` on selected source assets | Resolve expected publisher files, preserve originals and identify missing assets. | No |
| T2 | `frank_rg` | Series refresh of a supplied report such as `frg.express.portfolios` | Recognize the delivered report, place it in the correct family and assess the expected report inventory. | No |
| T3 | `dbf_csv` | `operation.dbf.export_csv` for a DBF member | Resolve the form and issue grid, inspect archive membership, retain technical CSV and preservation evidence, record optional original and DBF retention. | No |
| T4 | `banking_forms` | `scenario.series.refresh` on one form issue | Select subjects in the correct namespace, assemble periods, save observations and optional models, render per-form books and handle partial sets. | Yes |
| T5 | `industry_apk` | Analysis preparation and a formula on selected components | Resolve debt and issuance periods, retain the difference between published totals and agricultural calculations, and deliver the selected books. | Yes |
| T6 | `escrow_history` | `operation.observations.history` on accepted issues | Resolve the expected layouts, produce per-issue records and a territorial workbook with ten measures. | Yes |
| T7 | `kep2` | `scenario.kep2.render` for a selected input | Identify the issue and indicator formats, check the monthly book and optionally produce a long CSV. | Yes |
| T8 | `regional_mart` | Regional matrix and selected period profiles | Establish the regional edition, its coverage and its own publication conditions. The national book needs a further contract. | No |

A positive flag is only permission to look. The reusable-result path also examines task settings, scope, product choices, naming and appearance, build compatibility and changes to relevant inputs and heads. Explicit refresh or rebuild can bypass the shortcut. A task without that shortcut can still reuse prior materials or records. A task with the shortcut can still require an acquisition.

`run_task` normally prepares the task, obtains preflight information and runs the plan. With progress enabled it can submit and observe a handle. A preview-only request stops after inspection. `OPEN_RUN_ID` selects an existing occurrence. Publication resumption has a separate workspace condition. These branches must remain visible when adapting the task to a different interface. Printing a previous result and performing a new calculation can show identical numbers and imply different obligations.

### 8.2. A controlled three-way comparison on Form 135

Use one DBF record for registration 2000, issue 1 April 2026, field `C2_3`, code `H1.0`. The metric is `cbr.forms.135.section3.H1.0.actual`, in percent with scale 1. Both source variants have 191 bytes. They differ in the token 10 or 77. The recorded evidence names the source digest, record 1 and the field. This permits a comparison below the level of workbook display.

| ID | How the request was made | Observed selection and answer | Retained output or further proof |
|---|---|---|---|
| B1 | Prepare a direct series refresh on supplied DBF bytes for April. Change the caller's issue mapping to July after preparation. | The four-task plan returned April, token 10, value 10 and its evidence. Repeating with supplied 77 yielded April and 77. | `dataset` and `assessment`. The caller did not request a persistent CSV or book. |
| B2 | Place the original file in an offline space, prepare `banking_forms` for that registration and run the plan. | Same April cell and source reference. | CSV 489 bytes, digest prefix `719440ee6d0942`. XLSX 5,599 bytes, `d65d8c1a70f4c5`. |
| B3 | Use the notebook task adapter with the same options and original in a separate empty space. | One admission in preflight. Same selected digest and cell. | Both files matched B2 in length and digest. |
| B4 | After notebook review and immediately before the ordinary run, replace the DBF with the 77 variant under the same name. | The plan digest was stable. Preflight still described one admission. The resulting issue recorded the replacement digest. Its CSV referred to the 77 source. | CSV 489 bytes, `7fb1b1c4a892ab`. XLSX 5,600 bytes, `85cfbeabe447e5`. |
| B5 | Repeat the unchanged analytical plan, then reopen the earlier run by ID through the adapter. | A repeat acquired a new run ID and `reused_from` pointing to the earlier occurrence. Reopening returned the requested original ID. | The same product references were available in both cases. |

B1 shows that a prepared direct input is insulated from a change to the caller's dictionary in this experiment. B4 concerns a file that had yet to be admitted. The latter is a valid behavior for a request to process eligible inputs at run time. It is insufficient for a user authorizing exactly the bytes seen during a review. The analytical preview had no exact witness, and trying to execute that report directly raised `space.exact_goal_review_required`. A notebook should describe this choice before asking a user to approve an expensive run.

A separate readback compared every byte of the CSV and XLSX for B2 and B3, then used a CSV reader and openpyxl with cached cell values to inspect the two formats. The original workbook contained the numeric value 10. The replacement run contained 77. Both agreed with the respective source token, evidence digest and CSV. This is strong evidence for the adapter under the given options. It is weak evidence for independent numerical correctness because both paths use the same managed implementation. The independently supplied source tokens and the expected record coordinate improve the observation check. The experiment exercised the notebook's Python adapter locally, with no hosted kernel, browser, remote filesystem, session expiry or live publisher.

### 8.3. Reuse has at least three independent levels

1. **Carrier reuse.** A complete technical conversion can supply a semantic task after removal of the local DBF. A test obtained the form result without HTTP requests. A different registration outside the selected source rows did not qualify for the same records reuse.
2. **Statistical reuse.** Changing a display label for the same registration preserved the observation references while the product cache missed. In a separate validation case, the publisher changed 10 to 20. Both subsequent validations contacted the publisher. The second could reuse the confirmed rows. A cache hit therefore does not imply zero source calls.
3. **Product reuse.** Repeating compatible work can return retained files under a new occurrence. Reopening a specific occurrence must preserve its own partial or complete result even if the latest run is better. A later successful form set cannot silently complete an earlier partial publication.

### 8.4. A failure one consumer beyond the saved model

The controlled two-month form case used 12 and 20 with `save_models=True`. It retained observation and model records for each month, without original or technical references. The stored operand identity matched its input. Recomputing April from observations yielded the saved model identity. A raw observation passed as a model, a duplicate issue and corrupted model bytes were correctly rejected by their respective gates.

The intended next step, `workbook_from_records`, failed. A diagnostic rerun observed both the single-model and two-model paths without changing the verifier's return value. The renderer supplied nonempty XLSX payloads of 5,595 and 5,652 bytes with ZIP signatures. Lineage was present, and the product's lineage and source uses matched the view. `command.product.verify` still returned `qualification.authority_required`. The enclosing failure was `acceptance.coherent_outputs_missing`.

In `core/rendering/verification._matches` the content path decodes UTF-8 and compares CSV, JSON or JSON Lines. It has no XLSX readback branch. The exception or unsuccessful comparison reaches the same qualification diagnostic. A ZIP signature and matching source references cannot establish cell correspondence. A second issue is visible by inspection. The model helper expects `product` while the rendering operation forwards the verification ports `representation` and `assessment`. This later access was unreachable in the failing run and needs its own confirmation after the first defect is resolved.

**Acceptance test for the proposed correction.** Reopen one and two models offline, verify subject coordinates, dates, numeric cells, missing statuses, layout and provenance against the model, then read the accepted representation through the public output port. Mutate one displayed value without changing the metadata. The verifier must reject it and identify the mismatch. Keep distinct reasons for unsupported representation, inconsistent evidence and actual content disagreement.

## 9. How failure and cancellation propagate

### 9.1. Demand, acceptance and commitment have different lifetimes

The space writer coordinates the named graph. Ready steps can return local values or submit actions to the execution service within a bounded window. The count of calls is incremented before the step is prepared. Consequently, preparation refusal, local projection and submitted command execution require separate measurements. A coordinator or service failure classified as a session failure escapes the local branch handler. Isolation of ordinary goal failures is not a guarantee of continued execution after loss of the service.

`Execution._withdraw` starts at the withdrawing goal's value and requested writes. Each loses one demand. Only the transition to zero withdraws its requirements and requests cancellation of a live action. A goal that references a retained group can keep its producer alive even when the producer's original requester has left. The time at which a result becomes durable matters independently. As a point of comparison, even the ordinary Python future interface limits cancellation once work has started [E3]. The goal mechanism adds a decision about continuing work on behalf of other consumers.

A controlled experiment used two R3 goals on the same supplied SME release, each requiring retention. A synchronization event paused the writer immediately after the extraction ticket was obtained or just after the records save was settled. The caller withdrew goals through the public handle, then released the writer. This fixes the observation point without depending on sleep duration.

| ID | Demand removed | Outcome by goal | Executed managed work and remaining evidence |
|---|---|---|---|
| X1 | First of two identical demands at extraction | Cancelled, succeeded. The aggregate was partial. | One projection and one save. One retained group was accessible, including from the cancelled row. That row lost its live dataset. |
| X2 | Both at extraction | Cancelled, cancelled. | Admission and extraction had started. No projection or save followed. The store and selection were empty. |
| X3 | Both immediately after the shared save | Cancelled, cancelled. Zero verified goals. | One committed records entry remained. Both rows exposed group evidence. The first no longer exposed a live dataset. |
| X4 | First goal at extraction, with the second replaced by ZIP delivery of `Ref('first', 'group')` | Cancelled, succeeded. | The remaining dependency caused projection, save and ZIP preparation. One group remained. No recipient was involved. |

A cancellation acknowledgment tells the user that demand was withdrawn. It does not certify deletion, reversal of a publication or absence of recipient effects. A user interface should show surviving dependents, committed members and unresolved transfers beside a cancelled goal. Automatically deleting X3 would destroy evidence. Automatically replaying X4 could duplicate an effect in a real delivery workflow.

### 9.2. The location of the failure determines its reach

| ID | Fault or limit | What survived in the controlled case | Correct next action |
|---|---|---|---|
| X5 | Two goals share invalid SME bytes. | One common material inspection. Both failed in both orders. | Replace or requalify the common input. Reordering cannot repair it. |
| X6 | An `OSError` is raised at `space.capture` for the original while another goal requests transient R3. | Archive goal failed with material accepted and group absent. R3 succeeded. The selection was empty. | Retry the required save if the same evidence is available. Preserve the qualified parser result for consumers that permit transient use. |
| X7 | A ZIP has `max_scratch_bytes=1`. A sibling files offer uses the same group. | From three successes to two. `archive.output_limit` affected only ZIP. One membership decision, one saved group and the files offer survived. | Choose adequate capacity or an authorized alternative delivery form. Preserve the group and the original selection. |
| X8 | Three commands share a run budget of two objects, with one worker. | Only items 0 and 1 performed work. The run failed with `budget.objects`. A later one-item run succeeded. | Distinguish a run budget from the state of the data. Reconcile any earlier effects before splitting the job. |
| X9 | A live 600-byte result remains open under a service retention cap of 1,800 bytes. | A second independent result failed with `value.retention_capacity_exhausted`. Closing the first allowed the next result. | Release unused handles. Ownership includes mappings and inputs as well as payloads. Closing the handle does not invalidate already copied bytes. |
| X10 | A damaged Form 135 waits while a separate Form 802 is ready. | The independent book can finish before the delayed failure. | Retain per-form receipts. Apply the release's required-member policy afterward. |

For a step with failed prerequisites, the named executor records the first failed parent selected by the dependency traversal and traces its originating producer. A different owner receives a blocked prerequisite diagnostic. The same owner can inherit the underlying failure. One recorded cause is useful for repair but cannot prove that every other dependency was healthy. Inspect the remaining branches before concluding that one repair will complete the set.

### 9.3. Limits on selection can change whose question is answered

Two independent supplied inputs, complete SME R3 and the ruble principal sheet, had no retention obligations. Both were valid. Each was placed first in turn. Only `Limits(joins=…)` changed. The table shows preflight decisions. Budgets 4 and 8 were also executed in both orders.

| ID | Configured joins | Reported graph joins | First goal | Second goal | Execution where checked |
|---|---:|---:|---|---|---|
| L1 | 3 | 6 | Exhausted | Exhausted | Preview only |
| L2 | 4 | 6 | Compute | Exhausted | 1 of 2. Reversing the order switched which goal succeeded. |
| L3 | 5 | 6 | Compute | Exhausted | Preview only |
| L4 | 7 | 8 | Compute | Exhausted | Preview only |
| L5 | 8 | 8 | Compute | Compute | 2 of 2 in both orders |

The partition chooser gives a later search at least one unit of allowance even after subtraction of earlier attempts. The solver increments its count before rejecting an over-budget attempt. The resulting total can exceed the configured figure. A separate cap of three requirements raised `goals.budget_exhausted` during preflight itself. A limit can stop the whole request or leave a local gap depending on where the limit was met.

**Two credible policies remain.** With explicit priority, reserve capacity in declared order and tell the caller which demands were deferred. For equal-priority independent goals, distribute a first feasible search fairly or reject an indivisible set before the first side effect. Choosing which policy applies is a product decision. In either case record attempted and admitted joins separately and count any hard global quota before issuing more work. A missed search opportunity is distinct from an absent publication.

### 9.4. Read the verdict at its own level

The named aggregate gives priority to unknown outcomes, then global or unanimous cancellation, then success of every goal. Remaining runs with a successful goal or an accepted value can be partial. The remainder fail. Its coverage calculation is separate. Unknown execution gives unknown coverage. Full success with no reported restrictions gives complete coverage. Some verified work gives partial coverage and zero verified goals gives none. A missing assessment contributes no restriction to this calculation. A consumer requiring explicit statistical evidence must check that evidence.

This explains why the five-goal run could be successful and partial, and X3 could be cancelled with no verified goals and a durable member. The aggregate field `rejected` counts the difference between expected and successful goals. It can include cancellations and blocked goals. It cannot be used to count bad statistical observations. A required batch member, a scenario completion rule and a strict release may reject an otherwise useful partial set.

### 9.5. Recover the exact effect after an interrupted acknowledgment

A subprocess test writes to a controlled durable recipient and exits with code 47 after recipient commitment, before the client can complete acknowledgment. A later source is added and scratch payloads are removed before recovery. The journal and recipient lookup preserve the original attempt, destination, membership and requested `stored` level.

| ID | Delivery shape | Interrupted ordinal | New writes on resumption | Second resumption |
|---|---|---:|---|---|
| D1 | One file | 0 | None | Same confirmation |
| D2 | Set of three files | 1 | Only ordinal 2 | No further write |
| D3 | ZIP of the original set | 0 | None | Same confirmation |

In each case lookup began at the interrupted position. The later source remained outside the attempt. This is a concrete instance of keeping retry intent distinguishable from a new request [E4]. The evidence depends on a recipient capable of reliable lookup. If the recipient cannot establish what happened, preserve the unresolved outcome and ask for reconciliation before repeating an irreversible effect. A new complete selection is a new intent.

## 10. When a downstream result is equivalent

### 10.1. Office density from two tables and from an integrated snapshot

The question covers a single coordinate, Adygea at the subject perimeter on 1 January 2024. The synthetic office rows have 10 head offices, 10 branches and 10 additional offices. Mobile offices are excluded. The population observation is 501 persons. The independent result is `(10 + 10 + 10) × 100000 / 501 = 5988.0239520958…` offices per 100,000 persons. The quantities are artificial controls.

| ID | Route | What the test and additional probe established | Boundary |
|---|---|---|---|
| U1 | Two accepted records references | The agreed subject crosswalk and date gave the expected value. The row carries component references and denominator annotations. | It has no integrated parent fact IDs. Its source evidence must remain available by a different route. |
| U2 | Primary integrated snapshot | Same scope identity and value. The derived row has four parent fact IDs. | A primary snapshot alone was refused for the final density table. The calculation still had to be accepted. |
| U3 | Calculated records, then wiki | The records output contained the same value and numerator 30. It created no wiki by itself. A later wiki from the records matched the direct wiki byte for byte. | Supports a lightweight offline workflow when this evidence is adequate. |
| U4 | Immutable derivation from the snapshot | One derived fact, four parent references and four evidence entries. The managed and direct derivation returned equivalent descriptors. Reopened publication identified the derived content. | The test checks the identity and selected content of the integrated publication. It does not assert universal byte equality across all three publication forms. |
| U5 | Change only the requested perimeter to `alternative` | Both U1 and U2 yielded zero rows and failed assessment. The same gap listed all four missing components. | No inference from a familiar territory name to a different requested perimeter is justified. |
| U6 | Supply `formula_revision=2` to an otherwise unchanged derivation | A distinct snapshot ID resulted. Repeating the original derivation returned the prior identity. Invalid value or missing parents was refused. | This changes derivation parameters. It does not test a different arithmetic implementation. |

These observations support retaining both lightweight records and integrated evidence paths. They converge at a qualified result for a particular purpose. Requiring a database for U3 would add work with no demonstrated benefit for that consumer. Omitting parent verification from U4 would remove the feature for which the integrated path was chosen.

### 10.2. A national zero, an absent indicator and a moving denominator

A minimal 1-YUR input dated and available 1 January 2020 was pinned through January 2020 with a knowledge cutoff of 1 February. The national row contained 500 active entities, a missing field, a true zero for cessation by bankruptcy liquidation and 401 commercial active entities. The same path was then overwritten with a blank instead of the zero and pinned again. Both pins were built after the replacement. The earlier pin preserved the zero.

| ID | Build on pinned inputs | Regional preparation | National result and evidence |
|---|---|---|---|
| P1 | A, both regional and macro scenarios | One territorial render with regional books enabled | Two country indicators. The liquidation indicator has one observed zero at 31 December 2019 and one missing monthly coordinate. The macro audit reports two missing positions overall. |
| P2 | A, macro scenario only | One territorial render with regional books disabled | National workbook bytes and audit bytes exactly matched P1. The underlying statistical work was still required. |
| P3 | B, both scenarios, national zero replaced by absence | One territorial render with regional books enabled | Only the active-entities indicator remained in the country layout. The macro audit reported one missing position overall. |

The national extractor takes prepared country evidence. A genuine zero qualifies. A series without a qualifying national value can disappear from the layout. The lower missing count in P3 therefore accompanied a **loss of information**. A stable comparison across editions needs the candidate universe, included series, exclusion reasons and unmet positions against a fixed requested population. A product can still offer an adaptive layout if it shows which rows disappeared and why.

### 10.3. One release may legitimately combine several attempts

Three local publication checks used the regional component of P1. With `allow_partial=True`, the standalone national book of P2 passed and four paths were returned. Substituting P3 failed with `Changed or mismatched regional evidence` before the destination appeared. With partial publication disabled, even the intact P1 pair failed the incomplete macro check before creating a destination.

These are two independent gates. Matching evidence establishes the relationship between the products. The partial release policy establishes whether that relationship has adequate coverage for publication. Same-attempt identity alone would reject the useful P1–P2 combination. Permission to release partial output alone would accept the invalid P1–P3 combination. Neither gate certifies storage by another party or notification of a reader.

### 10.4. Five additional checks on the limits of generalization

| ID | Family and question | Control and observed outcome | Rule that can travel |
|---|---|---|---|
| A01 | Ministry of Finance. Can a common catalogue page or result stand for several statistical tasks? | The monthly, quarterly and annual budget plan shared one index but preserved three checks and three extractions. In a separate executed case two identical period-flow goals used one call and two equal results. | Discovery, selection and transformation have different sharing conditions. An estimated graph does not establish a network count. |
| A02 | Ministry of Finance. Can derived records re-enter the same method? | Monthly year-to-date readings 10, 25 then 12, 30 in a new year produced 10, 15 then 12, 18. Quarterly 100, 240 then 110, 270 produced 100, 140 then 110, 160. Reapplying the flow command to the derived intervals failed. | Units alone cannot select a method. The basis, interval, frequency, year boundary and treatment already applied must be qualified. |
| A03 | Frank RG. Is an internet acquisition required for the standard refresh? | A supplied workbook was selected from a controlled folder with HTTP forbidden. The tested mapping preserved `10.1234567890123456789012345`, a 30 April observation, a 1 May issue, the exact source identity and the input file. | A registered local delivery can satisfy a source requirement. Recognition, a reviewed mapping and evidence are still required. One supplied layout cannot establish family-wide coverage. |
| A04 | Rosstat. Does a common workbook make all roles inseparable? | A synthetic 2024 bulletin with a broken municipal check still yielded 87 regional rows and 87 averages. The municipal dataset was unavailable. Only the regional role was saved and later supplied 87 urban observations offline. | The scope of failure and the scope of retention can both be narrower than the scope of reading. A material reference to a different issue was refused separately. |
| A05 | Bank of Russia SORS. Can a saved intermediate replace a completed calculation? | The controlled solver case preserved strict, rounding and selection phases, six result rows and a primary ruble debt of 100. A compiled problem round-tripped without a solver session and retained feasibility. The SDK strict route also reached six rows and an optimal strict status. | A portable problem, feasibility, optimality under the selected method and certification of the displayed grid are distinct promises. One successful phase cannot discharge a later required one. |

### 10.5. Forecasts expose the difference between a closed period and available evidence

The forecasting test starts from an accepted dataset reference and checks the requested period against a cutoff. An additional controlled run used a monthly November 2026 corporate observation of 100 million rubles, the same accepted-use mechanism and a selector for corporate lending. A plain row field named `available_on` was varied. It is an experimental annotation here. The forecast loader does not declare it as an authoritative publication receipt.

| ID | Supplied row annotations | Cutoff | Outcome |
|---|---|---|---|
| H01 | 30 November only | 29 November | `forecast.facts_invalid`. The period had yet to end. |
| H02 | 30 November only | 30 November | 100,000,000 rubles. |
| H03 | 1 December only | 30 November | The same value with a different observation identity. |
| H04 | Both rows with the same value | 30 November | `forecast.facts_ambiguous`. Neither was silently preferred. |

The implementation checks the end of the selected period, the referenced accepted dataset, selection uniqueness, status, unit, numeric value and scale. Fingerprinting the whole row makes H02 and H03 distinguishable. It does not evaluate the extra annotation as a knowledge-time constraint. This is a boundary of the given interface. The probe did not create an authentic late publication or establish that a higher-level historical selector would admit it.

For an exact historical forecast, require a trusted selection receipt for the edition known at the cutoff or return an explicit limitation. The November FNS column in section 6 illustrates the consequence. Reconstructing that column today and claiming that its evidence was already available at November close are different questions. A future adapter must bind the latter condition if it offers historical replay.

## 11. How to measure the cost of a result

### 11.1. Define the experiment before choosing a timer

The primary comparison has eight conditions in three rounds. Each condition ran in a fresh process on Linux, CPython 3.12.16, AMD EPYC 9V74, pinned to logical CPU 3, with `PYTHONHASHSEED=0` and single-thread OpenBLAS and OpenMP settings. Constant input bytes were reused within and across rounds. Fresh roots were empty. A replay reopened only its own preceding root, with creation disabled and network offline. Concurrent independent checks on the host and the operating system file cache were uncontrolled. The small samples support local comparisons. Production latency remains unmeasured.

| ID | Requested outputs and constraint | Baseline | Comparison |
|---|---|---|---|
| C | Principal, arrears and share. One supplied workbook. No requested persistence. | `Csolo`, three sequential reviews and runs in one space | `Cjoin`, one review and run for all three |
| F | Y2, M04 and R3. Identical external-only policy, all four retention positions forbidden. | `Fsolo`, three sequential reviews and runs in one space | `Fjoin`, one review and run for all three |
| R | Two native ruble tables and their retention. | `R`, supplied workbook | `Rreplay`, same two demands, read exclusively from retained records |
| J | Five FNS goals, including panel and ZIP. | `J`, initial registered reads, retaining legal, register and panel | `Jreplay`, records only, retaining register and panel, with legal already present |

C and F isolate grouping under common policy. R and J compare two ways to obtain the same outputs after a restart. R changes the input kind. J also changes the requested save of the legal table. Section 11.5 holds the request itself constant to test what repetition alone buys. All external traffic used finite in-process providers. “Index” and “asset” count different requests, including when both belong to one logical acquisition.

The outer elapsed timer used `perf_counter_ns` from immediately before the first review through the last result close, including projection checks and reading the ZIP. CPU used `process_time_ns` [E5]. Preparation of the fixture, imports, space creation or reopening and final space teardown are outside the timed interval. The accounting wrappers ran in all conditions. Counts, logical table identities and projected facts agreed across the three repetitions of each condition. All four paired comparisons preserved the checked output identities in each round.

### 11.2. Compare physical work and fulfilled obligations

In the table, steps are managed admissions, actions are nested results seen at settlement, and commands are physical invocations started. The last two columns concern the answers. Restricted counts refer to reported goal assessments, including the share in C and the panel in J. For separate runs, count distinct requested goals once across the three successful results.

| ID | Steps | Actions | Commands | Index + asset | Response bytes | Extractions | Workbook calls / sheets / cells | Records bytes opened | Verified | Restricted |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| Csolo | 9 | 6 | 15 | 0 + 0 | 0 | 3 | 3 / 5 / 35 | 0 | 3/3 | 1 |
| Cjoin | 5 | 2 | 5 | 0 + 0 | 0 | 1 | 1 / 2 / 14 | 0 | 3/3 | 1 |
| Fsolo | 17 | 16 | 48 | 3 + 3 | 84,879 | 3 | 1 / 64 / 4,668 | 0 | 3/3 | 2 |
| Fjoin | 13 | 11 | 34 | 2 + 2 | 81,885 | 2 | 1 / 64 / 4,668 | 0 | 3/3 | 2 |
| R | 6 | 4 | 11 | 0 + 0 | 0 | 1 | 1 / 2 / 14 | 0 | 2/2 | 0 |
| Rreplay | 6 | 2 | 6 | 0 + 0 | 0 | 0 | 0 / 0 / 0 | 5,159 | 2/2 | 0 |
| J | 18 | 15 | 44 | 2 + 2 | 81,885 | 2 | 1 / 64 / 4,668 | 0 | 5/5 | 3 |
| Jreplay | 11 | 6 | 12 | 0 + 0 | 0 | 0 | 0 / 0 / 0 | 3,192 | 5/5 | 3 |

C fed 23,931 versus 7,977 logical workbook bytes to the reader. Both F conditions fed 78,358 bytes of the inner workbook. Their acquired material totals were 84,584 and 81,665 bytes before counting index bodies. The numbers describe different boundaries. Adding workbook bytes to response bytes would charge the same information twice. The projected row counts were 6 for C, 122 for F, 4 for R and 122 for J on both sides.

Both joined three-goal cases reported `shared=4` at the managed level. Both reported zero `invocations_avoided` at the command coordinator. This is compatible with the general advantage of computing several outputs together when they share intermediate work [E2]. Here the reduction had occurred before the coordinator saw the commands. A cache-hit dashboard alone would miss it entirely.

### 11.3. Waiting, processing and elapsed time

Each column is a median in milliseconds across the three independent process runs. The range is the minimum and maximum outer elapsed time. The review column is timed at the caller. Waiting, invocation and acceptance are cumulative durations from settled action work accounts. Dependency waiting is part of waiting. The account also records preparation, admission, input preparation, commitment and finalization. Per-command intervals may overlap and are measured over a different population from the caller's elapsed interval.

| ID | Elapsed | Range | CPU | Review | Waiting | Of which dependencies | Invocation | Acceptance |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Csolo | 1,181.92 | 1,172.86–1,272.15 | 1,162.73 | 25.06 | 380.68 | 372.46 | 42.10 | 102.73 |
| Cjoin | 658.37 | 584.38–705.04 | 651.34 | 26.44 | 182.44 | 180.41 | 29.97 | 45.57 |
| Fsolo | 6,416.43 | 6,068.67–6,495.72 | 6,269.02 | 30.36 | 8,085.74 | 8,055.95 | 425.28 | 2,585.84 |
| Fjoin | 5,471.12 | 5,126.03–5,740.02 | 5,431.07 | 26.54 | 9,658.22 | 9,490.96 | 441.02 | 2,870.19 |
| R | 1,148.05 | 1,075.54–1,211.54 | 1,111.35 | 26.97 | 315.15 | 309.84 | 96.91 | 139.44 |
| Rreplay | 838.49 | 782.00–852.60 | 829.83 | 44.37 | 301.55 | 296.13 | 7.06 | 138.82 |
| J | 8,021.08 | 7,376.24–8,530.26 | 7,901.67 | 31.28 | 12,309.81 | 12,193.32 | 1,194.40 | 3,919.85 |
| Jreplay | 2,928.49 | 2,340.45–3,116.65 | 2,905.83 | 66.15 | 1,062.12 | 1,033.58 | 147.55 | 729.19 |

The C median fell by 44.3%, F by 14.7%, R by 27.0% and J by 63.5%. These are ratios of medians taken within each pair. The F comparison is the useful counterexample. Elapsed time fell, summed waiting rose, and invocation time did not fall. Several dependents can wait on one expensive legal workbook at the same time. Counts show that work was removed. The phase totals alone cannot identify the critical path or assign the full time difference to a particular optimization.

### 11.4. Distinguish storage traffic, evidence size and memory

Process reads and writes below are median Linux `rchar` and `wchar` deltas in bytes. They include interpreter and journal activity as well as payloads [E6]. Device read counters had a median of zero in every primary condition. Cached or supplied bytes still required processing. Growth is the net change in logical file sizes under the space root. Selected bytes sum retained references. Peak memory is Linux process high-water resident memory, converted from KiB to MiB [E7]. The starting resident size and peak each have their own sampling boundary.

| ID | Process reads | Process writes | Device write counter | Root growth | Selected bytes | Start MiB | Peak MiB | Peak managed tickets |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Csolo | 31,742,939 | 91,368 | 135,168 | 15,593 | 0 | 123.55 | 168.49 | 1 |
| Cjoin | 11,464,997 | 33,383 | 45,056 | 8,122 | 0 | 124.55 | 168.47 | 1 |
| Fsolo | 31,955,619 | 100,915 | 143,360 | 25,140 | 0 | 123.57 | 168.42 | 1 |
| Fjoin | 11,677,677 | 42,281 | 57,344 | 17,020 | 0 | 124.52 | 168.43 | 2 |
| R | 31,880,151 | 644,443 | 729,088 | 73,524 | 5,159 | 122.66 | 168.52 | 1 |
| Rreplay | 11,453,675 | 58,858 | 73,728 | 33,597 | 5,159 | 121.57 | 168.51 | 0 |
| J | 43,442,691 | 1,330,799 | 1,458,176 | 474,718 | 3,640 | 123.71 | 168.48 | 2 |
| Jreplay | 22,942,307 | 108,453 | 118,784 | 78,406 | 981 | 122.49 | 168.49 | 2 |

Three distinctions prevent misinterpretation. First, transient C and F created run evidence even with zero selected output bytes. Second, Rreplay still selected 5,159 bytes and performed two opens despite a peak of zero outstanding managed tickets. Synchronous work and already retained members remain real. Third, the named `scratch_bytes` for J was 3,829 on both sides. The implementation totals the sizes of accepted offers. It does not sample the largest simultaneous temporary allocation. The whole-process peaks near 168.5 MiB include imports. These measurements establish no material memory improvement. A memory-sensitive decision would need isolated per-phase sampling and larger concurrent inputs.

### 11.5. Repeat the identical request with the same authority

A second block of twelve processes used three new pairs per family. Within each pair the same request constructor, material, provider, network authority and retention policy were used in the initial and reopened space. The second process ran a fresh review with the same question. Caches in the first interpreter were gone. These measurements belong together. Host timing differed from the first block, so compare each repeat with the initial row in this table.

| ID | Source calls | Extractions / opened members | Commands | Elapsed ms and range | CPU ms | Waiting / invocation ms | Process reads / writes, bytes | Net growth, bytes | Peak MiB |
|---|---:|---|---:|---|---:|---|---|---:|---:|
| R initial | 0 | 1 / 0 | 11 | 1,393.02 (1,368.32–1,607.08) | 1,346.18 | 356.93 / 110.35 | 31,880,151 / 644,443 | 73,524 | 168.58 |
| Rrepeat | 0 | 1 / 0 | 11 | 1,191.87 (1,062.02–1,335.66) | 1,185.51 | 332.39 / 51.67 | 31,889,959 / 60,013 | 34,486 | 168.45 |
| J initial | 4 | 2 / 0 | 44 | 6,449.40 (6,365.78–7,712.80) | 6,345.39 | 10,518.56 / 1,002.99 | 43,442,691 / 1,330,799 | 474,718 | 168.51 |
| Jrepeat | 0 | 0 / 2 | 12 | 3,091.49 (2,219.51–3,092.04) | 3,042.83 | 1,191.33 / 137.89 | 23,002,314 / 233,180 | 203,134 | 168.41 |

Rrepeat reread the workbook, the same two sheets and fourteen occupied cells. Supplying the material again kept the explicit entrance. The reduction in write traffic cannot be interpreted as a saved extraction. Jrepeat had permission to contact the publisher and still chose two retained members totalling 3,192 bytes. It selected 3,640 bytes for retention, as on the initial run. Its search accounted for 23 joins versus 16 initially, even as the execution became cheaper. All three R pairs preserved both goals with no restriction. All three J pairs preserved all five goals with the same three restrictions. Every paired output comparison passed.

This distinction is operationally important. “Repeat” may mean reopen, submit the same intent again, allow only stored evidence, check for a correction or force execution on material supplied again. A UI offering a single repeat button must say which question it asks. A benchmark must do the same.

## 12. A proposed common model

### 12.1. Preserve the differences that explain the evidence

Three designs can explain some of the examples. They differ on the expensive cases. The following evaluation is a proposal for the future public core.

| ID | Design | What it handles well | What the experiments require beyond it |
|---|---|---|---|
| A1 | Make every public question an invocation of an authored scenario. | Clear sequence, finite methods and explicit mandatory steps for a known report. | Dynamic named sets require additional goals, reusable subsets, changing availability, heterogeneous retention and independent cancellation. Encoding every combination as a scenario would multiply definitions. |
| A2 | Translate every request into a fully optimized space query. | Source selection, sharing and replay over a common inventory. | A direct supplied calculation can require a particular method without a store. A release must preserve its authored checks and mandatory effects. A cheaper cached value can violate the caller's instruction. |
| A3 | Preserve authored actions and outcome requests. Give both the same representation of obligations, accepted uses and effects. | Direct execution remains narrow. A space can plan over eligible alternatives. The notebook can add an explicit product and recovery policy. | Requires a common evidence vocabulary, typed handoffs, distinct authorities and tests of the first real consumer. Recommended for staged adoption. |

The most reusable part of the system is the decision about whether an output can satisfy the **next use**. A method, stored member, transient value or product can be substituted only if that decision remains true. Domain knowledge supplies the conditions. General mechanisms enforce and account for them. The work required to prove the substitution belongs in the cost comparison.

### 12.2. The minimum information shared across entrances

The following records are conceptual responsibilities. They can be implemented by the existing objects and receipts. No universal database, mandatory exchange format or new public class follows from the table.

| ID | Information | Minimum fields or relations | Earliest owner |
|---|---|---|---|
| Q1 | Desired result | Goal key, output role and type, scope and expected grid, indispensable companions, mandatory versus optional, accepted restrictions. | Request author or task specification |
| Q2 | Freedom of choice | Fixed method or selectable outcome, permitted origins, network and cutoff, correction rule, pins, reuse and required recomputation. | Caller within host and catalogue authority |
| Q3 | Statistical basis | Series, issue, edition, source date, availability, native roles, controls, coordinates, units, identity of methods, formulas and references. | Domain and comparison definitions |
| Q4 | Review and outstanding checks | Selection under review, relevant inventory identities, rejected candidates and reasons, pending observations, binding strength, expected reads, writes and limits. | Planner observing the authorized state |
| Q5 | Realized work | Run and attempt, actual parents, physical work ID, inputs actually opened, released scope, callers served, time and resource charges. | Executor and provider |
| Q6 | Accepted use | Goal and port, value identity, eligibility for that consumer, assessments, gaps, controls, cause of refusal and evidence references. | Domain method and acceptance contract |
| Q7 | Durable result and effect | Member and descriptor identities, committed group, destination, effect identity, acknowledgment level, unresolved state, recovery pointer. | Space writer, transfer journal and recipient |
| Q8 | Summary for a caller | What was asked, accepted, restricted, saved, offered, confirmed or left open and which next actions remain valid. | Projection of Q1–Q7 through the client |

Persist only the evidence needed for the promised lifetime. A one-shot direct calculation can return Q1, Q2, Q3, Q5 and Q6 in memory. An exact reviewed release also needs Q4 and Q7. Expanding one scope must never implicitly expand another. Reading a control sheet for W2 does not authorize retaining it as a new primary dataset or including it in a transfer.

### 12.3. A decision procedure for the planner and writer

1. **Close the question.** Expand the expected population before looking at available results. Preserve the difference between “all required reports,” “all discovered reports” and “these named reports.” Record the authority for each. Reject contradictory permissions and unresolved mandatory parameters early.
2. **Ask the domain about evidence.** Request native roles, hidden controls, permitted transformations, scope containment, property dependencies and disqualifying conflicts. Preserve the coordinates of explicitly requested pairs. Keep the FNS calendar, agricultural component list and geographic agreements local to their owners.
3. **Form alternatives with reasons.** A verified result, retained source, supplied data, authorized acquisition or a derivation on a compatible snapshot can each be a candidate. Reject incompatible historical cuts, editions, evidence, profiles, lifetimes and mandatory effects before ranking. Expose absence, policy denial, contradiction and limited search separately.
4. **Compare only admissible alternatives.** Honor caller priority and mandatory outcomes. Compare the union of physical work keys, retaining separate validation and write costs. An estimate with unknown bytes remains unknown. Reserve quota for the required set and its final checks. Expose any unresolved choices before effects begin.
5. **Present the decision.** Identify the chosen source and edition where known, the first point still open, expected work, affected destinations and scope of approval. A plan that depends on a future body must show it. Ask for a second approval only if the task explicitly requires approval of material that was unavailable before acquisition.
6. **Revalidate at use.** Compare relevant dependencies under the applicable writer or snapshot boundary. Validate bytes when opened. For a strict request stop on a changed essential dependency. For current selection rebind the affected group and report the change. Never mix two editions to repair a missing sibling silently.
7. **Execute and release.** Maintain dependencies and demand separately from action nesting. Charge work once at its actual boundary. Validate before projecting a broader result onto a smaller scope. Continue independent goals where their contracts permit. Release values as uses end, accounting for live external handles.
8. **Settle each obligation.** Check actual output ports and companions against the request. Record observations, restrictions, persistence and outstanding effects separately. Preserve the earliest causal diagnostic and unaffected evidence. A failed save can leave a valid value. A successful offer can leave delivery entirely open.
9. **Recover from receipts.** Reopen an existing result when that was requested. For a new calculation compare the stored basis with the new intent. For delivery resume the original attempt and exact members. For an unknown effect reconcile it at the recipient before considering a new write.

### 12.4. What a review should bind

| ID | User intent | Evidence to compare at launch or reopening | Consequence of a change |
|---|---|---|---|
| I1 | Use what is eligible when work starts. | Authority, current selection rules, issue scope and permitted changes. | Resolve again and expose a difference, including the actual edition. |
| I2 | Use precisely the selection I reviewed. | Essential route decisions, pins, source and issue, member scope and relevant local identity. Show all late checks. | Stop before affected work when an essential choice changes. An unrelated inventory insertion should not invalidate the review. |
| I3 | Reproduce an earlier calculation on its historical information set. | Verified bytes or sufficient retained observations, known availability, formula and reference identities, relevant execution settings and closure of required controls. | Refuse an exact claim if any material input is unavailable. Offer an explicitly labelled current recomputation only if permitted. |
| I4 | Run this method again. | Authored method and effective dependencies, inputs and required verification. | Preserve actual execution even if an equivalent product exists. A fresh acquisition requires its own permission. |
| I5 | Open the result already issued. | Original run or release identity, retained members, checks and original partial or complete status. | Report missing or damaged evidence. Any regenerated output needs a new occurrence. |
| I6 | Finish this interrupted delivery. | Original recipient, destination, attempt, exact member set, condition and acknowledgment level. | Query unresolved effects. A changed destination or member set requires a distinct intent. |

A route witness and a scientific basis should be independently inspectable. Otherwise V8 can look unchanged because the route survived, or an unrelated inventory entry can invalidate an expensive calculation. If a body is still unknown, identify the latest safe point for approval. A result that requires exact evidence can be staged before publication. A direct transient calculation can simply return what it consumed.

### 12.5. Make the trade-off in sharing explicit

For two compatible masks A and B compare the cost of separate reads and validation with one read of their union, two projections, both acceptance checks and the lifetime of the broader intermediate. Account for the peak of simultaneous live data and the delay imposed on the earlier consumer. A shared producer can save requests while increasing memory or delaying a small urgent goal. W1–W5 support merging because the broadest admissible mask was already needed by two goals. The large legal workbook in F is a counterexample to assuming that one fewer request saves the dominant read.

A practical ordering is to invalidate incompatible alternatives first, reserve mandatory work, apply explicit priorities, then minimize scarce effects and provider calls under resource bounds. Estimate bytes, decodes, writes, memory and elapsed time from measurements at the same boundary. Keep estimates apart from observations. An optimization is justified only when the required outcome vector is preserved and the selected cost improves without exceeding a hard limit. Avoid assigning the whole cost of shared work to whichever goal happens to own the first producer.

For example, the marginal cost of adding W1 to W2 is a projection and its acceptance if the required principal rows are already present and admissible. It becomes a new read if the principal used as a control was restricted to fewer coordinates, the requested edition changes or policy differs. If the combined mask exceeds available memory, split by supported partitions, verify each against one edition and reassemble only under a declared completeness rule. Without a trusted partition contract, defer or reject the demand explicitly.

### 12.6. A concrete outcome visible at three levels

Consider the restricted share W3 inside W5. A useful response can report the following fields without exposing implementation internals.

| ID | Consumer | Information to expose | What the consumer can then decide |
|---|---|---|---|
| V01 | Person examining a value | 1 July 2026, national share 0.1, Moscow unavailable because principal is zero, 2 requested coordinates, one numeric answer. | Use the national figure, inspect the gap or require full numeric coverage. |
| V02 | Workflow selecting evidence | Exact edition and principal and arrears roles, their controls, share calculation, requested scope and accepted dataset reference with lifetime. | Reuse the calculation for the same scope or retain the operands to support a later independent calculation. |
| V03 | Operator checking cost | Three goals accepted, one restriction, one workbook extraction with two roles, three projections, no records selected for retention and no recipient. | Explain the saving and decide whether an offline follow-up requires a separate save. |

The model also needs to describe X3 without contradiction. It would show two withdrawals, zero fulfilled goals, one committed group, no remaining live output for the first goal and no recipient effect. That is a more useful recovery instruction than either “everything failed” or “the file exists.”

### 12.7. Where a developer would change the system

| ID | Proposed addition | Define or modify here | Reuse without transferring ownership | Disproving test |
|---|---|---|---|---|
| N1 | A new source with several reports in one archive | Domain recognition, issue identity, archive roles, mandatory members, masks, scope and evidence. Declare eligible methods and storage transitions. | Selection, demand tracking, writer isolation, receipts and client projection. | A damaged unrequested member must have the declared effect. A missing mandatory companion must block the qualified result. |
| N2 | A new indicator using two series | Calculation definition, required properties, temporal and territorial agreement, rounding, undefined cases and evidence of parents. | Candidate resolution, shared reads, native retention and independent derived records. | A familiar name with a different perimeter, a late revision or a zero denominator must not pass as a valid numeric answer. |
| N3 | A new workbook over existing facts | Product layout, stable or adaptive membership, formatting, output schema, content verifier and release policy. | Existing observation selection, common computations, storage and delivery authority. | Remove an entire indicator and mutate one rendered cell. The audit must expose both changes. |
| N4 | A notebook or machine client for those results | Options, defaults, binding mode, progress, page coverage, workspace lifetime and available recovery actions. | The same request, real checks and receipts, with projection appropriate to the client. | Swap a local file between preview and execution, reopen a prior partial run, or close the client during delivery. Each response must identify what remains valid. |
| N5 | A recipient supporting durable confirmation | Destination capabilities, conditional write, effect identity, lookup and proof of actual storage. | Authorized member selection and journal recovery. | Interrupt after the recipient commits, add a new local member, and resume twice. Neither a duplicate nor the later member should appear. |

## 13. How to reproduce and challenge the findings

### 13.1. Execution scope and test results

Use the public implementation at `ba5fe9512f6d78f48f1302aa0f62aec7d4f9cb1c`. The checkout at `ec4f1ceac07251413814cb65fdd0458827e59a50` differed only by one research document. The product and test trees matched. Tests ran locally on 28 December 2026 with no changes to source, tests, packaging or workflows. The seven selections covered 662 distinct test identifiers. They include 645 cases on execution and its main consumers plus 17 checks on selected specialist methods. Counts exclude all instrumented reruns and benchmark processes.

| ID | Boundary exercised | Passed | Failed | Skipped | pytest seconds |
|---|---|---:|---:|---:|---:|
| A | Action preparation, execution limits, scheduling, acceptance, progress and direct SDK | 272 | 0 | 0 | 61.76 |
| B | FNS, space, transfer restart, banking forms and Bank of Russia worksheets | 176 | 6 | 1 | 355.59 |
| C | Notebook routes, analytical lifecycle, progress and comparable direct calls | 81 | 0 | 0 | 199.36 |
| D | Economic books, national projection and regional worksheet parity | 21 | 0 | 1 | 227.82 |
| E | Catalogue, recipes, compact goals, machine projections, evidence and harmonisation | 87 | 0 | 0 | 57.34 |
| F | Delivered Frank RG material, SORS stages and forecasting | 13 | 0 | 0 | 51.73 |
| G | Cumulative budget intervals and derived period flows | 4 | 0 | 0 | 9.66 |
| Total | Distinct selected test cases | 654 | 6 | 2 | Per-group durations above |

Use a Python environment with the applicable project test dependencies and `psutil`. Observed versions included CPython 3.12.16, pytest 9.2.0, openpyxl 3.1.5, XlsxWriter 3.3.5, requests 2.34.2, psutil 7.2.2, pandas 2.2.3, SciPy 1.17.0 and highspy 1.16.1. The commands below use Bash from the repository root with dependencies already available. Run groups independently so B's nonzero exit does not suppress later groups. The XML warning about `record_property` with the default xunit2 family is separate from the request-policy failure.

```bash
export PYTHONPATH="$PWD/src:$PWD:$PWD/tests${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
reports=$(mktemp -d)
check_group() {
  local group="$1"
  shift
  python -m pytest -q -p no:cacheprovider --tb=short -rs \
    --junitxml="$reports/$group.xml" "$@"
}
check_group A \
  tests/actions_target/test_{named_goals,goal_compilation,intent_and_plan_seal,graph_dependencies,preparation,partial_and_effect_admission,operation_transitions,source_selection,cascade_members}.py \
  tests/core_target/test_{admission_bounds,work_accounting,work_accounting_physical,work_accounting_waiting,execution_obligations,scheduling,acceptance_commit_protocol,execution_progress}.py \
  tests/sdk_target/test_{direct_service,notebook_progress,work_accounting_api}.py
check_group B \
  tests/integration/space/fns \
  tests/integration/space/test_{goal_planning,preflight,named_composition,shared_evidence,managed_run,universe_transitions,transfer_restart,zip_delivery,banking_forms_reuse}.py \
  tests/integration/standard_routes/test_cbr_worksheet_{goals,editions,boundaries}.py
check_group C \
  tests/integration/notebook_tasks/test_{task_routes,parallel_admission,analytical_run_lifecycle,analytical_workspace,progress_diagnostics,notebook_shared_directory,analytical_dbf,dbf_exports,escrow}.py \
  tests/integration/standard_routes/test_notebook_task_equivalents.py
check_group D \
  tests/integration/standard_routes/test_{economic_marts,country_projection}.py \
  tests/integration/space/test_regional_worksheet_parity.py
check_group E \
  tests/actions_target/test_{catalog_census,declared_recipes,recipe_contract_preservation}.py \
  tests/integration/space/test_{compact_goals,index_plan,transfer_acknowledgement,result_bindings}.py \
  tests/domains_target/fns/test_harmonisation.py \
  tests/core_target/test_execution_composition.py \
  tests/sdk_target/test_{machine_projection,resolved_machine_contracts}.py
check_group F \
  tests/domains_target/frank_rg/test_runtime_routes.py \
  tests/cbr_sors_restoration/test_staged_route.py \
  tests/forecasting
check_group G tests/domains_target/minfin/test_static_domain.py \
  -k 'test_budget_ytd_intervals_exact_values_and_source_coordinates or test_budget_change_compares_matching_accumulation_windows_and_rejects_different_months or test_sdk_deaccumulation_returns_actual_period_intervals_resets_year_and_cannot_repeat'
```

### 13.2. Six failing cases with four distinct explanations

| ID | Test and count | Classification | Falsifiable next check |
|---|---|---|---|
| K1 | `test_separate_and_joined_execution_have_identical_facts_and_less_work`, one | Incompatible test setup. The newly requested access boundary is narrower than the already normalized inputs. | Respecify the two reads on the goals. Keep rejection of a real authority expansion. Measure the same facts, index, asset and extraction counters. |
| K2 | `test_combined_and_cold_worksheet_routes` and two cases of `test_local_component_qualification`, three | Consumer admission mismatch. The consumer requires a qualified use which the native origin cannot produce through the inspected generic accessor. | Reopen a legitimate worksheet and a false origin. Check admission and the property result independently. Then inspect both goal diagnostics and accepted ports. |
| K3 | `test_save_calculated_records_and_render_again_without_carriers`, one | Incomplete representation verification across the offline model path. A second output-name mismatch is a static finding. | Verify XLSX cells and evidence, then access the declared result port. Mutate a displayed value. Preserve distinct diagnostics. |
| K4 | `test_currency_reconciliation_preserves_reported_figures`, one | Summary shape disagreement. With `examples=0` the assertion expected an empty mapping. The result included `{'unevaluated': []}`. The preceding assertion already confirmed four unevaluated positions. | Decide whether empty buckets belong in the public schema. Assert counts, source numbers and sample serialization separately. This failure by itself says nothing about a balance being wrong. |

The optional reviewed worksheet corpus and the regional publisher corpus were absent. The two skipped tests were `test_qualified_edition` and `test_regional_publisher_parity`. The wider controlled fixtures cannot substitute for them. No claim is made that dispatch works for every publisher issue, that all tests in the repository pass, or that a successful in-process delivery guarantees a real external destination.

### 13.3. Inputs and controls for the measurements

Generate one workbook, one legal archive and one complete SME JSON document and hold them fixed for all comparisons. ZIP timestamps and compression can change lengths and identities across independent generations. In particular, different workbook bytes may correctly lead to a new edition even with identical cells. The measured inputs had the following identities.

| ID | Constructor | Bytes | SHA-256 |
|---|---|---:|---|
| C | `test_cbr_worksheet_goals.workbook()` | 7,977 | `56885e0e9aeed8d8aa1a755b1c4652928c0a0bc5fb5e8178978410db8070b45d` |
| L | `fns.fixtures.archive()` | 78,746 | `26f7c3bc0cd4750c02e75429f9489880758c16c6155d312d610504ce9ef9cdcc` |
| M | `test_goal_matrix.complete_sme()` | 2,919 | `b8bbf48e8495b4f728207f2594d00d4296465cf8e4709ec3330e4582a576b7af` |

The finite publisher uses the 1 December legal index fixture. Its registered network designation enables the ordinary access policy against the supplied provider. No live HTTP endpoint is required. The comparisons use full semantic fingerprints of the projected fields listed in section 6 plus table identities. For the panel they compare bytes. For the ZIP they compare the mapping of member names to uncompressed byte digests. Equality of compressed archive bytes was outside the requested guarantee. The independent checks in sections 6, 7 and 10 cover selected content that equality between two routes could otherwise miss.

### 13.4. Runnable measurement example

The following example reproduces the measurement boundaries and primary counters. The timed experiment also recorded masks, individual actions, expected worksheet values and the interval until return from each managed run. The example was exercised separately with a newly generated input set. Its ten modes preserved the six expected pairwise comparisons. Keep it in a temporary directory, for example as `sample.py`. No change to a repository module is needed.

```python
import gc, json, os, resource, sys, time
from collections import Counter
from dataclasses import asdict, replace
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import psutil
from stratbox.core.formats.spreadsheets import cells
from stratbox.sdk import DataSpace, Goal, Request
from stratbox.sdk.analytical.execution.progress import TaskProgress
from stratbox.shared.data.codecs.identity import fingerprint
from tests.integration.space.fns import fixtures as ff, test_goal_matrix as f
from tests.integration.standard_routes import test_cbr_worksheet_goals as c

mode, base = sys.argv[1], Path(sys.argv[2]).resolve()
if mode == "seed":
    base.mkdir(parents=True, exist_ok=True)
    for name, body in (("corp", c.workbook()), ("legal", ff.archive()), ("sme", f.complete_sme())):
        (base / name).write_bytes(body)
        print(name, len(body), sha256(body).hexdigest())
    sys.exit()

book = (base / "corp").read_bytes()
ff.archive = lambda: (base / "legal").read_bytes()
counts = ff.Counters()
pub = f.publisher(counts)
assert pub.resources[ff.SME_DATA][0] == (base / "sme").read_bytes()
replay, repeat = mode.endswith("replay"), mode.endswith("repeat")
key = mode.removesuffix("replay").removesuffix("repeat")
root = base / sys.argv[3] / key
if not (replay or repeat):
    assert not root.exists()
external = key[0] in "FJ" and not replay
if key[0] == "F":
    group = [replace(g, read_from=("external",)) for g in f.request().goals[:2]]
    group.append(Goal("register", target=f.SME, issue=f.SME_DAY, profile="R3",
                      result="records", read_from=("external",)))
    def plan(items):
        return Request(tuple(items), network="registered", read_from=("external",),
                       forbid=("originals", "readables", "records", "wiki"))
elif key[0] == "C":
    group = (*c.PAIR, "overdue_share.rub")
    def plan(items):
        return c.books.request(c.CORP, tables=tuple(items), material=book)
if key == "J":
    plans = [f.request(warm=True) if replay else f.request(retain_legal=True)]
elif key == "R":
    args = {"read_from": ("records",)} if replay else {"material": book}
    plans = [c.books.request(c.CORP, tables=c.PAIR, retain=("records",), **args)]
else:
    plans = [plan([g]) for g in group] if key.endswith("solo") else [plan(group)]

clock, io, outputs, reports = Counter(), Counter(), {}, []
reader, settle = cells.read_workbook_cells_stream, TaskProgress.settle
def measured_read(*args, **kwargs):
    w = reader(*args, **kwargs)
    io.update(books=1, book_bytes=w.identity.size, tabs=len(w.sheets),
              cells=sum(len(s.cells) for s in w.sheets))
    return w

def measured_settle(self, handle, result=None):
    if result is not None:
        a = result.work_accounting.total
        clock.update({k: v["sum_ns"] for k, v in asdict(a.phases).items()})
        clock.update({"wait_" + d.kind: d.totals.sum_ns for d in a.details if d.phase == "waiting"})
        io["submitted"] += 1
    return settle(self, handle, result)

opts = {"mode": "offline", "network": "offline"} if replay else {
    "network": "registered" if external else "offline", "providers": {"http": pub}}
proc, tick = psutil.Process(), time.perf_counter_ns
def disk():
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())

with DataSpace.open(root, create=not (replay or repeat), **opts) as space, \
        patch.object(cells, "read_workbook_cells_stream", measured_read), \
        patch.object(TaskProgress, "settle", measured_settle):
    counts.calls.clear()
    pub.requests.clear()
    gc.collect()
    size, start, rss = disk(), proc.io_counters(), proc.memory_info().rss
    cpu, wall = time.process_time_ns(), tick()
    for request in plans:
        t = tick()
        review = space.preflight(request)
        clock["review"] += tick() - t
        with space.run(review) as r:
            assert r.outcome == "succeeded" and r.manifest["witness"] == review.witness
            w = r.manifest["work"]
            reports.append((r.manifest["outcome"], w["admitted"], w["observed"],
                            w["coordinator"]["physical"], w["admitted_steps"], w["shared"],
                            w["peak_actions"], w["retained_bytes"], w["scratch_bytes"]))
            for row in r.manifest["goals"]:
                k = row["goal_id"]
                goal = r.goal(k)
                if goal.accepted("dataset"):
                    d = goal.output("dataset")
                    outputs[k] = (d.identity, fingerprint((d.series, d.issue, d.edition, d.rows,
                                                           d.additions, d.coverage)))
                if k == "panel":
                    outputs[k] = sha256(goal.output("representation").data).hexdigest()
                if k == "package":
                    with ZipFile(BytesIO(b"".join(goal.output("offer").chunks()))) as z:
                        outputs[k] = {n: sha256(z.read(n)).hexdigest() for n in z.namelist()}
    clock["wall"], clock["cpu"] = tick() - wall, time.process_time_ns() - cpu
    end = proc.io_counters()
    io.update({k: getattr(end, k) - getattr(start, k)
               for k in ("read_chars", "write_chars", "read_bytes", "write_bytes")})
    io.update(rss=rss, maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024,
              growth=disk() - size, body=sum(len(pub.resources[u][0]) for u in pub.requests))
    print(json.dumps([mode, outputs, reports, clock, io, counts.calls], default=str))
```

Use a new empty directory for each series of rounds. In this example `sample` points to the temporary copy of the preceding Python block. Use an available CPU in place of logical CPU 3 on a different host. Each line in a result file contains mode, comparison values, reports, nanosecond totals, process and reader counters, and provider counters. Compare the second item of each pair before computing medians over the third through sixth items.

```bash
export PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
base=$(mktemp -d)
python "$sample" seed "$base"
measure_round() {
  local series="$1"
  shift
  for mode in "$@"
  do
    taskset -c 3 python "$sample" "$mode" "$base" "$series" >> "$base/$series.jsonl"
  done
}
measure_round primary1 Csolo Cjoin Fsolo Fjoin R Rreplay J Jreplay
measure_round primary2 J Jreplay R Rreplay Fjoin Fsolo Cjoin Csolo
measure_round primary3 Fsolo Fjoin Cjoin Csolo J Jreplay R Rreplay
measure_round same1 R Rrepeat J Jrepeat
measure_round same2 J Jrepeat R Rrepeat
measure_round same3 R Rrepeat J Jrepeat
```

### 13.5. Recover the exact comparison intended by the FNS test

The measurement example uses one space for the three separate runs. The repository test makes a different choice. It opens a distinct space for each goal and for the combination, in one interpreter, and traces Python allocations. A second intervention retained that test body and every assertion. It narrowed the inherited goal reads in a temporary request factory and froze the archive constructor. With the same imports as section 13.4, the following is the entire intervention. Here `base` contains the fixed inputs.

```python
from tempfile import TemporaryDirectory

original = f.request()
narrow = replace(original, goals=tuple(replace(g, read_from=("external",))
                                       for g in original.goals))
with TemporaryDirectory() as root, patch.object(ff, "archive", lambda: (base / "legal").read_bytes()), \
        patch.object(f, "request", lambda: narrow):
    f.test_separate_and_joined_execution_have_identical_facts_and_less_work(
        Path(root), lambda name, value: print(name, value))
```

Every assertion passed under this intervention. Legal, micro and register each had one index call, one asset call and one extraction. The combined run had two of each. Peak managed actions were 1, 1, 1 and 2. Peaks of traced Python allocations in bytes were respectively 85,918,704, 3,839,941, 3,114,165 and 12,787,036. The legal case ran first in the same interpreter. Lazy imports and previously initialized state can affect later samples. These peaks cannot be summed or interpreted as the memory saved by joining. The isolated process results provide a separate control. The original unmodified test remains a failure in group B. Its comparison in `796930a` is a useful performance requirement even though the fixture violates the effective read policy.

### 13.6. Reconstruct the targeted interventions

The table gives the fixture, exact mutation and observation point for checks outside the unmodified test groups. Use isolated temporary roots. Instrumentation must forward the original callable with its arguments and return its result unless the column explicitly specifies a replacement. For failure cases record goal outcomes and diagnostics before accessing a potentially absent output.

| ID | Starting point and controlled change | Observation and comparison |
|---|---|---|
| E01 | With the C fixture retain `c.PAIR` through `c._run`. Prepare a records-only pair, an unpinned review and an old-edition review. Insert independent SME R3. Then retain only debt from `c.workbook(1252, omit=True)`. | Compare witnesses after each insertion. Execute the old review, plain plan and pinned review separately. For W8 use the old edition for both `overdue_share.rub` as records and `debt.rub` as aligned. |
| E02 | Use all permutations of the three C goals in `Request` at windows 1 and 16. For two native roles reverse only the second `read_from` tuple. Inspect a further control with a records-only second tuple. | Index output by goal key, compare identity, masks, admissions, opened sources and actual reader calls. The unchanged mask set can have a different serialized order. |
| E03 | Use `f.request()` then `f.request(warm=True)`. For full replay use `retain_legal=True` in the first request. For ZIP tracing use Y1 and Y2 aligned to `f.BOUNDARY` with external reads. | Count `ZipFile.open` only when the parent contains `release_I.xlsx`. Compare Y1 and Y2 identities separately. Inspect the package member map before the result closes. |
| E04 | Preflight one external R3 goal. Replace `pub.resources[ff.SME_DATA]` with the same JSON plus one trailing space and unchanged media type. Reuse the review with `b'? broken'` as a second mutation. | Record the lack of preview calls, equality of route witnesses and eventual material admission or refusal. Keep source-byte identity distinct from statistical edition identity. |
| E05 | Read the second `SAMPLE` of `test_regional_parity` via `read_wide`. Supply it to an aligned M04 goal at 1 December. Rerun its review with `stratbox.domains.fns.methods.alignment._reference` returning 64 lowercase `b` characters. | Compare native rows, additions, identities and each property receipt. The mock changes a dependency identity only. |
| E06 | Use `test_banking_forms_reuse` as `t`. Supply `t._dbf('10')` or `t._dbf('77')` as a `Material` with source `t.TARGET` and metadata `issue_id=t.DAY`, `format='dbf'`. Pass the same issue and format to the direct refresh. For the other paths write to `space.incoming(t.TARGET) / t.NAME` and use `t.OPTIONS` offline. | Compare the direct row and raw CSV. In `run_task` use `TASK='banking_forms'` with discovery, preview-only and progress false. Wrap the instance's `run` to swap the file after the adapter has set `preflight`. Read `t._issue(result)` and selected references. Repeat the plan and reopen the first ID. |
| E07 | Use `t.Index` for April and May DBFs with values 12 and 20, `date_to=t.NEXT` and `save_models=True`. Retain the `form-model/` references. Reopen offline. | Call `workbook_from_records` for the first model and for both. Observe `core.rendering.verification.verify` and the child diagnostics at `RunResult.require`. Compare media type, nonempty bytes, lineage, source uses and the requested output port. |
| E08 | Supply the two R3 goals of section 9 with distinct keys and `retain=('records',)`. In the ZIP case replace the second with the group reference. Pause `ManagedRun.begin_prepared` after the original call for `operation.series.extract_any`, or `Execution._done` after completing `save_records`. | Use an event to signal the pause, issue `handle.cancel_goal` for the specified keys, release the event in a finally block and collect the result. Inspect the store, selection and accepted ports independently. Use a separate root per case. |
| E09 | Request retained SME R3 plus `operation.delivery.zip` and `operation.delivery.files` over the same `Members(Ref('r','group'))`. Change only the ZIP scratch limit from default to 1. Separately pair transient supplied R3 with the first C goal in both orders. | For ZIP inspect `membership_decisions` and outcomes. For search vary `Limits(joins=j)` over 3, 4, 5, 7 and 8. Read `review.resolutions[0].joins`, then run the reviewed 4 and 8 cases. Test `Limits(requirements=3)` separately. |
| E10 | Use `test_qualified_regional_density_both_routes_and_immutable_derivations`. At the first call for each of the records and snapshot paths, invoke the underlying `stationary_offices_per_100k` again with only the requested coordinate's perimeter changed to `alternative`. | Preserve the unmodified result for the original assertions. Inspect both additional results for rows, four missing components and failed assessment. Keep the formula identity check separate. |
| E11 | Use the 1-YUR input in section 10.2. The header is `region_code,region_name,le_not_ceased__all,le_bankruptcy_proceedings__all,le_ceased_bankruptcy_liquidation__all,le_not_ceased__commercial`. Leave code blank and use the exact national label from the economic mart fixture. Pin the row ending `500,,0,401` and then `500,,,401` via `pin_records` with the `WIDE` schema from `stratbox.actions.products.economic_marts.snapshot`. | Build A with `scenario='both'` and `'macro'` and B with `'both'`. Count `runtime.territory.render` calls and inspect `include_books`. Check the country layout, monthly coverage and audit. Publish the three combinations in section 10.3 into separate empty targets. |
| E12 | Follow the accepted-value construction in `test_accepted_dataset_to_two_scenarios_and_reproducible_revision`. Use a `SourceDataset` with corporate metric, period `2026-11`, RUB, scale 1,000,000 and value 100. Add the ISO `available_on` field to one or two rows as in H01–H04. | Load by `AcceptedUseRef` and `FactSelection` with only the corporate metric filter. Compare 29 and 30 November cutoffs, scaled value, identity and ambiguity. No input is claimed to carry authoritative publication-time evidence. |

### 13.7. What would falsify the proposed generalizations

1. **Sharing preserves the question.** A change in projected scope, control result, reference identity, required retention or comparison fact under a joint mask, with stable inputs and sufficient resources, falsifies unconditional sharing for that method. Randomize goal order and compare the smallest failing pair.
2. **Evidence survives reuse.** A retained subset producing full coverage for a larger requested population, or an older accepted sibling silently paired with a partial correction, falsifies the applicable reuse rule. Remove the original and retain only the evidence the contract claims is sufficient.
3. **Effects can be isolated.** An unrelated goal losing a valid value after an independent write failure, or a duplicate recipient write after a confirmed recovery, defeats the proposed independence claim. Interrupt at each durable boundary, including the interval after recipient commitment.
4. **The measured savings generalize.** Run official multi-period files with large controls, unequal masks, different memory caps, slow providers, contention and a repeated correction. Report distributions of end-to-end delay, time to the first useful answer, peak live data and bytes per accepted scope. If combined work misses the declared deadline or capacity, retain the separate route for that profile.
5. **Equivalent results are independently correct.** Agreement between two callers of the same mapper is insufficient. Verify selected source cells, units, exclusions and period boundaries independently, then corrupt one input, one descriptor and one output cell in separate trials. A silent acceptance identifies the next missing check.

## 14. What to preserve and what remains open

### 14.1. Which ideas already have an implementation basis

The distinction between an authored method and a question about an outcome is supported by observable behavior. The request and solver changes `fd3b873` and `1635b9e` establish bounded demands and inventory-based choices. The execution change `6cd5c6f` makes named demand and independent writers operational. The coverage change `9b241aa` is consistent with the separation seen in the five-goal run. These changes establish the intended mechanisms. Their actual limits are visible in V7, W8 and X3.

Two other boundaries show why intention needs a consumer test. The worksheet method in `b7eacf5` verifies a prefixed origin. The generic identified-use rule in `9f5a533` admits a bare digest and explicitly excludes plain labels and derived rows. Each check has a defensible purpose. Their composition excludes the tested valid worksheet. Likewise the typed representation comparison introduced in `9c79510` and the offline workbook use in `927da69` do not yet meet at a working verification path. The evidence supports a contract mismatch. It does not establish a deliberate decision to exclude the users of those paths.

The worksheet integration in `a7e29b7` and correction ordering in `9344b5a` support selection by edition before reuse of a sibling. The observed producer counters in `95b34fb` support charging shared work once. Their existence does not make an extraction counter a measure of sheet count, a selected reference a measure of disk writes, or an eligibility declaration proof of actual reuse.

### 14.2. Disposition for consolidation

| ID | Disposition | Finding to carry forward | Safeguard or next decision |
|---|---|---|---|
| S01 | Preserve | Commands, operations, scenarios and cascades describe authored work. Goals describe demands. Tasks add selection and product policy. Attempts and effects need independent identities. | Keep direct, managed and client entrances comparable at declared outputs. |
| S02 | Preserve | Choose admissible evidence before optimizing it. Share common reads while keeping scopes, controls, writes and acceptance separate. | Retain W1–W5, the two-part archive control, role-specific failure and the narrow-region replay as distinct tests. |
| S03 | Preserve | Treat source date, comparison coordinate, availability and display date independently. Keep native, derived and integrated evidence paths. | Carry the calendar, geography, denominator, control and historical cutoff tests with the general rule. |
| S04 | Preserve | Track fulfillment, coverage, persistence and delivery independently. | A cancelled goal may have a durable member. A verified product may have gaps. An offer may have no recipient. |
| C01 | Clarify first | The qualification and XLSX verification boundaries currently exclude legitimate expected consumers. | Establish typed occurrence evidence and format-aware content verification. Test the next public consumer and all negative controls. |
| C02 | Clarify first | A review can contain accepted observations, decisions still subject to change and completely unknown future bytes. | State the requested binding, prove late checks, and make the consequence of a changed input visible. |
| C03 | Clarify | The meaning of empty assessment, empty sample bucket, selected bytes, scratch bytes and reported joins depends on the producer. | Publish precise units, evidence scope and a stable denominator. Keep a separate counter for rejected work. |
| C04 | Clarify | The FNS comparison uses already normalized demands under a newly narrowed policy. | Construct both sides with the same explicit reads. Preserve the access violation as a negative test. |
| O01 | Open | When equal-priority goals cannot all be explored, may request order determine the winner? | Compare declared priority, equitable allocation and indivisible completion on L1–L5 before making order normative. |
| O02 | Open | Which notebook tasks promise the exact reviewed material and which resolve at launch? | Choose by task and user intent. A declaration requiring unseen exact bytes creates a separate staging duty. |
| O03 | Open | Does a national release require a stable list of indicators, an adaptive list with explicit exclusions, or both views? | Compare P1 and P3 against the same required grid. Decide which omissions block release. |
| O04 | Open | Which evidence must remain available to prove a historical question, for how long and at what storage cost? | Separate reopening, recalculating, checking a correction and reconstructing the information set at a cutoff. |

### 14.3. Recommended sequence and the principal open question

1. **Restore the four broken expectations.** Keep true authorization and evidence checks strict. Fix the fixture policy, establish the native-source handoff, verify workbooks through their consumer and settle empty-sample semantics. The exit condition is a positive and a negative public test at each boundary.
2. **Expose the actual promise.** Have every entrance report the binding mode, pending inputs, requested acceptance and retention, then the actual result and outstanding effects. Validate with the file swap, edition correction, changed reference and recipient interruption.
3. **Make alternatives comparable.** Move repeated rules for admissibility, evidence and resource accounting into common mechanisms only where the controls agree. Keep source-specific transformations, products and release decisions with their owners. Use the same comparison on a new family before claiming generality.
4. **Optimize under declared constraints.** Count physical reads and verification, measure the first usable result as well as total elapsed time, test equal-priority allocation and require unchanged obligations. Generalize performance claims only after representative publisher and host measurements.

**The principal open question is which changes a user consents to when approving a run.** That decision determines what must be pinned, which evidence can be substituted, whether work can be shared, which results may survive a partial failure and what a repeat is allowed to do. Stratbox already has several mechanisms for those decisions. The proposed common model makes the contract visible to each caller and checks its fulfillment at each consumer.

## 15. External sources

The following sources support only the comparison concepts and measurement conventions indicated. The Stratbox observations and proposed decisions stand on the implementation and experiments described above.

| ID | Source | Specific claim used |
|---|---|---|
| E1 | [OpenLineage object model](https://openlineage.io/docs/spec/object-model/) | A job describes work and a run identifies an occurrence of that work. Section 2 adds the internal distinctions needed here. |
| E2 | [Dask user interfaces](https://docs.dask.org/en/stable/user-interfaces.html) | Computing multiple results together can share intermediate work. Section 11 measures where that saving actually occurred in Stratbox. |
| E3 | [Python 3.12 Future.cancel](https://docs.python.org/3.12/library/concurrent.futures.html#concurrent.futures.Future.cancel) | A future already running or finished cannot be cancelled by this method. Section 9 separately examines withdrawal of demand on shared work. |
| E4 | [AWS Builders’ Library on safe retries with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | A caller-provided request identity helps distinguish a retry from a new intent. Section 9 tests identity and recipient reconciliation at a delivery boundary. |
| E5 | [Python 3.12 time functions](https://docs.python.org/3.12/library/time.html) | The performance counter measures elapsed intervals. Process CPU time excludes time asleep. Section 11 distinguishes those quantities and accumulated action waits. |
| E6 | [Linux process I/O accounting](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html) | Bytes returned through read and write calls differ from storage-layer byte counters. Section 11 reports these separately. |
| E7 | [Linux getrusage](https://man7.org/linux/man-pages/man2/getrusage.2.html) | Linux reports maximum resident set size in KiB. Section 11 converts the process high-water mark to MiB. |
