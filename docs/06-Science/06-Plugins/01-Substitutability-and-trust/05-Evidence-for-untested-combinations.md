# Evidence for untested combinations

**Four successful checks can cover every pair of settings and still miss a reversal of the result.** A replacement reader gets the right quarter from a corrected file, the right quarter from a corrected stream and the right answer after a restart. Will the corrected stream still give the right answer after a restart?

The answer depends on what could go wrong. This example compares hypothetical readers on eight precisely defined inputs. It shows when four checks suffice for a numerical conclusion, when even seven fall short and when a single additional check is the better choice.

## Contents

1. Set an independent expectation for each issue.
2. Find what four successful checks rule out.
3. Examine errors that can cancel.
4. Calculate the missing value under a weaker assumption.
5. Decide whether a tolerance preserves the sign.
6. Choose the next check.

## 1. Two issues with opposite answers

Two series A and B give cumulative flows in millions from 1 January through 31 March and 30 June. For each issue separately the populations, units and definitions agree and the first three months in the June amount use the same basis as March. The flows add over time. Take the difference between A and B for the second quarter.

| Issue | A through March | A through June | B through March | B through June | Second quarter A less B |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 100 | 260 | 90 | 240 | 160 − 150 = +10 |
| Corrected | 130 | 260 | 90 | 240 | 130 − 150 = −20 |

Establish the amounts from separately retained, verified issues. If a reader silently restores the old March figure, a control that takes March from that same reader will also expect +10. They can agree exactly on the wrong issue. If there is no evidence that the corrected March belongs with June, even −20 lacks support as a quarterly comparison.

Keep the calculation fixed. Change three things about the request to the replacement reader. Write one digit per choice in this order.

| Digit | 0 | 1 |
| --- | --- | --- |
| x, requested issue | Original | Corrected |
| y, input | File | Stream with the same contents |
| z, execution | Uninterrupted | Restart at a specified checkpoint |

For a restart use the same preparation each time, including an old March value in earlier history. In every case the task is to recover the requested issue. Assume a fixed reader version, all eight cases allowed, repeatable behaviour under these conditions and an answer in each case. Missing output and refusal require separate checks.

## 2. What four passes establish

Compare the exact number returned after calculation with the independent expectation.

| Case | What was exercised | Expected | Observed |
| --- | --- | ---: | ---: |
| 000 | Original file, uninterrupted | +10 | +10 |
| 011 | Original stream, restarted | +10 | +10 |
| 101 | Corrected file, restarted | −20 | −20 |
| 110 | Corrected stream, uninterrupted | −20 | −20 |

Choose any two columns of digits. Read down those columns and the pairs 00, 01, 10 and 11 each appear exactly once. This is **pairwise coverage**. Four cases are the minimum because a single pair of columns already needs four different rows.

Suppose a defect always gives a wrong number whenever a corrected issue arrives on a stream, regardless of restart. Case 110 would expose it. The same argument works for any specified values of any two digits, or of just one. These four passes rule out any condition of that kind **sufficient by itself to force a wrong number**.

Now suppose every restarted stream restores the old March figure and the other paths read the requested issue. In 011 that figure happens to be right. In 111 the reader would return +10 instead of −20. No checked result changes. The other four cases, 001, 010, 100 and 111, also cover every pair once and would expose this failure. A report of coverage without the actual cases cannot tell the analyst which comparison took place.

## 3. What if errors can cancel?

Let e be the reported difference minus its correct value, in millions. Write e(101) for the error on case 101. First suppose each setting adds a fixed amount to the error, independently of the other settings. With a constant a and increments p, q and r this means

**e(x,y,z) = a + px + qy + rz.**

Adding the errors in 011, 101 and 110 counts each increment twice and the constant three times. Subtract the error in 000 and divide by two. This gives

**e(111) = [e(011) + e(101) + e(110) − e(000)] / 2.**

Under this assumption the four exact passes settle the missing comparison. The assumption needs its own grounds. For example, separately verified stages could each add a fixed offset with no other changes to the calculation. Merely fitting the four answers gives no check on that explanation.

Now allow an additional amount for each pair of settings. A contribution from a pair can disappear when combined with other contributions. Consider

**e(x,y,z) = 30xy + 30xz − 30x.**

There is no term involving all three settings together. With x equal to zero the error vanishes. In 101 and 110 one positive term cancels the negative term. In 111 both positive terms apply, leaving +30. In 100 the error is −30. The same four passes fit both a perfect reader and this one.

An error made up of pair contributions need not produce a failure whenever either pair occurs. That is why the guarantee in section 2 survives this counterexample.

## 4. Can seven answers settle the eighth?

Suppose the error is any sum of a constant, individual effects and pair effects. For binary choices a term depending only on x and y can take any four values. In the following equality it occurs once on each side for every choice of x and y. The same cancellation works for the other two pairs and for simpler terms.

**e(111) + e(100) + e(010) + e(001) = e(110) + e(101) + e(011) + e(000).**

Thus knowing the other seven errors fixes e(111). This equality is also the only restriction on the eight numbers under this model. To see why, set the constant from 000. Choose the three individual increments to match 100, 010 and 001. At 110, add the amount still missing there times xy. Do the same at 101 with xz and at 011 with yz. None of these additions changes an earlier fit. The equality now fixes the last value.

If even one other case is missing, increase e(111) by any amount. Increase the other missing error by the same amount if it is on the opposite side of the equality, or decrease it by that amount if it is on the same side. All observed values stay fixed and the equality still holds. So **all seven other cases are necessary for this indirect inference** without further limits.

If an extra error can occur only in 111, it can have any size even after seven exact passes. A branch that restores an obsolete value only for the corrected stream after a restart would do just that.

## 5. Does a small tolerance protect the conclusion?

Suppose the control retains only a pass whenever the absolute error is at most b million. Treat errors as real amounts before rounding. Take b = 3. Must the reader still report that A is below B on the corrected issue?

| Error assumption | Passes available | Largest possible absolute error at 111 | Possible reported difference in millions |
| --- | --- | ---: | ---: |
| Fixed increments | The four in section 2 | 2b = 6 | −26 to −14 |
| Individual and pair effects | All seven other cases | 7b = 21 | −41 to +1 |
| Unrestricted | All seven other cases | No finite bound from these passes | Either sign or zero |

For the first line put +b at the three cases with two ones and −b at 000. The formula in section 3 gives +2b. This is attainable with a constant of −b and three increments of b. For the second line put +b on the right of the equality and −b at the three known positions on the left. The construction in section 4 realizes +7b. Reversing all errors gives the other endpoints. The triangle inequality rules out larger magnitudes.

With pair effects, a strict negative result follows from these seven passes alone exactly when **7b < 20**. At equality the reader can give zero. Keeping the signed errors instead of pass marks can make the answer much sharper. If all seven are +3, the missing error is also +3 and the reported difference is −17. A correct sign alone still falls short of a promise to recover the exact amount.

## 6. Which check is worth doing next?

If the only live question is 111 and the exact history can be recreated safely, check 111 directly against the retained issue. One further exact comparison settles that numerical case under repeatability. Inferring it via section 4 would require three more comparisons after the first four, plus evidence for the restriction on errors. Indirect reasoning is useful when that particular case is costly or unavailable and the restriction has independent support.

If the task covers every allowed combination and there is no such support, any omitted case can hide an arbitrary discrepancy. Eight exact comparisons cover this small, fixed list. They establish nothing about other restart points, changes of version or concurrent writes. A successful result on one attempt cannot rule out a timing-dependent failure on the next.

Finally, inspect the issue identity, qualifications and effects separately. A reader that opens the wrong issue but returns the right amount can pass every numerical check. A restart used for comparison must also respect the original effect boundary. Replaying a read supplies no permission to send a second copy of a report.

## Related reading

- [Compatibility for a specific use](01-Provider-compatibility-for-a-specific-use.md) identifies which requests and consequences a replacement must preserve.
- [Testing a calculation against its inputs](../../01-Stratbox/07-Data-roles-and-transformations/02-Testing-a-calculation-against-its-inputs.md) explains how two checks can share the same mistake.
- [Evidence for a source use](../../01-Stratbox/07-Data-roles-and-transformations/08-Evidence-for-a-source-use.md) asks what can be reconstructed when the history of the inputs is itself incomplete.
- [Replacement after an interrupted transfer](../02-Provider-guarantees-and-limits/01-Replacement-after-an-interrupted-transfer.md) separates the next read from the outcome of an earlier delivery.
