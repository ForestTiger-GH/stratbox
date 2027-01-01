# Why did the SDK stop reporting progress?

**Check the action handle first.** A command can finish while its first progress update is still waiting for a callback to return. A different command can be waiting for resources even with a worker idle. If you need the history, the suggested replay position can skip the earliest failure.

This guide describes the local Python SDK in Stratbox `26.1229.1437` at revision `cbedd6de`. It follows the implementation of an open `StrategyBox` with its standard in-memory store. The schedules and numbers below are worked examples. They establish possible explanations for a quiet display. They give no estimate of the delay on your machine.

## Contents

1. Check whether the original action finished.
2. Locate a missing update in the three sets of counters.
3. See how two different failures give the same replay hint.
4. Read a bounded part of the journal without repeating the action.
5. Check what the workers are doing.
6. Explain a waiting ticket when a worker is free.

## 1. Did the action finish?

Keep the original `box` and the `handle` returned by `box.submit`. Read the state before closing the session. These inquiries do not submit another action.

```python
state = handle.snapshot()
session = box.session
status = session.observer_status()
counts = session.statistics()
```

Check `state["run_id"]` against the request you are investigating. Inspect `state["tasks"]` for the stage of each task. `state["done"]` describes the run phase. When `handle.done()` is true, use `handle.result()` to obtain the result or examine the exception it reports. A finished action can have failed. Check the result's `outcome`, `diagnostics` and `diagnostics_omitted_count`. Inspect the required outputs before releasing the result. A closed result can retain metadata after its values have been released.

If the snapshot shows an unfinished action, inspect `handle.progress(group_by=None)` and the waiting tickets in §6. A caller willing to wait briefly can use `handle.result(timeout=1)` for a one-second wait. If the wait expires, the action can continue. A deadline set at submission and an explicit cancellation request are separate controls.

The handle describes one run. The counters and observer describe the service, which can accept other runs. Each call above reads at its own time. Take another reading if a task changed in between. A fresh box with a new memory store cannot reconstruct this stream after the old session closes.

### Why did a sixty-second wait produce no JSON?

In `action_session.py` the two progress options take different paths. With `--progress`, the live display and final result share one wait allowance after submission. If display takes 58 seconds, at most about two seconds remain for the result. With `--progress-json`, the example waits for the result first. Only then does it print one bounded `progress_view`. A timeout can leave the console empty while the action continues. Normal exit from the box context can still wait for work to finish.

Read the run ID, `same_state_revision` and the continuation offsets in the view. Components may reflect separate instants. Even a final view supplies no dataset. The example sends one required series request. For several issues [match each returned dataset to its requested position](02-Current-source-cascade-results.md). A direct `source_route.py` call instead prints diagnostics and, on success, the series, issue, row count and value identity. These summaries do not deliver files.

### When only the run ID remains

If you still have the original open session, try `state = session.status(run_id)` with the known ID. It returns the same kind of snapshot. While the run is available, `session.workload_snapshot(run_id).phase` can show `finishing` even after all commands have settled. From outside the callback, use `session.result(run_id, timeout=1)` for a bounded wait. Inspect the returned result as above.

There are two timing traps. A `run.admitted` fact can become visible just before the run appears in the session lookup. A `run.finished` fact can become visible before the result is ready. The time between these steps has no stated bound here.

A missing key can raise `KeyError`. Check the session and ID and, if admission was still in progress, check again after submission returns. Releasing a result also removes the entry. A handle kept by the original caller can still supply its snapshot. A successful lookup at one instant gives no guarantee that the next lookup will succeed. With only the ID, go to §4 and use that ID directly in the run filter if the history is retained. A missing key alone cannot tell you whether the command ran.

## 2. Which update went missing?

When a caller supplies `observer=callback` to a plain `StrategyBox`, the service offers journal facts to a queue. One separate thread calls `callback(fact)`. If `status` is `None`, this service has no such dispatcher. The action and journal can still be available.

| Field | What happened | What to check next |
| --- | --- | --- |
| `counts["journal"]["published"]` | The publisher counted a confirmed fact before offering it for observation | Look for its run and sequence in the journal |
| `counts["journal"]["failed"]` | The publisher recorded a publication failure | Check the run's diagnostics and what was actually recorded |
| `counts["journal"]["observation_failed"]` | An exception escaped the offer to the queue | Check the journal even if the observer has no record of that offer |
| `status.dropped` | An offer was refused or a waiting fact was detached on close | Check count and byte limits, closure and retained details |
| `status.failed` | A callback raised an exception caught by the dispatcher | Check what the callback may already have changed |
| `status.delivered` | The callback returned normally, even if it returned `False` | Seek a separate receipt if another party had to accept something |

An ordinary queue refusal returns `False` to the publisher. A callback can fail later on its own thread. Both can occur with `observation_failed` equal to zero. A missing callback alone cannot establish that the journal write failed.

Read the effective limits on `session.settings`. By default `observer_queue_capacity` allows 256 waiting facts. The active call is outside that count. The byte limit `observer_queue_bytes` is 4,194,304 by default and includes both `queued_bytes` and `active_bytes`. For example, with a limit of 1,000 bytes, an active charge of 700 and an empty queue, a charge of 300 fits and 301 does not. This comparison assumes space in the queue and an open dispatcher.

A slow call can keep `active` true. Later facts can accumulate in `queued` or be dropped. Closing the dispatcher drops those still waiting and permits the active call to finish separately. A status with both `closed` and `active` true is possible. Check history while you still have access to the open store.

## 3. Can the replay hint skip a failure?

Yes. `first_missed` records the first miss the dispatcher **noticed**. A lower sequence can fail later. For each stream, `replay_after` looks at that first miss, the active coordinate and the stream positions still visible in `diagnostics`. It takes the smallest available sequence and subtracts one. The result is a tuple of pairs of stream ID and exclusive starting position. A callback that is still active might succeed. The calculation does not scan the waiting queue or start a replay.

Consider four facts on stream S, offered in sequence. Allow one waiting fact, enough bytes for it and the active fact, and just one diagnostic entry. Each exception here is a fresh ordinary error with a single cause entry followed by the entry for the failed callback.

1. The callback for 1 is busy. Fact 2 waits. Fact 3 is dropped. The first recorded miss is 3. With 1 still active, the hint for S is 0.
2. Let the callbacks for 1 and 2 finish. One raises an exception, the other returns normally.
3. Offer 4. Its callback raises an exception. Take a new reading after the callback exits and before another offer.

| History | Returned normally | Raised | Dropped | Earliest position without a normal return |
| --- | --- | --- | --- | --- |
| A | 2 | 1 and 4 | 3 | 1 |
| B | 1 | 2 and 4 | 3 | 2 |

Both readings give one delivery, two failures and one drop. Five diagnostic entries were produced, one for the drop and two per exception. Only the occurrence at 4 remains. The first miss is still 3. With nothing active the hint is now **after 2**. A read starting there yields 3 and 4, missing the earlier failure in either history.

The default `observer_diagnostic_capacity` is 256 entries. A longer history can displace earlier details even at that setting. Check `history_truncated` and `diagnostics_omitted_count`. The latter counts discarded diagnostic entries. Several entries can describe one incident. An empty hint is also inconclusive if an offer raised before the dispatcher could record it.

## 4. How far back should I read?

Use a position through which you can independently account for **every** required earlier fact on the same stream for the same purpose. If only positions 1 and 3 are confirmed, the continuous prefix ends at 1. In §3, without separate confirmations, start after 0 if all four facts are retained. The position of a different consumer or the greatest sequence seen by a display is insufficient.

Read only the history you are authorized to inspect. Use `journal = session.journal` and `cut = journal.checkpoint()`. Check `cut.stream_id` against the original stream. Record `cut.tail` as the last position in this inquiry. A position `p` is usable only if `cut.retained_after <= p <= cut.tail`. The floor `retained_after` marks the end of the unavailable prefix. If it has passed your evidence, identify the gap. For example, a confirmed prefix through 2 and a floor of 5 leave 3 through 5 unresolved. A separate inspection after 5 can still describe the suffix. Stop on a changed stream or a position beyond its tail.

### Reading one page

For a complete stream inspection, take the following step only while `p < cut.tail`. Here `p` is the last position inspected, initially the end of the verified prefix or zero for a full read from the beginning. An empty interval needs no page.

```python
page = journal.read_page(
    after=p,
    limit=100,
    scan_limit=min(1000, cut.tail - p),
    max_bytes=4194304,
)
```

Check the same stream, `page.after == p`, empty `page.filters`, and `page.retained_after <= p < page.scanned_through <= cut.tail`. Also check that `page.tail` still covers the target. An unfiltered page provides every position from `p + 1` through `page.scanned_through`. Inspect the facts, then use `page.scanned_through` as the next local reading position. Keep a page or time budget. Stop when you reach the original tail, even if `page.has_more` now reflects later arrivals.

### Following only one run

Add `run_id=state["run_id"]` to the page request and verify that `page.filters` contains that selection. The scan can cross facts from other runs. With a target of 4 and a scan limit of 2, the first two positions can both belong to other runs. An empty `page.facts` with `scanned_through == 2` calls for the next page after 2. That page can contain both facts you wanted. Keep this filtered reading separate from evidence about the entire stream.

The byte budget can shorten a page. If the first selected fact cannot fit, the reader can report `evidence.page_limit`. A retention change can cause `journal.cursor_expired`. On an error, a gap, no advance or a spent budget, keep the last verified position and identify what remains unread. Obtain adequate access or capacity for the same history before continuing.

Match each fact's `stream_id`, `sequence`, `run_id` and `kind` to the question. A `work.started` record precedes a further eligibility check and dispatch. A confirmed `acceptance.committed` group can be observed before the task receives its outputs. Check the actual result separately.

Reading a page does not acknowledge it. Leave registrations and acknowledgements alone during inspection. Acknowledging a filtered page can advance a consumer past facts that were absent from the selection. If a callback could have sent a message before raising, consult the receiving system's record before contemplating another send. Repeating the action cannot fill a gap in its old history.

## 5. What does an idle worker mean?

Compare `counts["resource_claims"]` with `pool = counts["parallelism"]` and the effective `session.settings.max_workers`. A plain default configuration permits up to 100 workers. The configured limit, claims held and active workers answer three different questions.

| Field | Reading |
| --- | --- |
| `resource_claims` | Units already acquired. A worker claim can precede entry into a worker and remain until completion is observed. |
| `active_workers`, `peak_workers` | Workers currently inside measured work and the highest such count for this scheduler |
| `active_resources`, `peak_resources` | Units attributed to that work. Unlisted resource names can share the label `other`. |
| `completed_work_by_phase` | Finished worker jobs by phase, including exceptional exits |
| `work_seconds_by_phase` | Sum of the measured durations of finished jobs in each phase, in seconds |

Two jobs running together for three seconds each can add six seconds in one phase. Preparation of inputs and acceptance of results can also occupy workers. To count calls to the execution backend for a specific run, read `handle.work_accounting(group_by=None)`. The observer thread is separate from the worker pool.

## 6. Why is a command still waiting?

Look up `state["waiting_tickets"]` by task ID and compare `state["tasks"]`. A command can acquire a ticket when it cannot obtain its claims. A pending command can also be waiting on inputs, dependencies or a run slot. The absence of a ticket gives no assurance that a worker is running it.

For a new producer, find the smallest ticket among pending tasks still requesting execution **across the service**. A single handle may reveal only part of that set. To explain a particular delay you also need the commands' resource requests and the limits in `session.settings`. Without those details the following is a possible cause.

For each resource the candidate needs in a positive amount, add the units already held, the candidate's request and the oldest eligible waiter's request for that resource. Omit the last term when there is no such waiter or the candidate is that waiter. A sum above capacity prevents the new start. Each producer needs one worker. The worker limit is `max_workers`. Other capacities come from `capacities` and default to one for an unlisted name.

### Two workers or three?

One command holds one worker and one of two CPU units. The oldest waiting command needs a worker and both CPU units. It cannot yet run. A younger producer needs one worker, one network unit and no CPU. The network has one unit free. Assume the runs are active, inputs are ready and there is no reuse.

| Pool limit | Worker calculation | Consequence for the younger request |
| --- | --- | --- |
| 2 | 1 held + 1 requested + 1 protected = 3 | It waits even though the second worker is idle |
| 3 | The same sum fits | Its network request also fits. It can pass the claim check. |

The protected unit affects the comparison. It is absent from acquired claims. The CPU shortage blocks the older task but enters no CPU comparison for the network-only candidate. A younger candidate asking for one CPU unit would face a sum of four against two even with the larger pool.

If the older task ceases to request execution, check which ticket is now eligible. Joining an existing call or using a completed result can avoid a new producer altogether. Input preparation and acceptance check worker availability separately. Passing one comparison gives no deadline for a start or a result.

## Related reading

- [Read one action's work counts](01-Current-work-accounting.md#2-read-one-action) to distinguish calls, joins and reuse.
- [Inspect an existing source cascade](02-Current-source-cascade-results.md#2-locate-both-outputs-of-the-original-run) to find what came back from a particular request.
