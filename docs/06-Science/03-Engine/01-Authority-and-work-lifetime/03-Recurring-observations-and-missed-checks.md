# Recurring observations and missed checks

A check of a release can finish while the duty to check again remains in force. Conversely a user can disable future checks while an earlier accepted operation still needs an answer. **An occasion that was due, an attempt to observe and an accepted edition are different events.** Their counts can disagree even in a failure-free history.

The host in this discussion is the authority that can accept and account for work. Its lifetime and responsibility are independent of any particular interface or operating system. The examples distinguish possible promises and their consequences. They assume no particular scheduler.

## Contents

1. Identify the occasion whose outcome matters.
2. Count obligations across clock and rule changes.
3. Account for a week of missed checks.
4. Derive which histories share the same displayed day.
5. Compare the evidence needed for different promises.

## 1. Which responsibility survives?

One analyst requests a view of the latest issue. Another requests a check at every close for a month. A third asks to be told of each correction. A single visit can give all three the same document today. Tomorrow the first request can be complete, the second may be due again and the third may still need a delivery from yesterday.

For a recurring obligation, first identify who accepted the rule, when it applies and which source, selection and time basis it covers. Then distinguish the individual occasions, the work admitted for them and the effects actually observed. A rule effective only during an active session can end at disconnect. A separately accepted watch can continue while all clients are absent. A saved local choice alone establishes neither contract.

An accepted attempt can be awaiting resources, running or of uncertain outcome after contact loss. Withdrawing authority for future occasions need not answer what happened to that attempt. If the authority also withdraws outstanding work, there remains a question about effects already produced and a separate need to establish when withdrawal took effect.

## 2. One label, two instants

A daily appointment at 08:00 local time differs from an interval of 24 elapsed hours whenever the local offset changes between appointments. A weekday can also be a holiday. An elapsed interval measured from completion moves later after a slow check than the same interval measured from the preceding scheduled time.

| Change | Collision or ambiguity | Decisive question |
| --- | --- | --- |
| A clock skips directly from 01:59 to 03:00 | A 02:30 appointment has no local instant. Moving it forward an hour puts it at 03:30 beside an existing appointment. | Are two nominal checks owed or is one observation at the resulting instant sufficient? |
| A local hour repeats | A single 02:30 label in that hour has two candidate instants. | Which occurrence counts, or are both due? |
| A rule changes before yesterday's late check is admitted | Two revisions can each name the same elapsed period. | Which revision, if either, still owns the debt for that period? |

A record unique by instant could drop a nominal duty in the first case. Uniqueness by clock label could drop a real second check in the second. Uniqueness within each revision could admit yesterday's check twice in the third. The rule for supersession decides whether two entries describe a duplicate. Keeping only the next calculated time loses the evidence needed to answer these questions.

## 3. Seven occasions without contact

Take seven daily checks, all within the age limit and none admitted. Suppose a returning host can start at most two individual catch-up runs in one pass.

- For a current view, one timely observation of the latest issue can suffice. It cannot certify what a reader would have seen on the other six dates.
- For a duty to attempt each occasion separately, at least five lack an individual new run in this pass. The cap leaves their order and later eligibility open.
- For a duty to observe at each original instant, a late attempt can record a miss. A genuine historical archive might recover earlier content. It cannot make the late attempt timely.
- For a duty limited to live sessions, there may be no debt. A stale request for a further action may also require renewed authority even if a historical inquiry remains permitted.

Now suppose two of the seven already had accepted jobs with unknown outcomes. Only five are certainly unadmitted. Rechecking the two accepted jobs can reveal completed effects. Repeating all seven as fresh requests risks duplicating those effects. A count of available workers alone cannot decide which work may be combined, skipped or repeated.

## 4. Sixty-four histories with yesterday's date

Assume three ordered occasions. At the start the host retains the original edition O for yesterday. On each occasion exactly one of five outcomes occurs.

| Outcome | Meaning |
| --- | --- |
| N | No attempt |
| F | An attempt fails without a view |
| O | Successful view of the old edition |
| C | Successful view of its same-day correction |
| A | Successful view of a later day's edition |

Assume a fixed ordering O < C < A and retain the greatest edition seen, including the initial one. A successful view of a lower edition still counts as a successful observation. For example, C, F, O leaves C after two successful views. O and C show the same date. A withdrawal or a policy that replaces on every success would require another model.

| Retained after three occasions | Zero successes | One | Two | Three | Total |
| --- | --- | --- | --- | --- | --- |
| O | 8 | 12 | 6 | 1 | 27 |
| C | 0 | 12 | 18 | 7 | 37 |
| A | 0 | 12 | 30 | 19 | 61 |

For k successes choose k of the three positions. Fill the rest independently with N or F in 2 to the power 3 − k ways. For O only one successful sequence is allowed. For C use O and C and exclude the all-O case, giving 2^k − 1. For A choose from three successful views and exclude sequences using only O and C, giving 3^k − 2^k. Multiplying supplies the table.

Among 125 histories, 64 retain yesterday's date. Of these 37 include the correction and eight include no success. Only N, N, N has no attempt. If an attempt at every occasion is independently confirmed, the 64 reduce to 27 because each occasion can then be F, O or C. If all three also succeeded, eight histories remain. There is still a choice between seeing only the old edition and seeing a correction. The counts measure logical possibilities under these rules, without assigning probabilities.

## 5. Evidence for the promise made

A date plus a credible time and scope of successful observation can answer a freshness question about the date. Establishing the latest document also needs the edition and selection rule. If an issue changed twice between checks, even successful checks at every agreed time may miss the intermediate text. Evidence of all changes would require stronger access to history or an equivalent guarantee.

Keeping each occasion and its disposition costs more than retaining the latest successful view. It permits a distinction between an omitted check and a failed one. Counting notices is a poor substitute. An unchanged view might warrant no notice, a correction can warrant several deliveries, and a scan may prepare a notice without sending it. Each further claim requires evidence at the point where its effect becomes knowable.

## Related articles

- [Acceptance and work lifetime](01-Acceptance-and-work-lifetime.md) examines a single request after contact loss.
- [Transfer and notification](../02-Coordination-and-failure-models/02-Transfer-and-notification.md) distinguishes a retained result from a delivered message.
- [Checks with overlapping deadlines](../03-Execution-placement/09-Checks-with-overlapping-deadlines.md) counts the extra observations needed when two reviews can share just one turn.
- [Independent cancellations and release coverage](../02-Coordination-and-failure-models/10-Independent-cancellations-and-release-coverage.md) tests whether several changes can leave a release without a scheduled check.
