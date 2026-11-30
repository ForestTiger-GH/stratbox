# Wave III implementation and qualification gates

Every one of the 67 steps below has a specific evidence requirement and an explicit decision. All implementation regressions passed the complete final04 suite. Runtime captures retain their runtime03 identity under the exact reviewed test-only bridge. All 67 steps and all nine stage gates passed within the documented qualification scope.

## E00 — Baseline and implementation decision

**G00: passed**; 9/9 steps passed.

Owners: `scripts/qualification_inventory.py`, `scripts/probe_wave_ii_limits.py`, `scripts/benchmark_wave_ii.py`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E00.01 | Pin baseline commit, build, tree and execution environment. | passed | baseline_inventory, baseline_regression |
| E00.02 | Capture complete action, binding, domain, portable-type and error inventories. | passed | baseline_inventory, contracts |
| E00.03 | Map every journal emitter, consumer and growing event field. | passed | event_audit |
| E00.04 | Classify old rich state, source, assessment, authority and accepted-index fields. | passed | contracts, source_growth, event_audit |
| E00.05 | Review required atomic groups, independent prior outputs, reports and cancellation. | passed | full_regression, trace_review |
| E00.06 | Map schema epochs, profiles, checkpoints and incompatible recovery formats. | passed | contracts, full_regression |
| E00.07 | Preserve baseline regression and original-limit stress evidence. | passed | baseline_regression, baseline_limits |
| E00.08 | Qualify one local SQLite and immutable-object durability protocol. | passed | full_regression, trace_review |
| E00.09 | Bind every implementation stage and acceptance check to code and execution evidence. | passed | trace_review, decision |

Reviewed acceptance checks: Q13, Q14, Q15, Q16, Q18, Q19, Q20, Q21, Q22, Q26, Q28, Q29, Q30, Q31, Q42, Q45, Q51, Q58, Q60, Q64, Q75, Q78.

## E01 — Canonical semantic contracts

**G01: passed**; 7/7 steps passed.

Owners: `src/stratbox/shared/data/state_evidence.py`, `src/stratbox/shared/data/processing/state.py`, `src/stratbox/shared/data/codecs`, `src/stratbox/core/execution/acceptance`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E01.01 | Separate physical objects, accepted occurrences, commitments, evidence and explicit links. | passed | contracts, full_regression |
| E01.02 | Keep deterministic versioned identities and exact source, origin and attempt scopes. | passed | contracts, full_regression |
| E01.03 | Declare atomic groups, portable availability and accepted/reported dispositions. | passed | contracts, full_regression |
| E01.04 | Use typed exact authority queries and direct dependency bindings. | passed | contracts, full_regression |
| E01.05 | Declare compact event, producer epoch, page and horizon contracts. | passed | contracts, event_audit, full_regression, structures |
| E01.06 | Register explicit portable types, safe errors and pre-encoding validation. | passed | contracts, full_regression, package |
| E01.07 | Exercise a complete RAM-to-retained-output route through the ordinary SDK. | passed | full_regression, package |

Reviewed acceptance checks: Q01, Q02, Q03, Q04, Q07, Q08, Q09, Q10, Q12, Q13, Q16, Q17, Q27, Q28, Q31, Q33, Q34, Q38, Q42, Q65, Q68, Q70, Q74.

## E02 — Immutable evidence and atomic ledger

**G02: passed**; 7/7 steps passed.

Owners: `src/stratbox/core/storage/evidence`, `src/stratbox/core/observability/journal/sqlite.py`, `src/stratbox/core/runtime/profiles/local.py`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E02.01 | Provide bounded memory and persistent evidence-owner contracts. | passed | full_regression, source_growth |
| E02.02 | Stage, seal, verify and publish immutable objects with deduplication. | passed | full_regression, benchmark_matrix |
| E02.03 | Chunk and resolve large typed proofs under finite traversal budgets. | passed | full_regression, benchmark_matrix |
| E02.04 | Use one fenced SQLite writer and atomic canonical rows, facts and roots. | passed | full_regression |
| E02.05 | Reserve commitment capacity and protect stage leases and roots. | passed | full_regression, persistent_profile |
| E02.06 | Read exact accepted occurrences, authority and representation availability. | passed | full_regression |
| E02.07 | Compose the owner set through memory StrategyBox and OperatingProfile. | passed | full_regression, persistent_profile, package |

Reviewed acceptance checks: Q02, Q03, Q04, Q05, Q06, Q07, Q08, Q09, Q13, Q20, Q21, Q22, Q26, Q30, Q41, Q42, Q43, Q44, Q47, Q48, Q55, Q56, Q57, Q58, Q60, Q65, Q76.

## E03 — Atomic acceptance and compact events

**G03: passed**; 8/8 steps passed.

Owners: `src/stratbox/core/execution/acceptance`, `src/stratbox/core/observability/facts.py`, `src/stratbox/core/observability/journal`, `src/stratbox/core/notifications`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E03.01 | Build immutable accepted records and shared proof references. | passed | full_regression, source_growth, benchmark_matrix |
| E03.02 | Commit required output groups and forwarding scopes through one receipt. | passed | full_regression, structures |
| E03.03 | Establish cancellation, ambiguity and failure-drain boundaries outside the coordinator lock. | passed | full_regression |
| E03.04 | Replace the former journal format with exact SQLite-ledger pages. | passed | full_regression, event_audit |
| E03.05 | Externalize every growing aggregate, obligation and event detail. | passed | event_audit, source_growth, original_limits, structures |
| E03.06 | Migrate notifications, observers, diagnostics and certified cursors. | passed | full_regression, event_audit |
| E03.07 | Measure transaction costs and retain full durability before acknowledgement. | passed | full_regression, benchmark_matrix |
| E03.08 | Migrate every caller and remove retired production acceptance emitters. | passed | contracts, event_audit, package, trace_review |

Reviewed acceptance checks: Q02, Q13, Q14, Q15, Q16, Q18, Q19, Q20, Q21, Q23, Q24, Q25, Q26, Q27, Q28, Q29, Q30, Q33, Q53, Q63, Q64, Q73, Q75, Q76, Q77, Q78.

## E04 — Normalized Source State

**G04: passed**; 7/7 steps passed.

Owners: `src/stratbox/core/storage/source_state`, `src/stratbox/core/observability/projections/source_state.py`, `src/stratbox/core/processing/assessment.py`, `scripts/probe_source_state.py`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E04.01 | Store one accepted result and distinct compact source links. | passed | full_regression, source_growth |
| E04.02 | Resolve committed manifests through the recorded producer epoch. | passed | full_regression |
| E04.03 | Apply rows, quotas, current pointers and checkpoints atomically. | passed | full_regression, source_growth |
| E04.04 | Bound exact current/history/result/link reads and preserve their horizon. | passed | full_regression, source_growth |
| E04.05 | Archive or retire normalized groups and rebuild from verified seeds. | passed | full_regression, persistent_profile |
| E04.06 | Migrate processing assessment, actions and SDK consumers. | passed | contracts, full_regression, package |
| E04.07 | Measure 15,000 observations and 50/4,000 source uses under fixed row/fact budgets. | passed | source_growth, original_limits, benchmark_matrix |

Reviewed acceptance checks: Q28, Q29, Q30, Q31, Q32, Q33, Q34, Q35, Q36, Q37, Q38, Q39, Q40, Q41, Q43, Q44, Q45, Q52, Q54, Q58, Q59, Q76.

## E05 — Lineage, exact authority and public reads

**G05: passed**; 6/6 steps passed.

Owners: `src/stratbox/core/execution/acceptance/index.py`, `src/stratbox/core/materials`, `src/stratbox/sdk/state.py`, `src/stratbox/sdk/machine_evidence.py`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E05.01 | Preserve every processing basis, source use, certificate, component and selection field. | passed | full_regression, contracts |
| E05.02 | Index canonical direct and reverse dependencies without multiplying transitive closure. | passed | full_regression, structures |
| E05.03 | Require exact typed authority for acquisition, source-use and certificate checks. | passed | full_regression |
| E05.04 | Bind retained representations to exact accepted occurrences and provider scopes. | passed | full_regression |
| E05.05 | Expose bounded result, evidence, state and dependency machine views. | passed | full_regression, package |
| E05.06 | Preserve historical revisions, neutral vintages and scientific proof graphs. | passed | full_regression |

Reviewed acceptance checks: Q03, Q10, Q27, Q31, Q36, Q38, Q41, Q42, Q43, Q47, Q66, Q67, Q68, Q70, Q74, Q76.

## E06 — Retention, admission and recovery

**G06: passed**; 8/8 steps passed.

Owners: `src/stratbox/core/storage/evidence/reservations.py`, `src/stratbox/core/observability/journal/reservations.py`, `src/stratbox/core/runtime/maintenance.py`, `src/stratbox/core/runtime/profiles`, `src/stratbox/core/recovery`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E06.01 | Protect all live run, journal, observation, dependency, effect, notification and export roots. | passed | full_regression, persistent_profile |
| E06.02 | Bound collection and retirement with exact preconditions and interruption recovery. | passed | full_regression, persistent_profile |
| E06.03 | Coordinate archives, consumers, verified seeds and history floors before pruning. | passed | full_regression, persistent_profile |
| E06.04 | Reserve service, commitment and future-projection capacity; account for backlog and settlement. | passed | full_regression, source_growth, persistent_profile |
| E06.05 | Compose one coherent profile writer with readiness, usage and maintenance reports. | passed | full_regression, persistent_profile, package |
| E06.06 | Verify full and externally dependent recovery packages independently. | passed | full_regression, persistent_profile, package |
| E06.07 | Keep external effects and notifications monotonic through crashes, suffixes and transfer. | passed | full_regression, persistent_profile |
| E06.08 | Reject incompatible old profiles and packages before mutation. | passed | full_regression, contracts |

Reviewed acceptance checks: Q24, Q32, Q35, Q44, Q45, Q46, Q47, Q48, Q49, Q50, Q51, Q52, Q53, Q54, Q55, Q56, Q57, Q58, Q59, Q60, Q61, Q62, Q63, Q64.

## E07 — Complete repository cutover

**G07: passed**; 7/7 steps passed.

Owners: `src/stratbox/actions`, `src/stratbox/domains`, `examples`, `scripts`, `docs/current-how`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E07.01 | Review all baseline action, method, port, binding and domain dispositions. | passed | contracts |
| E07.02 | Compile every composite and prepared route with selected target/error contracts. | passed | prepared_plans, contracts |
| E07.03 | Execute representative CBR, Rosstat, FNS, Minfin, Frank RG and SORS routes. | passed | full_regression, package |
| E07.04 | Migrate SDK, examples, scripts, provider guides and packaging. | passed | contracts, event_audit, package, documentation |
| E07.05 | Remove retired production classes, payloads, readers and aliases. | passed | event_audit, contracts, package |
| E07.06 | Preserve useful regression semantics and review every replacement test. | passed | trace_review |
| E07.07 | Publish self-contained current documentation with accurate scope limits. | passed | documentation |

Reviewed acceptance checks: Q64, Q65, Q66, Q67, Q68, Q69, Q70, Q71, Q72, Q73, Q74, Q75, Q76, Q77, Q78.

## E08 — Frozen qualification and release decision

**G08: passed**; 8/8 steps passed.

Owners: `scripts/qualification_wave_iii.py`, `scripts/qualification_wave_iii_structures.py`, `scripts/benchmark_state_evidence.py`, `scripts/local_release_check.py`.

| Step | Required result | Decision | Evidence roles |
|---|---|---|---|
| E08.01 | Capture complete architecture, ownership and semantic contract comparison. | passed | contracts, prepared_plans, event_audit, trace_review |
| E08.02 | Run the full regression suite and explicit crash/fault/negative vectors. | passed | full_regression, collection, trace_review |
| E08.03 | Repeat identical offline fixtures with original budgets and raw resource measurements. | passed | benchmark_matrix, original_limits |
| E08.04 | Complete actual 15,000/100,000/1,000,000-observation, 4,000-use and 10,000-member workloads. | passed | benchmark_matrix, source_growth, structures |
| E08.05 | Verify recovery, archive/prune/seed and monotonic external obligations. | passed | persistent_profile, full_regression |
| E08.06 | Build and install wheel and sdist in clean environments and execute public entry points. | passed | package |
| E08.07 | Tie every requirement and invariant to actual evidence from the frozen tree. | passed | trace_review, decision |
| E08.08 | Recheck the final version, documentation and executable tree after all required fixes. | passed | documentation, freeze_manifest, decision |

Reviewed acceptance checks: Q01, Q26, Q27, Q29, Q30, Q45, Q46, Q51, Q53, Q58, Q61, Q63, Q69, Q73, Q75, Q77, Q78.

Exact evidence file names, byte lengths and SHA-256 values for each role are in `final-decision.json`; every step also carries those references in `step-decisions.json`.
