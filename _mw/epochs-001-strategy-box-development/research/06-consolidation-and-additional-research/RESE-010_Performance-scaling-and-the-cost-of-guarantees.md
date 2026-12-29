# RESE-010. Performance, scaling and the cost of guarantees

**Assessment** 29 December 2026 · **Implementation tested** Stratbox `cf82ebe4dc89af3f7025ae0557de13f084a48ed7` · **Scope** Statistical operations, execution, retained evidence, integrated history and workbook delivery

**Recommendation for evaluation.** Share a verified input for the lifetime of a well-defined use. Keep the decision to accept each result, retain it or release it independent. Start with one workbook read for related sheets, one verified traversal for a complete in-process read of history and one regional calculation for a coherent four-book edition. Preserve separate paths for a single value, a resumable reader and a publisher repeating an earlier release. These are engineering choices under review. This study changes no execution policy.

**Measured locally.** On three goals from one workbook, sharing cut physical workbook decodes from three to one and won all 20 paired comparisons. On two registers it saved a fetch yet lost four of five comparisons at concurrency two without retention. Reading 3,072 integrated facts took 2.416 s in 24 small pages and 0.116 s in one pass. Each page verified the whole snapshot. A separate 9,024-row table passed physical checks but exhausted a 10,000-object metadata budget on typed opening. On 488 real CSVs, regional assembly consumed 753 of 892 seconds in the standalone national build. A single internal replay from ready regional evidence reproduced the entire national result in 41.26 s, excluding public request handling. The timings below distinguish repeatable work counts, noisy local latencies and proposals requiring a new contract.

## Contents

1. **What counts as a saving** defines equivalence, the measurement boundaries and the failure controls.
2. **The price of one quarterly value** separates process startup, planning, calculation, evidence and persistence.
3. **Which goals should travel together** compares two registers and three sheets, including replay, damage and cancellation.
4. **How work grows and overlaps** varies the planning graph, workbook shape and worker supply.
5. **How much history to prepare** compares scans, two indexes, integrated storage, correction and loss of a process.
6. **When a retained answer is sufficient** follows office density from two sources to a second consumer.
7. **Where large tables stop** isolates metadata, payload and scratch limits and tests bounded alternatives.
8. **Where four reports spend their time** measures a real release, regional reuse, explanation, rendering and delivery.
9. **Which changes to attempt first** sets priorities, rejection tests and operating choices.
10. **Findings for consolidation** assigns each result to a decision and a falsifier.
11. **External sources** specifies the limited measurement and implementation claims supported by external documentation.

## 1. What counts as a saving

### 1.1 The unit of comparison

A user may need a number once, an accepted statistical result that survives a restart, or a release another reader can verify. The useful endpoint determines what may be removed. For a dashboard, the first admitted page can be useful. For a four-book release, an early workbook cannot authorize the other three. For a historical replay even a numerically identical later edition can be wrong.

| Code | Invariant to hold fixed | Independent reason to reject a faster route |
|---|---|---|
| Q1 | Exact occurrence, availability cut, selection, permission to read and allowed destinations | A broader read, a second publication, or an unwanted copy of an original |
| Q2 | Value, scale, period and basis, perimeter, definition, source coordinate, absence status and eligible use | A changed footnote, a rounded component sum substituted for the published total, or a blank treated as zero |
| Q3 | Required coverage, exclusions, failed members, evidence of parents and method, visibility after restart | Fewer eligible rows silently turn an incomplete fixed scope into a complete variable scope |
| Q4 | Delivery state and recovery rights | A valid file exists locally while no authorized edition can be reopened by its recipient |

A candidate can eliminate work **inside** one verified operation when its inputs are stable and each consumer retains its own acceptance decision. A new process needs an independently checkable binding to retained bytes and method. A new projection may also need another purpose, dictionary, geography or control set. The cheapest valid comparison fixes Q1–Q4 first. Tables of lower-level timings explicitly narrow this contract.

### 1.2 What was timed

All experiments below were local on Linux x86-64, CPython 3.12.16, SQLite 3.55.0, openpyxl 3.1.5 and XlsxWriter 3.3.5. The shared machine exposed nine logical processors and about 9.73 GiB of RAM. The workspace volume was 20 GiB. CPU shares and storage latency were variable. Use one numerical-library thread, `PYTHONHASHSEED=0`, bytecode writes disabled, the source directory and repository root on the import path, temporary stores and an isolated scratch directory per heavy worker. Source retrieval preceded the timed calculations. Network access for data was disabled or replaced with a counted local fixture. No external publication took place.

**1.2.1 Clocks.** Wall time uses `perf_counter`. Process CPU uses `process_time` across threads [E1]. Timers wrap the named calls in the same process, except where a parent times a child. Medians show min–max in brackets. Times in a row are independently aggregated. Wall ranges describe dispersion, with no inference of statistical significance. Short comparisons rotate or reverse order unless described as component batches. Runs with different fixtures, store duties or timer boundaries cannot be subtracted as if paired. There was no OS page-cache flush. Cold means a new process or empty application state as indicated.

**1.2.2 Accounting.** A parent interval includes its children. Summing action waits, checks and concurrent CPU as user latency would count some intervals twice. For an explicit overlap control, sum the task spans and subtract the duration of their union. For the real coordinator, use elapsed time, process CPU, peak admitted actions and summed phase counters separately. Process peak RSS is a high-water mark including imports and earlier operations in that worker. Directory growth counts logical bytes including control files. Input calls count application reads or decodes. Neither these counters nor process character I/O measure storage-device traffic. Kernel cache residency, isolated allocator peaks for every action, server delay and network throughput were unavailable.

**1.2.3 Existing instruments.** In `benchmark_execution.sample`, box startup and plan preparation precede the submission-to-result timer. Joining, optional polling and a second submission in the reuse case can fall inside it. Output equality is checked afterwards. `benchmark_analytical_routes` times `workspace.run` inside a worker. Provisioning and independent artifact inspection are separate. `benchmark_qualification_reads` times a qualification page and compares signatures including claims and knowledge cut outside the interval. `benchmark_lifecycle_evidence` distinguishes seeding, opening and individual queries. None of those intervals by itself answers how long an analyst waits from a fresh interpreter to a checked edition.

### 1.3 Reproducible regression boundary

Run the following selection locally from the project root with the same dependencies and pytest 9.2.0. Temporary instrumentation in this study consisted of timing wrappers, counted providers and local controls. The recipes below specify the inputs and expected answers independently of those wrappers.

```bash
python -m pytest -q -p no:cacheprovider --tb=short -rs \
  tests/performance \
  tests/integration/space/{test_goal_planning,test_transition_readers,test_universe_transitions}.py \
  tests/integration/space/fns/{test_goal_matrix,test_goal_cancellation,test_scope_preparation}.py \
  tests/integration/standard_routes/{test_cbr_worksheet_goals,test_country_projection,test_economic_marts}.py \
  tests/core_target/{test_http_parallelism,test_parallelism_profile}.py
```

**Observed** 99 passed, two failed, four skipped. The register comparison failed on read authority before timing. The worksheet test encountered partial success on qualified alignment. Section 3 preserves both failures and narrows the experiments accordingly. The skipped restoration gates require opt-in real inputs or the unavailable optimization backend. There is no full-suite, solver-backend or production-host performance claim here.

**How to interpret the earlier findings.** The three-to-one workbook read reduction in RESE-002 is an observation about shared input work. It does not imply a threefold reduction in latency. The version and purpose conditions in RESE-003 determine whether a retained answer is eligible for a new use. Sections 3 and 5 test these propositions independently. The code at the tested commit is unchanged from the study baseline `ba7a6cb61e414ef0af582e3748e113497bcb5bf5`. The timing, failure and restoration results below are new measurements unless explicitly identified as earlier observations.

## 2. The price of one quarterly value

### 2.1 Startup changes the best first step

Alternate five fresh Python workers with five workers that start the same small harness and exit. In a used worker import `StrategyBox`, `catalog_snapshot` and `Material`, take two snapshots, assert object identity, enter a box with provider discovery disabled and prepare `command.material.identify` on the bytes of `catalog benchmark` once and ten more times. The control includes harness imports. The parent clock includes launch and teardown. No calculation runs in this probe.

| Code | Interval | Median ms [range] |
|---|---|---:|
| S1 | Minimal worker, end to end | 84 [31–131] |
| S2 | Used worker, end to end | 17,949 [14,300–19,547] |
| S3 | Imports within S2 | 2,364 [1,923–3,290] |
| S4 | First catalog construction | 14,770 [11,711–16,007] |
| S5 | Second catalog lookup | 0.031 [0.024–2.297] |
| S6 | Box entry | 24.3 [11.4–53.2] |
| S7 | First preparation | 72.0 [57.6–133.0] |
| S8 | Mean per preparation in each ten-call block | 8.94 [4.56–10.66] |

Median used-worker CPU in the inner interval was 17.09 s, median peak RSS 142,980 KiB. Even a perfectly free numerical function leaves most fresh-start latency intact here. Reusing an already reviewed catalog in a compatible session is the first operational lever for repeated interactive calls. A persisted catalog would need an exact definition and capability binding, invalidation and a measurable advantage over rebuilding. A long-lived worker keeps memory and potentially obsolete definitions alive. Restart with changed capabilities must trigger fresh review.

### 2.2 G controls the meaning before it controls the clock

Construct `SourceDataset("fixture.investment", rows, assessment=Assessment("complete"))`. Use two reported quarterly interval flows for RU in `iso3166-1`, empty dimensions, perimeter and footnote `firms-A`, metric and definition `investment`, methodology `survey`, reference `geo`, RUB at scale 1,000, YTD from 1 January 2026. Ends are 31 March and 30 June, amounts 100 and 260, evidence references `a` and `b`. Under a common population and start, subtracting adjacent cumulative amounts gives Q2 = 160 thousand or 0.16 million RUB.

| Code | Change just one condition in the scientific calculation | Expected check and observation |
|---|---|---|
| G1 | Replace 260 by 270, then independently change the first amount to 130 with the original 260 | 170 and 130 respectively. A cached Q2 needs both parent editions. |
| G2 | Express 260 thousand as 0.26 million | The mixed-scale pair failed with `calculation.preceding_ytd_required`. `convert` maps 0.26 million to 260 thousand exactly. Preserve the source scale, record conversion and use the comparable pair. |
| G3 | Change the declared perimeter, then separately the definition | The first loses its comparable predecessor. The second yields `calculation.semantic_mismatch`. Preserve both source values. |
| G4 | Change only the free-text coverage note to `firms-B` | Identity changed, yet the calculation returned complete and 160. A changed population in prose must trigger interpretation or review before subtraction. |
| G5 | Move the end to 29 June | The calculation still labeled the result 30 June and complete. A calendar mapping cannot independently establish coverage of the final day. |

G4 and G5 are negative controls for successful executions. Faster replay of the exact output would repeat the same unresolved judgment. The domain owns effective scope and interval admission, the shared function owns arithmetic on admitted operands, and a product owns display scale and rounding. An unresolved note should leave the two reported totals visible with the derived quarter withheld pending evidence.

### 2.3 Direct, prepared and submitted are different endpoints

Use `operation.calculate.flow` with `observations` bound to G. Capture the argument triple reaching `shared.data.datasets.calculations.calculate_flow` during one successful prepared execution, immediately restore the function and use that exact triple for the direct comparison. The bare scientific call with `semantic_profile=scientific` had identity prefix `3a5514408f31`. The public call and its exact direct counterpart agreed on rows and identity `1af79e7f5d42`. Equality of 160 alone would have admitted a different contract.

Warm the catalog. In separate memory and directory `StateEvidenceStore` blocks, rotate direct, `box.prepare`, `box.run(plan)` and `box.invoke`, discard the first rotation, keep nine. For each executed plan require success and obtain the dataset inside the result context. Check rows and identity after timing. With one output, return is the first usable answer. A plan alone has no result.

| Code | Operation | Memory ms [range] | Directory ms [range] | CPU ms, memory / directory |
|---|---|---:|---:|---:|
| G6 | Direct, already bound | 2.61 [1.93–6.35] | 2.75 [1.87–10.32] | 2.59 / 2.75 |
| G7 | Prepare only | 8.43 [6.18–12.56] | 10.53 [5.99–64.06] | 8.44 / 11.04 |
| G8 | Execute the existing plan | 70.68 [45.76–224.18] | 99.70 [50.79–220.40] | 65.60 / 91.93 |
| G9 | Invoke from the public request | 122.33 [68.92–430.65] | 120.75 [61.45–531.31] | 110.38 / 111.27 |

In memory, the G9 phase medians in ms were 33.23 preparation, 14.48 admission, 2.12 waiting, 1.05 input preparation, 4.60 invocation, 8.42 acceptance, 18.44 commitment and 15.36 finalization. Invocation was roughly 4% of median elapsed time. The exact direct function cost about 2% on this basis. These ratios characterize this tiny case. The directory and memory ranges overlap substantially. Neither a speed ranking between stores nor an additive decomposition of the median follows.

Each managed call started one invocation with zero cache hits. Seven coordinator fact appends occupied a nested median 14.85 ms on G9 in memory and 15.91 ms on disk, measured around the bound `facts.append`. G8 appends took 9.97 and 17.85 ms. This includes callback work and overlaps other phases. The directory held 4,992,042 logical bytes before closing after the reference execution and ten runs of each managed path, including control state. Peak RSS across blocks was 144,712 KiB. A direct function returns the dataset without this run history, recovery record or independent admission.

### 2.4 Cost of constructing and recovering evidence

For the unbound scientific fixture, time eleven consecutive batches per component on the same process, divide by the batch size and report the resulting distribution. Use compact UTF-8 JSON over `canonical_tree` and `restore_tree` with a 500,000-node ceiling. Input and output encoded to 1,568 and 4,848 bytes. The recovered output identity matched. This is a codec probe, separate from the store journal.

| Code | Component | Calls per batch | Microseconds per call [range] |
|---|---|---:|---:|
| G10 | Decimal subtraction | 5,000 | 0.204 [0.164–0.567] |
| G11 | Wrap the two rows with their assessment | 100 | 49.8 [45.5–100.8] |
| G12 | Traverse input references on the row tuple | 100 | 195 [173–520] |
| G13 | Scientific calculation including dataset construction and evidence | 20 | 1,508 [1,156–6,428] |
| G14 | Canonical tree and JSON encoding of the result | 20 | 347 [275–621] |
| G15 | SHA-256 on already encoded bytes | 1,000 | 7.28 [4.35–47.24] |
| G16 | Parse and restore the typed result | 20 | 821 [586–2,523] |

Optimizing subtraction or the final hash alone has a very small ceiling here. Reusing checked operands and a prepared selection can matter. For an exploratory value, allow the scientific operation with explicit assumptions. When downstream work depends on provenance, pay for the admitted result and retain parents, decision, algorithm and controls. Fine-grained progress samples may be aggregated separately from evidence required to explain acceptance or recover an interrupted action.

## 3. Which goals should travel together

### 3.1 An identical request envelope

In `actions/preparation/sharing.py` the choice of common producer depends on the demand partition, equivalent choices, ownership and checks. It can reduce the graph before the coordinator sees any invocations. `core/execution/coordinator/engine.py` then arbitrates ready work and claims. In `work_accounting`, avoided invocations count joins to an invocation and cache hits. A producer removed during planning contributes neither. In every timed bundle below that counter was zero.

**A.** Use the synthetic local publisher from `tests/integration/space/fns/test_goal_matrix.py` and freeze the generated legal archive bytes. Request legal Y2 and SME M04 aligned to 1 December 2026 plus the SME R3 register of 10 November. Explicitly set each goal and the request to `read_from=('external',)` with the registered fixture as the only provider. In the unmodified test `test_separate_and_joined_execution_have_identical_facts_and_less_work` a goal admits a broader source set than its enclosing request. `goals.read_outside_policy` prevents the comparison. The measured variant restricts the goals, preserving the request boundary. No fallback to retained material is possible.

**B.** Freeze `test_cbr_worksheet_goals.workbook()`, use `books.request` with `debt.rub`, `overdue.rub` and `overdue_share.rub` from those bytes offline. The principal of 1,250.5 and arrears of 125.05 imply a 0.1 fraction. The second denominator is zero, so its share must be unavailable. A sole arrears consumer still requires the principal control.

**3.1.1 Protocol.** Warm the Python process and catalog. Open an empty temporary space per variant. Execute three one-goal requests sequentially in that space or a single three-goal request. Set both `with_parallelism(p)` and the request window to p. Forbid original, readable and product retention throughout. Either forbid all records writes or allow just one explicitly requested retained table, the register in A or principal in B. Five rounds reverse capacity order and alternate the pair order. Time preflight, run, eligibility checks, dataset access and result closure. First is the first accepted set available to this synchronous caller before closure. It can cover one goal in separate mode and all three in joint mode. Space opening, fixture construction and final comparisons are outside.

Compare series, issue, edition, rows with evidence, additions and coverage against the first successful result for **every** variant. Check the store separately for zero or one retained records reference and zero original references. A records-only permission does not require persisting all inputs.

### 3.2 Latency and work can point in opposite directions

The time unit is seconds. Each row represents five paired bundles. Peak is the observed joint peak of actions, distinct from the configured ceiling. Each pair of medians is separate / joint.

| Code | Capacity and retention | Separate elapsed [range] | Joint elapsed [range] | First accepted | Process CPU | Peak | Joint wins |
|---|---|---:|---:|---:|---:|---:|---:|
| A1 | 1, transient | 15.87 [11.62–17.93] | 12.82 [9.38–15.98] | 9.75 / 12.82 | 13.74 / 10.52 | 1 | 5/5 |
| A2 | 2, transient | 14.02 [9.50–16.44] | 14.85 [9.90–19.94] | 8.26 / 14.85 | 12.96 / 14.51 | 2 | 1/5 |
| A3 | 4, transient | 16.49 [10.82–31.24] | 16.14 [10.07–19.71] | 9.61 / 16.14 | 15.01 / 14.46 | 2 | 3/5 |
| A4 | 2, register retained | 20.60 [13.18–30.35] | 15.89 [12.06–18.31] | 12.06 / 15.89 | 19.12 / 16.17 | 2 | 4/5 |
| B1 | 1, transient | 3.79 [2.42–4.76] | 1.10 [0.64–1.39] | 1.14 / 1.10 | 3.58 / 1.04 | 1 | 5/5 |
| B2 | 2, transient | 3.74 [2.60–4.81] | 1.09 [0.84–2.72] | 1.53 / 1.09 | 3.57 / 1.01 | 1 | 5/5 |
| B3 | 4, transient | 4.34 [2.59–5.01] | 1.18 [0.54–2.42] | 0.88 / 1.18 | 3.93 / 1.14 | 1 | 5/5 |
| B4 | 2, principal retained | 4.88 [2.60–5.62] | 2.03 [1.45–2.98] | 2.10 / 2.03 | 4.57 / 1.97 | 1 | 5/5 |

**A.** Index calls, asset fetches and admitted extractions each fell from three to two. The heavy workbook was read once in both variants, with 64 sheets and 4,668 materialized cells. The saved duplicate concerned the other register. At A2 the medians of action acceptance sums were 4.80 / 8.69 s and waiting sums 16.68 / 30.15 s. Multiple waiting intervals overlap each other and active work. A rise in summed waiting does not establish a causal delay of 13.47 s. A2 measured a real reversal in elapsed medians, with wide overlap. A slower remote provider could reverse it again. Under a simple serial assumption the missing third fetch would have to save about another 0.83 s on the critical path to offset the observed median difference. This is a sensitivity estimate.

**B.** Workbook reader calls fell from three to one, sheets from five to two, cells from 35 to 14 and admitted extractions from three to one. At B2, reader medians were only 24 / 11 ms. The acceptance sums were 503 / 109 ms, commitment 790 / 232 ms and preparation 271 / 92 ms. Sharing eliminated whole managed paths. Raising capacity above one added no observed action concurrency in this case. If the user needs only principal immediately, forcing it to wait for unrelated consumers may lose the first-answer advantage seen at B3.

**3.2.1 Storage cost.** Median retained counters in A4 and B4 were 533 and 2,335 bytes per bundle in either mode. Median total directory growth in the joint variants was 329,685 and 213,015 bytes, compared with 191,196 and 182,298 in transient A2 and B2. Catalogs, control state and records incur different costs. Peak process RSS across all 80 bundles was 166,904 KiB. Zero reported scratch bytes for these requests cannot establish zero temporary I/O inside libraries.

### 3.3 Replay is another workload

The following are single transition probes. Inside an open space with parallelism two, time `space.run` through inspection of the named results, including the package check in A. Exclude imports and catalog construction. Independent imports and catalog setup in the fresh replay worker cost another 2.63 and 13.03 s. A reused process can therefore finish the nominally more expensive first execution before a fresh process finishes replay.

| Code | Invocation | Wall / CPU s | Physical work and check |
|---|---|---:|---|
| A5 | Five-goal `request(retain_legal=True)` | 21.66 / 19.89 | Two index/asset pairs, two extractions, two native saves, alignments, a panel and a three-member ZIP offer. No original retained. |
| A6 | New interpreter, offline, `request(warm=True)` | 11.15 / 9.68 | Two records reads, zero extractions, projections, one records save, two alignments and panel/package rebuilt. Dataset and panel digest prefixes matched A5. |
| A7 | Change only the geography reference digest to 64 letters `b` in the replaying evaluator | 6.71 / 6.15 | Aligned identities changed for both series. Register identity, observed values, aligned columns and panel content stayed fixed. |
| B5 | Native pair retained from material | 2.60 / 2.24 | One extraction and two saves |
| B6 | Same process, records only | 1.41 / 1.30 | Two records reads, same pair of table and content digest prefixes |
| B7 | New interpreter, records only | 2.42 / 2.19 | Same evidence comparison and zero original reads |
| B8 | Reopen for share and aligned debt together | 1.96 / 1.73 | Share succeeded, alignment failed. The bundle was partial. |

A5–A7 use the five-goal fixture with synthetic labels and explicit partial-panel permission. The native SME issue is 10 November 2026, the legal issue 1 December. Check the SME M04 member and fixture value 13,169, the native R3 controls, the aligned boundary of 1 December and the panel member against the bytes in the ZIP. Both issue dates must survive. The aligned CSV uses the boundary. Calling `reporting_date` on that boundary with `next_month_start` gives 30 November for the month-end presentation. Storing only the label would destroy information needed on replay. A7 perturbs the reference identity without changing lookup results. Section 6 tests a change in the actual mapping. Digest prefixes here were 16 hex characters, a regression check weaker than full byte comparison.

**3.3.1 Where B8 first diverges.** In `domains/cbr/methods/records/workbooks.py` the workbook origin is constructed and verified as `sha256:` followed by the edition. `StatisticalTable.source_uses` requires a bare 64-character lowercase hex origin for this native case. The observed debt table had a 71-character origin and zero qualified uses. `test_combined_and_cold_worksheet_routes` expects both goals to succeed. Its mixed path failed, and the isolated replay exposed `source.qualified_use_required` on alignment. Preserve a single validated origin representation at this boundary, then test direct and restored qualified uses against a changed parent. Retries or more workers cannot reconcile those predicates.

### 3.4 Damage, withdrawal and pressure

**3.4.1 Damage.** In `test_damaged_table_does_not_discard_valid_sibling` append another Moscow observation of 1 solely to the arrears sheet, request both native tables with records retention and check inventory. Only principal survived. A second local run added the dependent share to that damaged request. One extraction produced a partial bundle, with `records.table_rejected.cbr.observation_duplicate` for both arrears and share and a single principal save. As a selectivity control, adding the duplicate to the unrelated total sheet instead left the three requested projections successful. The separate correction test changes principal to 1,252 in a new edition with the arrears sheet omitted. It keeps the old pair addressable, rejects mixing new principal with old arrears and refuses stale promotion. This is the lower bound on safe reuse after a correction. For a dependent share the numerator and denominator must belong to the same eligible edition.

**3.4.2 Cancellation.** Gate `ManagedRun.begin_prepared` immediately after submitting the shared extraction, cancel only the share and release the gate. The observed result was partial. One extraction fed two successful projections, the share was cancelled, no table remained in inventory, a second cancellation returned false and a subsequent share request succeeded. The register cancellation tests withdraw one or both consumers after submission. A surviving demand kept its result. Withdrawing all demands removed eligibility for both. Neither test establishes how quickly an uncooperative external reader stops.

**3.4.3 No free worker.** The origin-slot test holds a local adapter slot, sets the next request deadline to 0.05 s and separately cancels a waiter. Both controls act before another adapter entry. Model this as a capacity wait, separate from a failed read. A second process opening the same active offline space during the large-table probe also received a busy-root refusal. Closing the owner permitted the independent read. Deleting a lock, broadening read authority or resubmitting a write whose outcome is unknown would invalidate the comparison.

## 4. How work grows and overlaps

### 4.1 Goals, common parents and an abrupt planning boundary

The solver in `actions/preparation/solver.py` counts the union of work by key and refuses incompatible facts or choices. It ranks by priority, then effects, requests, size, decodes and writes in order, then steps. This ordering protects explicit priorities. It has no measurement of the actual storage latency, destination contention or time until the first usable answer. A2 illustrates the difference.

For a reproducible isolated probe, create a root requiring n named leaves. Leaf i contributes `Work(parent[i mod p], decodes=1)` and `Work(goal[i], writes=a)` with choice a equal to zero, or either zero or one in the two-choice variant. Use distinct choice names per alternative within a leaf. Call `solve` with default limits, seven rotations. With one option the expected work cardinality is n + p for p ≤ n.

| Code | Leaves / parents / options per leaf | Joins | Distinct work or stop | Median ms [range] |
|---|---|---:|---|---:|
| P1 | 1 / 1 / 1 | 4 | 2 | 0.036 [0.029–0.163] |
| P2 | 8 / 1 / 1 | 18 | 9 | 0.104 [0.088–0.399] |
| P3 | 64 / 1 / 1 | 130 | 65 | 1.023 [0.781–1.429] |
| P4 | 64 / 8 / 1 | 130 | 72 | 1.064 [0.983–1.173] |
| P5 | 64 / 64 / 1 | 130 | 128 | 1.169 [1.108–1.445] |
| P6 | 4 / 4 / 2 | 33 | 8 | 0.571 [0.321–0.637] |
| P7 | 5 / 5 / 2 | 53 | 10 | 1.061 [0.802–1.436] |
| P8 | 6 / 6 / 2 | 58 | Root alternatives exhausted | 1.046 [0.793–1.296] |

The default limits are 32 levels, 4,096 requirements, 32 alternatives and 50,000 joins. Five binary leaves fit 32 combinations. Six allow 64, so the top-level alternatives budget stops exploration before a complete ranking. A cheap failure is no completed plan. If alternatives are truly independent, factor them after proving identical obligations at the join. A common cap increase exposes much larger search spaces and does nothing to resolve scientific ambiguity.

A different mechanism, dependency analysis in `tests/performance`, visited 502, 5,002 and 50,002 expressions for widths 100, 1,000 and 10,000. The regression reports three-run median times of 1.49, 24.63 and 307.40 ms without ranges and traced peaks 91,784, 873,880 and 8,921,280 bytes. This family shows near-linear visit counts. A wide deterministic expression graph and a graph with many alternative interpretations deserve separate budgets.

### 4.2 Rows and worksheets impose different costs

Generate constant-memory XLSX sheets `T0` through `T(n-1)`. Zero-based row j on sheet i is `[1000*i+j, 2*j, 3, 4]`. Precompute byte identity, pass a fresh in-memory stream to `read_workbook_cells_stream` with a selector for T0 or no selector, rotate five times and compare the entire first-sheet cell sequence separately. Generation and source hashing precede timing. Both paths still open a workbook.

| Code | Sheets × rows each | Selected cells / all | T0 only ms [range] | Whole workbook ms [range] |
|---|---|---:|---:|---:|
| X1 | 1 × 64 | 256 / 256 | 12.9 [7.5–224.4] | 7.9 [5.8–10.1] |
| X2 | 4 × 64 | 256 / 1,024 | 21.6 [11.3–24.2] | 26.3 [22.8–45.7] |
| X3 | 16 × 64 | 256 / 4,096 | 37.0 [30.4–55.1] | 143.1 [92.2–214.4] |
| X4 | 4 × 256 | 1,024 / 4,096 | 47.2 [42.9–48.6] | 112.5 [87.6–151.4] |
| X5 | 4 × 1,024 | 4,096 / 16,384 | 189.5 [173.5–200.8] | 435.3 [417.6–658.0] |

T0 was identical in all five pairs. Skipping irrelevant cell materialization is valuable for a sparse selection. It still costs more to find one sheet among sixteen than among four in this sample. X1 cautions against adding a selection layer to a tiny single-sheet reader for speed alone. With real workbooks retain visibility, alias ambiguity, footnotes and all control sheets required by the result. Physical screening does not decide which facts are comparable.

### 4.3 A controlled loss of parallelism

As a scheduling control outside the Stratbox coordinator, give a `ThreadPoolExecutor` 16 independent tasks. Each either sleeps 7 ms then converts 1,234 million RUB to 1.234 billion, or inflates the same gzip payload of 6,000 lines `i,unit,1234` and sums the first column to 17,997,000. Submit contiguous batches, run items sequentially in each batch, collect with `as_completed`, verify the 16 unique task numbers. Rotate and reverse order across nine trials at 1, 2, 4 and 8 threads and batch sizes 1, 8 and 16. Include pool creation and shutdown. A returned batch is the first usable unit.

| Code | Work, workers / batch | Wall ms [range] | First ms | CPU ms | Sum / union / overlap ms |
|---|---|---:|---:|---:|---:|
| W1 | Wait, 1 / 1 | 151.4 [120.3–183.2] | 10.0 | 6.5 | 128.4 / 128.4 / 0 |
| W2 | Wait, 4 / 1 | 55.7 [33.6–120.0] | 12.8 | 7.8 | 142.9 / 39.9 / 97.6 |
| W3 | Wait, 4 / 8 | 74.7 [61.9–89.8] | 65.5 | 4.8 | 131.3 / 69.9 / 61.8 |
| W4 | Wait, 4 / 16 | 146.0 [119.9–255.3] | 144.3 | 8.5 | 137.9 / 137.9 / 0 |
| W5 | Wait, 8 / 1 | 44.4 [22.2–66.1] | 10.8 | 11.0 | 142.7 / 31.7 / 102.5 |
| W6 | Inflate and sum, 1 / 1 | 86.3 [37.7–159.1] | 11.6 | 49.5 | 80.7 / 80.7 / 0 |
| W7 | Inflate and sum, 2 / 1 | 65.5 [36.1–111.5] | 8.6 | 60.3 | 114.0 / 64.5 / 53.3 |
| W8 | Inflate and sum, 4 / 1 | 116.7 [59.6–179.2] | 42.7 | 75.8 | 209.3 / 100.0 / 119.2 |

The union counts elapsed time with at least one task active, including time asleep. Overlap is computed per trial before aggregation, so medians need not subtract exactly. One giant batch destroys overlap even with idle workers. Additional threads increased median CPU and elapsed time from W7 to W8. The broad ranges preclude a universal optimum. Keep independent waits schedulable, group genuinely common decodes, and place separate limits on simultaneous large bodies, admission and origin slots.

## 5. How much history to prepare

### 5.1 A common numerical task with several assurance levels

Generate monthly observations for the tenth of month m in 2026. For areas `R0…R(n-1)` and series `S0…S(k-1)` set the stock count to `100000*m + 100*i + j` at area i and series j, scale one, reported, perimeter all, source anchor `L(i*k+j+1)`. The query asks for R1/S1 ordered by month. It must return 100,101 in January, 200,101 in February and so on. Issue a second January changing only R1/S1 by +5. Both old and corrected cuts must remain independently selectable.

For the minimal implementations, write one UTF-8 CSV per month with LF, ordered columns `date,region,series,count,state,anchor` and rows in area then series order. Use the SHA-256 of each file as its edition. Read bytes, verify the expected digest, decode, check the header and convert counts to integers. Compare all seven fields including digest to the formula and anchor for both cuts. The memory dictionary maps `(region,series,date,digest)` to the full row. The SQLite control uses an ordinary local database, an integer value, text for other fields and a `WITHOUT ROWID` primary key in the same order. Equality on the leading columns narrows the lookup [E2]. Select the approved digest set and order by date.

Both indexes are disposable accelerators for a fixed accepted cut. Their warm lookups trust construction and assumed exclusive custody. They omit the integrated model, perimeter resolution, conflict policy, cross-source qualification and publication controls. A timed CSV scan checks every selected source digest again. These measurements price different trust assumptions. Section 5.3 adds a whole-file check at re-entry.

### 5.2 Build, correct and query

Alternate memory and disk builds five times in fresh destinations, committing initial ingestion and then the extra January separately. Keep the old edition. Within each build rotate the four readers three times, alternating old and new selections, for 15 queries per reader. Include read-only connection open and close only in the reopen row. Exclude generation, independent comparison, teardown and interpreter startup. The entire returned series is the usable result.

| Code | Time in ms, median [range] | 12 × 32 × 8 = 3,072 | 12 × 128 × 32 = 49,152 |
|---|---|---:|---:|
| I1 | Read all 12 CSVs | 7.550 [3.552–32.280] | 116.727 [50.439–271.804] |
| I2 | Build dictionary | 21.592 [7.393–52.900] | 228.661 [174.560–607.351] |
| I3 | Add January to dictionary | 0.786 [0.361–4.483] | 20.606 [7.004–91.504] |
| I4 | Memory query | 0.037 [0.017–0.287] | 0.050 [0.018–2.990] |
| I5 | Build and commit SQLite | 132.056 [102.957–249.630] | 862.219 [634.195–1,077.838] |
| I6 | Add and commit January | 45.224 [8.861–283.819] | 509.112 [395.968–579.909] |
| I7 | Open connection already held | 0.103 [0.043–0.588] | 0.125 [0.036–4.181] |
| I8 | Reopen read-only, query and close | 0.493 [0.175–2.403] | 0.669 [0.160–8.082] |

At the larger size, median CPU ms for scan, dictionary build, disk build and disk correction were 106.60, 223.26, 676.39 and 182.22. The disk correction paid appreciable elapsed time beyond process CPU. The CSV totals were 118,776 and 2,006,244 bytes. Dictionary live allocations in a separate traced construction were 1,460,280 and 23,735,332 bytes, with peaks of 1,527,966 and 24,603,863. SQLite occupied 368,640 and 5,935,104 bytes before correction, 405,504 and 6,455,296 after it. Peak process RSS reached 47,524 KiB in the combined harness. None of these sizes includes a second remote copy or the entire operating-system file cache.

### 5.3 Break-even depends on the lifetime of trust

Let B be setup plus maintenance during the interval and T1 and T2 the per-query costs of the scan and index under the chosen custody assumptions. The first strict win is `floor(B / (T1 - T2)) + 1` if T1 exceeds T2. Otherwise there is no time-only break-even. Include rebuilds after process loss, revalidation after changes and the cost of retaining the older selection. These thresholds use unrounded medians and describe a model, with no tail-latency guarantee.

| Code | Assumption | First winning query, small / large | One additional January, small / large |
|---|---|---:|---:|
| I9 | One dictionary build, trusted until process loss | 3 / 2 | 3 / 3 |
| I10 | SQLite built once, trusted open connection | 18 / 8 | 24 / 12 |
| I11 | Same disk index, read-only reopen for each query | 19 / 8 | 26 / 12 |
| I12 | Three complete dictionary builds across short sessions | 9 / 6 | 9 / 7 |

For I12 the model charges an incremental correction once. If each later rebuild must also preserve the superseded edition in memory, charge that extra load on every affected rebuild. A session with just one request cannot amortize a dictionary that it always discards.

**Integrity control.** Set the February R1/S1 value to 42 with a valid SQL update. SQLite `quick_check` returned `ok` before and after the edit, while the result differed from the independent expected sequence. Structural checks [E3] cannot establish an accepted economic value. Anchor the cut, source versions, interpretation and accelerator content in an independently trusted record. Keep the CSVs available for rebuilding.

**Recovery control.** Rebuild a clean twelve-month database and retain its digest separately. In nine fresh processes alternate the order of scan and verified disk read. The query clock includes hashing the entire closed database and opening it read-only, with stable local custody between hash and open. Interpreter startup and preparing the expected digests are outside both clocks. The scan and checked database took 4.48 [3.35–13.78] and 2.79 [1.29–7.87] ms on the small panel, 57.75 [39.27–132.62] and 9.94 [8.71–42.20] on the large one. Using the earlier build medians with these new paired query costs gives illustrative thresholds of **79 and 19**. These are optimistic where digest creation, custody or recovery costs extra. A concurrent writer would require a pinned immutable object or a consistent transactional view. A checksum followed by a fresh open alone cannot provide that guarantee.

### 5.4 Integrated history pays for a different answer

Use the same formula with the observation header in `test_universe`, namespace `region`, target `census`, raw token equal to the count and one retained records publication per month. Register a dictionary for each area, identity subject mappings effective 1 January 2026, and a model mapping each metric to the same named stock count at scale one. Call `Universe.integrate(..., strict=True)`. The build clock starts after publication and registration. Vary only the indicated dimension from one row to the next. Build and correction are single observations. Rotate five subsequent reads, comparing the exact ordered fact rows for complete traversals and the independent twelve- or three-month sequence, unit, status and perimeter for the narrow query.

| Code | Months × areas × series | Facts | Build ms / added bytes | R1/S1 slice ms [range] | Full iterator ms [range] | All pages of 128 ms [range] |
|---|---|---:|---:|---:|---:|---:|
| U1 | 3 × 8 × 4 | 96 | 74 / 209,307 | 5.99 [5.06–9.65] | 7.14 [5.95–10.14] | 9.33 [8.53–10.98] |
| U2 | 12 × 8 × 4 | 384 | 390 / 606,592 | 24.42 [15.02–137.62] | 35.33 [12.50–112.68] | 125.05 [60.14–189.90] |
| U3 | 12 × 32 × 4 | 1,536 | 317 / 2,203,037 | 61.10 [55.22–135.56] | 55.22 [47.01–106.32] | 607.05 [536.93–1,101.11] |
| U4 | 12 × 32 × 8 | 3,072 | 600 / 4,354,446 | 126.76 [110.93–146.49] | 115.51 [97.86–223.75] | 2,416.10 [2,069.92–2,523.66] |

The U2/U3 inversion in single build times is a reason to rely on work counts and ranges. At U4 the database occupied 4,333,568 bytes. Repeating integration on the same references returned the identical snapshot in 141.33 [108.21–148.25] ms. The revised January incurred 690.99 ms and another 4,305,294 logical bytes after publishing the new input. The original still returned 100,101 and the new cut returned 100,106. Peak RSS reached 67,312 KiB. For this simple query a 126.76 ms integrated slice cannot repay its build by beating a 7.55 ms basic scan. The model, historical cuts and derivation rights must be useful independently.

### 5.5 Why a full traversal can be cheaper than a narrow request

Trace `core/storage/universe/queries._view` through `_published`, `_verified`, `_snapshot` and `_fingerprint`. Each independent page reopens the verified view. Filtering operates over ordered entries and the page also has a selection-bound cursor and digest. A derivation can additionally require its parent to be verified. The stream enters one view for the traversal. Both use the same published basis. A conflict-rejecting selection may also need to screen the result before exposing its first row.

| Code | U4 path | First usable ms | CPU ms | Snapshot fingerprints | Nested fingerprint ms | Full wall ms [range] |
|---|---|---:|---:|---:|---:|---:|
| U5 | `iter_slice` to exhaustion | 89.16 | 115.51 | 1 | 83.02 | 115.51 [97.86–223.75] |
| U6 | `slice`, 128 and next cursors | 111.68 | 2,415.83 | 24 | 2,074.52 | 2,416.10 [2,069.92–2,523.66] |
| U7 | `slice`, 2,000 and next cursor | 205.40 | 392.28 | 2 | 170.78 | 392.30 [252.33–573.97] |
| U8 | Twelve selected facts | 126.76 | 126.01 | 1 | 94.31 | 126.76 [110.93–146.49] |

The 24 fingerprints occupy about 86% of U6 by the ratio of medians. At fixed small page size, repeated whole-snapshot work grows approximately with `facts × pages`. The iterator reduced total elapsed time about 20.9-fold for this complete read. It does not issue individually resumable, digested pages. The harness accumulated all rows for comparison. Iterator memory requirements need a separate bounded-sink measurement.

**Falsifier.** Change R0/S0 to 777 only in the new snapshot and query R1/S1. All four panel sizes raised `universe.snapshot_changed` and the old pin still worked. Checking just the projected rows would miss the edit. For a trusted full in-process read, offer a scoped verified reader that carries basis, pin, cancellation and row limits through one consistent view. Close it on early exit. Preserve independent page verification after a restart or at an untrusted boundary. `sdk/space/comparison._selection` currently checks the first page basis, follows cursors, compares identity and rejects loops. Any replacement must preserve those properties or explicitly give up resumption. A process-global flag keyed only by snapshot name would fail the mutation test.

## 6. When a retained answer is sufficient

### 6.1 C measures four different user requests

Use the neutral fixture from `test_qualified_regional_density_both_routes_and_immutable_derivations`. Capture three stationary office categories with ten units each on 1 January 2024 in one territory. Select the corresponding region in the test population bulletin with 501 residents. Build a single-coordinate scope from that date, entity and perimeter. The independent expectation is `30 × 100000 / 501 = 5988.0239520958…` offices per 100,000 residents. The high value reflects deliberately small synthetic inputs.

Register `density_model`, integrate the office and population references, call `stationary_offices_per_100k` with the two records and again with the integration pin. Compare scope identity and exact value and check the arithmetic independently to within 0.0000000001. The calculated fact has four parent IDs and no gaps. Call `derive` with strict admission and separately `space.build("regional.stationary_offices_per_100k", output="records", ...)`. Rotate the four readers seven times after setup.

| Code | Request | Wall ms [range] | CPU ms | What the caller learns |
|---|---|---:|---:|---|
| C1 | Recompute from two source records | 2,881 [1,785–5,341] | 2,256 | Current matched operands, result and comparison proof |
| C2 | Recompute from the integrated primary pin | 4,196 [2,836–5,548] | 3,380 | Same scope and value with the reviewed integrated basis |
| C3 | Open the retained derived record | 1.98 [1.44–14.91] | 1.98 | A saved row, checked for the exact value and the counts 30 and 501 |
| C4 | Slice the derived pin | 20.07 [14.07–59.01] | 16.00 | The derived observation and its four parent edges |

Single setup observations in ms were 55.6 for model registration, 173.9 for primary integration, 145.0 for derivation from ready output and 2,912.7 for building and saving the derived record from the direct request. The CSV body was 179 bytes. The local universe directory after setup was 1,404,942 bytes. Peak RSS reached 169,676 KiB. Saving a row is attractive on a second unchanged viewing if a saved answer is sufficient. Adding C3 to a job that must recompute from corrected inputs saves no such work.

### 6.2 Invalidation and the next consumer

**C5.** Replace the office correspondence perimeter alone with `other` and construct a fresh integration. Both direct and integrated routes return zero derived rows and matching scope identities. The direct result reports one gap. The previous pin still returns the original value. A changed formula revision parameter creates another snapshot even when the value is unchanged. This tests revision identity without claiming that a new formula was executed.

**C6.** A downstream table consumer can use the completed derivation. The selected regression verifies byte equality of the direct and saved-record table, reopens the integrated publication, confirms four pieces of parent evidence and finds no new primary observations in the derivation. Feeding that derivation to the density calculator as primary integration instead gave `comparison.reviewed_model_required`. Deriving from the wrong parent also fails. To support a new ratio using density, explicitly declare a derived operand, its granularity and parents and forbid adding overlapping parents as further observations. Where a combined rate is desired, aggregate eligible non-overlapping numerators and denominators before division. A mean of territorial rates gives a different estimand.

**C7.** Changing a stored parent value caused the affected derived slice to fail while a distinct revision remained readable in the regression. Removing the manifest and reconciling against the matching committed derivation restored it. This is a more useful recovery guarantee than simply persisting a small value. Use the extra history when that difference matters.

## 7. Where large tables stop

### 7.1 A verified read and an unavailable typed result

Use the public corporate issuance workbook, 175,674 bytes, SHA-256 `3e02e731d79ff2a7615b2c8cd1469658232560dc87a53b5642950f36ae0da5d9`. In the regional worksheet parity fixture, call `_records` on the rolling originals input for `cbr.corporate_lending.corp_new_loans_subj` in an empty offline space. The single retention call took 436.32 s wall, 426.76 s CPU and reached 508,264 KiB RSS. It left three records references and zero originals.

Reopen in a fresh interpreter, select `issued.rub`, 11,360,962 bytes, SHA-256 `522356277f8f227624a92d05ba389b924045986a629c269031c6700475aa684d`. Run physical, typed, typed, physical, physical, typed in that order. The physical call `space.open_records(ref)` returned verified rows and evidence. The typed call also supplied `profile=ref.metadata['profile_id']`, `selection='full'` and `purpose='regional'`.

| Code | Three observations per path | Wall s [range] | Median CPU s | Endpoint |
|---|---|---:|---:|---|
| L1 | Managed physical read | 92.03 [91.77–94.45] | 92.12 | 9,024 verified rows each time |
| L2 | Managed typed open | 109.59 [98.91–111.56] | 100.99 | All three failed before a coherent typed result |

The same worker reached 947,244 KiB RSS, retaining the previous output during parts of the sequence. L1 includes physical validation, managed evidence and result handling. Section 7.2 isolates the bare member read. L2 measures time to failure. The outer diagnostic `acceptance.coherent_outputs_missing` alone does not identify a capacity limit.

**7.1.1 First observed divergence.** In `actions/operations/records/interpretation/open.py`, a profile selects read, reconstruct and validate. The physical variant ends at read. Instrument `actions/model/contracts.canonical_input_refs` at bound call sites, preserve the exception and repeat directly with the reconstruct command's rows port. The typed variant hands on a tuple of ordinary rows. Reference discovery explores mapping values, lists and tuples and counts distinct visited object identities, including leaves. A scientific body can remain opaque. In every managed failure the first trapped condition was `value.input_metadata_limit`, dimension nodes, 10,001 against 10,000. The full tuple failed during reverse traversal inside row index 8,796. That index does not identify a corrupt row.

**7.1.2 Independent count.** Traverse the same containers with an identity set and no early exit. Prefixes of 1, 100, 227 and 228 rows contained 45, 4,401, 9,989 and 10,033 objects. The first three passed. The fourth tripped the same limit. The whole table contained 396,993 distinct objects, even beyond the scanner's allowed maximum argument of 100,000. Object sharing affects the count. The 227-row result is specific to these prefixes.

### 7.2 Change shape at fixed row count and change rows at fixed shape

Build a tuple of n distinct integers starting at 10,000, each wrapped in d nested unary tuples. The predicted count is `1 + n × (d + 1)`. Run the same discovery call five times per shape in rotating order.

| Code | n / d | Count without early stop | Median ms [range] | Outcome |
|---|---|---:|---:|---|
| L3 | 1,000 / 1 | 2,001 | 8.81 [5.87–9.55] | Pass |
| L4 | 1,000 / 8 | 9,001 | 44.93 [38.17–84.01] | Pass |
| L5 | 1,000 / 9 | 10,001 | 49.50 [44.26–65.08] | Stop |
| L6 | 4,999 / 1 | 9,999 | 39.42 [35.49–73.42] | Pass |
| L7 | 5,000 / 1 | 10,001 | 35.46 [32.42–42.84] | Stop |
| L8 | 9,999 / 0 | 10,000 | 39.50 [28.98–92.56] | Pass |
| L9 | 10,000 / 0 | 10,001 | 38.23 [22.71–77.11] | Stop |

**7.2.1 Lower-level positive control.** After closing the owning space, read the very same member with `space.read` and pass bytes, stored descriptor and group identity to `actions/products/economic_marts/regional._restore` in a new worker. Read took 0.055 s. The existing internal path checked the group, rows, reconstruction, pending controls and domain. It returned 9,024 rows, matched the full projected identity and had no pending controls. One restore took 10.87 s wall, 10.30 s CPU with peak RSS 186,376 KiB. Nested row verification took 3.26 s and reconstruction 5.68 s. Substituting a false group identity raised `records.group_identity_mismatch`. Altering the last data bytes raised `records.pin_mismatch`.

This control shows a viable validation mechanism. Its cost cannot be advertised as a managed speedup. It starts with already resolved material and does not provide the whole invocation, source acceptance or recovery history. Public selection of retained groups can itself require qualification before rendering.

**7.2.2 Proposed repair.** Carry a verified table body or immutable staged reference with an explicit bounded descriptor across the managed port. Only the producer can issue it after validating the exact bytes, scope and row encoding. At consumption require the correct profile, selection, purpose, table, edition, loss claims, pending controls and qualified source use. Bound body bytes, expansion, rows, field lengths and cancellation independently. Preserve generic binding discovery for untrusted control structures. Require L1, a successful managed L2, exact agreement with the lower-level result, corrupt-body and wrong-purpose rejection and clean cancellation before considering this repair complete.

### 7.3 Streaming trades memory for scratch space

Generate 24,000 dictionaries, keys v0 through v7, integer `10*i + j` at zero-based row i, column j. Compare materializing the list before encoding, the general `sdk/space/acquisition/writer._stage` and a fixed-schema streaming writer. For both specialized variants check the eight ordered fields and integer tags, use `encode_cell`, LF CSV and a final blockwise digest pass. Use five rotated fresh workers per variant. Start after imports, stop after descriptor creation. Compare the entire descriptor including column order, type runs, row count and SHA-256. Every CSV was 1,255,136 bytes with digest prefix `be9e2841999a`.

| Code | Path | Wall s [range] | Median CPU s | Median prior / final peak RSS KiB | Extra spool bytes |
|---|---|---:|---:|---:|---:|
| M1 | List, fixed schema | 0.518 [0.342–0.826] | 0.518 | 43,648 / 66,048 | 0 |
| M2 | General single-pass input, typed spool and replay | 0.849 [0.779–2.112] | 0.849 | 43,112 / 44,392 | 4,183,112 |
| M3 | Fixed-schema row stream | 0.407 [0.276–0.585] | 0.406 | 43,348 / 44,628 | 0 |

M2 discovers columns across sparse non-rewindable input and preserves absent values and type runs. M3 is preferable only when the schema is authoritative before the first row and a late mismatch aborts the staged output. It does not cover the general irregular input contract. M1 can remain reasonable for small tables. The M2 spool used 3.33 times the final CSV size **in addition** to the growing destination. Its size was measured by `fstat` on the open temporary file because an anonymous temporary file may have no directory entry [E4].

### 7.4 Detect the limit that actually fired

| Code | Capacity or failure | Control and observation | Appropriate response |
|---|---|---|---|
| BND1 | Metadata graph | L4–L9 and the real member separate identity counts from byte volume | Change the body boundary while preserving safe binding discovery |
| BND2 | Encoded field and row shape | A single ASCII token of length 131,071 passed. At 131,072 `records.field_limit` fired. Code also bounds rows at 5,000,000, columns at 1,024 and type runs at 250,000. | Identify the field or schema. A larger worker pool cannot change these limits. |
| BND3 | Scratch capacity | A one-byte staging allowance raised `records.spool_limit`. The normal preliminary spool ceiling is 2 GiB. | Reserve space for both passes or require a fixed schema. Test actual disk exhaustion separately. |
| BND4 | Expansion | A 16-byte repeated payload compressed with zlib passed with declared size 16. Declaring 15 was rejected, as was 268,435,457 before expansion. | Keep per-table limits and exact expansion checks even for a tiny compressed input. |
| BND5 | Query bytes | The integrated page path checks both requested row count and 8 MiB of encoded rows. A sole oversize row can fail. | A smaller page can bound ordinary batches. It cannot divide one oversize row. This is a code boundary. |
| BND6 | Deadline, cancellation or busy space | Section 3 observed pre-entry timeout, selective withdrawal and ownership refusal. The SQL cancellation regression checked rollback during verification. | Distinguish cancellation, delayed capacity, a failed input and an already committed action before retry. |

**Late cancellation control.** With 5,000 one-column integer rows, raise a cancellation exception on the fourth progress check, during replay. Calling the internal staging helper alone left a 19,372-byte partial file at its caller-provided path. Running the same interruption inside `encode_records` with a synthetic route and the observation reader selected left an empty workspace. The enclosing temporary directory owns cleanup. A partially written path is neither a retained record nor evidence of successful publication. An abrupt process kill or a full filesystem still requires a separate recovery experiment.

## 8. Where four reports spend their time

### 8.1 Pin one edition and hold its duties fixed

The public Tabularium selection through November 2026 has an availability cut of 24 December 2026. Use its base release, before subsequent supplementary series, with expected selection SHA-256 `19f56cd34521c328f618d7389c6958e077718c952a54a90ad5094478f169d978`. The 488 CSVs totaled 3,397,192,365 bytes. Each input digest was checked. The selection consists of 275 banking entries, 84 issues of each of two business registers, 36 statistics entries and nine fiscal inputs. Among them are 305 source observation tables, 168 regional archives, six compact population inputs and nine budget tables. The figures below describe an offline rebuild of the selected records, independent of upstream acquisition and extraction from original releases.

**8.1.1 Recipe.** In three fresh processes set distinct temporary roots on the same volume. For every release entry preserve relative name, target, issue, schema, availability, source digest and CSV digest. Call `sdk.economic_marts.pin_records(root, entries, through="2026-11", as_of="2026-12-24", compress=True)`. Supply `ExecutionSettings` with 512 MiB maximum plan bytes, 1,024 MiB maximum admitted plan bytes, 1,024 MiB retained bytes and `with_parallelism(4)`. Call `build_marts` once per worker with `regional`, `macro` or `both`. Check each resulting snapshot against the independent release pin, compare coverage and ledger digests against the release, then compare local outputs across routes. These settings reproduce a workload. They are not minimum resource requirements.

**8.1.2 Instrumentation.** Use wrappers at the importing call sites. Count every `snapshot.payload` used in validation, the regional and national payload calls, `Source.data` and `assembly._extract` by domain. Time `Matrix.ingest`, period derivation, coverage, gap generation, ledger export, workbook creation and the verification nested inside it. In the national projection time `country.project` including its ledger read, `national._merge`, sheet writes, layout and sheet verification and `runtime._edition`. Aggregate inclusive wall and process CPU independently. A parent samples logical files under the temporary root, RSS, thread count and process character I/O about every half second. Short peaks and unlinked files can escape this sampler.

Pinning includes reading, comparing digests, optional level-four zlib compression for sufficiently large inputs and a validation pass. The retained payload sum was 101,784,331 bytes, about 3% of the CSV bytes. Expansion still occurs. Every SDK build validates before invocation, packs the selection and validates again after unpacking in the handler. With both products there are two handler boundaries. Timers exclude checkout, imports, independent inspection, saving diagnostic copies and publication unless explicitly stated. No public workbook is returned to the synchronous caller until the requested build completes.

### 8.2 The shared computation dominates the standalone macro request

The operating dependency is regional statistics first, then country projection alongside native national series. Even when only a national workbook is requested, `runtime._country` calls `regional.render(..., include_books=False)` for this selection. It still constructs the matrix and both compressed ledgers. A request containing only eligible native national targets can bypass that branch. The regional-only call stops before the national projection. The combined route transfers a matching regional snapshot, audit and evidence. It does not reopen the regional spreadsheets to calculate the country.

**Single observations.** Full and national workers started together. The regional-only worker began about 465 s later. They shared the machine with other local work. No elapsed difference here is a repeatable speed factor. In an earlier RESE-006 trial the same selection took 647.3 s combined and 446.0 s national only under different scratch and host conditions. The current comparison uses the same mounted volume for all three and adds instrumentation. The reliable comparison is the number of input passes and identical outputs.

| Code | Interval or resource | Regional only | National only | Both |
|---|---|---:|---:|---:|
| T1 | Initial pin, wall / CPU s | 64.30 / 58.60 | 49.64 / 45.96 | 51.50 / 47.94 |
| T2 | SDK build, wall / CPU s | 875.45 / 839.65 | 891.69 / 841.84 | 1,575.03 / 1,525.24 |
| T3 | Pin through first complete API return, s | 939.77 | 941.34 | 1,626.54 |
| T4 | Build-time SDK and handler validation, wall s | 11.46 + 13.36 | 11.75 + 13.80 | 10.76 + 31.28 |
| T5 | Payload calls inside T4, count / s | 976 / 17.02 | 976 / 17.54 | 1,464 / 28.14 |
| T6 | Pack and unpack combined, s | 0.054 | 0.087 | 0.089 |
| T7 | Regional payload recovery / source byte reads, s | 6.63 / 4.24 | 6.75 / 4.83 | 11.25 / 7.45 |
| T8 | Matrix assembly, s | 743.48 | 753.32 | 1,271.86 |
| T9 | Ingestion / derivation / coverage within T8, s | 724.90 / 13.43 / 5.15 | 725.50 / 21.95 / 5.87 | 1,241.45 / 20.98 / 9.42 |
| T10 | Gap explanations / observation ledger, s | 9.25 / 24.75 | 10.27 / 23.01 | 13.52 / 50.44 |
| T11 | Regional XLSX creation including verification / verification alone, s | 49.83 / 22.31 | — | 123.12 / 56.99 |
| T12 | Country projection including ledger read, s | — | 3.06 | 2.15 |
| T13 | National merge, render and checks together, s | — | 56.69 | 33.21 |
| T14 | Final edition audits, s | 0.085 | 0.087 | 0.252 |
| T15 | Peak process RSS, KiB | 687,952 | 687,748 | 688,052 |
| T16 | Sampled peak named scratch, bytes | 3,190,356,279 | 3,165,261,095 | 3,191,044,690 |

T3 means return of all requested outputs **with their reported gaps**. T4–T14 are selected inclusive intervals within T2. For example T7 sits inside ingestion, T5 inside validation and T11 includes its verifier. In the combined worker the regional audit was constructed around 1,563 s after the start of pinning, before the national result. The public call still had work to do. The sampler observed at most three threads per worker including the calling thread despite a configured parallelism of four. No assumption of four simultaneously productive actions is justified.

Process read/write character counters at the final samples were 10.86/6.85 GB regional, 9.85/6.75 GB national and 10.87/6.87 GB combined. These coarse counters include worker startup, output copies and, for the combined worker, the extra reuse and delivery probes. Named scratch returned to zero in each process. Use the call counts to compare builds and the process totals only to size an experiment.

The sum of the two separate T2 observations is 1,767.14 s of serial elapsed intervals. The single combined observation was 1,575.03 s. The difference of 192.11 s is a comparison of separate trials, with no controlled estimate of a future saving. Even nominally identical regional assemblies varied from 743 to 1,272 s. The invariant advantage is one regional assembly instead of two, 451 source reads instead of 902, and one pair of explanation ledgers instead of two. A parallel pair can finish sooner on separate capacity while consuming that extra work and requiring a binding check across both outputs.

**How to read the budget.** The 451 regional payloads expand to 2,878,243,800 bytes of staged CSVs, with separate source reads and extraction. The remaining 37 enter national processing. The 488-table validation passes include decompression and integrity work. Treating every payload access as a fresh disk read would overstate traffic. Conversely, quoting the 101.8 MB transport size as a scratch requirement would miss most of the disk budget. At a sampled high point the regional SQLite files occupied 263,606,272 bytes. Across all workers, independently observed peak scratch values cannot simply be treated as simultaneous. Budget for overlap when admitting concurrent builds.

In the standalone national run, 753.32 of 891.69 s, about 84%, went to regional assembly. Of the 725.50 s ingestion interval, 521.35 s were inside 168 register extractions, 170.53 s inside 275 banking extractions and 8.88 s inside eight regional statistics extractions. The register CSVs totaled only 3,624,876 bytes against 2,727,063,200 banking bytes. File size alone would have pointed to the wrong first profiling target. Extraction includes building, qualifying and emitting observations. Assigning that entire time to CSV decoding would be equally misleading.

The country ledger reader alone took 2.90 s within 3.06 s for country projection. National merge took 56.20 s, the four writer calls together 0.169 s, layout inspection 0.009 s and sheet verification 0.211 s. Audit assembly took 0.087 s. In the regional-only process, three rendered books took 49.83 s including 22.31 s of post-write verification. The residual 27.51 s includes row generation, formatting, workbook close and packaging. Sequential row emission bounds worksheet buffering [E5]. It says little about matrix size, the audit or the compressed workbook bytes still held in memory.

### 8.3 A local optimization that did less work without a consistent speed win

Take the last two register specimens from the same real cut. Read each once with `domains.fns.methods.products.inputs.wide`. The legal issue on 1 December, 40,322 bytes, became 10,767 native rows in 2.58 s. The SME issue on 10 November, 6,653 bytes, became 623 rows in 0.137 s. These are single loads. Call `alignment.evaluate(table, use="regional")` on the prepared native object, then fully consume `regional.contributions` and capture qualifications and unresolved items. In an isolated comparison intercept the coverage identity getter. Count all accesses in both variants, but in the second retain one digest for the same immutable object only until that evaluation returns. Alternate five pairs and discard the temporary mapping on each call.

| Code | Evaluation | Normal wall s [range] | One digest wall s [range] | Nested digest s, normal / once | Contributions, qualifications, unresolved calls |
|---|---|---:|---:|---:|---:|
| D1 | Legal register | 2.825 [2.642–3.913] | 2.951 [2.693–4.840] | 0.253 / 0.023 | 285, 2, 2 |
| D2 | SME register | 0.356 [0.151–0.485] | 0.266 [0.142–0.694] | 0.028 / 0.002 | 1,044, 2, 2 |

The getter ran nine computations versus one. The complete aligned objects, identities, receipts, emitted contributions and both diagnostic streams agreed. Median contribution generation after ordinary evaluation took 34 and 11 ms. The legal evaluation median actually rose. The useful finding is repeated hashing in `shared/data/harmonisation/evaluate.apply` and validation of constructed properties, with a much smaller ceiling than the entire alignment cost. Do not extrapolate eight eliminated hashes into a release speed claim. Compare larger samples by issue type before adding lifetime or invalidation complexity.

### 8.4 From a country observation to a checked cell

The regional matrix reported 935,092 satisfied positions out of 947,337 required. The 12,245 gaps comprise 10,564 monthly, 1,299 quarterly and 382 annual positions. Its 6,286 supplementary values do not erase them. There were zero rejected source entries, 503 grouped unresolved entries and 1,458 qualification entries. A successful build and an incomplete product can coexist.

The national layout held 118 measures, 78 drawn from the country projection and 40 native. It satisfied 12,838 of 13,100 required positions, leaving 262 gaps. Open the closed files with openpyxl in read-only, values-only mode. For each admitted national country row and role use its key to locate the regional sheet through `sheets_for(role=...)`. Compare date row 6 from column C in the regional sheet to column E in the national sheet. Compare country row 7 against the audited national row, including blank cells. Verify that trailing cells used only for title width are empty before excluding them. Regional books had 93, 91 and 92 worksheets including contents.

| Code | Country projection | Series present in this role | Date columns | Positions compared | Required | Numeric | Of which zero | Differences |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| D3 | Monthly | 77 | 84 | 6,468 | 6,113 | 6,042 | 67 | 0 |
| D4 | Quarterly | 75 | 28 | 2,100 | 1,979 | 1,979 | 18 | 0 |
| D5 | Annual | 76 | 7 | 532 | 500 | 500 | 2 | 0 |
| D6 | All three | — | — | 9,100 | 8,592 | 8,521 | 87 | 0 |

The 579 blank comparisons include 508 positions outside requirements and 71 required gaps. The remaining 191 national gaps belong to the native scope. This is a cross-product delivery check with an independent file reader. Both products can share an incorrect source interpretation. Two controls address that risk.

**8.4.1 Independent flow arithmetic.** On the three sheets of the original workbook identified in Section 7, read July–September 2026 from CN3, CO3 and CP3. Sum the reported monthly millions in each row and divide by 1,000 for billions. Compare with the national quarterly sheet.

| Code | Published series | July | August | September | Expected and observed Q3, billion RUB |
|---|---|---:|---:|---:|---:|
| D7 | Total | 8,139,930 | 7,183,059 | 7,663,124 | AF66 = 22,986.113 |
| D8 | Ruble component | 7,596,759 | 6,688,568 | 7,170,822 | AF67 = 21,456.149 |
| D9 | Foreign currency component | 543,171 | 494,492 | 492,302 | AF68 = 1,529.965 |

The two August components sum to 7,183,060 million, one above the published total. Replacing the independently supplied total with a component sum would change Q3 by 0.001 billion. The source difference survives a correct calculation. Its cause is outside this test.

**8.4.2 Last value, zero and absence.** Select just the 1 November and 1 December 2026 legal register archives, naming each temporary CSV by its ISO issue date. Retain the November horizon and December cutoff, recalculate the digest after each local edit and pin again. In the first national source row replace only the 1 December `le_not_ceased__all` value, first with zero and then with an empty field. Inspect the national monthly row for `fns.1yur.all.not_ceased` and its coverage. Only the original pair represents publisher data. The edits are controlled tests of missingness.

| Code | Local selection prefix | October / November | Satisfied / required | Missing | Latest observation |
|---|---|---:|---:|---:|---|
| D10 | `8ff2ada9f9` | 3,045,174 / 3,032,391 | 2 / 84 | 82 | 30 November |
| D11 | `bdf67a8b42` | 3,045,174 / 0 | 2 / 84 | 82 | 30 November |
| D12 | `959359abe0` | 3,045,174 / blank | 1 / 84 | 83 | 31 October |

The blank added one `unavailable` to 82 `no_record` positions. The previous observation kept the measure admitted. No extrapolation to the other 486 inputs is required to detect that distinction.

### 8.5 A smaller scope and an appearance-only change

For a second, fully synthetic control write `reg.csv` as UTF-8 with LF, issue 1 January 2020, availability 2 January, horizon December 2019, cut 1 February 2020, target `fns.1yur` and schema `regional-archive.v1`. Use ordered fields `region_code`, `region_name`, `le_not_ceased__all`, `le_bankruptcy_proceedings__all`, `le_ceased_bankruptcy_liquidation__all` and `le_not_ceased__commercial`. The national row has an empty code, the publisher's Russian label for the Russian Federation and values 500, empty, 0, 401. The territorial row has code 31, the official Russian label for Belgorod Oblast and values 20, empty, 1, 12. Remove the source directory after pinning and build national only.

The baseline emitted 500 and 0 in rows 8 and 9 on all three sheets. Replacing 500 with 501 changed the three corresponding values. Clearing the sole national zero removed its measure from the eligible layout. The selected scope fell from two measures to one and both builds reported complete. Therefore require a comparison of **which** measures and dates were promised before replacing an earlier release. A boolean completeness flag can improve when an obligation disappears.

In a temporary rendering wrapper, change only the national title font color to `#DFEFEF` after `styles(book)`. The selection stayed `3145bae16f…` and all cell values, including the contents sheet, matched. The workbook hash prefix changed from `9c4fdd69e8` to `543643bdb3`. Only `workbooks` differed in the audit. This control reran the calculation. A renderer that accepts an approved layout and statistical basis independently could avoid that work, subject to the same file checks.

For the real edition, both compressed ledger hashes matched the public reference. All four locally generated workbook hashes differed from their archived counterparts. In an in-memory ZIP copy, preserve member order and metadata and replace only the first contents-sheet title height literal `33.75` with `34`. Each resulting digest matched its archived reference exactly. The checker allows the point or whole-pixel encoding for this height. This identifies a presentation difference. It gives no license to substitute a regenerated package for exact archived bytes.

### 8.6 Reuse the checked regional evidence and prove where reuse stops

**8.6.1 What exists today.** The regional matrix lives in a temporary directory. The reusable material returned by the combined run is the snapshot identifier, audit and two cell-addressable ledgers. The public `build_marts` entry accepts selected records and a scenario. It does not expose a switch for passing an arbitrary previous regional result. The following internal control uses the already verified output from the same worker. Here `pinned`, `settings` and `edition` are the values in Section 8.1. Import `snapshot` and `runtime` from `stratbox.actions.products.economic_marts` and `SimpleNamespace` from `types`.

```python
r = edition["regional"]
inputs = dict(
    records=snapshot.pack(pinned),
    regional_snapshot=r["snapshot"],
    regional_audit=r["audit"],
    regional_evidence=r["evidence"],
)
context = SimpleNamespace(checkpoint=lambda: None)
# Time the following call only.
again = runtime.macro(inputs, settings, context)
assert again["macro"] == edition["macro"]
```

One run took **41.26 s wall and 41.13 s CPU**. It unpacked the selection, validated all 488 payloads in 8.80 s, checked the regional binding and projected country values in 2.37 s, rendered the national product including merge and verification in 29.98 s and assembled its audit in 0.073 s. It made zero regional extractions and no regional workbook. Equality included the full national workbook and audit. The control excludes initial packing, SDK admission, scheduling, persistence across sessions and cancellation handling. Its no-op checkpoint is for this timing probe only. It demonstrates the removable work. Dividing 891.69 by 41.26 would conflate different endpoints, machine load and initial state.

The handler checks that all three regional inputs travel together, the snapshot matches, the horizon and cutoff agree, the evidence digests match and there are no rejected regional inputs. The country projector checks eligible sources, axes, periods, coverage and declared derivation inputs. A future cross-session reader must also independently bind the producer, geography, profile, method, eligibility rules, retention authority and accepted audit. Matching a ledger against a digest stored alongside it is insufficient when both could have changed. Different input cuts fail the current whole-snapshot match even if only a native national input changed. A narrower reusable regional key would need a proven dependency partition and a new joint release binding.

**8.6.2 Full equality and recovery cost.** The national workbook was 137,442 bytes, SHA-256 `60bb2d9f744f4b1bb1abe175a22d46682751e7eaff9388545e7cfa5fe1f99e1f`. Its audit was 5,608,636 bytes with digest `0675f736e6a0b7ae85a39584e1e6264d117c46ef24eea48e4a1a7fcdb7bdc732`. For each role compare the complete workbook mapping, audit bytes, evidence mapping, completeness and pin of the combined run to the corresponding independent run. Every comparison passed. Both coverage maps matched the public reference.

| Code | Material | Bytes | What it permits |
|---|---|---:|---|
| D13 | Monthly, quarterly, annual XLSX | 3,957,698 / 1,667,239 / 799,351 | Inspect the regional presentation |
| D14 | All four workbooks | 6,561,730 | Retrieve exact presentation bytes |
| D15 | Regional audit | 4,913,240 | Inspect selection, coverage, qualifications and ledger bindings |
| D16 | Compressed observations / gaps | 23,473,912 / 87,398 | Revisit regional operands and reasons for absences |
| D17 | Two audits and both ledgers | 34,083,186 | Explain and compare the edition, subject to independent acceptance |

The supporting material is about 5.2 times the size of the workbooks. A recipient who needs display only can receive four files. The release custodian must retain the required proof separately if promising explanation or recovery. A national-only response has its audit and country trace but no returned regional ledger pair. Account for that loss before treating the two requests as interchangeable.

**8.6.3 Local delivery.** Call `publish_marts` on the combined result to a new temporary destination under `wiki`. Default publication refused the incomplete edition. With explicit partial permission, verification, staging, byte readback and directory rename took 0.148 s wall and 0.148 s CPU in the combined worker. Independent readback matched all four files. Only workbooks were delivered. In another temporary destination reconstruct the bundle from the two separate responses and independently change the gap ledger, a national workbook or the macro snapshot. Each was refused even with partial permission and created no destination. The unmodified partial bundle could be written, and a repeat at the same destination was refused. These local checks establish neither remote acknowledgment nor an automatic right to supersede a prior edition.

## 9. Which changes to attempt first

### 9.1 Ranked decisions with a stopping rule

Priority follows loss of usable results first, recurring removable work second and local tuning last. A ranking is conditional on the workload. Rows 1–2 restore admissibility. Rows 3–5 have direct evidence for avoided physical work. Later rows require stronger evidence of net benefit. None is an implemented change in this study.

| Rank | Change and owner | Expected gain and principal risk | Equality gate and reason to decline |
|---|---|---|---|
| 1 | Separate a verified records body from control traversal at the managed command boundary | Restore the large typed path. Opaque wrappers could hide undeclared bindings or bypass purpose checks. | L1–L9, exact 9,024-row identity, loss claims, wrong profile, corrupt member, cancellation. Reject if arbitrary callers can mint a trusted body. |
| 2 | Align native source identity at the domain and qualified-use boundary. Require effective coverage for G. | Avoid retries of inadmissible inputs and prevent fast replay of an invalid quarter. A permissive normalization could link a different parent. | Both B8 goals must have the intended evidence. Reject ambiguous identities. Withhold G4 or G5 until the scope or end is justified. |
| 3 | Offer one verified traversal for complete in-process history consumers | Remove repeated full fingerprints under one stable view. Long reads can hold resources and lose resumability. | U4–U8 equality, off-query edit, changed pin, conflict before first row, early close and memory cap. Keep pages for remote or resumable reads. |
| 4 | Share a producer for the same occurrence and compatible masks, with independent terminal decisions | Remove duplicate workbook decodes, validation and action setup. Grouping can delay a fast answer or expand access. | Repeat A and B at fixed authority, time both endpoints and test damaged siblings and withdrawal. Split if required first-answer latency, scratch or allowed reads differ. |
| 5 | Use the combined edition for a common cut. Evaluate a durable verified regional input for later national work. | Remove a second 451-source assembly. Stale geography, a new policy or unauthenticated ledgers can produce a plausible wrong result. | Match D3–D12, both audits, exclusions and evidence. Change each dependency independently. Decline reuse when the binding or custodian is missing. |
| 6 | Reuse a reviewed catalog and bind an already selected plan within a compatible session | Reduce fresh-start and repeated planning work. Long-lived state can retain stale definitions. | Repeat S1–S8 and G6–G9 with changed capabilities, definitions and cut. Rebuild whenever the effective authority differs. |
| 7 | Add a fixed-schema writer only for proven regular inputs | Remove the M2 spool. Late columns and type changes can silently corrupt a row stream. | Compare complete descriptors, sparse rows and late cancellation. Fall back before publication if schema stability cannot be guaranteed. |
| 8 | Introduce a disposable index only above a measured break-even | Avoid repeated scans at the cost of memory, correction and verification. | I1–I12, old and new cuts and the valid SQL edit. Decline below the appropriate threshold or when rebuilds consume the saving. |
| 9 | Profile register alignment by issue and cache immutable evidence only within a verified call | Eliminate repeated digest work. D1 already shows that a cheaper component may not improve the call. | Preserve all receipts and unresolved contributions. Require paired end-to-end benefit over representative issues before retaining complexity. |

### 9.2 Operating choices

| Code | User requirement | Storage and evidence | Scheduling and recovery |
|---|---|---|---|
| O1 | One value from supplied data | Use a typed scientific call on comparable inputs. Preserve the two operands, units, effective scope, rule and absence reason if the result will be cited. | Start with one execution. If the result must be accepted later, use a managed run now. A direct result has no recoverable run history by itself. |
| O2 | Recurring publication | Retain approved records by edition, method and reference bindings, coverage, exclusions, both ledgers and exact delivered files. Keep routine timing telemetry separately. | Reuse the reviewed catalog and common decodes, build the four books on one pin. Begin with a bounded small window. Increase it only for demonstrably independent waiting. Verify before promoting a new destination. |
| O3 | Large retrospective study | Keep immutable source cuts and an integrated model for cross-source audit or derivations. Use disposable memory or disk lookup for repeated narrow reads when I9–I12 justify it. | Admit concurrent large bodies by bytes and scratch. Use one verified view for full local traversal and independently pinned pages for resumption. After restart verify the cut and rebuild disposable indexes if custody is uncertain. |
| O4 | Intermittent session or constrained access | Retain only authorized native groups and the decision evidence needed for the promised offline uses. Check typed reopening before discarding the only usable input. | Estimate fresh catalog and validation costs separately. Expose which goals survived, which require new access and which can be retried from records. |

### 9.3 Minimal recomputation and remaining decisions

**9.3.1 If a source changes**, record a new occurrence and rerun affected controls and descendants. A correction to either cumulative operand can change G. An issue-level change to the national November stock need not change an already closed September quarter. Preserve both cuts and test that no new product silently fills a missing sibling from an older edition. A flat file rewrite may be necessary even when the economic change affects one cell.

**9.3.2 If geography, definition or method changes**, preserve extraction evidence, recompute the affected qualifications, rebuild the compatible selection and invalidate dependent calculations and coverage. A7 shows why apparently unchanged values still need new evidence. C5 shows when a value must disappear. If only appearance changes, retain the statistical basis, regenerate the presentation, verify the finished file and create a fresh delivery identity. This is the desired incremental boundary. The current public build can still repeat the full matrix.

**9.3.3 Decisions reserved for the product owner.** Define the first useful answer for each request, mandatory measures and dates independent of observed availability, who may approve a partial edition and what evidence must remain reopenable for how long. Decide whether the cost of a new persistent regional checkpoint is justified by repeat national work. Give each consumer only the evidence needed for its declared use while keeping an auditable release with the custodian.

**9.3.4 What would change the ranking.** Rerun at least three alternating trials of each heavy route on an otherwise idle host, then repeat under the expected queue and storage pressure. Separate fresh process, reused process and controlled filesystem state. Record wait distributions, peak live bodies, temporary allocations including anonymous files, accepted first answer, cleanup after late cancellation and exact result checks. For host portability test quota exhaustion and abrupt termination on the actual storage class. For release qualification use an independent recipient, a changed reference, an omitted evidence member and an interrupted acknowledgment. A faster isolated function earns deployment only if the promised endpoint improves under the same obligations.

## 10. Findings for consolidation

| Code and finding | Conditions | Evidence and counterexample | User consequence | Destination after review |
|---|---|---|---|---|
| F1. Compute the quarter only from comparable accumulated flows. | Same start, valid end, perimeter, definition and converted scale | G gives 160 thousand. Changed prose or a short interval can still return 160 without adequate grounds. | Show the two totals and the reason a quarter is withheld. | Science, Target WHAT |
| F2. Reuse prepared work within a compatible session. | Stable definitions, inputs and authority | The first catalog cost 14.77 s in the median. A prepared plan still executed once with zero hits. | Repeated analysis avoids startup while retaining an explicit execution record when requested. | Current HOW, Target HOW |
| F3. Share eligible physical reads while settling each goal independently. | Same occurrence and permitted source, compatible controls | B used one decode instead of three. A saved a fetch but lost four of five pairs at capacity two without retention. | Quicker complete bundles where justified, with valid siblings available after failure. | Architecture, Target HOW |
| F4. Preserve old cuts and invalidate only justified descendants. | Exact source, geography, formula and eligibility retained | The register reference changed proof without changing values. The office perimeter removed a result. | A saved figure remains explainable and cannot silently become the current one. | Science, Current HOW |
| F5. Price a lookup index over its actual lifetime. | Known query volume, edit rate and trust boundary | The small open index crossed at 18 queries. Fresh checked reads suggested 79. A valid SQL edit defeated a structural check. | Choose simple files for rare reads and verify durable accelerators on recovery. | Target HOW, Architecture |
| F6. Verify once per stable full traversal. | One continuous trusted view, unchanged pin | At 3,072 facts, 24 pages repeated the fingerprint 24 times. An off-query edit still has to fail. | Faster full reads with separate resumable pages where needed. | Current HOW, Low-Level Design |
| F7. Separate control limits from table size. | Explicit verified body, bounded descriptor and exact reconstruction | 9,024 verified rows exceeded input graph limits. Internal restoration succeeded and rejected both altered controls. | A retained table becomes useful only when the promised type can actually reopen. | Architecture, Low Code Design |
| F8. Budget scratch and ownership through cancellation. | Stable schema or general spool with owned staging | A 1.26 MB CSV used a 4.18 MB spool. Late cancellation left a partial file in staging until owner cleanup. | Cleanup and restart can be distinguished from publication. | Target HOW, host qualification |
| F9. Build regional statistics once per coherent release. | Same inputs, cutoff, method and accepted evidence | All four files and both audits agreed across routes. A national-only response omits the regional ledger pair. | Avoid duplicate assembly while preserving the promised explanation. | Current HOW, Target HOW |
| F10. Separate completeness, visual equivalence and exact delivery. | Fixed obligations plus independent verification of the released package | A zero can disappear along with its measure. A title change altered bytes only. The real bundle had 12,245 regional and 262 national gaps. | Inspect omissions and approve any partial issue explicitly before distribution. | Target WHAT, release qualification |

## 11. External sources and the claims they support

| Code | Source | Specific use and limit |
|---|---|---|
| E1 | Python 3.12, [performance counter](https://docs.python.org/3.12/library/time.html#time.perf_counter) and [process time](https://docs.python.org/3.12/library/time.html#time.process_time) | Section 1 uses elapsed intervals including sleep and a separate process CPU clock excluding sleep. Neither clock attributes waiting to an individual dependency. |
| E2 | SQLite, [Query Planning, multi-column indices](https://www.sqlite.org/queryplanner.html) | Section 5 places region and series first in the local lookup key so equality can narrow the range. Actual construction, correction and lookup times come from the local panels. |
| E3 | SQLite, [PRAGMA quick_check](https://www.sqlite.org/pragma.html#pragma_quick_check) | Section 5 uses a structural consistency check with documented omissions including index-content matching. The economic mismatch was independently observed by comparing values to a fixed oracle. |
| E4 | Python 3.12, [TemporaryFile](https://docs.python.org/3.12/library/tempfile.html#tempfile.TemporaryFile) | Section 7 measures an open descriptor because a temporary file can lack a persistent directory entry on Unix. This limits the directory sampler in Section 8. |
| E5 | XlsxWriter, [Working with Memory and Performance](https://xlsxwriter.readthedocs.io/working_with_memory.html) | Section 8 relies on the documented row-by-row flushing and sequential-writing constraint of `constant_memory`. This bound applies to worksheet buffering, leaving the rest of the report pipeline to be measured independently. |
