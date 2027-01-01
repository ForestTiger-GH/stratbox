# An interrupted conversion

The host has returned one readable table. Then it reaches its limit inside another member. **Which answer is complete and how much work may continue?**

**Target definition AV-1.** Proposed terms for an accepted conversion, including an unattended attempt. Use the existing [work limits](../../01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md) and [attempt history](05-Queued-work-runs-and-attempts.md).

## Contents

1. Which allowance applies?
2. What happens at the limit?
3. Is the early table usable?
4. Who can resume?

## 1. Which allowance applies?

**AV-01 · Account.** Identify the job, bounded quantity, included work, actor bearing the charge, period and effect of repetition. A limit on content decoded during the job differs from a limit on the download, concurrent storage or the size of the file delivered. Apply all binding restrictions, including nesting and member limits.

**AV-02 · Example.** Permit up to 12 MiB of cumulative decoded member content for one job, counting intermediate containers and repeated decoding. One MiB is 1,048,576 bytes. Two outer members yield 3 and 4 MiB. The latter is itself an archive yielding one 5 MiB table. The charge is 12 MiB even if the intermediate 4 MiB was released immediately.

## 2. What happens at the limit?

**AV-03 · Boundary.** Exactly 12 MiB meets this ceiling. A further decoded byte exceeds it. Completing the job at the boundary requires evidence of the end within every applicable limit. Unknown remaining size cannot establish completion. If the next mandatory step cannot fit, report the unmet condition before incurring forbidden work.

**AV-04 · Repetition.** Decoding the first member again would bring cumulative use to 15 MiB. A restart of this same job cannot restore the spent allowance. Reuse of an authorized, already verified copy may avoid that charge if it needs no further decoding. It still has access, time and storage conditions.

## 3. Is the early table usable?

**AV-05 · Scope.** If the order requires the sole member with a particular name, a later occurrence could invalidate the choice. Preserve the [selection evidence](../../01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md). An independently identified first occurrence can satisfy a narrower request only when its required context and completeness are established and that use is permitted.

**AV-06 · Effects.** Separate a partial inventory, verified retained table, provisional output, final placement and recipient access. Account for surviving material and any required cleanup. A limit reached after one transfer leaves that transfer in the [outcome](10-Completion-partial-results-and-effects.md) even if the collection failed.

## 4. Who can resume?

**AV-07 · Continuity.** Establish the same source edition, member identity, complete prior consumption, applicable terms and remaining authority. Lost progress evidence can preclude further work within a hard limit. An authorized change to the terms or a new order must identify its relation to the original and respect shared restrictions.

**AV-08 · Outstanding delivery.** Resolve an uncertain prior placement under [the repeated action rules](../../01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md) before issuing another copy. Show the requester what remains due, who can decide, which deadline still applies and what happened if the requester left. A later successful return cannot erase the original interruption or a missed commitment.
