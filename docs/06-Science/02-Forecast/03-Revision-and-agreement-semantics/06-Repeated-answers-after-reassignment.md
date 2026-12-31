# Repeated answers after reassignment

At 09:00 the person recording a forecast review refuses Alex's approval because Blair now holds the assignment. At 09:05 the same answer arrives again. At 09:05:30 the assignment returns to Alex. At 09:06 a third copy appears, now marked **accepted**. The forecast still reads 115. Has Alex approved it under the new assignment?

**No.** All three copies carry the same earlier decision. Under a rule that requires the grant in force at acceptance, Alex still owes an answer. The surprising part is how the mistaken acceptance can arise. In this example, keeping a refusal for six minutes can allow the mistake even though keeping it for three minutes prevents it.

## Contents

1. Identify the act behind the three deliveries.
2. Reconstruct the refusal at each time.
3. Count the effects of giving a refused answer another chance.
4. Test two ways to renew a refusal.
5. Establish what the reviewer still needs to do.

## 1. One decision to make

A manager needs one decision on a specific forecast and its assumptions. The **position** is that one place in the review. The **grant** is one person's authority to fill it for a particular term. Transferring an open position changes the grant. Returning it to a previous holder creates another grant.

Alex sent an approval during the first term. It had yet to reach the deciding authority when Blair took over. Every delivery in the opening example concerns the same action, subject and reason. Blair never answered. A refusal here means the authority declined to record Alex's action as a decision. It leaves the position open. A valid objection by Blair would instead be a decision about the forecast.

We will compare the required grant check with an inadequate test that asks only whether the sender currently holds the position. Assume the deciding authority examines one arrival at a time and has a reliable clock. The same round governs every arrival. The timing rules below are hypothetical.

## 2. When did the refusal lapse?

Suppose a fresh examination that results in refusal starts a period of length h. A copy received during the period gets the earlier refusal. Looking up that refusal leaves its end time unchanged. **At the exact end of the period the next copy gets a fresh examination.**

| Time at the deciding authority | Keep for three minutes | Keep for six minutes |
| --- | --- | --- |
| 09:00 | Refusal expires at 09:03 | Refusal expires at 09:06 |
| 09:05 | Examine again. Refuse until 09:08. | Retrieve the earlier refusal. It still expires at 09:06. |
| 09:05:30 | Return the open position to Alex. | Return the open position to Alex. |
| 09:06 | Retrieve the refusal made at 09:05. | Examine again. A name match lets the old approval through. |

The longer period prevented a new examination **while Blair still held the assignment**. That is why the shorter one covered the last delivery. Checking the actual grant would refuse the old answer in both columns.

For positive whole minutes, only **one and six** give a mistaken acceptance here. At one minute the refusal made at 09:05 also expires by 09:06. At two through five minutes the middle copy receives a fresh refusal lasting beyond 09:06. Above six, even the first refusal covers the last copy.

Remove the middle copy. A three-minute period now also lets the mistake through. With just an initial refusal and one later copy, a longer period cannot introduce this reversal. A copy arriving after the longer period has already outlasted the shorter one. The third arrival makes a difference because there can be a second refusal.

## 3. How many outcomes change on a repeat?

Set aside the clock. Add one answer from Blair and keep just **two** deliveries of Alex's original action. Use four letters.

- **A** is the first arrival from Alex and **a** its exact repeat.
- **B** is Blair's answer. It can fill the position only before the return.
- **R** is the return to Alex if the position is still open. An accepted answer closes the position.

A precedes a. Of 12 possible orders, the six with B before R all give Blair's decision. In those six, any earlier arrival from Alex was refused while Blair held the position. Consider the remaining six.

| Order at the authority | Require the correct grant | Check the name and keep the first refusal | Check the name and reconsider a refusal |
| --- | --- | --- | --- |
| AaRB | Open | Open | Open |
| ARaB, ARBa | Open | Open | Alex |
| RAaB, RABa, RBAa | Open | Alex | Alex |

The name test first makes **three** mistakes when R comes before either delivery and before B. It makes **two more** if a refusal can be reconsidered. In ARBa, Blair's answer arrives between the return and the repeat. Blair's term has ended too.

With m copies of Alex's action, including the first arrival, there are `(m + 2)(m + 1)` orders for positive m. Choose the slots for R and B. Fill the rest with the copies in order.

1. If the first refusal binds, the name test can wrongly accept only with R first. B has **m + 1** possible slots.
2. If every copy gets a new examination, take the half of all orders with R before B. Exclude only the one with every copy before R. This leaves **(m + 2)(m + 1)/2 − 1** mistakes.

With ten copies this gives 11 versus 65 mistakes in 132 orders. These are counts of possible orders. No likelihood of a particular order is assumed.

## 4. Which delivery starts the next period?

Return to the clock example without an answer from Blair. Alex's first delivery still precedes the return. Fix one positive whole number h of minutes.

**Renew only after examination.** Write down the first refusal. Skip copies until the first arrival at least h minutes later. That arrival gets an examination. If Blair still holds the position, start again there. The first examination after the return gives the mistake under the name test. This procedure works on irregular schedules.

Suppose instead there is a copy every minute starting at minute zero, and the assignment returns just before minute six. The last copy comes at six. Examinations fall at multiples of h. The wrong acceptance occurs precisely for h equal to **1, 2, 3 or 6**, the divisors of six. In particular three now fails, even though it worked in the opening example. The additional copy at minute three starts a refusal expiring exactly at minute six.

More generally, with the first n copies before the return and q more after it, both counts positive, test whether the first multiple of h at or above n falls at or before `n + q − 1`. Increasing h to a multiple of itself can only remove possible examination times on this regular schedule. The opening example shows why the regularity matters even for a change from three to six.

**Renew on every delivery.** Suppose retrieving the refusal also restarts the period. Until a mistake occurs, every arrival leaves a refusal covering the next h minutes, excluding the endpoint. Check each arrival after the return against the immediately preceding arrival, even if it came before the return. The first gap of at least h ending after the return permits the mistake. In the opening example the only gap ending after the return lasts just one minute, from 09:05 to 09:06. Neither three nor six allows the mistake.

With that renewal rule a longer term cannot introduce a qualifying gap on the same schedule. Frequent repeats can also keep a refusal in force indefinitely. And if the **first** delivery occurs after the return, there is no refusal to renew. Even a permanent record of earlier refusals would then leave the name test exposed.

## 5. What can the manager rely on?

First recover the actual request, the position and its successive grants. Identify the action behind each delivery, the disposition recorded by the deciding authority and the time and rule under which it took effect. When investigating a suspected repeat, include intervening arrivals that got only a copy of an earlier refusal. A list of successful decisions alone cannot reconstruct either clock in section 4.

| Evidence | What follows under the stated mandate |
| --- | --- |
| The only favorable answer came from Alex's first grant and first arrived during Blair's term. | It cannot fill the position on return. Resolve any incompatible recorded acceptance before relying on the review. |
| Alex now submits a new decision under the new grant on the still open position. | It can count if all other conditions hold. Alex can reach the same conclusion for the same reasons. |
| A decision was already validly accepted before the proposed transfer. | Recover that outcome. Under the rule here, a filled position could never have been transferred in the first place. |
| The original receipt is missing. | The action might never have arrived, might have been refused or might already have succeeded. Find evidence of the earlier outcome before asking for another decision. |

The right to inspect the earlier answer is a separate question. A reader who lacks that right may need confirmation from the responsible authority. Even a properly filled position need not settle other questions about the issue or its distribution.

## Related reading

[Scope of a review decision](01-Scope-of-a-review-decision.md) · [Required advice](04-Required-advice-before-a-decision.md) · [A returning participant and an old message](../../05-Mobile/02-Constrained-participation/01-Delayed-notices-and-current-permission.md#3-a-returning-participant-and-an-old-message) · [Attribution of acknowledgements](../../06-Plugins/02-Provider-guarantees-and-limits/05-Attribution-of-acknowledgements.md)
