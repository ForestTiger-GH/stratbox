# Can you rely on a comparison report?

**A comparison can pass even when every prepared plan changed or an expensive case is missing on both sides.** Start with the claim you need to defend. Find its original inputs before copying the verdict.

This guide covers existing reports from the tools at `9340d34e`, Stratbox `26.1229.1437`. The two libraries under comparison can have different revisions. Check the reporting tools separately. Work from permitted copies of the reports, their companions and the original run records. An installed library alone cannot recover them. The steps below require no new execution.

For an assessment of an entire release, [identify which decision the evidence supports](11-Current-qualification-reports.md#1-which-decision-is-this).

## Contents

1. Recover the evidence used for a verdict.
2. Check two prepared plans.
3. Identify missing performance cases.
4. Read a timing, a peak and an outcome.
5. Check what survived a file conversion.
6. State the conclusion another reader can use.

## 1. Which report did the reviewer use?

In a `stratbox.functional-core-traceability/1` report find the question in `criteria`, `retained_wave_i_criteria` or `e2e_routes`. Read the row's required gates, test prefixes, executed cases, missing tests and blocking tests. Read actual outcomes, including skips. An earlier criterion can retain its test prefixes with an empty list of gates. Recover the earlier row if you need to establish that its additional checks were repeated.

For each required gate match the actual report to the path and SHA-256 in `gates`. If several versions were supplied under one name, the last entry controls. Check the producing command's outcome as well. If the file is absent or different, keep the recorded verdict attributed to its original review. Leave your own check of that file open.

| Report in hand | Next inspection |
| --- | --- |
| `stratbox.prepared-plan-comparison/1` | Read `baseline_ref_verification`, `counts`, `comparison` and both fixture lists. Locate the full plans using §2. |
| `stratbox.functional-core-performance-comparison/1` | Follow `baseline_reports` and `current_reports`. Match their file digests, case keys, source, environment and parameters to the individual captures. Use §§3–5. |
| One SDK result or notebook receipt | Start with [the record for that run](01-Current-work-accounting.md#1-which-record-do-you-have). It cannot reconstruct a comparison between two installations. |

## 2. Did the same request produce the same plan?

1. Check both captured sources, package versions and the identities before and after preparation. If the comparison names a required baseline reference, require the matching reference and `matched` equal to true. Inspect missing, extra and changed files. A stable copy can be the wrong copy. The comparison can write the summary and then exit with failure for a mismatch. The later plans gate does not test this field.
2. For a summary, locate the compressed JSON named in `full_evidence`. Match its size and digest before reading it and check the expanded size and digest too. Follow each `full_evidence_pointer` in the expanded object. For example, `/comparison/3/differences/0/after` selects the new value of the first difference in the fourth comparison. Large values over 4,096 canonical JSON bytes can be replaced this way. Both plan views are absent from the summary.
3. List the required fixtures first. Match each name once on both sides. Look separately for old names absent from the current list. The comparison iterates over current fixtures. Compare the actual `request`, including inputs, selected target and effects. A release fixture can keep its name while changing the publication it asks for.
4. Inspect the two statuses, any failures, each plan identity and the current `binding_qualification`. A prepared nested scope can count towards composite coverage even if the enclosing plan fails binding. Follow [the prepared request](../01-Discovery-and-preparation/01-Current-action-discovery.md#5-inspect-a-prepared-request) for the corresponding SDK inspection.
5. Compare `comparable_plan` with `plan` and the recorded normalization. The compact view drops terms including persistence, effect constraints and the scope target. Even the fuller view omits plan fingerprint and build fields. Recover the fingerprint from `plan_identity` and inspect the build separately. A difference disposition can cover a whole change of publication procedure. Read the actual differences.

Zero unexplained differences can coexist with zero equivalent structures. Even `equivalent_execution_structure` proves only agreement in the selected projection of two prepared plans. Require separate evidence of execution, acceptance and any publication.

## 3. Which measurements are missing?

Write down the intended subset before reading the comparison. For full execution and format coverage at this revision expect these 22 names per side. Join the family and each suffix with an underscore.

| Family | Required suffixes for the full set |
| --- | --- |
| PERF01 | `direct_selected_catalog`, `direct_fresh_catalog`, `chain` |
| PERF02 | `map_1`, `map_1000`, `map_10000` |
| PERF03 | `material_ram`, `material_staged`, `material_retained` |
| PERF04 | `shared_acquisition`, `shared_decode` |
| PERF05 | `large_acceptance` |
| PERF06 | `dbf_serial`, `dbf_parallel`, `dbf_csv_zip_serial`, `dbf_csv_zip_parallel` |
| PERF07 | `concurrency_cancellation`, `effect_reservations` |
| PERF08 | `diagnostics_1000`, `diagnostics_10000` |
| PERF09 | `recovery` |
| PERF10 | `overlay_lifetimes` |

The last two PERF06 names come from `stratbox.functional-core-format-performance/1`. The other twenty come from `stratbox.functional-core-performance/1`. For each side reconcile the capture keys with the comparison rows. Check for extra, missing and repeated names. Both statuses must be `measured`. A partner missing on one side appears in the findings. Removing both ZIP cases on both sides still leaves PERF06 represented. The family check can also survive loss of both 10,000-item observations.

If the question includes preparation or discovery, check that population separately. The `stratbox.wave-i-closure-benchmark/1` report has 28 case keys, including identity, catalogue, preparation, verification, page, preflight, diagnostic and lifetime checks. A valid closure report can have unsupported cases. The `stratbox.fundamental-contracts-benchmark/1` report uses a different `results` list for a direct command, chain and 1,000-item map. It times three preparation paths and repeated verification of the final plan. Neither preparing a map nor viewing its first page establishes completion of the items.

## 4. Which number belongs to which attempt?

Read each side of the case. Compare effective settings, workloads and environment. The comparison checks executable, Python runtime, platform and machine among populated environment records. Inspect omissions, dependency differences and changed limits yourself.

- Count `samples_seconds`, compare with `sample_count` and recalculate the median. Ordinary cases default to one warmup, five timed calls and a separate allocation call. With times of 4, 6, 9, 10 and 20 seconds in that order, the median is 9. The attached `observation` comes from the call lasting 20. The traced peak comes from yet another call.
- For `PERF02_map_10000` the default is one timed execution without warmup or traced allocation. Use its own count. Two absent peaks can appear as `not_measured`. Process peak memory can reflect earlier cases. A smaller map supplies no missing peak for the larger one.
- Check `measurement_exception` for fewer than five samples. Inspect `unexplained_regressions` and the reason and evidence for each disposition. The default trigger is an increase **above** 15 percent relative to a positive baseline. From 20 to 23 reaches the threshold. From 20 to 24 exceeds it. A reviewed increase remains an increase.
- Inspect what actually happened. PERF05 can time a refusal. In PERF04 look for one physical call, four logical results and the correct source assignments for decoding. A request to join does not establish a shared invocation. In PERF07 check the pending effect separately from the next confirmed effect.

Check whether Python assertions were enabled in the original run. Disabling them can skip an actual wait or cancellation and can leave `restored_confirmed` true without the receipt check. If the run record cannot settle the mode, require direct evidence for the affected action before claiming it occurred.

## 5. Are the ZIP files identical?

For the format cases check the ordered members `source.dbf`, `table.csv` and `preservation.json`. Compare the observed member sizes and digests. If you have the files, inspect them directly. The fixture exports all 1,000 physical records, including 59 marked as deleted. The one-based deleted positions start at 1 and end at 987 in steps of 17. Verify leading zeroes in the codes, three fractional digits in the values and the preservation record against the actual CSV.

Check the four conversions and four packing calls per invocation. Compare `archive_sha256` separately across the selected observations. The automatic comparison checks member information but omits this archive field. Two archives can hold identical members in order and differ in a ZIP comment. The attached observation alone cannot establish the bytes of every repetition.

## 6. What can another reader rely on?

Report the two exact versions, selected requests, missing cases, original outcomes, limits of inspection and the strongest supported comparison. For example, “Both reports show the same CSV digest for the four-worker case. Neither includes the packaging run. ZIP equality remains open.” Keep a legitimate narrow result even if the whole claim fails. Use [the intended rules for measured comparisons](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#5-which-requests-got-faster) before claiming that most users would wait less.

For analytical, execution and lifecycle reports [identify the measured interval](08-Current-timing-reports.md#1-which-clock-was-running). For a state matrix [check whether the two sides can be compared](08-Current-timing-reports.md#5-is-a-state-ratio-available).
