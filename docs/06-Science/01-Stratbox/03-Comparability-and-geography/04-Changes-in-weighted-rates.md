# Changes in weighted rates

**Both group rates can fall while the portfolio rate rises from 4.6% to 8.4%.** Even with both sets of group weights, the two portfolio rates alone cannot establish that both groups cut their rates. Two different accounts of the change can support the very same headline.

The examples use exact, invented closing balances and comparable annual rates. They explain changes in a weighted average. A causal explanation of who moved, why prices changed or what a borrower would have paid requires other evidence.

## Contents

1. Recover a reversal from the balances behind the weights.
2. Test whether a published average determines the group changes.
3. Divide a change between rates and composition under different questions.
4. Handle a new group with no earlier rate.
5. Separate the growth of balances from the change in the average rate.

## 1. The exposures behind the mean

Take two disjoint groups covering the outstanding balance at each of two closes. Each rate describes its group on the same basis, weighted by that balance. All balances are in billions of a common currency.

| Group | Earlier balance | Earlier rate | Later balance | Later rate |
| --- | ---: | ---: | ---: | ---: |
| A | 90 | 4% | 12 | 3% |
| B | 10 | 10% | 108 | 9% |
| Total | 100 | 4.6% | 120 | 8.4% |

Divide each balance by its own column total. The shares move from (0.9, 0.1) to (0.1, 0.9). In percentage units the earlier average is 0.9 × 4 + 0.1 × 10 = 4.6. The later one is 0.1 × 3 + 0.9 × 9 = 8.4. The increase is 3.8 percentage points, or 380 basis points. Relative to the earlier rate the increase is about 82.61%.

Both rates fell by one point. Applied to the earlier balances they would have brought the average down to 3.6%. At those new rates, moving eight tenths of the weight toward the group with the six-point higher rate adds 4.8 points. Together the changes give −1 + 4.8 = 3.8 points.

The calculation depends on the exposure. If the question concerns new contracts signed during a month, the two closing balances alone do not supply their volumes. Even a perfectly reconciled closing rate may fail to answer that question.

## 2. A second explanation for the same 8.4%

Suppose the group rates for the later date have disappeared. The later balances, the portfolio rate and the complete earlier table survive. Call the two unknown rates x and y in percentage units. The final average requires

```text
0.1x + 0.9y = 8.4
x + 9y = 84
```

As a test, restrict both rates to whole percentages from 0 to 15. Then 69 ≤ 9y ≤ 84, so y is either 8 or 9. There are exactly two possibilities.

| Later A | Later B | Change in A | Change in B | Average using earlier weights |
| ---: | ---: | ---: | ---: | ---: |
| 3% | 9% | −1 point | −1 point | 3.6% |
| 12% | 8% | +8 points | −2 points | 11.6% |

Under the second account, replacing the rates alone on the original portfolio adds seven points. The weight shift then subtracts 3.2 points. The same 8.4% now supports the opposite sign for **each** contribution in this order.

On this grid either exact later group rate settles the matter. Without the grid there can be many more possibilities. For instance, 7.5 and 8.5 also fit. With real-valued rates still limited to [0,15], B must have fallen because 84/9 is below 10. Allowing a negative rate for A breaks that inference. Rates of −6 and 10 give the same average with B unchanged. The evidence needed for “both fell” is stronger than the evidence for “B fell”.

A correction from the first account to the second leaves the displayed aggregate unchanged. The table, the example explaining the change and any sentence about both groups need review. A check comparing only the two published averages would miss the correction.

## 3. The order of substitution

Use a third possible issue. Keep both sets of balances and the original rates. This time the later rates are **3% and 8%**. The rate gap between the groups has narrowed from six to five points. Compute all four averages.

| Weight basis | Earlier rates | Later rates |
| --- | ---: | ---: |
| Earlier balances | 4.6% | 3.5% |
| Later balances | 9.4% | 7.5% |

Both paths across the table give a rise of 2.9 points. Their intermediate answers address different questions.

| Question | Contribution of rates | Contribution of weights | Check |
| --- | ---: | ---: | ---: |
| What did the rate changes mean for the original balances? | 3.5 − 4.6 = −1.1 | 7.5 − 3.5 = +4.0 | +2.9 |
| What were the rate changes worth on the final balances? | 7.5 − 9.4 = −1.9 | 9.4 − 4.6 = +4.8 | +2.9 |
| What split gives the two orders equal weight? | −1.5 | +4.4 | +2.9 |

**Why the answers differ.** For each group write its old share as w and its old rate as r. Multiply the new share by the new rate and subtract the earlier product.

```text
(w + Δw)(r + Δr) − wr = w Δr + r Δw + Δw Δr
```

Summing the last term gives the interaction. Here it is (−0.8)(−1) + (0.8)(−2) = −0.8 point. Using the original basis twice gives −1.1 and +4.8. Showing the interaction separately then gives −1.1 + 4.8 − 0.8 = 2.9. The first path puts the interaction in the weight contribution. The second puts it in the rate contribution. Averaging the paths splits it equally. Adding the interaction again to the averaged split would give 2.1, a double count.

For the first two issues in section 2 the equal-order splits are (−1, +4.8) and (+3, +0.8). To check the second, the changed rates contribute +7 on the original weights and −1 on the final weights. Their average is +3. The remaining +0.8 belongs to composition under this convention.

A named question can select one path. A symmetric description requires both crossings to be admissible. A rule available only to one class of borrowers may have no defensible application to the earlier population. If neither crossing can be interpreted, a difference between two reported endpoints may be the strongest answer.

## 4. Entry without a prior rate

Return to the first case with final rates 3% and 9%. In a separate scenario a new group C takes one fifth of the final portfolio at 6%. The final shares are now 0.08, 0.72 and 0.20. The aggregate becomes

```text
0.08 × 3 + 0.72 × 9 + 0.20 × 6 = 7.92
```

Among continuing groups alone the final shares are 0.08/0.80 and 0.72/0.80. Their average is still 8.4%. The movement from 4.6% to 8.4% adds 3.8 points. Including the entrant then subtracts 0.48 point, leaving a rise of 3.32 points. These two steps need no earlier rate for C.

For a symmetric split over **all** groups, try to apply the earlier rates to the later weights. Call C's missing earlier rate z. The crossed mean is 0.08 × 4 + 0.72 × 10 + 0.20z = 7.52 + 0.20z. Every z leaves the observed earlier average unchanged because the earlier weight was zero. Yet the rate contribution averaged over the two orders is

```text
[(3.6 − 4.6) + (7.92 − 7.52 − 0.20z)] / 2 = −0.30 − 0.10z
```

Suppose separate evidence justifies a hypothetical range from 4% to 10%. At 4 the contributions are −0.70 and +4.02. At 10 they are −1.30 and +4.62. Each pair sums to 3.32. Taking −0.70 and +4.62 together would require two different earlier rates for C. Without support for the assumed range even these bounds have no standing.

With exits as well, first compare the old full set with its continuing subset at the old date. Then compare the continuing groups on their own totals. Finally add entrants at the new date. An empty intersection or a zero total on either continuing date prevents the middle comparison. A missing rate on a **positive** final share can leave even the final mean unavailable. Dropping that group answers a narrower question.

## 5. Contributions to the growth of balances

In the original two-group example, balances rose by 20 billion. A fell by 78 and B rose by 98. Match each percentage to its denominator.

| Quantity | A | B | Denominator |
| --- | ---: | ---: | --- |
| Own balance growth | −86⅔% | +980% | Each group's own earlier balance |
| Contribution to total growth | −78 points | +98 points | Earlier portfolio balance of 100 |
| Share of net increase | −390% | +490% | Net increase of 20 |

The contributions to growth sum to 20 percentage points. The net shares sum to 100%. The change in the portfolio rate requires the rates as well as the balances. If the later balances had been 12 and 88, the net change would be zero. The contributions to growth would still exist and cancel. The net shares would be undefined.

A shift in balances can reflect entry, exit, repayment, valuation or reclassification. A claim that money moved from A to B requires evidence connecting the same positions across dates. Even a perfect decomposition of the two totals leaves that history open.

## Related reading

[Populations and weights](01-Populations-weights-and-boundaries.md) · [An analyst-defined indicator](../01-Economic-measurement/05-Evidence-for-an-analyst-defined-indicator.md) · [Comparison periods and index weights](../01-Economic-measurement/03-Comparison-periods-and-index-weights.md) · [A review after a revision](../02-Publication-and-vintage-evidence/06-Attributing-a-review-to-a-revision.md)
