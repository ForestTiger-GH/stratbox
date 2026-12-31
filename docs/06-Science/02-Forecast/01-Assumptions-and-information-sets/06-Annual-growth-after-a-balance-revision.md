# Annual growth after a balance revision

Two analysts predicted annual growth of 9% and 11% respectively for each of the next two years. The balance rose from 100 million to 120 million over the two years. One report puts the intervening year-end balance at 96 million. Another puts it at 125 million.

**The 11% forecast fits both reports better under the annual score below. If all we know is that the balance was between 96 and 125 million, the 9% forecast can win.** The difference turns on which balances the evidence allows. A third question, who came closer to total growth over the two years, already has an answer.

## Contents

1. Recover both rates from the same observation.
2. Locate the two ties and the change of winner.
3. Bound the advantage without observing the exact balance.
4. Change the weights, the loss or the forecast horizon.
5. Check whether the two rates belong to the same history.

## 1. Two rates from one balance

Assume both analysts issued their paths at the same time, before the two years. The balances are positive closing stocks on the same perimeter, in the same currency and on the same accounting basis. Use unrounded amounts in millions. Let x be the intervening balance. For the main comparison use the same x in both annual calculations.

| Annual growth | Calculation in percent | At x = 96 | At x = 125 |
| --- | --- | ---: | ---: |
| First year, u | 100 × (x / 100 − 1) = x − 100 | −4 | 25 |
| Second year, v | 100 × (120 / x − 1) = 12000 / x − 100 | 25 | −4 |

An upward correction to x raises the first year's growth and lowers the second year's growth. In the first calculation x is the closing amount. In the second it is the starting amount. If the first rate is 25%, the first year ended at 125. That leaves a fall of 4% to reach 120.

Call the 9% path A and the 11% path B. Score the two annual predictions by adding the **squared errors in percentage points**. Lower is better. At x = 96, A misses by 13 and 16 points, so its score is 169 + 256 = 425. B misses by 15 and 14, scoring 225 + 196 = 421. At 125, the rates exchange places. Each forecast has a constant rate and each year carries the same weight. Both scores survive the exchange.

## 2. Two ties inside the range

Try 110 million. The annual rates are 10% and 100/11%, or about 9.09%. Both analysts miss the first rate by one point. On the second, A misses by only 1/11 of a point and B by 21/11 points.

| Middle balance in millions | A score | B score | Lower score |
| ---: | ---: | ---: | --- |
| 96 | 425 | 421 | B |
| 100 | 202 | 202 | Tie |
| 110 | 122/121 | 562/121 | A |
| 120 | 202 | 202 | Tie |
| 125 | 425 | 421 | B |

To recover every change of winner, subtract B's score from A's. For a single rate g, the difference is `(g − 9)² − (g − 11)² = 4(g − 10)`. Add the two differences and substitute the rates from section 1.

`D(x) = 4(u + v − 20) = 4(x + 12000/x − 220) = 4(x − 100)(x − 120) / x`.

Since x is positive, the two factors in the numerator decide the order. **A wins strictly between 100 and 120.** At 100 and 120 the scores tie. Below 100 and above 120, B wins.

A reviewer who knows that one of the two reports is exact can endorse B for this score without deciding which report is right. A reviewer given only the closed interval [96,125] must allow both winners and a tie. Evidence restricting the balance to [104,116] would settle the comparison for A. Widen that last interval to include 120 and a strict win is no longer assured.

## 3. How large could the advantage be?

Each annual rate can reach −4% or 25%. Choosing −4% twice would give D = −112. Choosing 25% twice would give D = 120. Neither pair leads from 100 to 120.

Assume now that every real balance in [96,125] is possible. The largest D is **4**, attained at both ends. To see the bound, expand `(x − 96)(x − 125) ≤ 0` and divide by x. This gives `x + 12000/x ≤ 221`.

For the smallest D, subtract twice the square root of 12000 from the same sum.

`x + 12000/x − 2√12000 = (x − √12000)² / x`.

The right side is nonnegative. It reaches zero at about 109.5445 million, where both years grow at the same rate. The smallest D is therefore `4 × (2√12000 − 220)`, about **−3.644**. The two annual scores can each exceed 400 while their difference stays within these tight bounds.

If the balance can take only whole millions, the point of equality in that square is unavailable. Checking the 30 integers from 96 to 125 gives 19 wins for A, two ties and nine wins for B. These counts describe the choices allowed by that grid. They say nothing about the probability of a win.

## 4. A different meaning of accuracy

**Give the first year more weight.** Let its share be w and the second year's share be 1 − w. At equal weights the weighted average is half the previous sum. The order stays the same. At 96 the weighted difference is `4 × (15 − 29w)`. At 125 it is `4 × (29w − 14)`. B wins at both ends only when `14/29 < w < 15/29`. With 60% on year one, A wins at 96 and B wins at 125.

**Use absolute annual errors.** At 96 and 125, A misses by a total of 13 + 16 = 29 points and B by 15 + 14 = 29. At 110, A loses 12/11 points and B loses 32/11. Squaring had given extra weight to the larger miss.

**Ask for growth over the whole two years.** The actual growth factor is `(x / 100) × (120 / x) = 1.20`. The middle balance cancels. A predicted a factor of 1.09 × 1.09 = 1.1881 and B predicted a factor of 1.11 × 1.11 = 1.2321. Against 20% growth, A misses by 1.19 points and B by 3.21. A wins even when the annual score favors B.

Here each pair of predictions describes one path. If an analyst instead gives the expected growth in each year across several possible paths, multiplying the two average factors can give a wrong answer. For example, give the two paths in section 1 equal probability. Each ends at 120, but the mean growth in each year is 10.5%. Compounding those two means gives 22.1025% growth.

## 5. One record or two releases?

Suppose an assessment takes year one's closing balance from the first report and year two's starting balance from the second. It pairs −4% with −4%, producing a compounded fall of 7.84%. Reversing the editions pairs 25% with 25%, giving a rise of 56.25%.

Those pairs can answer a question about separately published rates if the release rule calls for them. They cannot describe a single path starting at 100 and ending at 120 through one common balance. To check a claimed path, recover x as `100 × (1 + u/100)` and as `120 / (1 + v/100)`. The results must agree on the assumed exact basis. With rounded rates compare the implied ranges first. A common amount supports arithmetic compatibility. Its actual use still requires evidence of the selected editions.

Keep the issued forecast fixed while changing its outcome evidence. Record which releases count, what other amounts remain possible, whether the annual rates share a balance and how the errors are scored. A missing year, a zero starting amount, a change in coverage or an updated forecast can require a different comparison. One winning path on this example establishes no general forecasting skill.

## Related reading

[Scoring forecasts with partial outcome evidence](02-Scoring-forecasts-with-partial-outcome-evidence.md) · [A revised entry and its consequences](../02-Table-interpretation/01-Comparison-of-forecast-tables.md#5-the-effective-value-and-its-consequences) · [Numerical use of an issued forecast](../03-Revision-and-agreement-semantics/02-Numerical-use-of-an-issued-forecast.md#3-one-comparison-or-a-grid)
