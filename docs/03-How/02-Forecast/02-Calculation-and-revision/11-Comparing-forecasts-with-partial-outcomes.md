# Comparing forecasts with partial outcomes

**Use one admissible outcome for all forecasts of the same quantity.** Two predictions can each be perfect on a possible allocation while no single allocation makes both perfect.

**Target Forecast procedure.** Apply where exact values are unavailable but a total, component range or printed observation can support a limited [assessment](09-Resolving-and-scoring-a-forecast.md). All numbers below are in millions.

## Contents

1. Establish the admissible allocations.
2. Compare losses at the same allocation.
3. Test the decision boundary.
4. Distinguish printed amounts from the underlying values.
5. Update the finding with new evidence.

## 1. Which combinations remain possible?

**A1 · Recover the constraints.** Under [PZ-01](../../../02-What/02-Forecast/02-Facts-and-calculations/20-Partial-evidence-and-shared-outcomes.md#1-which-outcomes-are-possible) record target, source editions, eligibility, units, measurement precision, bounds, treatment of endpoints and permitted inferences. Use the actual evidence for each restriction. A missing amount by itself supplies no range. If no combination survives, flag the conflicting premises for review and withhold the comparison.

For [PZ-02](../../../02-What/02-Forecast/02-Facts-and-calculations/20-Partial-evidence-and-shared-outcomes.md#1-which-outcomes-are-possible) suppose two mutually exclusive and exhaustive classes total exactly 5.6. Evidence places the first amount x from 5.3 through 5.6 inclusive and permits every allocation in that range. Set the second to 5.6 less x. Taking both component maxima would give 5.9. Preserve every additional common constraint across cases and dates.

## 2. Can both authors be right?

**A2 · Evaluate both on a common x.** For [PZ-03](../../../02-What/02-Forecast/02-Facts-and-calculations/20-Partial-evidence-and-shared-outcomes.md#2-which-comparisons-hold-throughout) sum the absolute errors of the unrounded components. A predicts (5.3, 0.3) and B predicts (5.6, 0). As x rises, A loses twice the excess over 5.3 and B loses twice the shortfall from 5.6.

| Actual split | A loss | B loss |
| --- | ---: | ---: |
| 5.30 and 0.30 | 0 | 0.60 |
| 5.45 and 0.15 | 0.30 | 0.30 |
| 5.48 and 0.12 | 0.36 | 0.24 |
| 5.60 and 0 | 0.60 | 0 |

Check each row against the fixed sum of losses 0.60. Reporting two zeros together would violate this check.

## 3. Does the evidence establish a winner?

**A3 · Compare the loss difference with zero.** Under [PZ-04](../../../02-What/02-Forecast/02-Facts-and-calculations/20-Partial-evidence-and-shared-outcomes.md#2-which-comparisons-hold-throughout) the difference A less B increases by four for every unit of x and is zero at 5.45. Intersect the actual admissible set with the three regions below, equal to and above 5.45. Each nonempty intersection supports a possible verdict. Only one nonempty region gives a definite verdict on these terms.

A lower bound strictly above 5.45 guarantees B wins. Including 5.45 permits a tie. Preserve holes and open endpoints. Counting examples cannot establish probabilities. Where calculation stops early, one valid witness establishes possibility. Declaring a winner for all requires exhaustive coverage or a valid bound over the remainder.

## 4. Which amount was the target?

**A4 · Reproduce the reporting rule.** For [PZ-05](../../../02-What/02-Forecast/02-Facts-and-calculations/20-Partial-evidence-and-shared-outcomes.md#3-what-did-the-publisher-print) at x = 5.48 the unrounded result favors B. Now ask about individually printed components. Round each nonnegative amount to whole millions, taking halves upward. The observation and A both print (5, 0). B prints (6, 0). A wins on the printed cells. On the total both predict 5.6, which rounds to six. Adding printed parts would answer a different question.

For [PZ-06](../../../02-What/02-Forecast/02-Facts-and-calculations/20-Partial-evidence-and-shared-outcomes.md#3-what-did-the-publisher-print) invert the rounding rule if only the first printed amount is known. A five gives 5.3 ≤ x < 5.5 after applying the original range. All three raw verdicts survive. A six gives 5.5 ≤ x ≤ 5.6 and establishes B's raw advantage. Check whether inference and onward release are allowed. A verdict can itself reveal a protected bound.

## 5. What can another analyst recover?

**A5 · Preserve the original finding.** Under [PZ-07](../../../02-What/02-Forecast/02-Facts-and-calculations/20-Partial-evidence-and-shared-outcomes.md#4-what-should-the-reader-report) if an approved estimate replaces missing detail, retain the estimation rule, selected values, inputs, dependence on the candidates and allowed use. Choosing A's allocation as the estimate would force A's loss to zero. Label the comparison against that estimate explicitly.

For [PZ-08](../../../02-What/02-Forecast/02-Facts-and-calculations/20-Partial-evidence-and-shared-outcomes.md#4-what-should-the-reader-report) recover the constraint set and authority after interruption. When a total or component is revised, establish which earlier restrictions still apply. Rebuild the joint set before reusing a comparison. Recheck [shared periods](12-Scoring-a-path-on-one-history.md) and [eligible cases](13-Ranking-forecasters-with-missing-cases.md). Preserve the earlier conditional verdict. A narrower range for another release or definition need not resolve the original question.

**FIXED.** Every asserted joint result must use compatible evidence. Disjoint component optima cannot be combined.

**BOUNDED_OPEN.** The evaluator can target the underlying split, its printed cells or the total under declared rules. Compare all three at 5.48 and change the lower endpoint to test whether a tie survives.
