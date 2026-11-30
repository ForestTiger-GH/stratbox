# Final performance investigation — Wave III freeze03

**Reviewer recommendation: accept the documented architectural costs, with every regression flag retained. The 15% threshold is not cleared.** All 12 declared target cases completed successfully. Five scientifically identical successful case pairs exceed the core-time investigation threshold. The 100,000-row and million-row cases also exceed the peak Python allocation threshold. The largest memory increase is material: the single million-row array pair rises from **51,074,835 to 178,935,701 traced bytes, or 3.5034×**. This review records that cost explicitly.

The recommendation concerns the performance investigation. The root reviewer records the separate release decision. The plan defines 15% as an investigation threshold, rather than an automatic performance ceiling or permission to discard evidence.

## Evidence and completeness

- Paired matrix: [benchmark-state-final.json](benchmark-state-final.json), status `passed`, SHA256 `c7b673bb574b04e4810197f1b4ee91ecc9d790a3de3a341b08b89c106ef6eba7`.
- Independent review: [performance-review-final-03.json](performance-review-final-03.json), schema `stratbox.performance-regression-review/1`, stage `complete`, status `reviewed`.
- Read-only metric extraction: [review_performance_regressions.py](review_performance_regressions.py). The review records all input hashes and cross-checks every comparable ratio and flag against the paired matrix.

The paired evidence contains **134 samples across 12 fixtures**: 112 measured samples and 22 excluded warmups. Each ordinary fixture has five measured fresh-process runs after one warmup per variant. The million-row numeric case has one full measured run per variant and no warmup, as declared before execution. All 67 target samples, including warmups, passed. The target matrix wrapper exited zero, preserved its source identity and completed at 16:04:24 UTC after approximately 4,144 seconds.

For all fixture pairs, row counts, source-use counts, port counts, scientific row digest, value identity and source-use sequence identity match. Exact output checks apply to executions that actually succeeded. Outcome parity is recorded separately: **five case pairs succeeded end to end in both versions; seven baseline case pairs refused** and receive no timing or memory ratio. A legacy live invocation may have produced a correct value before its source projection refused; that does not establish a successful end-to-end baseline result.

The performance samples use executable tree `ceee14312b7b8222a832f6aa063519ab773db7cba67201cea145570e983865b9` and build `stratbox:0.31.0:3a39d3643f7f63efd208e3d650aa467f8f8dc543732f31f53511b4f14b3d9df7`. The separately verified test-only bridge preserves their relationship to the final full-suite tree. This review does not replace either original executable hash.

## Core time and memory findings

The core metric is exactly **invocation plus projection**. It excludes fixture construction, scientific output checking, source queries, durable payload rereading, full integrity verification and final storage inspection. The ordinary rows below are medians of five measured samples. The million-row row is **one observed pair**, not evidence of a stable population ratio.

| Successful fixture pair | Measured samples per variant | Baseline core, s | Target core, s | Absolute increase, s | Increase | Time flag |
|---|---:|---:|---:|---:|---:|---|
| W01: 8 observations, 1 source | 5 | 0.176792 | 0.266936 | 0.090144 | 50.99% | Retained |
| W03: 15,000 observations, 1 source | 5 | 23.060481 | 30.321021 | 7.260539 | 31.48% | Retained |
| W04: 15,000 observations | 5 | 23.207579 | 29.405568 | 6.197988 | 26.71% | Retained |
| W04: 100,000 observations | 5 | 160.757487 | 185.161117 | 24.403630 | 15.1804% | Retained |
| W04: 1,000,000-row numeric array | 1 | 0.431099 | 0.795507 | 0.364409 | 84.53% observed | Retained |

The 100,000-row ratio is close to the threshold but remains above it at full precision; it is not rounded down or reclassified.

| Successful fixture pair | Baseline peak Python bytes | Target peak Python bytes | Change | Allocation flag |
|---|---:|---:|---:|---|
| W01 | 2,814,359 | 2,256,321 | −19.83% | False |
| W03 source1 | 35,263,878 | 34,491,662 | −2.19% | False |
| W04 15,000 | 35,262,138 | 34,490,959 | −2.19% | False |
| W04 100,000 | 163,211,009 | 206,598,359 | **+26.58%; +43,387,350 bytes** | Retained |
| W04 1,000,000 array | 51,074,835 | 178,935,701 | **+250.34%; +127,860,866 bytes** | Retained |

RSS also rises. Baseline→target median or single-pair RSS is 38,326,272→42,082,304 bytes for W01; 139,296,768→153,563,136 for W03 source1; 139,452,416→153,268,224 for W04 15,000; **589,238,272→715,292,672 for 100,000**; and **99,581,952→245,645,312 for the million-row array**. The last two increases are 21.39% and 146.68%.

Python peak allocation covers the tracing interval. RSS is the fresh process high-water mark and includes imports, native allocations and tracer overhead. Tracer metadata itself rises from 103,485,264 to 122,782,736 bytes in the 100,000-row case. These are distinct measures, and owner byte quotas are not a universal process RSS limit.

## Whole-harness CPU and full validation are separate costs

| Fixture | Baseline whole harness, s | Target whole harness, s | Baseline CPU, s | Target CPU, s | Target proof/value/full-validation phase, s |
|---|---:|---:|---:|---:|---:|
| W01 | 0.247362 | 0.524378 | 0.247212 | 0.515659 | 0.084485 |
| W03 source1 | 26.113359 | 41.512216 | 26.114966 | 41.530803 | 7.856176 |
| W04 15,000 | 26.189350 | 41.902366 | 26.201189 | 41.866024 | 7.042291 |
| W04 100,000 | 181.299674 | 252.757422 | 181.259653 | 253.061620 | 47.127473 |
| W04 1,000,000 array | 50.511298 | 60.164262 | 46.122678 | 59.870759 | 20.829620 |

The final phase expands accepted records, checks proof sharing, rereads the complete portable value, verifies its scientific identity, validates the journal's full retained closure and cross-checks the normalized state against the canonical ledger. The legacy branch has no equivalent retained-value entrance and spends approximately 0.002 ms in this branch. It is therefore inappropriate to describe the whole-harness ratio as the cost of the core execution alone. The independent core regressions above remain after this extra phase is excluded.

For the million-row pair, target fixture construction and scientific output checking took less time than the baseline capture, while target full validation adds 20.830 seconds. Its total wall increase is 9.653 seconds, or 19.11%, and whole-process CPU increases 29.81%. This difference in component timings is preserved; the review does not subtract a guessed scheduling adjustment. One sample cannot establish stable phase proportions or a stable overall ratio.

CPU counters cover the whole child measurement interval. There are **no per-phase CPU or peak-allocation captures**. Independent phase medians need not sum to a median total, and nested function timers overlap. The 43.387 MB and 127.861 MB Python peak increases therefore cannot be assigned exclusively to acceptance, rereading or integrity validation from these observations.

## What the counters establish

All successful comparable invocations emit seven journal facts. Baseline uses seven append calls; target uses six appends plus one canonical acceptance commit. For the SourceDataset fixtures, the compact target acceptance fact is **1,610 bytes**, versus **2,563 bytes** in the legacy route. Each one-source target projection has one result and one exact source link. Observation count inside the scientific value does not become a corresponding number of source-state observation rows.

| Operations during invocation or projection | Baseline | Target |
|---|---:|---:|
| Invocation SQLite commits / statements | 0 / 0, file-backed journal | 9 / 321 |
| Projection SQLite commits / statements | 1 / 14 | 3 / 78 |
| SourceDataset invocation semantic fingerprint calls | 28 | 42 |
| SourceDataset invocation SHA256 constructors | 44 | 92 for W01; 107 for 15,000; 125 for 100,000 |
| SourceDataset invocation immutable-object encode calls | No corresponding store | 40 for W01; 44 for larger datasets |
| Invocation Python fsync calls | 24 | 22 / 32 / 44 for W01 / 15,000 / 100,000 |
| Million-row invocation Python fsync calls | 24 | 156 |

The new ledger, immutable payload/proof storage, capacity reservations and normalized rows are concrete additional work. Code inspection confirms that first-time portable preparation scans and validates the value, creates its canonical representation, and publishes bounded immutable objects and compressed chunks. Actual retained bytes and full successful rereads establish that this additional persistence happened.

The counters do not isolate the cost of each responsibility. For 100,000 rows, target canonical commit is only **38.637 ms**, while the median core increase is **24.404 seconds**. Attributing that increase to the SQL acceptance transaction would be unsupported. Admission-to-worker is 110.325→110.138 seconds and invocation fingerprint timers are 51.269→51.368 seconds. Much of the observed difference therefore appears after worker entry, where first-time payload preparation and durable acceptance execute, but the captured instrumentation contains no dedicated isolated payload-preparation timer. The synthetic handler itself takes only microseconds.

SHA256 constructor counts do not measure full payload hash passes or `update()` byte counts. Python fsync counters exclude SQLite C-level synchronization. Both source databases use WAL with `synchronous=2`, and the target ledger does too. No claim of fewer total hardware synchronizations follows from the Python counter.

The bounded query path has a visible cost: W01's median of per-run one-source page medians is 1.392→4.256 ms; W03 source1 is 1.419→4.635 ms; 100,000 rows is 1.579→4.322 ms. Across the repeated one-source query workload, both variants execute 21 query transactions, while target SQL statements rise from 147 to 274 and target record encodes from zero measured aliases to 64. The target additionally accounts for serialized page bytes and scan budgets and returns distinct summary/link views. This is bounded extra page work, rather than evidence of a universal latency guarantee.

All reported ratios come from the declared instrumented matrix: tracemalloc, function wrappers and SQLite trace callbacks are enabled. Equal enabled instrumentation does not imply equal overhead when operation counts differ. This review neither extrapolates the exact percentages to uninstrumented deployment nor subtracts an estimated instrumentation cost.

## Retained storage and allocation interpretation

At the same open-owner, pre-close phase, the baseline SourceDataset fixtures occupy 434,869 physical bytes. Target occupies 774,679 for W01, 848,990 for 15,000 rows and 1,258,633 for 100,000 rows. Their immutable-object buckets are 9,403, 83,714 and 493,357 bytes. The million-row array target occupies 4,947,868 bytes, including 4,182,592 immutable-object bytes, against 434,655 baseline bytes.

These totals include database, WAL and SHM files and are not compacted-database estimates. The legacy route stores the metadata needed for its old contract, but no equivalent portable payload closure. The target's small compressed retained size does not bound the in-memory cost of canonical encoding, decoding or complete scientific validation. Source inspection identifies those materializations as plausible contributors to the large allocation increase; without phase-specific peak captures, their exact shares remain unmeasured. The review accepts the observed peak cost explicitly and does not claim that every additional allocation is unavoidable or optimal.

All budgets were declared before execution. Both variants retain the matched 16 KiB journal-record and 4 KiB source-row envelopes and 1 GiB plan/runtime retained-value budgets. Target payload, object and ledger budgets are recorded separately and remain finite. No row limit or budget was raised during a failed sample to manufacture a successful comparison.

`/proc/self/io` physical byte counters are generally zero on this host despite nonzero character/syscall counts; the array pair records some physical reads. These counters and file sizes describe this local host. They do not establish device throughput, remote-filesystem behavior or hardware power-loss guarantees.

## Variability and recorded host activity

| Core distribution | Baseline range, s | Target range, s | Baseline CV | Target CV |
|---|---:|---:|---:|---:|
| W01 | 0.171–0.184 | 0.256–0.364 | 2.48% | 16.99% |
| W03 source1 | 22.557–23.311 | 29.390–31.722 | 1.28% | 2.87% |
| W04 15,000 | 22.728–23.621 | 28.433–33.448 | 1.65% | 6.89% |
| W04 100,000 | 158.738–162.402 | 182.878–186.394 | 0.82% | 0.73% |

For every repeated successful pair, the slowest baseline core sample is still faster than the fastest target sample. Descriptive interpolated p95 values and all individual observations are preserved in JSON; five samples do not establish a tail-latency SLA. There is no variability estimate for the single million-row pair.

The target capture records nine available CPUs and a shared qualification host. W01 measured at 14:55:22–14:55:27 UTC and W03 source1 started at 14:56:55–14:59:46 UTC, overlapping portions of the full suite, packaging, profile and structural qualification. Full04 ran 15:04:58–15:21:03, and the Repeat capture spans 14:54:16–15:25:37.

An additional documentation-only package validation ran **15:32:33–15:36:41 UTC**. It overlaps the first four W04 15,000 measured starts; the final sample begins at 15:37:16. The 100,000-row measured runs begin at **15:42:12–15:59:11**, and the million-row target starts **16:03:24**, after those recorded heavy jobs finished. These later windows are described as after the recorded jobs, **not as isolated execution**.

Target 100,000-row CPU/wall ratios are approximately 1.0000–1.0012, and source1 ratios are similarly close to one. The observed CPU increase therefore cannot be dismissed as scheduling wait alone. Host interference can affect frequency, cache behavior and instrumentation, but the evidence does not isolate those effects. No causal correction is applied. The million-row baseline ran earlier at 13:24:22 and has CPU/wall about 0.913 versus target 0.995, further limiting any single-pair generalization.

## Refusals and million-row scope

W02's two port-count fixtures and W03 source10 encounter the legacy source-row envelope; larger W03 source sets encounter its journal-record envelope. Their target counterparts succeed within the declared compact envelopes. They establish additional supported capability, with exact fixture identity retained; their refusal durations are not speedup baselines.

The positive million-row case uses a bounded selector input and a numeric array with **1,000,000 rows, two int64 columns, 2,000,000 scalar cells and a 16,000,000-byte scientific buffer**. Every row and value is checked. The target additionally performs a complete canonical reread and verifies that an undersized read fails with `evidence.object_limit`. This is the same admitted carrier route on both compared versions.

The earlier mapping-row million-observation attempts and their finite plan/copy refusals remain in the retained evidence. They are not relabelled as successful, replaced by the array sample or compared as speedups. A contiguous-array route cannot be used to infer a scaling law across the different 100,000-row mapping carrier.

## Final reviewer disposition

The investigation is complete for all mandatory fixtures. The recommendation is **`accept_documented_costs`**, with **`threshold_cleared=false`**, five retained time flags and two retained allocation flags. The basis is the exact preservation of scientific values and source identity, successful finite-budget canonical persistence and rereading, compact facts and normalized indexing, together with explicit disclosure of the measured time and memory cost of that stronger contract.

The recommendation contains no claim of universal improvement, unchanged small-call latency, stable single-sample ratios, a cleared 15% ceiling, an allocation optimum or an isolated causal decomposition. Root acceptance should reference this exact review and paired matrix, preserving all original successful, refused and failed captures. No additional benchmark, production change or test change was made for this review.
