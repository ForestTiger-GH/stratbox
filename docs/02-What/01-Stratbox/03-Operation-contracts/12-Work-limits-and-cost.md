# Work limits and cost

A request for one displayed figure may require an earlier month, a territorial mapping and a check of several alternatives. **The caller needs the cost of the authorized work, including obligations that produce no visible value.** Counts of requested figures, running workers and publisher exchanges answer different questions.

**Target definition WC-1.** Proposed Stratbox terms for resource decisions and reporting. Full accounting applies to managed work and direct requests that undertake measured service. A simple calculation on supplied values keeps the independent scope of [AR-01](01-Analytical-requests-and-result-scope.md).

## Contents

1. Decide what the allowance covers.
2. Recognize limits on simultaneous work.
3. Reconcile consumption with the request.
4. Compare costs across runs.
5. Test a claim that the same requests got faster.

## 1. What can I limit?

**WC-01 · Material costs.** Before accepting bounded work, state the units, scope, owner and period of each applicable allowance. Identify known amounts, estimates, possible growth and unknown costs. Include supporting observations, validation, retries, retained results, delivery and recovery where applicable. Distinguish a hard maximum, a planning estimate and a warning. A request imposing a hard limit that cannot be enforced must be refused or narrowed with authority.

**WC-02 · Composition of limits.** Preserve caller, shared workspace, provider and operation restrictions together. Include the cost of nested members, repeated passes and checks outside the selected return. A caller can tighten a supported limit. It cannot raise another party's ceiling. State the treatment of shared work, unsuccessful attempts, prior consumption and reservation. Two consumers cannot each claim all of a shared allowance already partly spent.

A maximum of three external attempts applies across participating layers for the same undertaking. If one visible attempt consumed two provider calls counted by that rule, only one remains. Reopening the interface cannot reset that allowance. The caller must be able to tell whether a refused request reached the provider.

## 2. Why is the next item waiting?

**WC-03 · Separate constraints.** Distinguish admitted, waiting, active and retained work. Identify the binding restriction where it affects the caller's choice. A worker count cannot establish the number of open results, permitted simultaneous transfers, available memory or safe starting rate. A finished operation can retain material until its last authorized use ends. A waiting task may have incurred preparation cost already.

**WC-04 · Size and progress.** Identify the quantity a size limit actually covers, including how compressed material, contained items, temporary copies and unknown sizes are treated. An estimate of zero for an uninspected container cannot certify zero consumption. A hard bound excludes an indivisible larger item. A scheduling target may allow an identified exception only on stated terms within every hard limit. Explain an impossible item, an exhausted allowance and a temporary wait separately.

Under a hard 128 MiB limit on simultaneous input bodies, a 70 MiB item and a 60 MiB item cannot fit together. A 70 MiB and a 58 MiB item can fit exactly before other charges. A single 150 MiB item cannot enter under that limit. A different offer with a 128 MiB grouping preference and a larger hard allowance can legitimately give a different answer. Permitting another item to pass the waiting one also depends on the [order requested](08-Combining-analytical-goals.md).

## 3. What did this request consume?

**WC-05 · Work account.** For a measured request identify the agreed members, work discovered, completed obligations, actual attempts, shared or reused contributions, skipped work and remaining uncertainty. Preserve the correspondence from a logical result to the work serving it. Show the unit and denominator of progress. A closed list of top-level tasks may still have an unknown amount of dependent work. Do not convert an interrupted expansion into a complete total.

**WC-06 · Physical use.** Distinguish requests for access, actual exchanges, responses, transferred amounts, internal repeats and local reuse where material. Distinguish simultaneous occupancy, cumulative consumption and lifetime peaks with their observation scope. Missing, invalid, withheld or unsupported measurements must stay distinguishable from measured zero where permitted. One earlier denial can explain several failures with zero new calls under [RE-06](../04-Data-identity-and-reuse/14-Sharing-and-reusing-analytical-work.md).

## 4. Did the second run save work?

**WC-07 · Time basis.** Give the start, end and basis for a reported duration. Distinguish elapsed time, accumulated effort, waiting, publication and the recipient's time to usable results. If two handlers work from second 0 to 4 and 1 to 5, they contribute eight handler-seconds within five elapsed seconds. An overlapping check from 2 to 3 cannot simply add a second to elapsed time. A delivery confirmed at 7 may still matter to the recipient.

**WC-08 · Comparable evidence.** Qualify a saving by the service, evidence, coverage, rights, environment, starting state and observation scope compared. Distinguish avoided work, work paid by a prior request, another user's continued work and work left out. A prompt exit after failing the first check cannot count as a faster complete calculation. A recovered product may lack its original timing. Mark the missing comparison and preserve the usable [result and recovery evidence](13-Partial-results-and-withdrawal.md).

## 5. Which requests got faster?

**WC-09 · Evidence of the measured action.** For a measured claim, identify the requested action, effective settings, starting condition, event that qualifies the result and evidence that the action occurred. Separate the cost and effects of observation where they matter. If checking an old table brought it from five applied changes to seven, the final seven establish its state after the check. Report readiness before opening only on evidence about that earlier state. For a claim of safe repetition, an unchanged table alone leaves open whether the repeat ran. Preserve that uncertainty. Inspection remains subject to [RV-02](10-Review-before-authorizing-work.md#1-what-does-review-itself-authorize).

**WC-10 · Comparison population.** A reader of a comparative claim can identify the eligible requests, actual members on each side, omitted cases, unit, statistic and denominator. Distinguish original requests from their attempts, setup, warmup and repeated measurements. Preserve the correspondence needed for a claim about the same requests. Where access or evidence prevents pairing, limit the claim to what the permitted information establishes. A comparison grants no right to reveal another reader's request.

Suppose each of three readers requests one extract. The extracts take 10, 20 and 30 seconds with A. For the same extracts in that order B takes 11, 21 and 5. The median falls from 20 to 11, yet two readers wait longer. If only the sorted columns survive, the order 5, 11 and 21 for B also fits the evidence. All three readers would then wait less. With only these two distributions, report the change in medians and leave the majority claim open.

**WC-11 · Missing completion times.** For a deadline claim, give the event, applicable clock, treatment of equality and original population. Separate verified completion by the deadline, established noncompletion by then and unresolved cases. Preserve the reason for a refusal, interruption or missing observation where disclosure permits. A repeat can add effort while the original request keeps its start. State any restriction to successful cases. Where the requested comparison remains unsettled, give the supported bounds or explain why even those cannot be disclosed.

For five requests with a deadline inclusive of second 12, two results arrive by then. Two others are known to be pending at that instant. The last observation for the fifth showed it pending at second 8. Without further evidence, between two and three met the deadline. The [last contact under PG-07](../../04-Desktop/03-Result-and-draft-visibility/04-Work-in-progress-and-remaining-time.md#4-what-ended) cannot settle the fifth. A promise that a shared service can meet the next deadline still requires [CA-05](../../03-Engine/03-Case-and-job-outcomes/08-Shared-capacity-and-progress.md#3-can-the-promise-be-met).
