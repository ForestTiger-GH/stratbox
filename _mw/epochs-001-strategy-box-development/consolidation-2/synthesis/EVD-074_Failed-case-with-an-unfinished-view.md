# Can a failed case still show a running step after restart?

Work 06 under DEC-249 at 9dcd8868ff2b61996dc11059ee99442a09ecfc82. For the reader of Desktop Current How 04/01 §§3–5 use the W and V paths in coverage/SRC-267. Numbers below are rows followed by lines. All decisive runtime paths are the same at the guide cut and V. Synthesis/EVD-073 separates the two registry generations. This study follows one selected analytical task after a successful local submission. Assume ordinary signal delivery, successful history writes and reload of those records unless varied below. This is a conditional source trace and a calculation on invented records. The frequency and causes of such exceptions in an installation are unknown.

## 1. Three ways out

1. A case is created before the worker at 5.65–76. The worker copies it at 21.35–42. At 4.140–187 the case and step enter running, a stage is set and both start events may precede an analytical refusal. After preflight succeeds and a submission returns, 4.88–118 assigns a starting view and emits an update. The reference from 67.233–251 and 69.32–42 distinguishes workspace, kind, action, run and scope. No final result follows from receiving that reference.
2. On the ordinary poll, a completed handle can itself raise. The handler at 67.302–336 converts that exception to a finished view with failed outcome and caches it. The runner at 4.119–122,188–194,221–267 can then mark the step and case failed under the default policy, set finish times, clear the stage and emit terminal events. This is the existing failed-with-finished-view case in the guide.
3. Now place an exception **outside** that conversion, after the starting view and before the next view is assigned. For example, on an unfinished poll 67.257–276 asks for a progress projection. If it raises, the earlier catch at 4.92–101 does not surround 110–118. Alternatively, a rejected result projection at 67.284–297,324–326 occurs in the success arm after the handle read. This requires a mismatch, which is not established for a correctly paired implementation. The outer worker at 21.47–69 logs an escaping exception, assigns failed and a message, then emits its final case. On this path it does not finalize the step, set finish times, clear the stage, replace the observed execution or create runner terminal events. This is the distinction behind the historical observation at coverage/SRC-266 lines 223–241. The new execution view and its recovery consequences require their own evidence.

The coordinator at 5.94–126,140–150 stores the final case and clears its active case. Worker and thread disposal are separate. At 47.65–73,214–220,242–256,298–313 a reference change and a delivered finish can each trigger a history save. A progress notification alone is routed to display. History 6.56–69 stores the case first. Case 23.138–184 and execution 69.63–84,100–110 can retain failed, a running step, the stage, message and the last starting view together. Compare two cuts of this same attempt. An interruption before the final save can leave the earlier running snapshot eligible for lookup. A successful save of the failure can remove that eligibility. Do not edit the status to choose an earlier cut.

## 2. Why the two displays differ

For the intact later record, 51.79–109 and 61.156–174 supply the worker message to the chat summary and retain the stage as a separate line. At 62.100–118 and 89.101–119 the panel header prefers the nonempty stage over the message. There is no elapsed case duration when the finish time is absent at 23.129–136. The failed heading, running step and starting summary can all be faithful to that record. The summary and run ID remain available through 79.8–24,99–104,143–161,200–202 and 89.141–172. The progress bar and cancellation button require a running **case** as well as an unfinished, uninterrupted view. A running **step** cannot restore the control. Nor can it tell whether the calculation is still active.

At 47.332–352 normal close can call 67.394–409, which can request cancellation and collect remaining handles. Its result cache, subsequent history save and any errors there are distinct. There is no write of a newly collected result back into this failed case by that close routine. No guarantee that the window closes successfully follows.

## 3. The next-launch test

At 3.127–145 a new client depends on workspace availability. At 6.78–104 the admission predicate for reconciliation is queued or running case **or** interrupted execution phase. The actual call further requires an execution, a client and a workspace. Compare the same step across these records.

| Saved case | Saved view | Result with client and workspace |
| --- | --- | --- |
| running | starting | Lookup attempted. An exact finished view can settle the case. |
| failed | starting | Skipped. The run reference can remain visible. |
| failed | finished | Skipped. There can be a recorded execution outcome in this row. |
| failed | interrupted | Lookup attempted whatever the step says. |
| warning | none | Skipped even with an interrupted step. |

When eligible, a matching finished view can repair a running or interrupted step, merge references and retain qualifications from other steps at 6.105–120. A missing candidate or handled failure changes the case to warning. An unfinished view becomes interrupted. A finished view is left finished and an absent one stays absent. These last two outcomes alone cannot induce a later retry after the warning is saved. The assertion at 92.183–239 covers wrong workspace, interruption and recovery at the original workspace. It does not test the failed starting pair.

Cross the seven decoded case states in 23.160–162 with absent, starting, running, finished and interrupted views, a running or interrupted step, and the joint availability or absence of client and workspace. Assume a well-formed reference in each present view. Of 140 combinations, 40 enter by case and 20 more by interrupted phase. Of these 60, eight have no view. Half the remaining 52 reach the lookup. A selected panel would show the cancellation control in only eight of the original records before reconciliation, independently of whether it is enabled. Of twenty failed records, four enter and two call. Even with the client, workspace, a present view and a running step, 15 of 28 skip lookup. These are predicate tests on stored records. They do not assert that every combination is generated by ordinary interaction.

## 4. Reader consequence

Keep the existing finished-failure row. Add the separate failed-with-unfinished-view inquiry, including the message hidden by the stage, the absence of a local stop control, and the difference between startup and an authorized operator lookup by exact run. Preserve uncertainty over effects before another submission. No new recovery interface or permission is inferred. Reopen for changed exception conversion, stage selection, event delivery, history save, lookup, client closure or visibility. Forward to 10 and 04.
