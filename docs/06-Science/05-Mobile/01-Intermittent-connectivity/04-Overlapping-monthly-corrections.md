# Overlapping monthly corrections

A phone receives all three corrected monthly amounts. It displays the right quarterly total of **306 million**. February is still four million too low and March is four million too high. Replaying all the messages in a different order cannot make all three months right.

Each message includes a corrected amount and an older figure for a neighboring month. The example concerns a device that replaces both figures together. It illustrates how a reviewer can test an explanation for a screen after a break in contact. It assumes no particular application.

## Contents

1. Reconstruct the quarter from three messages.
2. Test whether any order can give the intended table.
3. Identify the values guaranteed in every order.
4. Choose which months to refresh with limited evidence.
5. Check what would rule out the example.

## 1. Three messages for one quarter

A reviewer compares monthly loan disbursements in millions. The months cover the same population, the amounts are exact, and each loan disbursement belongs to just one month. An authorized statement gives the corrected figures for this review. Assume no further revision.

| Amount in millions | January | February | March | Quarter |
| --- | ---: | ---: | ---: | ---: |
| Earlier table | 90 | 100 | 110 | 300 |
| Corrected table | 96 | 104 | 106 | 306 |
| Message P | 90 | 104 | — | |
| Message Q | — | 100 | 106 | |
| Message R | 96 | — | 110 | |

Each sender paired a newly checked amount with a figure from a saved copy. The dash means “leave this entry alone”. The phone starts with the earlier table and applies all three messages exactly once, one at a time. It keeps the last amount applied for each month. The letters below give the order of application, which can differ from the order of transmission.

Take P, then Q, then R. P raises February to 104. Q puts February back to 100 and lowers March to 106. R restores the earlier 110 for March while correcting January. Both entries with errors have been correct at some point.

| Order | January | February | March | Quarter | Months still wrong |
| --- | ---: | ---: | ---: | ---: | --- |
| P Q R | 96 | 100 | 110 | **306** | February, March |
| P R Q | 96 | 100 | 106 | 302 | February |
| Q P R | 96 | 104 | 110 | 310 | March |
| Q R P | 90 | 104 | 110 | 304 | January, March |
| R P Q | 90 | 100 | 106 | 296 | January, February |
| R Q P | 90 | 104 | 106 | 300 | January |

Even the old quarterly total can return with two months corrected. These six orders exhaust the possibilities under the stated rule. The example gives no frequencies for real deliveries.

### Why a different order cannot solve it

- January needs P before R.
- March needs R before Q.
- February needs Q before P.

This would put P before itself. Equivalently, whichever message finishes last puts back one old amount. Even a hundred more applications of these same three messages leave that problem at the last one.

Add a fourth message S setting **only January to 96**. Now R Q P S works. It is the only success among the 24 orders. S must come last because each of P, Q and R writes a wrong amount. February and March still require R before Q before P. Requiring P before Q now makes success impossible. Requiring P before S leaves the solution available.

The earlier correct January in R is allowed to be overwritten. Insisting that every correct amount come after every stale copy would reject the solution. What matters for each month is the last message that sets it.

## 2. Can any allowed order give the intended table?

Take a finite collection of messages with known contents. Each replaces the entries it names with fixed values in one step. Count every known repeat separately. Every message must be applied once. Some must come before others. Assume those requirements are consistent and that any order respecting them is allowed. The starting table and the intended result are both known.

Work backward from the desired screen.

1. Mark every entry as still to be checked.
2. Among the remaining messages, find one that can come last. It must have no required successor left. Every still unchecked entry that it sets must receive the desired value. It may also set entries already dealt with.
3. Put it immediately before the messages already placed. Mark all entries it sets as checked. Remove that message from consideration and repeat.
4. If messages remain and none qualifies, no order works. When no messages remain, compare every unchecked entry with the starting table. Any discrepancy there also defeats every order.

For P, Q and R the first search fails. With S included, put S last and mark January. P now qualifies because its February is correct and S will settle January. Next comes Q in the backward search, then R. Reading forward gives R Q P S. A fourth month outside all the messages would keep its starting amount throughout.

### Why any qualifying choice is safe

Suppose a successful order of the remaining messages exists. Take **any** message that qualifies and move it to the end of that order, just before the part already placed. It has no remaining obligation to precede another message. Every entry it changes is either correct after the move or will be set by the part already placed. All other entries retain their final values. So if a solution existed, a solution still exists after this choice.

Conversely, an actual last message of a successful remainder would qualify. Failure to find one rules out success. Completing the search and passing the starting-value check supplies a witness. This test answers a question about possibility. It cannot identify which of several possible orders actually occurred.

## 3. What holds in every order?

For one month, list all messages setting its amount. Cross out a message if the ordering rules force another writer of **that month** to follow it. Follow the rules through intermediate messages even when they concern other months.

Every remaining writer can be the last one for this month. To see why, put each of the other writers before the chosen one by adding that requirement. A new cycle would need an existing route from the chosen writer back to another writer of this month. Such a route would already have crossed out the chosen writer. Without a cycle, an order exists. Repeatedly take an item with no remaining predecessor. If there were none, following predecessors would eventually revisit an item.

The month is guaranteed correct exactly when **all** its possible last writers give the intended amount. If no message sets it, check its starting value instead. Apply this test to every month. A single possible wrong ending for one month defeats a guarantee for the table. The different wrong endings need never occur together.

With P, Q, R and S, a rule placing P before S guarantees January. Both potential final writers R and S give 96. February can still finish at 100. If the rules instead put P before Q and Q before S, January remains guaranteed even though Q says nothing about January. February is now certain to end at 100.

## 4. How many months need a fresh copy?

Return to just P, Q and R. Suppose all messages have finished and only a fresh confirmed replacement can change a monthly entry. The reviewer can request any subset of the months in one follow-up. Count one unit per month requested. No further old messages can intervene.

| Evidence or choice available | Fewest months sufficient in the worst case | Reason |
| --- | ---: | --- |
| Reviewer chooses the original application order | 1 | R Q P leaves only January wrong. No order gets all three right. |
| Order is imposed and known before the follow-up | 2 | Some rows need two replacements. None needs three. |
| Order is hidden and no other observation is available | 3 | Each month can be wrong in some order. |

For any observation, keep all rows that fit it. **Request the union of their wrong months.** Leaving one of these months out fails in at least one remaining row. Replacing the whole union works in all of them. A smaller request can suffice if the reviewer learns which row actually occurred.

### What changes when the phone reports the total?

In the first example each of the six totals identifies a row. A total of 306 identifies February and March for replacement, even though it agrees with the authorized quarter.

Change only the corrected January from 96 to **94**, including the amount sent in R. The intended quarter is now 304. In the order of the six rows above the totals become 304, 300, 308, 304, 296 and 300. Consider the two ways of displaying 304.

| Order | January | February | March | Months still wrong |
| --- | ---: | ---: | ---: | --- |
| P Q R | 94 | 100 | 110 | February, March |
| Q R P | 90 | 104 | 110 | January, March |

March is always wrong. Each row has only two errors. Yet a reviewer who knows just the total needs **all three months** for a guaranteed repair in one request. If an additional inspection is permitted, checking January distinguishes 94 from 90 and identifies the other month to request alongside March. Whether that extra exchange is worthwhile depends on the cost of the inquiry and the chance to complete it before losing contact again.

## 5. When would the explanation fail?

Suppose each message came from one instant in a common history in which each month changed once and stayed corrected. P would have to be observed before R, R before Q and Q before P. The three messages could never have been prepared that way. With genuine consecutive changes and the right starting table, applying the changes in the original sequence also gives at least one successful order.

A device with reliable information on the issue of **each individual entry** could retain the later amount for each month if the issues are comparable and jointly valid for this review. A single date for each mixed message cannot supply those three separate comparisons. A fresh complete table for the permitted scope can settle the present values even if the earlier order is lost.

The tests assume whole messages, fixed assignments and a known end to the arrivals. If the phone can apply one month of a message, pause for another message and then apply the rest, the possible orders change. If a message adds a difference, its effect depends on what came before. A missing message, a newly restricted month or an amount rounded for display changes the evidence as well.

A correct screen after repair cannot show which figures a reviewer used before repair. For a disputed decision, check the actual version displayed, the request and the authority at the time. Permission to see a previous issue alone cannot establish the right to retrieve a correction now.

## Related reading

[Partial updates after disconnection](03-Partial-updates-after-disconnection.md) · [Reading progress across devices](02-Reading-progress-across-devices.md) · [Delayed notices and current permission](../02-Constrained-participation/01-Delayed-notices-and-current-permission.md) · [Corrections after forecast distribution](../../02-Forecast/03-Revision-and-agreement-semantics/05-Corrections-after-forecast-distribution.md)
