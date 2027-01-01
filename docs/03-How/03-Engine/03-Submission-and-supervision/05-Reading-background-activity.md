# Reading background activity

**Count the work the participant can follow or control independently.** A chat can have zero active tasks and an urgent unanswered question. It can also have an active listener and nothing new for the reader.

**Target Engine procedure.** Apply this to a workspace, conversation or filtered view on a connected client. It produces an account of activity under a named scope. Use the actual observation history separately to establish whether a source was covered.

## Contents

1. Decide what counts as an item.
2. Establish what is active at the cutoff.
3. Refresh a count without revealing hidden work.
4. Separate attention from execution and locate the right control.

## 1. What is the unit?

**A1 · Establish the population.** Under [BA-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#1-independently-controlled-work) choose workspace or conversation, participant, grant, cutoff, coverage and unit. Resolve authorized background items before counting. A build producing four books can be one controlled request with four stages. An independent recalculation can be another. A foreground action can make its conversation busy without contributing to the background total.

For [BA-02](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#1-independently-controlled-work) group links, attempts, repeated progress messages and status responses by the actual controlled item. A single watch can appear in several chats. Count it once in the workspace. Count two independently controlled watches separately even when one visit serves them. The sum of chat counts need not equal the workspace count.

## 2. Is an item active now?

**A2 · Qualify the observation.** For [BA-03](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#2-what-is-live) retain the last supported observation, scope, responsible party, attempt, actual time and applicable freshness limit. Apply the specified expiry boundary. Count an item only on current evidence of actual execution or a functioning listener. An enabled rule between checks, a job waiting for a worker or a request for input with no executor running adds nothing. During a requested stop continue counting a confirmed active worker while the corresponding activity persists.

For [BA-04](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#2-what-is-live) distinguish established inactivity from lost observation. Suppose there are three independently controlled items. One is a periodic rule known to be sleeping at each cutoff. The other two give the following readings.

| Change | Confirmed active | Unknown | What the reader can infer |
| --- | ---: | ---: | --- |
| Listener operating, build queued | 1 | 0 | The listener alone is active |
| Build starts, listener still observed | 2 | 0 | Two items are active |
| Evidence for the listener expires | 1 | 1 | The build is active. The listener could be |
| Build ends, listener still unobserved | 0 | 1 | No activity is confirmed. An idle workspace is unproven |

The last two rows assume a complete identified population and no other permissible states. Under those conditions the possible active totals are one or two, then zero or one. Missing population evidence can invalidate even those upper bounds. Keep the last known state with its time where permitted.

## 3. What changed since the last view?

**A3 · Reconcile the observations.** For [BA-05](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#3-which-reader-and-which-interval) apply [the visibility limits](../02-Web-access-and-sessions/03-Releasing-results-and-failure-evidence.md) before counting, ordering or drawing attention. Use one coherent revision or a qualified combination of observations. If only a page is available, label its count. A complete independently supported total can be shown at its own cutoff. Do not infer the population from a limited page. On a change of identity or scope rebuild the permitted selection.

For [BA-06](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#3-which-reader-and-which-interval) compare the actual item, observation and effective revision. Collapse a duplicate. Keep a delayed earlier observation as history and identify corrections against the displaced statement. If revisions conflict, [refresh from the authority](../04-Outcome-recovery/01-Recovering-an-unanswered-submission.md). An active total of two before and after a gap is compatible with replacing both active items. It cannot certify uninterrupted work. A frozen client cannot refresh the count by changing the displayed clock.

## 4. What needs attention?

**A4 · Offer the relevant inquiry.** Under [BA-07](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#4-what-needs-attention) distinguish a question awaiting an answer, a blocked obligation, a failure, a newly available result and unread content. A muted alert can leave [a question](03-Resolving-an-open-input.md) open. Reading the alert cannot end execution or prove that the result was used.

For [BA-08](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#4-what-needs-attention) let the participant locate the controlling request, evidence and next authorized action. A positive activity signal requires at least one confirmed active item in scope. Show uncertainty separately where relevant, including when none is confirmed. If only a count is known, withhold any control that would guess the subject. Require the [actual withdrawal scope](04-Withdrawing-work-and-settling-results.md) before asking for a stop. A completed check still needs evidence of the interval and releases examined.

**Design limits.** Counting unit, scope, freshness, protected membership and authority to act are FIXED. The host maintainer has a BOUNDED_OPEN choice of recomputing from a complete authorized view or applying verified updates with the same basis. Test linked watches, a hidden item, an expired observation alongside a live one and an old result after reconnection. Stop a dependent count when its basis is lost and preserve only a qualified last observation.
