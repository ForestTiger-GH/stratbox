# Partial updates after disconnection

A phone reconnects and receives a correction setting X to zero. The change list is complete, the new value is correct and the phone shows the right position in the history. Yet the table still contains Y, which disappeared in an earlier issue. **A complete list of changes can reproduce the new table only if the saved copy already agrees everywhere the list leaves untouched.**

For changes that overwrite entries with their final states, that condition is also sufficient. The comparison concerns the contents of one authorized view at a specified point. Identifying its predecessor, explaining a change and establishing the right to act on the result are separate questions.

## Contents

1. Reconstruct the stale entry after a missed removal.
2. Count the starting copies that yield the intended table.
3. Reverse two updates and test a late repeat.
4. Compare a change list with a complete replacement.
5. Check what a returning reviewer can still conclude.

## 1. The entry that survived a correction

Suppose a reader can inspect three entries X, Y and Z in successive issues of a table. Each entry has one of three states. It can be absent, present with value zero or present with value one. Write ∅ for a known absence within this scope. All three names have stable meanings and all values use the same unit.

| Position | State or action | X | Y | Z |
| --- | --- | --- | --- | --- |
| 40 | Last complete table saved on the phone | 1 | 1 | 1 |
| 41 | A replacement removes Y while the phone is offline | 1 | ∅ | 1 |
| 42 | Another issue changes X | 0 | ∅ | 1 |
| 42 on the phone | Starting at 40, the phone applies only the change from 41 to 42 | 0 | 1 | 1 |

The sender compares 41 with 42 and correctly sends just “set X to 0”. Y is absent in both. The phone can account for the last message while still missing the only instruction that would have cleared Y. Advancing its saved position to 42 gives the reader a misleading description of the copy.

Compare a list prepared directly from 40 to 42. It contains two instructions, “set X to 0” and “remove Y”. Dropping every unmentioned entry would lose Z. Filling Y with zero would preserve the correct sum of one while changing the mean over present entries from 1/2 to 1/3.

## 2. Exactly which starting copies work?

Call the sender's earlier map A, its target B and the receiver's saved map R. A map gives the state of every coordinate in the agreed scope. Let D contain exactly the coordinates where A and B differ. Assume the receiver applies the whole list once, with no competing edits. For each member of D the list specifies the state in B, including an explicit removal for ∅.

At a coordinate in D the result is B's state regardless of R. At every other coordinate the result is R's state and A already agrees with B. Hence **the result equals B exactly when R agrees with A outside D**. Any one disagreement there survives. Agreement on D before the update is immaterial.

For the change from 41 to 42, D contains only X. A saved copy with X absent, Y absent and Z equal to one succeeds even though X was present at 41. The phone with the original copy of 40 fails even though its X was correct for 41. A verified copy of 41 would suffice, but obtaining the right result cannot prove that the phone held 41.

There are 3³ = 27 maps for X, Y and Z. Choose an ordered pair A and B, then try each of the 27 starting maps R. Equal maps are allowed.

| Number k of changed entries | Ordered pairs A, B | Successful starts per pair | Successful triples A, B, R |
| ---: | ---: | ---: | ---: |
| 0 | 27 | 1 | 27 |
| 1 | 162 | 3 | 486 |
| 2 | 324 | 9 | 2,916 |
| 3 | 216 | 27 | 5,832 |
| All | 729 | | 9,261 |

For each origin choose the k changed entries in 1, 3, 3 or 1 ways respectively. Each has two possible replacements. The receiver has three choices on each changed entry and just one elsewhere. For example, the row for two changes gives 27 × 3 × 2² = 324 pairs and 324 × 3² = 2,916 successes.

As a cross-check, at one coordinate there are six unequal pairs with three successful starts each and three equal pairs with one each. The choices combine freely across the three coordinates. Thus 21³ = 9,261 of 27³ = 19,683 triples succeed and 10,422 fail. An empty change list leaves every starting error intact. A list changing all three entries corrects every starting error in these values.

## 3. Reversed delivery and late replay

Start this time with the correct map A. The intended sequence is A to B to C. Form the two complete lists for those consecutive transitions. Apply the second list first and the first list last. The question is whether the final map still equals C.

| Changes at one coordinate | Example in order A, B, C | Final state after reversal | Number of local triples |
| --- | --- | --- | ---: |
| Neither list writes | 1, 1, 1 | C | 3 |
| Only the first writes | 1, ∅, ∅ | B, equal to C | 6 |
| Only the second writes | 1, 1, 0 | C | 6 |
| Both write | 1, ∅, 0 | B, different from C | 12 |

Where both lists write, the earlier instruction overwrites the later one. In the last row the late removal erases a newly reported zero. There are three choices for A's state, two replacements for it in B and two replacements for B's state in C. This gives 3 × 2 × 2 = 12 failures out of 27 local triples. They include a return to the original value, such as 1, 0, 1. Reversal leaves zero.

**Reversal preserves the final map exactly when the two lists change disjoint sets of entries.** Each coordinate allows 3 + 6 + 6 = 15 successful triples. Of 19,683 ordered chains A, B, C, exactly 15³ = 3,375 survive reversal and 16,308 fail. These counts describe the possible maps under the stated rules. They give no estimate of how often real updates overlap or arrive late.

At positions 40 through 42 the two lists touch different entries. Receiving both in reverse order repairs the final table, although the intermediate display is wrong for 41. Losing the removal altogether leaves Y present. These are different failures.

Applying one fixed overwrite twice in succession has the same effect on values as applying it once. Now apply both lists in the correct order and replay the first one late. Every coordinate touched twice by the original pair reverts to B. The conflicts are exactly those in the reversal comparison. A relative instruction such as “add one” can change the value even on immediate repetition. A separate action such as sending a notice can occur twice even when the displayed value stays fixed.

## 4. A complete replacement and a missing interval

A complete snapshot supplies the state of every entry in its declared scope. It can establish the table at 42 without a copy of 41. A list of present entries has the same power if it is known to be exhaustive for that scope and omission means absence. An incomplete page of the very same entries lacks that property.

Consider two copies of a publication P and two copies of a later withdrawal W for one selection. Each message gives the whole disposition. Suppose the issuer establishes that W ranks above P, copies of each agree and the reader retains the highest rank received. There are six arrival orders, obtained by choosing the two positions for P among four. All end withdrawn, even W, W, P, P. The result uses the issuer's order and the full meaning of each message. Keeping only the highest numbered change in the phone example would discard the removal at 41.

A short list can reduce the amount transmitted when few entries change. It also makes the answer depend on retained evidence about the untouched entries. With a doubtful starting copy, a permitted complete view can settle the current values at the cost of transferring unchanged material. A snapshot of final values and a direct comparison of endpoints both lose the distinction between the histories 1, 1, 1 and 1, 0, 1. A reader investigating the intervening correction needs evidence of the transitions.

## 5. The scope of the returning reader's decision

Suppose the reader's renewed access covers only X and Z. The same two visible entries fit both a table in which Y was removed and one in which Y still exists outside the reader's view. Omission from that view supplies no instruction to remove Y from a wider table. A retained copy of Y supplies no permission to display it. Even describing the change to Y could disclose excluded information.

Now let access cover all three entries again. If Y became eligible during the interruption, later changes to X alone cannot establish Y's state. The answer depends on which history the grant covers and what evidence survives for that interval. A trusted complete view for the new scope can answer a present question while the earlier history remains unresolved.

Consider a forecast review that calls for inputs from the replacement issue. The first amount of 60 depended on Y. Once Y is absent, suppose the author permits using the mean of two contributions independent of Y. Their mean is (30 + 90) / 2 = 60 again. A list comparing amounts alone is empty if the other rows also agree. It can reproduce the figures perfectly while leaving the old attribution on the phone. Withdraw the author's permission to substitute and the arithmetic still works while the proposed basis for the new review fails.

For a historical reading the saved issue may be exactly the evidence wanted, where access permits. For a fresh decision the reader needs to identify the applicable issue, the contributions and calculation it represents, and the request the reader is still entitled to answer. A correct table at one position settles only the contents compared at that position.

## Related reading

If the phone received figures assembled independently, there may be no sequence of consecutive changes to recover. [Test whether any order can reproduce the corrected months](04-Overlapping-monthly-corrections.md), even when the quarterly total agrees.
