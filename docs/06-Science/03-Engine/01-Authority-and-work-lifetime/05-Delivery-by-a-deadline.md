# Delivery by a deadline

**Eight jobs ended during an hour in which six orders arrived. Only three of the six deliveries were confirmed by the deadline.** A later receipt can establish that a fourth delivery was timely. It cannot give the person who made the earlier report information they lacked at the time.

Consider a report on accepted work. A job ends when the party responsible for it records a final outcome. Delivery occurs when the intended destination accepts the required edition. The examples below compare ways of measuring these events under stated assumptions. They establish no service target.

## Contents

1. Reconcile the queue before calculating a percentage.
2. Follow the six new orders through the deadline.
3. Test the conclusion after a late receipt.
4. Recover what two totals can establish without individual matches.
5. Choose the evidence for a report or a correction.

## 1. Which jobs belong in the denominator?

Use one reliable clock. Count events after 09:00 through 10:00 inclusive. Four jobs were already open at 09:00. They all end during the hour. Six new orders A through F are accepted during the hour. Each gives rise to one job and one distinct obligation to deliver a particular edition to a specified destination by 10:00 inclusive. Four of those new jobs end during the hour. There is no other work.

| Inventory of jobs | Count |
| --- | ---: |
| Open at 09:00 | 4 |
| Admitted during the hour | 6 |
| Ended during the hour | 8 |
| Open at 10:00 | 2 |

The queue shrank by two. The ratio of endings to admissions is 8/6, or 133⅓%. That is possible because some of the work was already waiting. To ask how many **new orders** reached a final job decision, keep those same six orders in both parts of the calculation. The answer is 4/6.

For the delivery question keep all six orders, including any subsequently cancelled. This answers a question about the original intake. We will also examine a different rule.

## 2. What was known at 10:00?

Assume the job decisions are known. Each positive receipt identifies the order, intended edition, destination and acceptance time. The reporter can use these receipts. An acknowledgement of dispatch alone would be insufficient.

| Order | Job at 10:00 | Evidence available to the reporter by 10:00 |
| --- | --- | --- |
| A | Ended successfully | The destination confirms timely acceptance. |
| B | Ended successfully | The destination confirms timely acceptance. |
| C | Ended with the delivery unresolved | Contact was lost after dispatch. |
| D | Final checks still open | The destination confirms timely acceptance. |
| E | Ended cancelled | A complete history at the destination rules out acceptance through 10:00. |
| F | Still open | The destination's answer remains unknown. |

The four ended jobs are A, B, C and E. The three confirmed timely deliveries are A, B and D. Only A and B have both properties at the deadline. A final decision can leave a delivery unresolved, and a delivery can be confirmed while other checks remain open.

The lower bound on timely deliveries is three. The upper bound is five because E is excluded by a separate check at the destination. If C and F could each have arrived on time or failed to do so in any combination, both bounds are attainable. Neither, one or both could have arrived. This leaves an assertion of **at least four timely deliveries** unsettled. The two ways of getting exactly four give no probability for that outcome.

Cancellation alone would leave E's earlier dispatch in doubt. Remove the negative evidence and allow all three unresolved deliveries to have occurred. The upper bound rises to six. Instead keep the negative evidence and remove E from the population by an explicit cancellation rule. The original range of three to five deliveries now represents between 3/5 and 5/5 of the remaining orders. Changing the population changes the reported fraction even though nothing else happened.

## 3. A receipt arrives at 10:15

The destination supplies a reliable receipt for C at 10:15. It identifies the original delivery and records acceptance at 09:59. No new evidence arrives for F.

| Statement about the six orders | At 10:00 | Reassessment at 10:15 |
| --- | --- | --- |
| At least four were accepted by their destinations by 10:00. | Unresolved | Established |
| The reporter had proof of at least four timely acceptances by 10:00. | False | Still false |
| All timely acceptances are now identified. | Unresolved | Still unresolved |

The range for actual timely deliveries is now four to five. A second copy of A's receipt would leave it unchanged. A statement that C was present at 10:15, without an acceptance time or equivalent evidence, would still fit a late arrival. A report that keeps only the latest classification for C can lose the basis of the earlier judgment.

Now vary one premise. Suppose C and F needed the same remaining dispatch slot before 10:00, each would need the entire slot and there was no other route. At most one could have arrived on time. If either could have succeeded and neither was guaranteed to succeed, the initial range was three to four. Once C is proved timely the count is exactly four. F could still arrive later. The stronger bound comes from the shared constraint. It would fail if both orders could travel in one batch.

## 4. Two totals without the individual matches

Suppose a second reader knows only that among the same six orders four jobs had ended and three timely deliveries were confirmed by 10:00. Set aside the outcome labels, the individual matches and the negative evidence. Can the reader say that at least one of the ended jobs also had a confirmed timely delivery?

Yes. Only two jobs remain open, so at least one of the three confirmations belongs to an ended job. All three could belong to ended jobs. To see the remaining ambiguity, fix the identities of the four ended jobs and select three distinct orders to have confirmations.

| Ended jobs with confirmation | Choices among four ended | Choices among two open | Possible sets |
| ---: | ---: | ---: | ---: |
| 1 | 4 | 1 | 4 |
| 2 | 6 | 2 | 12 |
| 3 | 4 | 1 | 4 |

For the middle row choose two of the four ended jobs and either open job. The 20 choices overall are precisely the ways to select three of six. Restore just the fact that E is one of the four ended jobs and cannot have a timely confirmation. Only three ended jobs are eligible. The last column becomes 3, 6 and 1. The actual associations in the first report establish an overlap of two.

The lower bound of one depends on a common population. Suppose a report of endings covers A through F and names A, B, C and E. A separate report of confirmations covers B through G and names D, F and G. Both reports cover six orders. The two positive lists have **no order in common**. Matching totals or a common time of saving cannot repair this mismatch.

## 5. Evidence for an amended report

Select the obligation first. A recipient who needs three files may require all three before a delivery counts. A report on individual files can legitimately count two accepted files while that whole order remains unfulfilled. Counting attempts instead gives more weight to orders that were retried. Counting only closed cases can hide all the cases with slow or disputed replies.

For a reproducible statement, identify the included orders, the event and time rule, the evidence available at the reporting cutoff and the remaining uncertainties. Distinguish the time a delivery occurred from the time the reporter could establish it. Preserve the earlier result when a later finding changes the retrospective assessment.

A bound can settle a threshold without identifying everyone. Correcting a particular delivery requires the matching evidence and authority to act. Retaining individual records costs space and can reveal more than a reader of the aggregate is permitted to see. A complete answer for one purpose may legitimately leave the other open.

## Related articles

- [Acceptance and the lifetime of work](01-Acceptance-and-work-lifetime.md) separates acceptance, cancellation and continued execution.
- [Transfer and notification](../02-Coordination-and-failure-models/02-Transfer-and-notification.md) distinguishes two effects of one order.
- [Interrupted saves of local history](../../04-Desktop/02-Feedback-and-error-recovery/06-Interrupted-saves-of-local-history.md) explains how two collections can come from different saves.
- [Decision times and clock uncertainty](../../05-Mobile/02-Constrained-participation/06-Decision-times-and-clock-uncertainty.md) considers what changes when there is no single reliable clock.
