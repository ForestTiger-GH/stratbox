# Seasonal adjustment and endpoint revisions

A flow rises from 100 in September to 103 in October. **Relative to one seasonal reference it rises by about 0.98%. Relative to another it falls by about 2.83%.** Even with a fixed rule, the sign can change twice as later observations arrive.

The example uses invented monthly flows and a simple estimate of a recurring transition. Its arithmetic is exact. It isolates choices a reader also faces when examining a full seasonal decomposition. It gives no estimate of the quality of a particular filter.

## Contents

1. Decide which movement the comparison should retain.
2. Separate a change of seasonal reference from a later estimate.
3. Check what the calendar and the supplied dates can identify.
4. Distinguish the outputs and evidence of X-11 and SEATS.
5. Test revisions at the time relevant to the reader.

## 1. Which movement remains?

The reported amount increased by 3%. An analyst asks whether that is strong for October. Suppose comparable transitions have a stable multiplicative pattern. Denote by b the expected October amount per 100 units of September activity. A simple relative excess is

```text
observed October / (observed September × b / 100) − 1
```

With a September amount of 100 the sign depends on whether b is below or above 103. The excess is a comparison with an expected transition. Estimating a whole seasonally adjusted level series requires more information. A typical October change can contain trend and a changing number of working days. Here assume the secular growth contribution is zero and calendar exposure is comparable. If those assumptions fail, the reference can still describe past transitions but loses its clean seasonal interpretation.

A calendar-only comparison removes specified differences in exposure. A seasonally adjusted series removes an estimated recurring seasonal effect and may also remove calendar effects under a stated convention. A trend-cycle estimate smooths further and may suppress genuine short-run surprises. A publisher's adjusted series has its own definition and issue. Check which of these quantities the two operands represent.

## 2. A change of rule and a change of evidence

Four earlier October amounts per 100 in September were 98, 98, 106 and 106, in that order. Treat each comparable year equally. Keep the target pair out of the reference. Consider two claims about comparability made before looking at the target.

- A stable process supports pooling all four, giving b = 102.
- A separately documented permanent change before the last two years supports pooling only observations in the new regime, giving b = 106.

A break needs evidence beyond the preferred sign. A shorter history also sacrifices precision. With no defensible way to resolve the two premises, report the sensitivity.

Now suppose the next year's transition is 113. Both models admit it to a **retrospective** estimate of the original target. The following year's transition is 95. Retain every comparable year under each rule.

| Information through | All comparable years, b | Relative excess | After the break, b | Relative excess |
| --- | ---: | ---: | ---: | ---: |
| Target October | 408/4 | +1/102 | 212/2 | −3/106 |
| One later October | 521/5 | −6/521 | 325/3 | −16/325 |
| Two later Octobers | 616/6 | +1/308 | 420/4 | −2/105 |

Each excess is a fraction. Multiply by 100 for percent. The first column of excesses runs from +0.98% to −1.15% to +0.32%. Looking only at the first and last estimates misses the period when the same rule pointed down.

Read **across** a row to compare rules with equal access to history. Read **down** a column to compare information sets with one rule. Suppose the only saved answers are the upper left excess and the middle right excess. Attributing the entire difference to the new observation assumes the break had no effect. To isolate a path, first change the rule at the original date and then add the new observation, or take the steps in the other order.

The change of rule costs about 3.81 percentage points at the first date and 3.77 at the second. The totals along both paths agree. The contributions differ. Compare all four corners before claiming an order-independent split. A change in the raw figures introduces yet another comparison.

## 3. A calendar that cannot answer the question

Imagine quarterly measurements with a recurring fourth-quarter effect. In every historical year there was also exactly one extra operating day in the fourth quarter and none elsewhere. Suppose the excess over a known baseline is six units in each fourth quarter and zero otherwise.

An additive model attributes a units to the quarter and b units per extra day. Every observation gives either zero or the same restriction, `a + b = 6`. The explanations (6, 0), (2, 4) and (0, 6) all fit perfectly. All can leave zero residuals. In a fourth quarter with **no** extra day they predict excesses of six, two and zero respectively. Ten more years on the same calendar add no separating information. An otherwise comparable fourth quarter with no extra day and excess two would identify (2, 4) in this exact model. With noise, other shocks or a changed definition that observation requires further evaluation.

For an actual flow, identify operating days, holidays, transferred workdays, closures, geography and coverage. For a closing stock the observation day and settlement convention can matter more than the count of days. Know which calendar edition was available, how normal exposure was centred and which future values the estimation used. A missing calendar is different from a calendar showing no exception.

**Check the grid independently.** Assume six months from January through June were expected. Drop March and supply five surviving values with January as a starting label. The regenerated axis runs from January to May. April, May and June have each moved back one month. An engine returning the exact five submitted positions passes a length and label comparison with its input. Comparing the original dates with the six required months exposes the loss.

Dropping position i from a run of n months in this way mislabels n − i surviving values. Over all six single omissions the counts sum to 15. A missing June shifts none and still fails coverage. A dated gap with an explicit estimation treatment keeps the evidence needed to assess that treatment. A compressed sequence loses it.

## 4. Reading a fitted series

In an X-13ARIMA-SEATS analysis, the program name alone leaves choices open. An analyst can examine calendar and intervention regressors with a time-series error model, then compare two distinct decompositions. For a concrete comparison suppose both take the same positive monthly flows, logarithms, the same estimation interval and the same treatment of exceptional events.

| Decision | X-11 | SEATS |
| --- | --- | --- |
| Source of the components | Successive moving-average filters | Signal extraction using a fitted time-series model |
| Specific questions | Which filters, treatment of extreme values and endpoint extensions were used? What did the filter diagnostics show? | Was a decomposition feasible for the model used? Were the model or components approximated or replaced? |
| Evidence to compare | Adjusted history, seasonal factors, trend, irregular movements and filter diagnostics | Adjusted history, model components, trend, irregular movements and decomposition diagnostics |

Check the actual sample, treatment of prior adjustments, definition breaks, estimated specification, convergence and warnings. For a logarithmic fit a zero or negative value defeats the specified transform. An additive treatment of valid signed values would require a separately justified model. Three years of monthly data offer at most three observations for each calendar month before gaps or breaks. Seven years offer at most seven. Neither count by itself establishes a stable pattern.

An adjusted series can show little remaining seasonal evidence while model residuals still contain a working-day pattern. Record which series and effect each diagnostic examined, its precision, result and availability. An unavailable test provides no favourable evidence. A normal process exit cannot replace a missing output or override a reported estimation error. Check that the component tables belong to this run, match its historical dates and units and distinguish actual model extensions from the requested lengths. Model-generated future values can assist filtering. They are separate from observations and from a forecast submitted for review.

**Order matters.** Suppose a total of 200 consists of two equal flows. Divide the total by a seasonal factor of 1.25 to get 160. Dividing the components by 1 and 1.5 gives a sum of 166⅔. Even using the arithmetic mean of those factors for the total leaves a gap. A direct fit targets the aggregate. Indirect adjustment preserves a chosen component identity if coverage and weights support it. Weak component evidence can undermine that route. Hold the last observation fixed when comparing a quarterly fit with a sum of adjusted months. Including an extra October in one fit confounds frequency with later information.

## 5. Which revision matters?

For an adjusted monthly growth rate take both adjacent levels from the **same fit**. An earlier fit gives September 100 and October 101. A later fit gives September 104 and October 103. The revised movement is −1/104, about −0.96%. Mixing the old September and new October gives a spurious +3%. Retain the original +1% with its original estimate.

Fix a waiting time before comparing methods. With available histories ending at months 60 through 82, evaluate first estimates ending at 60 through 81. A wait of one month allows 22 comparisons. A wait of twelve permits only months 60 through 70, or 11 comparisons. A change of the median can reflect the changing set of months. Compare common origins to isolate the horizon effect, then disclose which recent months fall outside that comparison.

Truncating today's raw series tests the effect of later observations under the chosen estimation rule. To recover a real decision, use the data editions, calendars, transformations, actual review evidence and rights available then. Re-estimating parameters under fixed rules, choosing a model again, reviewing periodically after a shock and reusing projected factors until expiry can each produce a different revision history. Reconsider all estimates depending on a changed input before limiting the review to the last displayed point.

## Related reading

- [Standard comparisons and missing months](../01-Economic-measurement/06-Standard-comparisons-and-missing-months.md)
- [Information available at a cutoff](../02-Publication-and-vintage-evidence/01-Information-available-at-a-cutoff.md)
- [Common movements and selected correlations](02-Common-movements-and-selected-correlations.md)
- [Availability of past forecast errors](../../02-Forecast/01-Assumptions-and-information-sets/04-Availability-of-past-forecast-errors.md)
