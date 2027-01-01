# Which duration does a timing report describe?

**Two reports can give different p95 values for exactly the same twenty times.** First identify the event, the observations that entered the calculation and the rule used to select a value. Then decide whether both sides delivered the same result.

This is a guide to existing reports produced by Stratbox `26.1229.1437` tools at `9340d34e`. Use the original report, available child records and permitted run evidence. An earlier writer can use the same schema with different checks. If its version is unknown, restrict your conclusion to the observations you can recover.

For an extraction with independent short jobs or a ZIP transfer, [identify the sampled interval and the owner of each counter](09-Current-resource-reports.md).

## Contents

1. Locate the start and end of a measurement.
2. Recover the reference for a changed report.
3. Recalculate p95 and the fraction within a limit.
4. Distinguish an expected refusal from a lost result.
5. Check the two sides of a state comparison.
6. Explain what a cost decision covers.

## 1. Which clock was running?

Match the full `schema` below. Recover the cases, versions, inputs, resource limits, instrumentation, variants, warmups and measured attempts. Keep a separate count of observations that supply each metric. Start with the narrowest interval that answers your question.

| Schema | Read this interval | Keep separate |
| --- | --- | --- |
| `stratbox.analytical-benchmark/2` | `seconds` covers the workspace run through the manifest write. | Setup and initial inventory precede the clock. The manifest's own elapsed time ends earlier. Presentation and comparison follow. |
| `stratbox.data-lifecycle-benchmark/1` | `elapsed_seconds` covers the calendar or coverage exercise, including imports inside it. | A multi-day calendar case without exclusions also exercises a smaller limit that should refuse. |
| `stratbox.execution-benchmark/1` | For task cases `wall_ns` covers submission through getting results, including progress reads and waits. | Startup and plan preparation precede it. Result checks and closure follow. The catalog case summarizes cold catalog time instead. |
| `stratbox.lifecycle-evidence-matrix/1` | Follow each row to `stratbox.lifecycle-evidence-benchmark/1`. Its `measurement.seconds` covers the selected exercise. | One iteration per case, no warmup or paired speed comparison. In a cold case separate opening, first lookup and the median of the next nineteen. |
| `stratbox.state-evidence-matrix/1` | In `stratbox.state-evidence-sample/1`, `core_pipeline_wall_ms` adds invocation and projection for one attempt. | The worker's `elapsed_wall_ms` also covers preparation. Scientific verification, queries and proof and value reading lie outside the core. A lost worker can leave only an outer process time. |

In the execution report compare `physical.invocations_started` with the expected starts. Two independent concurrent submissions should double the number for one. The reuse case instead has one start, one follower joining active work and one later cache hit. The final hit enters the wall time after polling ends. Check the observed join and hit in `logical`. Compare workers and profiles separately even when the fixture matches.

A faster projection can coexist with a longer wait for a verified file. If you have only core times, leave the time to delivery open. For work actually performed, use [the SDK counts](01-Current-work-accounting.md#2-read-one-action).

## 2. Which run supplied the reference?

An old input gave 100. A revision should give 110. A reused profile and a fresh profile both give 120 for the revision. The two revised runs agree. Both are wrong against the expected 110.

In the analytical report inspect `input_inventories`, resolved requests, `measurements` and the separate `warmup`. Read the component flags in `matches_clean` with these references.

| Row | Compared with | Extra check |
| --- | --- | --- |
| `same-input` | Initial clean run in that round | Did the first run produce a manifest? A manifest alone permits a repeat even after failure. |
| `one-revision` | Fresh run of the revised case in `changed_clean` | Compare the same file positions. One changed file entry still allows changed options. |
| `one-option` | Fresh run with the revised option in `changed_clean` | The inventory must match. One changed top-level option can alter both geography and period. |
| `offline` | Original seed for that branch | Establish which input was absent and what was read in its place. An unchanged inventory can pass. |

Use `changes_from_seed` to compare each variant with its own initial run. Inspect `outcome`, coverage, fulfilment, effects, downloads, failure, task metrics and product comparisons before reporting agreement. For the revised request inspect mode, recorded responses and validators as well. A timeout, a seed with no manifest and a missing repeat have different causes. Record each missing attempt. Never fill it from another round.

With all three variants and no early exit, each round has ten workers. Clean and repeat use two, each changed case with a fresh reference uses three, and offline uses two. One warmup round and three measured rounds give forty workers but only three measured results per summary group. Only the exact pair `succeeded` and `complete` enters the time summary. Check `complete_samples` against `total_samples` and read the outcomes. Final completeness also checks comparisons and stable inputs, source and reporting tools. It excludes the warmup outcome. A single measured round can be complete under `scale_check`.

Inspect products separately. A workbook comparison reads sheet order, values, formulas, cached readings, cell types and number formats. A column width change can escape that check. A repeated ZIP name can hide an earlier member. Normalized evidence can preserve the number of causes while losing their identities. The journal and physical invocation deltas in `difference` are outside the equality check. Use original members and receipts when the claim depends on them.

## 3. Why do the p95 values differ?

Take a nonempty set of n reported times in a common unit and sort from shortest to longest. Count positions from one. Apply only the row for the observed field.

| Field | Observations | Position |
| --- | --- | --- |
| Execution `polling.p95_ns` | All measured `progress_queries_ns` readings pooled across samples | Round 0.95 × n up, keeping an integer unchanged. With polling enabled and zero reads the value is null. |
| Data lifecycle `p95_observed` | Passed measured records for that kind and size with the metric | Round 0.95 × n down and add one, capped at n. With five readings this selects the largest. |
| State summary `p95` | Measured rows with that metric for one case and variant, including unsuccessful outcomes | Interpolate at 1 + 0.95 × (n − 1). At position 4.8 take the fourth value plus 80 percent of the gap to the fifth. |

Suppose nineteen observations took 1 ms each and the last took 21 ms. The positions are 19, 20 and 19.05. The reported durations would be 1, 21 and about 2 ms. Only the first is below 1.5 ms. To answer “What fraction took at most 1.5 ms?” count directly. The answer is 19 out of 20 under all three conventions for this same list. Compare at full precision before rounding.

A progress read requests one page of up to ten branches at the root. A fast task may finish before the first read. Add a second task with just one read at 21 ms to the twenty above. Now 19 of 21 reads meet the limit. Giving each task with readings equal weight instead gives (19/20 + 0/1) divided by two, or 47.5 percent. Neither answers how many tasks finished within the limit. For that you need one completion time per task and the status of every unfinished task.

## 4. Did the exercise reach its expected result?

In the data lifecycle report check the warmups as well as the measured rows and verify source and harness identities. A passed summary row can coexist with an overall failure. Ten candidate dates with the five even offsets excluded leave five issues. A limit of five can still stop generation at the sixth date before exclusions. In a coverage exercise inspect duplicates and conflicts even when a position appears in the satisfied count.

In the lifecycle matrix match family, size, source, measurement and status to the original child. For a graph open `result.full`. Compare `found`, `expected`, `outcome`, any refusal reason and the individual pages. Count distinct affected uses. A repeated member within a single page can disappear from a set count. The root and 10,000 children make 10,001 positions. A bounded refusal with 10,000 found can pass the exercise. One position still lies outside that answer.

Check that the child belongs to this attempt. If a previous child file remains, a new worker can fail to create it and the collector can read the old success. Seek a fresh destination, process outcome and matching run record. Without them preserve the stored observation and withhold attribution. Check assertion mode too. Disabling assertions can skip a retirement, a repeated commitment or an import. Require evidence of the act itself.

## 5. Is a state ratio available?

1. Find the final matrix and original samples. A running declaration can survive completion. Verify actual fixtures and variants even under `full_matrix`. A target alone can pass.
2. Check both measured series for the same case. The full two-sided selection has eleven cases with one warmup and five measurements per side and a million-row numeric array with just one measurement per side. That gives 112 measurements and 22 warmups. Keep a row mapping and an array distinct even if their ordered numbers agree.
3. Inspect `outcomes` and `phase_ms`. A missing phase contributes zero to the core sum, while its time is absent from that phase's median. A failure during invocation can appear shorter. Compute the median of actual sums. Adding separate phase medians can give a different answer.
4. For this writer, `relative_timing_comparable` requires a common nonmissing value identity, passed measured outcomes and zero process exit codes on both sides. A single shared missing identity can satisfy `identity_parity`. Earlier reports may lack exit codes. Leave those checks open. An accepted baseline refusal provides no speed ratio.
5. Check the matrix status separately. Across all selected samples, including warmups, every process must exit with zero. Each target must pass. A baseline can pass or refuse. Each reported executable tree must match its initial entry. A failed warmup or a tree mismatch can leave a ratio on a failed matrix because the ratio check omits those conditions. Record the arithmetic, flag the failed condition and withhold the comparison for the claimed versions until the evidence supports it. A match checks the recorded identities. It cannot establish that the files stayed unchanged throughout execution.
6. Check input rows, order of source uses, returned values at every port, coverage and limits independently. Equal numbers with assessment status changed from `complete` to `unknown` support a narrower comparison of numerical work under different guarantees. Keep the failed full comparison visible.

## 6. What did a cost decision settle?

In the state matrix the investigation flag tests whether the target median core time divided by the positive baseline median exceeds 1.15. Exactly 1.15 leaves it clear. A separate review may test elapsed time, allocation or storage too. Read its metric, decision owner, versions, scope and retained findings. A reviewer's recommendation alone leaves acceptance open.

Keep traced Python allocations, process peak memory and retained file sizes separate. A smaller stored object can require more memory to prepare and read. Whole-run peaks cannot locate that increase within a particular phase. For example, a reviewer may accept a longer core time for durable retrieval while leaving the measured increase and its unresolved cause on record.

A reader with five successful measurements might report “All five revised workbooks matched fresh output on the checked cells. One formula cache had no independent reference. The timings cover the workspace run through the manifest write.” For a verdict built from several tests, [recover the supplied reports](07-Current-comparison-reports.md#1-which-report-did-the-reviewer-use).
