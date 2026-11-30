# Provisional performance regression review — freeze03

**Disposition:** two completed, scientifically identical successful comparisons exceed the plan's 15% median-time investigation threshold. The regressions remain explicit findings. Neither comparison exceeds the 15% peak Python allocation threshold. The remaining W04 samples and separately qualified million-row array route are pending; this note does not close the complete matrix.

The machine-readable extraction is [performance-review-final-03-provisional.json](performance-review-final-03-provisional.json). It records every input file's SHA256, raw measured values, counters, configurations, comparison exclusions and formulas. The read-only extractor is [review_performance_regressions.py](review_performance_regressions.py). No benchmark was rerun for this analysis and no production or test file was changed.

## Comparable completed samples

Each row below compares five measured fresh-process executions after one saved, excluded warmup. Value identity, complete ordered scientific row digest, source-use sequence identity, row count, port count and source-use count match between versions. W01 contains eight observations and one source use; W03 here contains 15,000 observations and one source use. Both versions succeed in all ten measured executions for each comparison.

| Metric, median | W01 baseline | W01 target | Change | W03 source1 baseline | W03 source1 target | Change |
|---|---:|---:|---:|---:|---:|---:|
| Core pipeline, ms | 176.792 | 266.936 | +51.0% / +90.144 ms | 23,060.481 | 30,321.021 | +31.5% / +7,260.539 ms |
| Whole measured harness, ms | 247.362 | 524.378 | +112.0% | 26,113.359 | 41,512.216 | +59.0% |
| Whole-harness CPU, ms | 247.212 | 515.659 | +108.6% | 26,114.966 | 41,530.803 | +59.0% |
| Peak traced Python bytes | 2,814,359 | 2,256,321 | −19.8% | 35,263,878 | 34,491,662 | −2.2% |
| Peak process RSS, bytes | 38,326,272 | 42,082,304 | +9.8% | 139,296,768 | 153,563,136 | +10.2% |
| Tracer metadata bytes | 1,359,472 | 1,842,064 | +35.5% | 14,786,288 | 17,896,432 | +21.0% |

The core metric is exactly `invocation + projection`. It excludes fixture construction, scientific result checking, source queries, durable proof/value rereading and final storage inspection. CPU counters cover the complete child measurement interval; these samples contain no per-phase CPU counter. RSS is the fresh process high-water mark, while the Python peak covers the tracing interval. Tracer metadata is reported separately and contributes to RSS, so reduced traced payload allocation does not imply reduced RSS.

## Phase separation

| Phase median, ms | W01 baseline | W01 target | W03 source1 baseline | W03 source1 target |
|---|---:|---:|---:|---:|
| Invocation | 148.601 | 226.126 | 23,022.099 | 30,225.125 |
| Projection | 28.045 | 42.996 | 38.650 | 82.018 |
| Scientific output verification | 2.358 | 2.377 | 1,679.637 | 1,732.321 |
| Source query workload | 38.451 | 102.398 | 38.336 | 113.402 |
| Durable proof/value read and full validation | 0.002 | 84.485 | 0.002 | 7,856.176 |

The last phase performs substantial target-only qualification: accepted-record expansion, proof-sharing assertions, complete portable value reread and scientific equality, journal integrity verification and canonical/projection cross-checking. The legacy route has no corresponding retained payload entrance; its branch performs essentially no work in that phase. The target's whole-harness ratio therefore measures a larger qualification contract. The core ratio still shows an independent regression after that extra phase is excluded.

Phase medians are calculated separately and are not an additive decomposition of a median total. Similarly, cumulative nested function timers cannot be added to attribute the entire regression.

## Observed work and its limits

For both completed pairs, invocation emits seven journal facts: baseline uses seven append calls; target uses six append calls plus one canonical acceptance commit. Target acceptance is a compact 1,610-byte fact, versus a 2,563-byte legacy accepted-output fact. Both source1 target projections contain one result and one exact source link. No multiplication of results by source cardinality explains these two timing differences.

| Instrumented operations | Baseline W01 / W03 | Target W01 | Target W03 source1 |
|---|---:|---:|---:|
| Invocation semantic fingerprint calls | 28 / 28 | 42 | 42 |
| Invocation SHA256 constructor calls | 44 / 44 | 92 | 107 |
| Invocation immutable-object encode calls | Absent in legacy storage | 40 | 44 |
| Invocation SQLite commits | 0 / 0 | 9 | 9 |
| Invocation SQLite statements | 0 / 0 | 321 | 321 |
| Projection SQLite commits | 1 / 1 | 3 | 3 |
| Projection SQLite statements | 14 / 14 | 78 | 78 |
| Invocation Python fsync calls | 24 / 24 | 22 | 32 |
| Projection Python fsync calls | 4 / 4 | 0 | 0 |
| Query SQLite commits | 21 / 21 | 21 | 21 |
| Query SQLite statements | 147 / 147 | 274 | 274 |
| Query projection-record encodes | 0 / 0 | 64 | 64 |

All phase counter sets are identical across the five repetitions of each completed comparison. The target has a canonical ledger, retained value/proof objects, capacity reservation bookkeeping and normalized projection rows. Code inspection confirms first-time payload preparation scans and validates the portable tree, encodes canonical bytes and, for a chunked value, compresses and publishes the object closure. Baseline storage has no immutable payload-object bucket. These are concrete additional responsibilities, not a measured isolated causal allocation of all elapsed time.

For W03 source1, measured canonical commit time is only 35.586 ms, versus a 7.261 s core median increase. Attributing the increase entirely to the SQL acceptance transaction would therefore be unsupported. Admission-to-worker rises from 15.735 s to 18.526 s; invocation fingerprint timers rise from 7.436 s to 8.615 s, but those timers overlap broader work. The synthetic handler itself remains approximately 0.006 ms. Preparation/sealing and post-worker durable acceptance matter more than handler computation in this fixture, but the exact isolated contribution of payload construction, Python allocation instrumentation and other runtime preparation was not measured.

Hash constructor counts are not counts of full payload hash passes and do not record `update()` byte counts. Python fsync counts omit SQLite's internal C-level sync operations. Both source stores use WAL with `synchronous=2`; the target ledger does too. The observations do not justify a claim of fewer total physical sync operations.

The measured source-page median also increases: W01's median of per-run one-source page medians is 1.392→4.256 ms; W03 source1 is approximately 1.4→4.635 ms. The normalized query enforces explicit serialized-byte and scan budgets and returns distinct summary/link views; the code and counter difference support additional bounded page accounting. These API-cost observations remain visible even though query time is outside the core metric. No universal latency SLA is inferred.

## Storage and I/O

At the same open-owner, pre-close inspection phase, baseline physical bytes are 434,869 for both W01 and W03 source1. Target totals are 774,679 and 848,990 bytes. The target immutable-object bucket increases from 9,403 to 83,714 bytes between the small and 15,000-row fixtures; the compact acceptance fact stays 1,610 bytes. Baseline's unchanged 6,597-byte non-SQLite bucket across those fixtures does not contain an equivalent retained portable dataset body.

These totals include WAL and SHM as well as database and object bytes, and are not a claim about compacted final database size. Source/ledger files are still open at capture. Observed `/proc/self/io` physical `read_bytes` and `write_bytes` are zero on this host, while character and syscall counters are nonzero. Consequently these captures support actual local logical-I/O counts and file sizes, not a device-throughput or power-loss claim.

## Variability and shared-host context

W01 core ranges are 171.271–183.661 ms baseline and 255.627–363.545 ms target. Interpolated p95 values are 182.317 and 358.537 ms; sample coefficients of variation are 2.48% and 16.99%. W03 source1 ranges are 22.557–23.311 s baseline and 29.390–31.722 s target, with p95 values 23.296 and 31.518 s and coefficients of variation 1.28% and 2.87%. Five samples describe the observed distribution; they are not a high-confidence tail estimate. Every target core sample is slower than every baseline core sample in these two completed pairs.

Baseline W01 ran at 12:07:53–12:07:56 UTC and baseline source1 at 12:08:37–12:10:23 UTC. Target W01 ran at 14:55:22–14:55:27 UTC; target source1 began at 14:56:55–14:59:46 UTC. The target capture records nine available CPUs and a shared qualification host. Target W01 overlaps the four-worker full suite and release validation; source1 additionally overlaps portions of the 120-cycle profile and structural qualification. These are sequential sample sets under different concurrent activity, not randomized interleaved isolated measurements.

That context may contribute to variability and runtime, but it does not explain away the observed cost. W01 target whole-harness CPU/wall ratios range 0.929–0.994; source1 ranges 0.995–1.002, with CPU totals rising alongside wall time. The evidence cannot identify an isolated scheduling effect, and this review does not subtract one or claim that all extra elapsed time is host contention.

## Reviewer recommendation

Keep `investigate_over_15_percent=true` for both completed core-time comparisons. Treat the investigation as a documented architectural cost review rather than a claim that the target met a 15% performance ceiling. The evidence supports recommending acceptance of the observed cost for the new canonical durable-state contract: exact scientific results are preserved, the new persistent proof/value path is exercised, compact facts and normalized rows hold, and peak traced Python allocation falls in these pairs. This recommendation does not assert that every extra millisecond is unavoidable or that a performance optimum was established.

Final reviewer acceptance must retain the absolute/relative costs and shared-host limitation and incorporate the still-pending successful W04 comparisons. A rejected baseline case is excluded from speed comparisons: W02 and W03 source10 fail the legacy 4 KiB source-row budget, while larger W03 source sets fail the 16 KiB journal envelope. The original million-row mapping entrance's `admission.plan_objects` failure remains preserved separately from the later array entrance. No failure duration is called a speedup and no original record is replaced.
