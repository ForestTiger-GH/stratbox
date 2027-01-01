# Queued work, runs and attempts

A host can owe a result before a worker has started. Once it accepts the request, the user must be able to ask what work is pending and why. A recovered acceptance without any route to start or conclude the work leaves the obligation open.

**Target definition JQ-1.** Proposed Engine obligations for accepted work, including client loss, dispatch problems and additional attempts. The terms describe observable responsibilities and leave the way work is scheduled open.

## Contents

1. Distinguish a run, a job and an attempt.
2. Locate an accepted request with no worker.
3. Follow a change of executor.
4. Determine what can still progress.

## 1. What is counted

**JQ-01 · Execution scope.** A run is one invocation serving a request. A job is a unit of work taken into custody for execution. An attempt is one try at performing that work. A request can await its first run, one run can require several jobs, and a job can succeed on its first attempt or need further attempts. A reusable result can serve a new request without a new computation. Preserve the relationships whenever a difference changes cost, control or evidence.

**JQ-02 · Known progress.** Distinguish a request awaiting decision, an accepted job waiting for a place, work assigned but unconfirmed, an observed start, a wait for a participant and a known end. A prepared place or assigned name alone counts as no observed start. State the time and scope of the observation. If a start may have happened, preserve the uncertainty.

## 2. No worker yet

**JQ-03 · Outstanding dispatch.** An accepted execution must remain accountable even if the accepting participant loses its reply before a worker is notified. Preserve a means for the responsible authority to start the work, identify the unmet condition or conclude the inability to fulfill it. Returning the same acceptance to a second client cannot discharge this duty.

**JQ-04 · Waiting terms.** Identify any prerequisite, competing use, deadline, priority or resource restriction material to the wait. Tell the authorized user what can change the outcome and when a stated waiting limit has been reached. A queue position is an observation within a scope. It cannot guarantee a start time unless that is part of the actual offer.

## 3. Another attempt

**JQ-05 · Change of assignment.** Distinguish another attempt from another observation of the same attempt. Preserve the worker's scope, why a change was allowed, what the earlier attempt accomplished and whether it could still act. A missing acknowledgement can follow actual assignment. Loss of contact alone cannot justify a competing write.

**JQ-06 · Eligibility to proceed.** Before a delayed start or retry, honor the accepted fixed choices and recheck the relevant live conditions, including remaining grant, budget, prerequisites, stop status and unresolved changes. Where these fail, explain the hold, applicable narrower choice or new [input required](04-Requests-for-additional-input.md). An alternative outside the accepted terms needs a new decision.

## 4. An unresolved queue

**JQ-07 · Progress of other work.** A repeatedly failing or uncertain job must not silently prevent unrelated eligible work from receiving the [service it was promised](08-Shared-capacity-and-progress.md). Identify a genuine shared constraint and affected scope. If promised progress can no longer be supported, expose that failure while preserving outstanding duties.

**JQ-08 · Closure by evidence.** A departed worker, absent queue entry, expired client session or stopped listener cannot establish completion. Account for work performed, disposition of each job and any surviving effects under [the completion rules](10-Completion-partial-results-and-effects.md). If the worker was the sole source of evidence, its loss can leave a genuine gap.

For example, the host accepts an export and the client closes. A later inquiry finds the export waiting. The user already has an acceptance. The missing fact is whether the export can still be dispatched. Repeating the order as new work risks a second export without answering that question.
