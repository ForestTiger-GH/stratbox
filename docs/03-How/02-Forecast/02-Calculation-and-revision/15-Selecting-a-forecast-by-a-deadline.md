# Selecting a forecast by a deadline

**Keep the alternatives, their amounts and their readiness times together for each decision.** An editor taking the first usable answer can select a mean of 105 or 95 even when each method averages 100 and wins the same number of races.

**Target Forecast procedure.** Compare an actual selection with authorized alternatives. Use exact minutes and millions below. A later evaluation does not change the answer that was available for issue.

## Contents

1. Set the decision clock and the fallback.
2. Recover the eligible alternatives.
3. Check what separate timing summaries lose.
4. Evaluate waiting against a cost or deadline.
5. Reconstruct the actual choice after interruption.

## 1. When can this editor act?

**A1 · Define readiness.** Under [DN-01](../../../02-What/02-Forecast/02-Facts-and-calculations/24-Choosing-a-forecast-before-a-deadline.md#1-which-figure-arrived-in-time) identify editor, target, information cutoff, common start, clock precision, necessary checks, visibility, selection policy, deadline, equality rule and authorized fallback. Record when the answer was produced and when this editor could actually use it. If two time ranges overlap, keep all feasible choices unless the policy establishes a tie or reliable order.

In this example accept the first usable result through the end of minute four inclusive. Assume both candidates are eligible once ready, each amount is visible at that time and the editor can act immediately. A result awaiting review is still pending. If a necessary action consumes time, include it before checking feasibility.

## 2. Which answers were ready together?

**A2 · Decide each case before averaging.** Under [DN-02](../../../02-What/02-Forecast/02-Facts-and-calculations/24-Choosing-a-forecast-before-a-deadline.md#1-which-figure-arrived-in-time) take an outcome of 100 for all four cases.

| Case | A minutes | B minutes | A amount | B amount | First ready | Wait for both and average |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2 | 90 | 90 | A, 90 at 1 | 90 at 2 |
| 2 | 1 | 4 | 110 | 90 | A, 110 at 1 | 100 at 4 |
| 3 | 3 | 2 | 90 | 110 | B, 110 at 2 | 100 at 3 |
| 4 | 3 | 4 | 110 | 110 | A, 110 at 3 | 110 at 4 |

Preserve any late member against its original case. The first-ready sum is 420 over four cases. A won three. Waiting requires separate permission to combine the two predictions.

## 3. Can the race be recovered from aggregate reports?

**A3 · Change the pairing.** For [DN-03](../../../02-What/02-Forecast/02-Facts-and-calculations/24-Choosing-a-forecast-before-a-deadline.md#2-what-does-an-average-hide) reverse the four pairs of times while keeping the amounts in place. The pairs are now (3, 4), (3, 2), (1, 4) and (1, 2). The chosen amounts are 90, 90, 90 and 110. A still wins three races. Each method averages 100 at each of its own delays in both histories.

Under [DN-04](../../../02-What/02-Forecast/02-Facts-and-calculations/24-Choosing-a-forecast-before-a-deadline.md#2-what-does-an-average-hide) use forecast less outcome. The selected mean signed error changes from +5 to −5. The mean absolute error remains ten for either first-ready history and either single method. Without the association between each amount and both readiness times, even the direction is uncertain.

## 4. Is waiting worthwhile?

**A4 · Evaluate an admissible alternative.** For [DN-05](../../../02-What/02-Forecast/02-Facts-and-calculations/24-Choosing-a-forecast-before-a-deadline.md#3-what-would-waiting-cost) use the original table with negligible additional preparation time. Always taking A costs two minutes on average and ten in mean absolute loss. Taking the first usable answer gives 1.75 minutes and ten. Waiting to average both gives 3.25 minutes and five. Separately account for any ongoing work, capacity and charges after an early choice. Early selection need not stop a calculation.

Under [DN-06](../../../02-What/02-Forecast/02-Facts-and-calculations/24-Choosing-a-forecast-before-a-deadline.md#3-what-would-waiting-cost) with a penalty of c millions per minute, waiting saves five at an additional 1.5c. It wins below c = 10/3 and ties there. A hard deadline changes feasibility. Through minute three inclusive, waiting alone misses cases 2 and 4. Scoring only 1 and 3 changes the [population](13-Ranking-forecasters-with-missing-cases.md).

Suppose the editor may wait through minute three and then use the sole eligible answer if necessary. The outcomes of that policy are 90, 110, 100 and 110 at minutes 2, 3, 3 and 3. The means are 2.75 minutes and 7.5 absolute loss. Compared with first ready, this policy saves 2.5 at one extra minute. If the editor needs time to prepare a fallback, recalculate the last safe decision point.

## 5. What was actually selected?

**A5 · Reconcile the decision.** Under [DN-07](../../../02-What/02-Forecast/02-Facts-and-calculations/24-Choosing-a-forecast-before-a-deadline.md#4-which-choice-can-be-reconstructed) preserve the active rule, allowed options, amount and time chosen, actor, any override, pending arrivals and the connection with the issue. After a lost reply check the authoritative selection and issued representation before trying again. A candidate completed after the deadline can inform another comparison. It cannot prove what was available earlier or change a prior issue.

Under [DN-08](../../../02-What/02-Forecast/02-Facts-and-calculations/24-Choosing-a-forecast-before-a-deadline.md#4-which-choice-can-be-reconstructed) distinguish verified replay, feasible bounds and alternative policies. If only marginal reports remain, retain the two histories as witnesses to ambiguity. Reopen eligibility when the audience, decision time, required review or [use of earlier scores](14-Recovering-the-use-of-earlier-errors.md) changes. Preserve independent evidence of prior delivery and leave any missing choice unresolved.

**FIXED.** A timely calculation becomes a candidate only after all checks for that decision. Preserve the alternatives at each original opportunity.

**BOUNDED_OPEN.** The authorized editor can select first ready, wait for both or use an explicit fallback. Move the deadline across minute four and test whether the original population can still be served.
