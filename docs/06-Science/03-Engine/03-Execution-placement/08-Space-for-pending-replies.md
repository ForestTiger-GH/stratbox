# Space for pending replies

Four checks on a release are still waiting for answers. Their provisional records occupy twelve units. The final records together will also occupy exactly twelve units. **With room for thirteen, an operator who can choose the next check after seeing the first answer can finish every case. Every fixed order can get stuck.**

Which capacity should the operator promise before starting? The answer depends on who controls the order, what they will know at each step and when the old record can give up its space.

## Contents

1. Reconstruct the possible replies.
2. Find an order that fits thirteen units.
3. Calculate the cost of a fixed order.
4. Resume after losing part of the evidence.
5. Compare a shared allowance with individual reservations.
6. Count a temporary second copy.
7. Test a new set of obligations.

## 1. Three possible outcomes

Consider checks A, B, C and D on the members of a statistical release. A final record includes the answer and any evidence needed to explain it. In this example the sizes come from an agreed format with a fixed total size. Use one unit throughout, such as a fixed block of storage.

- A and B each need either two or five units.
- C needs three or four.
- D needs one or five.
- The four final records together take exactly twelve.

A and B together require 4, 7 or 10. C and D together require 4, 5, 8 or 9. To sum to twelve the pairs must contribute either 4 and 8, or 7 and 5. This gives every possible case.

| Record sizes | A | B | C | D | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before any reply | 3 | 3 | 3 | 3 | 12 |
| Case 1 | 2 | 2 | 3 | 5 | 12 |
| Case 2 | 5 | 2 | 4 | 1 | 12 |
| Case 3 | 2 | 5 | 4 | 1 | 12 |

One case holds throughout. Each check can run once. Its answer becomes known only when its final record replaces its provisional record. Each replacement is indivisible. Initially assume the old space is reusable within that operation. All other records stay in place. No outside work, extra copy, rejection of a large answer or second attempt is allowed. All four replies must be recorded.

Before deciding whether these rules fit a real service, ask whether the service can choose which reply to receive next. If all senders can answer at once, the service may need space to hold their messages elsewhere.

## 2. A choice after the first answer

With an advance description of the case, twelve units suffice. Process every record that shrinks before any that grows. Occupancy first falls or stays unchanged and then rises back to twelve.

Without that description, look at the largest possible size of the first reply. A, B and D can each grow from three to five. C can grow from three to four. No first choice is safe with twelve. With thirteen, **only C can go first**.

- If C takes three, case 1 holds. Take A and B before D.
- If C takes four, D will take only one. Take D next. Either order of the last pair now fits.

| Case | Order chosen | Start | After first | After second | After third | At finish |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | C A B D | 12 | 12 | 11 | 10 | 12 |
| 2 | C D A B | 12 | 13 | 11 | 13 | 12 |
| 3 | C D A B | 12 | 13 | 11 | 10 | 12 |

The same first choice works in every row. The second choice uses only the first answer. Cases 2 and 3 need no further distinction. This proves that thirteen is sufficient and the first-step test proves it is necessary.

## 3. The cost of fixing the order

At thirteen a fixed sequence must also start with C. It has only three choices left for second place.

| First two | Case that defeats the pair | Space after the pair |
| --- | --- | ---: |
| C A | 2 | 15 |
| C B | 3 | 15 |
| C D | 1 | 14 |

So choosing the whole order in advance requires at least fourteen. Choose C D A B. In case 1 the occupied amounts after the four steps are 12, 14, 13 and 12. The other cases are already in the preceding table. Fourteen suffices.

### How bad can an uncontrolled order be?

Subtract each provisional three from the final size. The changes in case 1 are −1, −1, 0 and +2. In case 2 they are +2, −1, +1 and −2. In case 3 the first two changes of case 2 trade places. The largest sum of positive changes is three. Putting the increases first reaches fifteen. No partial sequence can exceed it.

For each of the 24 orders, take the largest occupancy over all three cases. Exactly eight orders need fifteen. The first pair must contain A and C, or B and C, in either order. The two remaining checks can go either way. That gives 2 × 2 × 2 orders. All sixteen others need exactly fourteen by the lower bound above. This count assigns no probabilities to the cases or the sequences.

## 4. A restart after C

The successor knows that C finished and the other three checks have yet to run. The stored answer is safe. The question is whether the next choice is still possible with thirteen.

If the current occupancy of this pool is known exactly, subtract the nine units still held for A, B and D. This recovers the size of C. Losing a separate message about C then costs nothing. A reading for the whole device, including unrelated changes, might give no such information.

Suppose the exact occupancy is unavailable but a reliable record rules out one case. A different continuation can work for each remaining pair.

| Cases still possible | Order after C | Occupancies after each of those three steps |
| --- | --- | --- |
| 1 and 2 | B D A | Case 1 gives 11, 13, 12. Case 2 gives 12, 10, 12. |
| 1 and 3 | A D B | Case 1 gives 11, 13, 12. Case 3 gives 12, 10, 12. |
| 2 and 3 | D A B | Case 2 gives 11, 13, 12. Case 3 gives 11, 10, 12. |

For a single remaining case use any row that contains it. If all three cases remain possible, the second-step table rules out every next choice at thirteen. A successor can proceed at fourteen with D A B. Waiting alone cannot identify the case. Asking for independent evidence, if permitted, can be cheaper than enlarging the pool.

This conclusion assumes the successor knows which records have already changed. Losing that information creates a separate problem. A smaller file is no proof that an external operation never happened.

## 5. Space held for answers that have yet to arrive

An operator may need a simpler guarantee that remains valid even when future workers know nothing about the possible combinations. Give each check enough space for its largest record. That takes 5 + 5 + 4 + 5 = **19 units**. Giving every check the same ceiling of five takes **20 units**. These are valid guarantees for the single-copy model. Neither depends on the reply order.

| Available knowledge and control | Minimum capacity under that rule |
| --- | ---: |
| Case known before choosing the order | 12 |
| Next check chosen after observing earlier answers | 13 |
| One fixed order chosen before any answers | 14 |
| Every order must work | 15 |
| Separate exclusive reservations sized by check | 19 |
| Equal exclusive reservations for all four | 20 |

The last two rows impose a different allocation rule. An unused unit assigned to B cannot help A. They also show what the assumption about a total of twelve is worth. Remove it and allow every combination of individual sizes. The four maxima can then occur together. Even an operator who knows the case in advance needs nineteen to cover all possibilities.

### What changes when a reply arrives?

Suppose a store uses a uniform limit M for each outstanding answer. Count only the bodies in its active pool. The provisional records are already included in the observed usage H. Let u be their number and U their combined current size. The charge, including room for their growth, is

$$
H - U + uM.
$$

This counts every final record at actual size and every outstanding one at its ceiling. Enlarging a provisional body within its limit increases both H and U equally. Finishing an answer of size f replaces its previous charge M by f. It can free M − f units while occupying the same one record slot. Moving a final body out of this pool can free its remaining charge and a slot, subject to the separate obligation to keep the evidence accessible.

For example, four provisional records together occupying 1 MiB with a ceiling of 16 MiB each account for 64 MiB if they are the only records. The additional reserve is 63 MiB. In a pool of that size, three outstanding replies and even one small final record of positive size leave too little room for a fourth full reservation. Knowing the apparent free space or the number of unoccupied slots alone cannot settle admission.

A reservation can guarantee room for a bounded answer in this accounting model. It cannot guarantee that an answer will arrive, that its evidence is adequate or that a separate transaction log, index or storage device has room.

## 6. The cost of keeping a second copy

Now the writer must preserve the provisional record while writing the complete final one. It can release the provisional record immediately after checking the new copy. No two writes overlap.

With three units in every old record, the peak at each step is its occupancy **after** replacement plus three. In every sequence the final occupancy equals the initial twelve, so the largest post-replacement level already covers the start. The first four bounds in the table become **15, 16, 17 and 18**. The first choices and the useful information are unchanged.

Unequal provisional sizes defeat the shortcut. Give A, B, C and D two, two, four and four units respectively. Keep the same three possible final cases. Choose C D A B.

| Case | Occupancy after each replacement | Occupancy just before releasing each old copy |
| --- | --- | --- |
| 1 | 11, 12, 12, 12 | 15, 16, 14, 14 |
| 2 | 12, 9, 12, 12 | 16, 13, 14, 14 |
| 3 | 12, 9, 9, 12 | 16, 13, 11, 14 |

With immediate reuse, twelve now suffices for this fixed order. With both copies present, sixteen is necessary and sufficient for an order chosen before any reply. Every possible first check can require a new copy of at least four units in some case. That gives the lower bound of 12 + 4. Adding the average old size of three would give only fifteen.

## 7. A test for a new set of obligations

For a finite set of possible cases, test a proposed capacity by working backwards. Make a separate decision only where the operator can tell the situations apart.

1. For each surviving case, add the sizes of all final records already stored and all remaining provisional records. Reject a state if any of these totals exceeds the allowance.
2. With no remaining check, the state passes. Otherwise try each permitted next check in turn.
3. In every surviving case compute the level after replacing that record. For a second copy also test that level plus the size of its own old record. Discard a choice if any case fails either relevant test.
4. Group the resulting cases by what the next operator can actually observe. For each group apply the test again with one fewer outstanding check.
5. The state passes if **one choice works for every group**. The next choice may differ across distinguishable groups. If the order has already been fixed, allow only its next member at each step.

This test is exact when the operator retains the observations used in the grouping. At the last step the size comparison decides the outcome. At an earlier step every successful procedure must start with an allowed choice that fits in every possible case, then be able to finish in each resulting group. Conversely, combine such a first choice with the successful continuation for each group. Repeating the argument proves both directions. For the single restart in section 4, start the test again from all cases consistent with the surviving evidence and the known completed set. If different histories can repeatedly become indistinguishable, separate continuations may prescribe incompatible choices. Such histories must share a decision wherever the operator has the same information. The simple recursion alone does not establish feasibility under repeated loss.

The test can be expensive for many cases. Independent ceilings can be easier to justify. Before taking credit for a smaller bound, establish the permissible combinations, what records must coexist, which choices are under control and what observations survive. A limit measured during a quiet run can miss a simultaneous peak or an answer that has yet to occur.

## Related reading

- [Peak storage in batch processing](03-Peak-storage-in-batch-processing.md) derives an order when contributions and releases are known.
- [Progress with indivisible groups](04-Progress-with-indivisible-groups.md) examines a different limit on what can leave the active pool in each pass.
