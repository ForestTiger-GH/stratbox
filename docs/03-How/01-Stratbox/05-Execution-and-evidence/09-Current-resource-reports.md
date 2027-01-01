# Reading a Stratbox resource report

**A reported peak of zero can mean that the sampling loop never ran.** Check when the counter was read and what it counted before using it to size a job or compare two runs.

This guide covers five report writers in Stratbox 26.1229.1437 at `9340d34e`. Use existing reports and permitted evidence about the run. The figures below illustrate checks and expected counts. They are no estimate of production throughput, capacity or recovery time.

## Contents

1. Check the workbook and short-command samples.
2. Identify the owner of a memory peak.
3. Read the staged ZIP report.
4. Distinguish an accepted output from a failed index update.
5. Reconstruct the maintenance cycle.
6. Read the recovery times and final positions.

## 1. Was the same workbook measured?

In the ownership report for `operation.series.extract_workbook`, identify the workbook independently. The built-in debt example has six sheets. Each has two labels, 26 headings, 96 row names and 96 × 26 values. That gives 15,720 populated cells and 14,976 expected observations. The zero stored as text is still an observation.

The report writes `physical_cells` as 15,720 even when an existing supplied workbook replaces the generated one. It obtains `dataset_rows` from the returned dataset. Equal labels, counts and file lengths cannot tell whether one cell was corrected. Preserve the exact input identity and the extraction result before comparing times.

| Field | What elapsed |
| --- | --- |
| `preparation_seconds` | Preparing the workbook request after the small independent plan was prepared. |
| `admission_seconds` | Submitting the prepared request until the caller got the handle. |
| `execution_including_admission_seconds` | From the same submission start through observation of completion. This includes admission and can include delay in the polling thread. |
| `reader_copy_seconds` | Accessing the dataset output after retrieving the result. Result retrieval itself is outside both this clock and the previous one. |

The default eight independent jobs are a **maximum**. They run one at a time during polling. After one reading, at least another second passes before the next becomes eligible. The large job can finish during a small call. An empty `independent_command_seconds` list supplies no latency observation. Pooling every short sample across runs can give more weight to slow extractions.

For a comparison, state how many large runs qualified, how many supplied any short samples and how you weighted them. Retain refusals and missing observations separately. See [the timing report](08-Current-timing-reports.md) for other clocks and comparison populations.

## 2. Whose peak is it?

The top-level `peak_observed_resident_bytes` and `peak_observed_working_bytes` are maxima from polls. A quick completion can leave both initialized to zero. A run without the statistics interface can return unavailable values. Even a real sample can miss a short allocation.

In `value_statistics` examine the coordinator's current and peak amounts separately. The snapshot follows the dataset read and precedes closure of the result. It cannot certify release after close.

| Managed state in MiB | Resident | Working | Together |
| --- | ---: | ---: | ---: |
| Result held during one operation | 8 | 1 | 9 |
| Later work after some release | 2 | 6 | 8 |

If these are the only two states, adding the two peak columns gives 14 MiB. The largest simultaneous amount is 9 MiB. Use `peak_owned_bytes` for the coordinator's combined peak. Process memory also includes other allocations.

The traversal list counts selected identity and isolation calls on datasets, workbook evidence and sets of table evidence. `polling_payload_traversal_delta` is the change in those counters across 100 status checks and associated statistics reads. A zero there leaves other types, work outside the instrumented calls and the cost of polling unmeasured.

## 3. What did the staged ZIP check prove?

In the streaming report follow the five entries in `stages`. The reader stages a generated source, removes that original, packs a stored ZIP, commits the archive, materializes a named copy and reconciles the **archive commitment**. The ZIP uses the staged source. A complete assessment concerns the commitment receipt. To settle a disputed named copy, [check the delivery itself](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#6-did-the-named-file-reach-its-destination).

| Quantity | Scope |
| --- | --- |
| `source_bytes`, `archive_bytes` | Generated content and committed ZIP size. Packaging adds structure. |
| `max_provider_read_request`, `max_provider_write_chunk` | Largest observed request and submitted chunk on the wrapped paths. The wrapper enforces one MiB per such call. |
| `provider_bytes_read`, `provider_bytes_written` | Cumulative amounts on those paths. Several passes can visit the same bytes. |
| `service_retained_ram_limit_bytes` | A 2 MiB limit configured for retained results. Staging, working space and total process memory are separate. |
| `peak_rss_delta_bytes` | Increase in the process high-water mark between readings when available. A high earlier peak can hide later allocation. |

The stage clocks stop before output access. The enclosing elapsed time includes work between calls and ends before cleanup. Source generation precedes the starting reading. For example, an earlier 200 MiB process peak and a later rise from 80 to 150 MiB yield a zero increase in the high-water mark.

## 4. Which limit did the index hit?

Start with the exact accepted result and the source index checkpoint. A small journal fact can refer to a large body and many proofs. Inspect the size of one record, the number of records and the total byte allowance separately.

In the source-state report, the default 15,000 observation rows stay fixed while source uses vary from one to 4,000. The uses form part of the dataset. Its encoded size can change. One indexed result can have thousands of links. A complete answer for one selected source gives no count of all source links.

For one new result with 50 distinct new coordinates, one link per coordinate and one current pointer per link, allow 1 + 50 + 50 + 50 = 151 records in the conservative estimate before the checkpoint reserve. Reused coordinates and existing pointers can change the eventual increase. A 4,096-byte single-record ceiling says nothing about whether all 151 will fit.

Two reports exercise different refusals.

- The source-state growth report applies a separate consumer limit of the link count plus two. A refusal should leave that index without new rows or a checkpoint. Registration at position zero can survive.
- The limit report uses a 50-record consumer for the 50-use case. For 4,000 uses it checks a later oversized journal append, then the next valid sequence. A progress line for a successful command precedes these checks. Look for the completed report and evidence that its assertions ran.

The original command can remain accepted when a separate index update fails. An index can also commit before its acknowledgement reaches the journal. [Check both positions](../07-Monitoring-and-recovery/03-Current-local-profile-recovery.md#1-can-i-reopen-the-existing-profile) before deciding whether work must be repeated.

## 5. How many times was the profile maintained?

The offline profile report uses a controlled publisher. For n cycles, the first half rounded down uses one revision. The remainder advances the revision each time. If the first response is full, repeat validators match and each intended change produces different bytes, expect one full response plus one per change. Check the recorded responses. Revision numbers alone cannot certify different bytes.

| Expected item | 9 cycles | 120 cycles |
| --- | ---: | ---: |
| Full responses | 6 | 61 |
| Unchanged responses | 3 | 59 |
| Maintenance calls and cursor checks, each | 10 | 121 |
| Calls requesting discard | 2 | 25 |
| Calls requesting pruning | 1 | 13 |

Maintenance follows each cycle. Every fifth cycle requests discard and every tenth requests pruning. A final call requests both, even immediately after the 120th. At 4,096 bytes per full body, 61 full responses contribute 249,856 body bytes. Counts of requests, affected records and bytes recovered from storage are different measures.

Each projection page has room for 32 units across retired pointers, records, source links, representations and coordinates. The exercise allows 16 pages. Finishing that projection and matching its cursors leaves other maintenance work possible. [Check receipt archiving and the journal separately](../07-Monitoring-and-recovery/03-Current-local-profile-recovery.md#what-can-remain-after-a-successful-pass).

## 6. Which state and time survived recovery?

The profile reopens once between the unchanged and changing phases. The program still has the publisher and retained representation in memory. An independent process would have to obtain its own inputs.

The `changing` duration already includes `export_and_verify`. With unchanged work of 7 seconds, changing work of 13 including 4 for export, and restoration of 5, the three nonoverlapping intervals total 25 seconds. Adding the export again gives 29. Use the reported `total` for its own interval, which includes other setup and ends before temporary directory cleanup.

Read `final_cursors` as the positions captured before export. Export can advance the index. The final state figures and the snapshot used for restoration are sampled again after export. An exact restored current view can coexist with deliberately incomplete history.

The restoration checks include the original providers, last artifact, source-state limits and writer restrictions. If an earlier issue is required, verify that issue's own surviving evidence. A restored current row cannot establish historical coverage. Directory maxima observed at different times also leave the simultaneous space requirement unresolved.
