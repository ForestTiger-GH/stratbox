# Counting independent trials

Two clients receive two answers to one question. The host may have performed one calculation. Three recorded calculations may still supply only one usable check. **Count the trials that meet the requested conditions together.**

**Target definition BJ-1.** Proposed Engine obligations when accepting, following and recovering [an independent calculation](../../01-Stratbox/03-Operation-contracts/38-Requesting-an-independent-calculation.md). These apply within one installation and across connected clients.

## Contents

1. What did the host accept?
2. Which trials count together?
3. What happened during execution?
4. Which duties survive a restart?

## 1. What did the host accept?

**BJ-01 · Intention.** Distinguish an inquiry about an existing trial, [another transmission](03-Acceptance-and-repeat-submissions.md) of its order and an order for a distinct trial with identical arguments. Preserve the earlier subject, intended number of evaluations, separation conditions and allowed common work. Never count renewed delivery of an answer as renewed evaluation.

**BJ-02 · Scope.** Identify the steps requiring separate work, evidence of separation, minimum coverage per trial and any required comparison between completed trials. If distinct capacity or [service conditions](../../06-Plugins/02-Compatibility-and-permissions/11-Independent-evaluation-across-providers.md) cannot be established, state the affected undertaking and any supportable narrower alternative.

## 2. Which trials count together?

**BJ-03 · Joint test.** Suppose the order requires two completed estimates using different evaluators and independently prepared controls. Each trial uses the same fixed input. E and F qualify as separate evaluators. X and Y qualify as separate controls. Reuse of either within a pair disqualifies the pair.

| Trial | Evaluator | Control |
| --- | --- | --- |
| First | E | X |
| Second | F | X |
| Third | E | Y |

**BJ-04 · Reference.** The second and third form a qualifying pair. Neither qualifies against the first. If the order requires an independent check of the first specifically, it remains open. A trial using F and Y could qualify. Show which trials support which claim. Separate counts of two evaluators and two controls cannot decide either order alone.

## 3. What happened during execution?

**BJ-05 · Account.** Associate each trial with the [jobs and attempts](05-Queued-work-runs-and-attempts.md) that actually supplied it, completed steps, dependencies used and gaps. If a replacement silently returns an earlier estimate, preserve any separately established control result. Exclude the reused estimate from a fresh evaluation count.

**BJ-06 · Adverse outcome.** Distinguish an eligible calculation with a disagreeing answer, an ineligible comparison, an interruption and an unknown outcome. Keep failed and abandoned attempts within the applicable evidence and [cost account](08-Shared-capacity-and-progress.md). Reporting only agreeing pairs can conceal the very defect the order sought.

## 4. Which duties survive a restart?

**BJ-07 · Reconciliation.** On [return](../04-Continuity-and-retention/04-Interruption-and-restored-history.md) recover what actually ran, whether a trial remains capable of finishing and which constraints a continuation must satisfy. A second attempt can finish the first trial. A lost reply leaves the corresponding trial uncertain until reconciled.

**BJ-08 · Effects.** Keep earlier publication, notification and transfer obligations with their original orders. A new trial confers no renewal of those effects. A completed comparison can coexist with an unresolved earlier delivery. Preserve separate [outcomes](10-Completion-partial-results-and-effects.md) for the calculation, check and authorized return.
