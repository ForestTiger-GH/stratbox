# Pairing returns across calendars

**Two scatter plots can contain nine points with exactly the same ending dates and describe different movements.** A return belongs to an interval. Matching only the last close can pair a one-session movement with a movement that began a session earlier.

This example uses invented index and security quotations, trading calendars and a split. The comparison is descriptive. It assumes the same currency and closing instant, no distributions and known quotation conventions. It gives no estimate for a real security.

## Contents

1. Recover both calendars and a common quotation basis.
2. Build the consecutive intervals before pairing observations.
3. Calculate a line from the seven matched movements.
4. Reproduce the two sets of nine and a tenth point.
5. Check what changed when the graph or the economic question changed.

## 1. Prices, closures and a missing close

The columns are days in April 2024. Weekends have no sessions. C means a scheduled closure. M means a scheduled close whose price is missing. In the example, both markets close on the 3rd, only the security closes on the 5th and only the index closes on the 16th.

| Day | Index | Security as quoted | Security on the original share basis |
| ---: | ---: | ---: | ---: |
| 1 | 100 | 50 | 50 |
| 2 | 102 | 51.5 | 51.5 |
| 3 | C | C | C |
| 4 | 101 | 51 | 51 |
| 5 | 103 | C | C |
| 8 | 105 | 52 | 52 |
| 9 | 104 | 51.5 | 51.5 |
| 10 | 107 | M | M |
| 11 | 106 | 53 | 53 |
| 12 | 108 | 54 | 54 |
| 15 | 109 | 27.5 | 55 |
| 16 | C | 28 | 56 |
| 17 | 110 | 28.5 | 57 |
| 18 | 109 | 28 | 56 |
| 19 | 112 | 29 | 58 |

A two-for-one split takes effect before the 15th. The holder of one old share now has two. Multiply all later quotations by two to measure what the original holding is worth. The move from the 12th to the 15th is 54 to 55, about +1.85%. Comparing 27.5 with 54 directly gives about −49.07%. The error would enter one return and affect the fitted line through all seven observations.

## 2. Two endpoints for each point

On each calendar start with successive **scheduled** sessions. A scheduled closure creates no expected price. A missing price invalidates the interval into that close and the interval out of it. The security therefore has no usable 9–10 or 10–11 return. The 11th can still start a valid 11–12 interval.

Compute a simple return in percent as 100 × (end price / start price − 1). Retain a pair when the two starts and the two ends coincide. These are the seven pairs, shown rounded. Use the original prices above for calculations.

| Interval | Index return x | Security return y |
| --- | ---: | ---: |
| 1–2 | 2.0000 | 3.0000 |
| 2–4 | −0.9804 | −0.9709 |
| 8–9 | −0.9524 | −0.9615 |
| 11–12 | 1.8868 | 1.8868 |
| 12–15 | 0.9259 | 1.8519 |
| 17–18 | −0.9091 | −1.7544 |
| 18–19 | 2.7523 | 3.5714 |

The shared closure permits 2–4 on both calendars. A rule requiring consecutive calendar days would discard it and the Friday-to-Monday return of 12–15. Neither closure implies a zero return on the omitted date.

## 3. A line through the seven movements

For a least-squares line with a constant, subtract each series mean. Denote the sums of squared centered values by Sxx and Syy and the sum of centered products by Sxy. Use b = Sxy / Sxx for the slope, a = mean y − b × mean x for the intercept and R² = Sxy² / (Sxx × Syy) for this one-factor fit with positive variations.

The means are approximately 0.674735 and 0.946182. The three sums Sxx, Syy and Sxy are about 15.500214, 27.422641 and 20.097810. Thus the fitted security movement is 0.071310 + 1.296615x, in percentage points, with R² about 0.950278. A one percentage point increase in the index return corresponds to about 1.30 percentage points more fitted security return within this descriptive comparison.

Two points near (−1, −1) correspond to different intervals. A dot representing both on a small display still stands for two observations in this calculation. A reader checking a possible outlier needs the interval and both quoted prices behind each coordinate.

## 4. The same nine ending dates

Compare two ways of admitting two more points. Both sets end on 2, 4, 8, 9, 12, 15, 17, 18 and 19.

| End | Pair consecutive returns by end alone | First restrict to dates when both markets were scheduled to close |
| --- | --- | --- |
| 8 | Index 5–8, security 4–8 | Both 4–8 |
| 17 | Index 15–17, security 16–17 | Both 15–17 |

On the 8th the security gains 100 × (52 / 51 − 1) ≈ 1.96%. The index gains about 1.94% from the 5th but 3.96% from the 4th. The second method measures movements between successive common scheduled closes. It deliberately extends an interval in one market. The first method preserves each market's individual session step but compares different elapsed intervals.

The common schedule includes the 10th even though its security price is absent. If the reader instead retains only dates with two observed prices, 9–11 becomes a tenth interval. Its endpoints support the two-day movement. They do not reveal either security return on the missing intermediate close.

| Choices before fitting | Pairs | Intercept | Slope | R² |
| --- | ---: | ---: | ---: | ---: |
| Consecutive sessions on both calendars, same starts and ends | 7 | 0.071310 | 1.296615 | 0.950278 |
| Match only the ending date | 9 | 0.092268 | 1.258105 | 0.930238 |
| Common scheduled closes, keep the break | 9 | 0.390993 | 0.906313 | 0.600385 |
| Common observed closes, bridge the break | 10 | 0.441882 | 0.929727 | 0.609678 |

The first criterion is appropriate for matching two individual session movements over exactly the same interval. The common schedule can be appropriate for a holder measuring returns only at joint closes. Picking the highest R² after looking at the results would change the selection procedure.

## 5. A different measurement

Retain the seven original pairs but omit the adjustment. The slope falls to about 0.471329 and R² to 0.001596. Using the correct adjustment but measuring 100 times the natural logarithm of each price ratio instead gives 1.294436 and 0.950024. Logarithms need positive ratios. Log returns add across consecutive intervals, while simple returns compound by multiplying the gross ratios.

Another tempting plot pairs the eleven common **levels**. With the adjusted security price as the vertical coordinate it gives slope 0.647436 and R² of 0.931134. Its slope is in currency units per index point. It cannot answer how two percentage movements relate. Similar fit statistics offer no unit conversion between these questions.

For actual use, check time zones, closing times, quotation basis, distributions, currency changes and the issue available at each endpoint. A later adjustment may be right for a retrospective study and unavailable for an earlier decision. A matching date is sufficient for the timing comparison here only because the example fixed the closing instant. The intervals, adjustment, gaps and chosen horizon are part of what another reader needs to repeat the calculation.

## Related reading

- [Publication dates and calendar placement](../02-Publication-and-vintage-evidence/02-Calendar-placement-and-native-dates.md)
- [A relationship chosen after searching](02-Common-movements-and-selected-correlations.md)
- [What a reduced chart preserves](../../04-Desktop/01-Analytical-interaction/07-What-a-reduced-chart-preserves.md)
