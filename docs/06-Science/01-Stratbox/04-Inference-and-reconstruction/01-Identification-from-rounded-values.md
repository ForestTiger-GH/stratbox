# Identification from rounded values

A printed 100 can establish the publication value exactly and still leave a threshold of 100 undecided. **A hidden quantity is identified when every admissible explanation gives it the same value and at least one such explanation exists.** A useful answer may instead be a range, an identified total, a threshold decision or an explicit statement of ambiguity.

All examples are conditional on stated numerical rules. They explain what follows from those rules. The rules for an actual issue need separate evidence.

## Contents

1. Recover possible values from a known publication rule.
2. Decide threshold questions, including ties and unattained endpoints.
3. Reconstruct related amounts under joint constraints.
4. Distinguish exact implications, conservative bounds and estimates.
5. Reassess a conclusion after a correction or a failed consistency check.

## 1. Publication precision and the inverse problem

Let a nonnegative amount x be published to the nearest multiple of a positive step h, with ties going to the larger multiple. A printed multiple p then permits

```text
max(0, p − h/2) ≤ x < p + h/2
```

At the lower tie the rule selects p. At the upper tie it selects the next multiple. Nonnegativity removes the negative part of the first interval. In units of a million with h = 1, 99.5 and 100.49 can both print as 100, while 100.5 prints as 101.

This reasoning requires the publication step, scale, admissible domain, treatment of ties and stage of rounding. A display with no decimal places could hide an unrounded stored amount. Truncation toward zero on positive amounts would permit [100, 101) for the same token. Rounding ties to the even integer instead would admit both 99.5 and 100.5 for 100. No unique interval follows from typography. If amounts are restricted to a grid, intersect the interval with that grid. Whole units in [99.5, 100.5) leave only 100.

## 2. Boundaries of a threshold claim

For a condition defined for every feasible value, ask whether at least one admissible value meets the condition, and whether at least one violates it. For a nonempty feasible set, only the first means the condition is certain, only the second rules it out, and both mean the evidence is insufficient to decide. If neither a satisfying value nor a violating one is possible, the premises are inconsistent. An incomplete search cannot establish that conclusion.

| Feasible set | What is settled under the stated unit rule | A claim still at risk |
| --- | --- | --- |
| [0, 0] | Only zero is feasible. | This depends on the evidence that forced the upper bound to zero. |
| [0, 0.5) | All values print as zero and every value is strictly below 0.5. | The underlying amount could be positive. |
| [0, 0.5] | All values are at most 0.5. | The right endpoint prints as one. A strict upper claim fails. |
| [99.5, 100.5) | Every value prints as 100 and exceeds 99. | Both 99.9 and 100.1 fit. Being at least 100 remains open. |
| [0, ∞) | All values are nonnegative. | No finite upper bound follows. A missing measurement alone may fail even to establish the sign. |

Writing down 0.5 as an upper limit discards a decisive fact unless the reader knows whether equality is possible. When using a conservative outer interval, a point inside it may still be impossible. A single feasible example can establish possibility. To establish necessity, exclude every counterexample.

## 3. Dependence between hidden amounts

Two amounts both print as zero under the unit rule. Their printed sum is exactly zero. Allow every pair from the two individual ranges. Their hidden sum lies in [0, 1). The pair (0.1, 0.1) gives a total printing as zero. The pair (0.4, 0.4) gives one. Adding printed entries and rounding the underlying total are different operations.

Now suppose two amounts x and y each lie in [4, 6] and a separate **exact** control gives x + y = T. Substitute y = T − x. Both intervals apply together, so

```text
max(4, T − 6) ≤ x ≤ min(6, T − 4)
y = T − x
```

| T | Feasible x | Consequence |
| --- | --- | --- |
| 10 | [4, 6] | The pairs (4, 6), (5, 5) and (6, 4) work. Taking both individual maxima gives an impossible sum of 12. |
| 11 | [5, 6] | Both lower bounds rise to 5. Either component can still be the larger. |
| 12 | [6, 6] | Both components are identified at 6. |
| 13 | Empty | The premises conflict. No reconstruction satisfies them together. |

The pairs listed for 10 exhaust the integer solutions. Continuous amounts also allow (4.25, 5.75). If the control 10 itself was rounded, the equality becomes a constraint on the sum, for example 9.5 ≤ x + y < 10.5. The pair (5, 5.4) now works. Treating the rounded control as exact would silently remove it.

The same issue changes quotients. Let the part be in [0, 4] and the whole in [2, 5], with part no greater than whole. Separate extremes give 4/2 = 2. The joint maximum is 1, attained for example at (3, 3). If a zero whole is feasible, the quotient may be undefined even with a zero part. Conditioning on a positive whole changes the population of admissible cases.

### A quarterly discrepancy exactly at the limit

Three monthly flows print as 3.1, 3.3 and 4.5 million. Their sum is 10.9 million. The separately published quarter reads **10.7 million**. Assume that the exact monthly amounts add to the exact quarter, with common coverage and measurement rules. All four figures are rounded independently to the nearest tenth of a million.

Each rounding can move an amount by at most 0.05. The discrepancy of 0.20 exhausts all four allowances. To attain it, every monthly amount must be at its lower tie and the exact quarter at its upper tie. There is only one possible triple.

| Item | Exact amount required | Printed amount required | Direction at the tie |
| --- | ---: | ---: | --- |
| First month | 3.05 | 3.1 | Up |
| Second month | 3.25 | 3.3 | Up |
| Third month | 4.45 | 4.5 | Up |
| Quarter | 10.75 | 10.7 | Down |

Under the rule in section 1 the quarter becomes 10.8. Under ties to even it also becomes 10.8 and each month rounds down. **Under either rule the discrepancy cannot come from rounding alone.**

To see why the rule matters, take a hypothetical rule choosing the odd last retained digit at a tie. Every printed value in the table ends in an odd digit. The same triple now works. Even a known discrepancy and a known step leave the answer open if the tie convention is unknown.

Move the printed quarter to 10.8. The triple 3.07, 3.27, 4.47 sums to 10.81 and gives the requested four readings under all three rules. No tie is involved. Conversely, displaying the quarter as a whole number makes 10.7, 10.8 and 10.9 look alike. A matching display cannot qualify the hidden amounts.

A failed test challenges the joint assumptions. A separately adjusted quarter, a different revision or a quarter formed by adding the already rounded months requires a different comparison. Preserve the reported figure and the reconstructed result while checking those premises.

## 4. Inference, bounds and point selection

Two closes each printed as 100 have printed change zero. If any two values in [99.5, 100.5) can occur together, their true difference lies strictly between −1 and 1. Neither extreme is attained. A common constraint that the two closes are equal would give an exact zero. A wider bound can be valid yet insufficient for the decision.

For a proposed range, check separately that no admissible value lies outside, that claimed endpoints are attainable or approached as stated, and that any claimed interior values are possible. Bounds alone can conceal gaps, particularly for integer quantities. A narrow numerical search can exhibit feasible examples. Failure to find a counterexample in that search cannot by itself prove a sharp bound.

Selecting (5, 5) when T = 10 because it minimizes the absolute gap between the parts is a reproducible decision. It adds a preference for balance. The observations equally allow (4, 6). A statistical estimate needs an account of why the assumed distribution or loss criterion is appropriate. A feasible range carries no probability of coverage for a future outcome. Reformatting an estimate to more decimal places supplies no new evidence.

A simple outer bound may settle a question cheaply. If every possible value is below the decision threshold, recovering exact extrema buys nothing for that decision. If the bound straddles the threshold, seek a sharper joint argument, obtain new evidence or leave the answer open. The cost of the stronger claim depends on all the relations that have to hold simultaneously.

## 5. Corrections and conflicting evidence

Changing T from 10 to 11 leaves the printed component ranges unchanged and invalidates the previously feasible pair (4, 6). Recheck every conclusion that used feasibility, including ratios, rankings and decisions about the smaller component. Retain the former conclusion with its original control.

When T = 13, first check units, sign, rounding stage, perimeter, duplicates, omissions and whether the control and components belong to compatible issues. A relaxed constraint may recover a useful scenario. Identify exactly which premise was relaxed and how the result changes. A solution to that scenario cannot establish consistency of the original evidence. An unfinished search, a proved contradiction and several equally feasible reconstructions warrant three different reports.

## Related articles

- [Populations, weights and boundaries](../03-Comparability-and-geography/01-Populations-weights-and-boundaries.md)
- [Quarterly flows from cumulative amounts](../01-Economic-measurement/01-Quarterly-flows-from-cumulative-amounts.md)
