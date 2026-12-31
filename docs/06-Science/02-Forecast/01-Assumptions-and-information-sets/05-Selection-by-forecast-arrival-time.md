# Selection by forecast arrival time

**Two methods can each have zero mean error, even at each of their own response times, while the first forecast ready for use overstates the outcome by five million on average.** The same separate checks are also consistent with an understatement of five million. The distinction lies in which forecast wins when the methods disagree.

An analyst is assessing a rule used to select one estimate for a briefing. All the figures below are invented. The calculation measures error on a fixed set of cases. It gives no probability of a future error and assumes no particular software for selecting forecasts.

## Contents

1. Reconstruct the forecasts that reached the briefing.
2. Discover what separate timing and accuracy reports lose.
3. Bound the mean error when only some records survive.
4. Compare the cost of an immediate answer with waiting.
5. Check ties, later corrections and the evidence of the original choice.

## 1. Four forecasts for a briefing

Each month two methods, A and B, forecast the same next month's lending volume, in millions of currency units. Both start at the same instant with a common information cutoff. For each of four months the eventual outturn is exactly 100. Every forecast is eligible once its checks finish. Both are ready within the permitted four minutes.

The editor takes the first forecast ready for use. Assume the times are exact. Signed error is forecast less outturn. A positive error means an overstatement.

| Case | A ready, min | B ready, min | A forecast | B forecast | First ready | Figure used | Signed error |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 1 | 1 | 2 | 90 | 90 | A | 90 | −10 |
| 2 | 1 | 4 | 110 | 90 | A | 110 | +10 |
| 3 | 3 | 2 | 90 | 110 | B | 110 | +10 |
| 4 | 3 | 4 | 110 | 110 | A | 110 | +10 |

A alone averages 100. B alone averages 100. The briefing averages 105. Its mean absolute error is 10, exactly the same as for each method alone. Someone looking only at this last score would miss the directional difference.

Check A's forecasts when it takes one minute. They average 100. At three minutes they also average 100. The same calculation for B gives 100 at both two and four minutes. These checks group each method's errors by its own readiness. Winning also depends on the **other** method's readiness.

## 2. Identical reports with opposite errors

Suppose an archive preserves the four pairs of forecasts and, separately, the four pairs of readiness times. It loses the link between them. It also reports each method's figures grouped by its own delay. Keep all these reports, including the number of times A and B win.

Here are two ways to attach the delays to exactly the same monthly forecasts. The first is the history above. Each time pair gives A's minutes followed by B's.

| Case | Forecasts A, B | Original times | Alternative times | Original selection | Alternative selection |
| --- | --- | --- | --- | ---: | ---: |
| 1 | 90, 90 | 1, 2 | 3, 4 | 90 | 90 |
| 2 | 110, 90 | 1, 4 | 3, 2 | 110 | 90 |
| 3 | 90, 110 | 3, 2 | 1, 4 | 110 | 90 |
| 4 | 110, 110 | 3, 4 | 1, 2 | 110 | 110 |

In the alternative history each method still supplies 90 and 110 once at each of its own delays. A still wins three cases. Yet the briefing averages 95. Both changes of selection occur on disagreements.

**How much of the archive is needed here?** B wins only at the time pair (3, 2). Start with A's total of 400. Replace A's number in that single case by B's. The change is +20, zero or −20. Dividing by four gives the only possible mean errors of +5, zero and −5. Knowing which pair of figures belongs to that one time pair settles the answer. A count of wins cannot do so.

One can also count the matching histories. Arrange the four different pairs of forecasts in the four time slots. There are 24 arrangements before checking the individual timing reports. Fix the figures in slot (3, 2). In slot (3, 4) A must have its other value. In slot (1, 2) B must have its other value. Each condition allows two pairs. Exactly one choice uses the same pair twice and must be excluded. In each of the three remaining choices the last pair balances the other two time groups automatically.

Thus twelve histories survive. Three put B's higher value in the winning disagreement, three put B's lower value there and six put a tie in figures there. These are counts of possibilities. Treating them as equally likely would add an assumption.

## 3. A bound from fewer records

For any positive number of cases n with both forecasts present, let aᵢ and bᵢ be their signed errors in case i. Let W be the cases in which B supplies the chosen figure. Then

$$
\text{mean selected error}
= \text{mean error of A} + \frac{1}{n}\sum_{i\in W}(b_i-a_i).
$$

This is a substitution in a sum. It works with unequal outturns across cases if both methods are scored against the same outturn in each case. The mean is unchanged exactly when the differences on the switched cases sum to zero. Agreement on every switched case is sufficient. Opposing differences can also cancel. Equal means on the complete panel only show that the differences sum to zero on **all** cases.

Now suppose the records have lost the assignments of winners to cases. Each method's errors are either +d or −d for a fixed d greater than zero, and each averages zero. Let r be the number of B wins. Suppose B is higher than A in m cases. It must be lower in exactly m other cases because the complete sums agree. There are n − 2m ties in figures.

If **any** r cases can be assigned to B, the largest possible absolute mean selected error is

$$
\frac{2d}{n}\min(r,\ n-r,\ m).
$$

Each positive switch adds 2d. At most r switches can contribute, and only m positive switches exist. Starting instead with B's total leaves only n − r switches in the other direction. To attain the positive bound, choose B on positive differences first, then ties, then negative differences only if needed. If r exceeds n − m this last step leaves m − (r − (n − m)) = n − r net positive switches. Reverse the order to attain the negative bound.

In the briefing, n = 4, d = 10, r = 1 and m = 1. The bound is five million. The two tables show that both endpoints survive even the additional timing constraints in this example. In another archive, precedence, shared delays or a fixed choice for certain cases may exclude one or both extremes. Intermediate values need not all be possible. With two opposite disagreements, no ties and one B win, the mean can only be +d or −d.

## 4. The price of waiting

Compare three permitted editing rules in the first table. Both methods run to completion. The reported time is when the figure can enter the briefing, with negligible time to combine the values. The last rule assumes that a derived average is an acceptable forecast for the stated purpose.

| Rule | Minutes by case | Mean minutes | Mean signed error, millions | Mean absolute error, millions |
| --- | --- | ---: | ---: | ---: |
| Always take A | 1, 1, 3, 3 | 2 | 0 | 10 |
| Take the first ready | 1, 1, 2, 3 | 1.75 | +5 | 10 |
| Wait for both and average | 2, 4, 3, 4 | 3.25 | 0 | 5 |

Waiting for both gives 90, 100, 100 and 110. Compared with the first answer, the mean absolute error falls by five million at a cost of 1.5 extra minutes per case on average. If one minute carries a fixed penalty of c million in the same loss units, adding the penalty to absolute error favors waiting when 1.5c < 5. The rules tie at c = 10/3. A penalty for directional error or a different case population can change the choice.

With a strict requirement to supply a number by the end of minute three, waiting for both fails on cases 2 and 4. Both other rules meet that deadline. Scoring the average only on cases 1 and 3 would change the comparison. A fallback at the deadline would be a fourth rule. The table measures delay to a usable answer. It gives no saving in total computation.

## 5. Reconstructing the original choice

Suppose the two checks are recorded in the same minute. If true order governs and finer evidence is lost, keep both choices open in a disagreement unless a record identifies the selected submission. If the agreed rule gives A priority whenever the recorded minutes tie, that same evidence can be sufficient. Distinguish readiness from transmission, display and approval. A forecast that arrived at minute one and qualified at minute three can lose to one that arrived and qualified at minute two.

For a retrospective explanation, recover the case and horizon, both eligible submissions, their versions, common cutoff, the decisive event and clock precision, the tie and fallback rules, and the choice that was issued. A record of the issued figure and the exact outturn can suffice to score it. It may still leave the choice unexplained. Equal figures do not identify their author.

If the outturn for case 3 is later corrected from 100 to 104, the original selection of 110 stands. Its error against the correction is +6. The mean signed error falls from +5 to +4. The older comparison remains reproducible on its original evidence. The two-point error assumption in section 3 no longer holds, even though the substitution identity still does.

## Related reading

[Timing of previous forecast errors](04-Availability-of-past-forecast-errors.md) · [Scoring with incomplete outcomes](02-Scoring-forecasts-with-partial-outcome-evidence.md) · [Rankings when forecasts are missing](03-Rankings-with-missing-forecasts.md) · [Time to the first qualified result](../../01-Stratbox/05-Reproducibility-and-cost/01-Equivalent-work-and-reuse.md)
