# Counting changes from repeated reports

**Nine messages can describe five changes or seven. Even if the publisher confirms exactly five changes, a reviewer may need eight of the messages to be sure of seeing a report of each.** This example shows how the answer depends on what the publisher records and what the delivery channel preserves.

An analyst needs the current amount for a briefing. A colleague must check every correction that could have affected an earlier briefing. The same two versions of a table can give these readers very different amounts of work.

## Contents

1. Follow one figure through a correction and a return.
2. Count the changes when reports can arrive in any order.
3. Use the order of the first reports to narrow the answer.
4. Choose a set of messages that covers every change.
5. Reconsider the evidence when a change leaves no report.

## 1. Two versions, three changes

Suppose loan disbursements since the start of the year total 260 million through June. The March total is either 100 or 130 million. Both versions use the same population, calendar and units. Treat the amounts as exact and additive, with the June total valid under either version.

| Event at the publisher | Through March | Second quarter |
| --- | ---: | ---: |
| Initial publication | 100 | 160 |
| X · Raise March from 100 to 130 | 130 | 130 |
| Y · Restore March to 100 | 100 | 160 |
| X · Raise March to 130 again | 130 | 130 |

At each X the quarter **falls** by 30 million because its opening cumulative amount rises. A colleague comparing the quarter to another region's 150 million would have to reverse the ranking three times.

Assume the publisher confirms the sequence. A rule requiring one review per change calls for three reviews. Keeping one entry for each new March amount would represent only two. Keeping both the old and new amounts in each entry still gives just two different pairs. The first and last X have the same pair.

Seeing 100, 130, 100, 130 on successive visits would be weaker evidence. A delayed copy of the original file could account for the third reading. The next example gives the reviewer stronger evidence than visits alone.

## 2. Nine reports in any order

Start a fresh observation period at March 100 and finish it at March 130. The publisher can only alternate between the two states. Count every switch and ignore any publication that leaves the state unchanged. A change to 130 is X and a return to 100 is Y.

The reviewer has the entire group of reports for this period. Every change produces **one or two** delivered messages. Each message correctly states the direction of one change. There are five X messages and four Y messages. There is no identifier to say which X or Y each describes. In this section the order of delivery is unrestricted.

The changes begin and end with X. There must be one more X change than Y changes. Five X messages need at least three changes and at most five. Each candidate also works for Y.

| X changes | Y changes | All changes | Extra X copies | Extra Y copies |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 2 | 5 | 2 | 2 |
| 4 | 3 | 7 | 1 | 1 |
| 5 | 4 | 9 | 0 | 0 |

To realize any row, give each change one message. For each direction, give the indicated number of different changes a second copy. Now deliver the messages in any order requested. This shows that the three counts are attainable.

## 3. First reports in order

Keep the same nine messages. This time the first report of each change arrives in the publisher's order. A second copy can arrive at any later position. The reviewer sees the following sequence.

> X, Y, X, X, Y, Y, X, Y, X

Number the publisher's changes from 1. Odd numbers denote X. Even numbers denote Y. The numbers below are possible explanations of the messages. The reviewer sees only the directions.

| Changes | Positions 1 and 2 | 3 and 4 | 5 and 6 | 7, 8 and 9 |
| --- | --- | --- | --- | --- |
| Five | 1, 2 | 1, 3 | 2, 4 | 3, 4, 5 |
| Five | 1, 2 | 3, 3 | 4, 4 | 5, 2, 1 |
| Seven | 1, 2 | 1, 3 | 2, 4 | 5, 6, 7 |

Notice the last message. It can describe the final change, repeat change 3 or even repeat the **first** change. In the second row the report of the final change arrived two positions earlier.

Nine changes would require all nine messages to be first reports. That would force alternating directions throughout. The two X messages at positions 3 and 4 rule this out. So five and seven are the only possible counts.

### How many ways can the messages be assigned?

- Positions 1 and 2 introduce changes 1 and 2.
- Positions 3 and 4 can be (1, 3), (3, 1) or (3, 3). Change 1 has room for only one more copy. Change 5 needs a report of 4 first.
- Positions 5 and 6 can similarly be (2, 4), (4, 2) or (4, 4). The first six positions therefore have nine assignments.

With seven changes the last three reports must introduce 5, 6 and 7. This gives **nine assignments**.

With five changes, position 8 must repeat whichever of 2 and 4 has appeared just once. At least one of positions 7 and 9 must introduce 5. Both can report 5, or either can repeat the one earlier X that has appeared just once while the other reports 5. All three possibilities work with every assignment to the first six positions. This gives **27 assignments**. These counts carry no probability weights.

Two checks expose the importance of the ordering rule.

- Suppose all copies of each change arrive together, in publisher order. Each uninterrupted group of identical directions then represents one change. The seven groups in the example give a unique assignment.
- Keep only the first-report rule and move three X messages to the front. That history is impossible. The first change can contribute only two X messages before the first Y. Check the claimed ordering, copy limit and coverage before relying on such a history.

## 4. Which messages can the reviewer leave out?

Suppose a colleague can pass on a selection of the nine positions. The selection must include at least one report of every change, **whichever of the possible assignments is true**. The colleague has no additional information about the labels.

First obtain separate confirmation that exactly five changes occurred. Keep the first-report rule. Every X position can be the only report of some change.

| Position at risk | How it could be the only report |
| --- | --- |
| 1 | Put both reports of 3 at positions 3 and 4, and both of 5 at 7 and 9. |
| 3 or 4 | Put change 3 only at the chosen position and repeat 1 at the other. Put 5 at both 7 and 9. |
| 7 or 9 | Put change 5 only there. Use the other position for the remaining copy of an earlier X. |

All five X positions are indispensable. The four Y messages cover two changes twice each. Any three Y messages cover both. Could a clever choice of two suffice? Position 2 can pair with any of 5, 6 and 8 as the two reports of change 2. The remaining pair then reports change 4. Thus **any** two Y positions could refer to a single change.

The minimum is **eight messages**, with four possible selections. Leave out any one Y. Each selection still contains three extra reports. Coverage alone gives no way to assign one review to each change.

If seven changes remain possible, all nine positions are needed. Positions 7 through 9 are the only reports of 5 through 7 in every such assignment. In the first six positions, 1 can appear alone if 3 appears twice, or 3 can appear alone in either of its two places. The same argument applies to 2 and 4. Omitting any position can lose a change. With the stronger guarantee that all copies arrive together, just one message from each of the seven groups would suffice.

## 5. One change leaves no report

Return to the first-report rule. Exactly one change is now entirely missing. Every other change has one or two messages, with first reports in order among those represented. Keep the same endpoints and the same nine directions.

There are five to nine represented changes, so six to ten actual changes. The endpoints require an odd number. Both remaining counts work.

| Actual changes | Missing change | Labels of the nine reports in delivery order |
| ---: | ---: | --- |
| 7 | 6 | 1, 2, 1, 3, 2, 4, 5, 4, 7 |
| 9 | 4 | 1, 2, 3, 5, 6, 6, 7, 8, 9 |

Even all nine messages now fail to cover every change. Without a limit on entirely missing changes, any number of unseen X and Y pairs could be inserted before the first observed change.

A publisher's register can settle the count if it covers the entire period, includes restorations and distinguishes each change. A name that stays with a change on every delivery and is never reused can associate the copies. Distinct names on the messages alone cannot reveal an omitted change. To establish which comparison was affected before a briefing, the reviewer also needs the times or order relative to that briefing and the figures actually used.

Obtaining the register can take time or require permission. Keeping more copies adds storage and review work. A reader who needs only the current quarter can use a verified closing state. A duty to contact each affected recipient needs separate evidence of the earlier reviews, audience and deliveries. The counting argument alone gives no reason to repeat an action.

## Related reading

- [Delivery order and retained revisions](../../01-Stratbox/02-Publication-and-vintage-evidence/05-Delivery-order-and-retained-revisions.md) compares a returned file with the highest local revision.
- [Detecting short-lived revisions](04-Detecting-short-lived-revisions.md) asks what can happen between visits.
- [Matching changes across two feeds](06-Matching-changes-across-two-feeds.md) starts with identified changes.
- [Transfer and notification](../02-Coordination-and-failure-models/02-Transfer-and-notification.md) distinguishes evidence of the two effects.
