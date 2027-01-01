# Conditional changes and past decisions

**A place can be vacant again without having stayed vacant.** An application deciding whether to publish a statistical edition has to distinguish those conditions. A caller trying to recover an earlier decision has a third question. The answer can be recoverable even after the conditions that allowed it have ceased to hold.

The examples use a single authority over an ordered history. Any permitted caller can present the question, including an unattended worker. The conclusions depend on what the authority can establish about past and current changes.

## Contents

1. Compare vacancy now with continuous vacancy.
2. Follow the withdrawal of an earlier edition.
3. Identify the point where a condition matters.
4. Distinguish an old decision from a new proposal.
5. Test what remains after a loss of history.

## 1. Two observations of an empty slot

A **slot** is the place in an identified publication series where one edition can be designated for use. It can also be empty. An edition can remain in the historical record after it loses the designation.

Assume that each accepted change in this slot advances a sequence number, called the generation, by one. The number starts at zero and is never reused in this history. A rejected proposal leaves it unchanged.

| Generation | Accepted change | Current designation |
| ---: | --- | --- |
| 0 | Initial state | Empty |
| 1 | Publish A | A |
| 2 | Withdraw A | Empty |

A reader saw the slot at generation 0 and proposes publishing B at generation 2. Compare two grants. Keep the caller, slot and proposed edition otherwise eligible in both cases.

- **Fill a currently vacant slot.** The vacancy condition holds at generation 2. This rule can suit a caller who has reviewed the present situation and can tolerate any prior occupancy.
- **Fill only if the slot has remained empty since my review.** The condition fails. The review preceded A. Even if the withdrawal removed the only visible reference to A, the intervening publication matters.

Reading the same empty label twice cannot distinguish these grants. A strictly advancing generation within the same continuing history distinguishes the two observations. To interpret a difference, the reader may still need the events. An advance need not mean that a particular edition was ever current.

## 2. A change that leaves the same edition current

Consider a different history. Assume an edition can be selected once. A replacement changes the designation. Withdrawal of an earlier selected edition records its loss of validity without displacing a later selection. A correction can have its own identity and refer to a withdrawn predecessor.

| Generation | Accepted change | Current designation | Consequence |
| ---: | --- | --- | --- |
| 0 | Initial state | Empty | No selection. |
| 1 | Publish A | A | A may now be cited as selected at this point. |
| 2 | Replace A with B | B | Evidence that A was selected survives. |
| 3 | Withdraw A | B | A reader relying on A has a new fact to consider. |
| 4 | Withdraw B | Empty | A does not return automatically. |
| 5 | Publish corrected C | C | C has its own decision even if some files match A. |

A caller reviewed B at generation 2. At generation 3 the condition “B is current” still holds. The condition “the history I reviewed has not changed” fails. A calculation that depends on A may need examination even if it reads its immediate input from B. Actual dependence on A is a further fact. The withdrawal alone cannot establish that the calculation is invalid.

Counting every change gives a simple conservative comparison. It can reject a proposed action after an unrelated change. A narrower condition can allow more actions if the authority can identify all the facts the caller actually relied on. Testing only B is insufficient when the caller's review also required A to remain usable.

## 3. The last comparison before an effect

Suppose two callers both read B at generation 2 and both hold conditional grants to replace exactly that state. Each makes a valid independent comparison before either changes the slot.

1. The first caller compares successfully.
2. The second caller compares successfully.
3. The first caller replaces B with C.
4. The second caller acts on its saved comparison and designates D.

At step 4, D displaced C. The second comparison said nothing about that state. Both local comparisons can be accurate while the second effect violates the grant.

For a proof about the actual change, a successful comparison and the change must have one place in the authority's order with no intervening relevant act. One way to meet that premise is to exclude competing changes throughout the comparison and effect. Another is a conditional operation at the owner that refuses a changed predecessor as part of the change itself. The first can delay other callers. The second can require a new review after refusal. Two independent owners doing their own checks provide no common ordering by themselves.

If both expect the very same generation and each success advances it, at most one can succeed in that order. The first success makes the other's expectation false. This proves an upper bound. Both can still fail, for example if the proposed editions lack required evidence. Nothing in the argument makes a separate file transfer or notification part of the change.

## 4. A missing reply to a past act

Suppose the response to the original publication of A was lost in the history of section 2. A caller returns after generation 5. The question is whether that particular instruction took effect.

Assume that the authority can recover a unique record binding the instruction to the slot, intended operation, exact edition, expected state, decision terms and resulting transition. The caller has permission to inspect it.

| Inquiry | What the retained record can support |
| --- | --- |
| H1 · Same instruction identity and exactly the same terms | Recover the original confirmation from generation 0 to 1. This lookup leaves C current. |
| H2 · Same identity but a changed edition, condition or other binding term | The old confirmation cannot answer the revised proposal. Resolve the conflict before relying on that identity. |
| H3 · New proposal based on generation 0 | The unchanged-history condition fails at generation 5. This says nothing against the original confirmation. |
| H4 · No matching record found | Identify which history and interval the inquiry covered, what it retained and whether a previous writer can still finish. Without sufficient coverage, the original outcome remains unknown. |

Applying today's precondition to H1 would turn a real earlier success into an apparent failure. Returning A's confirmation for H2 would attribute a decision to terms nobody accepted. A current grant to inspect a receipt need not include a grant to publish again.

## 5. A restored history

A restored copy ends at generation 2 with B current. One possible history ends there. Another continued through generation 5 while the copy was unavailable. The copy looks the same in both. Even its own next generation could be numbered 3 in both cases.

A generation comparison works only for the same slot and continuing authority, with no reset, reuse or missing relevant change. To rely on a restored owner, resolve its relation to the previous history, subsequent decisions and any earlier participant that could still commit. An intact earlier receipt may still establish a historical act. An unverified continuation cannot establish today's designation.

A reader who needs only the numbers in a preserved edition can sometimes answer a narrower question with permission to read that exact edition. A claim that those numbers are currently authorized for publication needs the current decision as well.

## Related reading

[Compare competing histories](01-Competing-histories-and-writer-handover.md) · [Separate a transfer and a notice](02-Transfer-and-notification.md) · [Check a collection during replacement](../../01-Stratbox/06-Release-and-receipt-evidence/02-Reading-an-edition-during-replacement.md)

[Independent cancellations and release coverage](10-Independent-cancellations-and-release-coverage.md) examines changes to different records that can break a common condition.
