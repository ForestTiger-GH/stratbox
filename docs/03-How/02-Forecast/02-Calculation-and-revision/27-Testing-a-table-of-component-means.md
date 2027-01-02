# Testing a table of component means

**A table can balance today only because two different groups happen to give the same answer.** To test whether the relationship survives a revision, change one component and its author's total together.

**Target Forecast procedure.** Inspect an independently averaged total alongside mean components. Decide what can be relied on after a change of contributor, a missing response or a revised value.

## Contents

1. Reconstruct the calculation for each column.
2. Test an admissible revision.
3. Establish the guarantee and bound the exposure.
4. Identify missing responses and precision effects.
5. Choose the supported remedy.

## 1. Which authors determine each number?

**A1 · Reconstruct the three populations.** Under [TW-01](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#1-which-figures-were-averaged) take exact additive submissions in millions on a common basis.

| Author | X | Y | Total |
| --- | ---: | ---: | ---: |
| A | 60 | 40 | 100 |
| B | 30 | 90 | 120 |
| C | 90 | 30 | 120 |

Check the [component identity](24-Converting-and-reconciling-components.md) for each contributor. For X, Y and total independently recover eligible members, actual contributors, exclusions and [normalized weights](23-Combining-rates-shares-and-averages.md). Assign zero influence to an excluded contributor. Identify whether the displayed total is independently averaged or defined by adding the displayed component means.

## 2. Can one valid edit break the equality?

**A2 · Perturb both affected cells.** Under [TW-02](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#1-which-figures-were-averaged) the equal-weight panel B and C gives X 60, Y 60 and total 120. Replacing the X calculation with A alone leaves those three numbers unchanged. Let A increase X to 62 and total to 102. All individual identities still hold. The B and C summary is unchanged. The mixed table shows 62 plus 60 against 120.

For [TW-03](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#2-which-equality-must-survive-a-change) define the gap as mean total less the sum of component means. Assume exact additive contributors, fixed normalized weights and the ability to vary one author's component and matching total independently of other components. Test those assumptions before promising a general guarantee.

## 3. What guarantees agreement after a revision?

**A3 · Compare the weights by author.** Under [TW-04](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#2-which-equality-must-survive-a-change) raise one author's X and own total by one. The gap changes by that author's weight in the total less their weight in X. Repeat for Y and for every contributor. In the mixed example A has no weight in the total and unit weight in X. Each additional unit reduces the gap by one. Equal panel sizes alone cannot settle the test.

For every allowed one-unit change to preserve the identity, the two weights must agree in each comparison. Conversely, equal weights for each author across columns let the weighted terms regroup into the sum of individual gaps, all zero. If weights change with the values or permitted revisions are linked, establish a new argument within those restrictions.

For [TW-05](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#3-how-large-could-the-gap-become) take both components from B and the total from C. If all four component amounts may independently vary between 30 and 90 inclusive, the largest gap is 180 − 60 = 120 and the smallest is −120. Both extremes are attainable. Requiring both authors' totals to remain 120 makes the gap zero for this particular arrangement. Neither range assigns probabilities to the possibilities.

## 4. Did the residual come from missing answers?

**A4 · Inspect the original evidence.** For [TW-06](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#3-how-large-could-the-gap-become) first compare definition, unit, rounding, individual identities and actual weights. Reconcile on common units at the specified [precision](18-Reproducing-the-arithmetic-of-a-forecast.md). Apply the [required tolerance](19-Resolving-discrepancies-and-missing-checks.md) to the named question. Passing it cannot establish common influence.

For [TW-07](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#4-what-if-part-of-the-panel-is-missing) use equal weights for A and B. The total mean is 110 and X averages 45. If B's Y is unavailable, A alone gives 40 for Y. The gap is 110 − 45 − 40 = 25. Restricting every column to A yields 60, 40 and 100. The table balances on a new population.

## 5. Which remedy is justified?

**A5 · Obtain a decision on the actual question.** Under [TW-08](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#4-what-if-part-of-the-panel-is-missing) distinguish these alternatives in the missing case.

| Decision | Consequence |
| --- | --- |
| Common complete panel | A alone represents all three positions |
| Separate available responses | Retain the gap of 25 and report the different populations |
| Define the total from the available component means | The new constructed total is 85 |
| Authorized reconstruction under the exact identity | Infer B's Y as 90, giving mean Y of 65 and total 110 on A and B |

Identify who adopts the rule and any limitation on its use. A derived 90 cannot establish that B supplied it. Check inference and disclosure rights first. Preserve the earlier [panel](26-Explaining-a-change-in-panel-results.md), omitted material and decision. Recheck all dependent means when a response is recovered or withdrawn.

**FIXED.** Numerical agreement at one point cannot establish consistency under independent edits.

**BOUNDED_OPEN.** The editor can choose an appropriate supported population or an explicitly constructed total. Change one contributor's component and matching total, then remove that component and reassess what the result means.
