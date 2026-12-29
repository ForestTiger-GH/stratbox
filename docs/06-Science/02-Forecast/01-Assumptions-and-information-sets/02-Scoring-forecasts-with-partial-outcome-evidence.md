# Scoring forecasts with partial outcome evidence

Two analysts predicted the same total and different allocations. **One forecast can be closer to the underlying amounts, the other closer to the published cells, and both exact on the total.** A ranking is identified by partial evidence only if the comparison gives the same order for every jointly admissible outcome and there is at least one such outcome.

The worked example concerns issued point forecasts in the same units. It illustrates the effect of the question and the information available. It establishes no general preference for a loss function or a forecasting method.

## Contents

1. Define the outcome and the eligible comparison.
2. Bound the difference between the two errors.
3. Test the order after rounding and aggregation.
4. Distinguish an observed outcome from a selected estimate.
5. Handle a correction or a missing case.

## 1. The target of the forecast

Take two issued predictions for the amounts in the same two exclusive classes for one region on one date. Assume they used the same reporting definition and met the same deadline. For a comparison of methods with equal information, check the actual inputs available at issue as well. A different information set can be legitimate in a comparison of delivered forecasts and material in a claim about the methods themselves.

| Forecast | First class | Second class | Total |
| --- | --- | --- | --- |
| A | 5.3 | 0.3 | 5.6 |
| B | 5.6 | 0 | 5.6 |

Suppose the first eligible outcome release establishes the exact total 5.6. Other evidence bounds the first component x between 5.3 and 5.6 inclusive. All points in this range are feasible. The second component is exactly 5.6 − x. There is no information assigning probabilities to the alternatives.

An assessment can ask about the two underlying components, the individually printed components or a total published after aggregation. It could also ask about a named method's estimate. Recover which question the predictions were meant to answer, including the release and revision convention. If only a scenario conditional on an event was issued, establish whether this is an eligible outcome for that scenario. A scenario that never applied cannot automatically enter a sample of unconditional errors.

## 2. A joint comparison

For the unrounded components, take the sum of the two absolute errors with equal weights. A lower score is better. Throughout the feasible interval, A is below or equal to x in the first component and above or equal in the second. Its loss is twice the first difference. B has the opposite signs.

- A loses 2(x − 5.3).
- B loses 2(5.6 − x).
- A's loss minus B's loss is 4(x − 5.45).

The sum of the losses is always 0.6. Each loss separately can be zero. Reporting two zero losses together would use x = 5.3 for A and x = 5.6 for B. The two forecasts have only one outcome.

| First component | Second component | A loss | B loss | Lower loss |
| --- | --- | --- | --- | --- |
| 5.30 | 0.30 | 0 | 0.60 | A |
| 5.45 | 0.15 | 0.30 | 0.30 | Tie |
| 5.48 | 0.12 | 0.36 | 0.24 | B |
| 5.60 | 0 | 0.60 | 0 | B |

The difference ranges from −0.6 to 0.6. A wins below 5.45, B above it. A known strict lower bound x > 5.45 would settle B's win even without a precise x. The weaker x ≥ 5.45 allows a tie. Comparing squared errors also gives equality at 5.45 here because the two absolute component errors within each forecast are identical. A cost that penalizes underestimation more heavily in one class would require a new comparison.

## 3. Publication precision and aggregation

Use nearest whole units with ties upward. First consider the underlying pair (5.48, 0.12). For an assessment of what each cell will print, round both predictions to that same precision. A predicts (5, 0), B predicts (6, 0) and the published pair is (5, 0). A has zero error and B loses one. The underlying comparison in section 2 favored B.

Now assess only the total. Both predictions and the outcome add to 5.6. All three totals print six. Adding the first two already rounded outcome cells instead gives five. That would silently change the target.

What if the only new evidence is that the first component printed five? For the original question this leaves 5.3 ≤ x < 5.5. Both rankings and the tie remain possible. A printed six instead implies x ≥ 5.5, sufficient for B on the underlying components. A useful finite check steps x through the 31 hundredths from 5.30 to 5.60.

| First print | A wins on underlying values | Tie | B wins on underlying values |
| --- | --- | --- | --- |
| 5 | 15 | 1 | 4 |
| 6 | 0 | 0 | 11 |

Counting grid points tests the arithmetic. Fifteen wins among twenty candidates do not give A a 75 percent chance of winning. That conclusion would require support for a probability model.

## 4. A selected estimate as the reference

Suppose a reconstruction convention assigns the whole printed six to the first component because the other component prints zero. With the original evidence, both 5.3 and 5.6 fit and the other component always prints zero. The convention removes the region in which A wins. A calculation that enforces the convention and finds a compatible allocation cannot supply independent evidence that the first component actually printed six.

There are legitimate reasons to predict a designated estimator. Define its issue, inputs, admissible alternatives, optimization criterion and treatment of ties. Choosing the left endpoint as its estimate makes A exact. Choosing the right one makes B exact. A successful reproduction settles the comparison with the specified estimator to the precision established. The underlying amounts can remain unknown. A stored grade without the method or its edition may conceal the difference between selecting a solution and proving it unique.

If an independent measurement later fixes x at 5.48 on the agreed basis, that evidence settles the underlying comparison. Copying A into the outcome column would also produce a perfect score for A while adding no measurement. A claim about independent predictive skill needs evidence for the origin of the outcome and the separation of actuals from the forecast being evaluated.

## 5. A changed release or population

Imagine a first component initially measured at 5.42 and later corrected to 5.48. The total remains 5.6. A's error rises from 0.24 to 0.36 while B's falls from 0.36 to 0.24. Both editions still print (5, 0). A first-release comparison keeps the earlier result. A comparison against the corrected measurement changes the winner. The forecasts as issued remain fixed. A rerun of one method after observing the correction is a different prediction exercise.

An overall ranking needs a common population and a rule for absent evidence. For example, on one measured case A beats B by 0.12. If one equally weighted case is missing and could favor B by 0.20, A's advantage on the observed case cannot establish the two-case ranking. If the missing difference in either direction is at most 0.05, A does win on the combined sum. Bounds shared across cases can make a sum of individual worst cases too pessimistic. Check whether the worst cases can occur together.

A decision to accept an assessment concerns a specific target and release. A message acknowledging the old comparison can survive a correction while saying nothing about approval of the new one. Recheck the conclusion when the eligible outcome, information cutoff, population, precision, loss or dependence on a reconstruction changes.

## Related articles

Use [forecast claims and revisions](01-Forecast-claims-and-revisions.md) to recover the original assertion. See [intersecting totals](../../01-Stratbox/04-Inference-and-reconstruction/02-Reconstruction-from-intersecting-totals.md) for a derivation of the interval and [the scope of a review](../03-Revision-and-agreement-semantics/01-Scope-of-a-review-decision.md) for the authority of an earlier response.
