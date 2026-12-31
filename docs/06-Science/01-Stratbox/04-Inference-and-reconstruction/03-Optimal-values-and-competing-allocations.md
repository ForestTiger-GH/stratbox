# Optimal values and competing allocations

A solver returns a reconstructed value of ten with the smallest possible worst error. Another analyst reports nine as the cheapest candidate. A third finds a feasible zero at still lower total cost. **All three calculations can be correct.** They can use the same source intervals and differ in the objective, the set of competitors or the claim made about one returned solution.

The examples use invented amounts in one unit. Printing means rounding nonnegative amounts to the nearest unit with ties upward. No choice of objective, grade or tolerance is assumed for an actual publication.

## Contents

1. Name the set on which the value is claimed.
2. Compare the largest deviation with the sum of deviations.
3. Recover the whole range of optimal values.
4. Price a restricted list and test its omissions.
5. Check whether separate choices fit one allocation.
6. Read inherited evidence and a changed grade.

## 1. The domain of the claim

Start with the set G of assignments consistent with the admitted observations. Include the same dates, units, nonnegativity, exact totals, reporting intervals, exclusions and justified relations between quantities everywhere they apply. A known whole can constrain two parts even when each looks plausible alone. Two parts of six apiece pass individual bounds from zero to six but violate a whole in [5.5, 6.5).

An extra convention can select a subset K of G. For example, an analyst might assign the same printed amount to a whole and to its largest component. An objective then selects an optimal subset of K. A computation with slack can instead explore a neighborhood inside K. Keep the question explicit.

| Question | Sufficient evidence | What could defeat it |
| --- | --- | --- |
| Can ten occur? | One joint assignment in the stated set with the target in [9.5, 10.5). | That assignment violates a constraint on another component. |
| Is ten necessary? | A nonempty set and exclusion of every other print throughout it. | An eligible nine even at greater cost. |
| Is ten necessary at the optimum? | An attained optimum and agreement of all optimizers on the print. | A different print at the same optimum. |
| Did ten win a comparison? | A declared list, objective, ranking rule and evidence resolving all relevant competitors. | An unresolved rival that could change the order. |
| Can two selected values be used together? | A common witness satisfying all restrictions including the joint cost test. | Incompatible witnesses or a shared limit counted twice. |

An empty K can expose a bad extra convention even when G has solutions. A numerical stop with no witness may leave both sets unresolved. A repeated pass that adds no new bounds establishes only that the particular procedure stopped improving its bounds.

## 2. Two objectives on one set

For each included published center, take the reconstructed amount minus the center as its residual. With equal weights one can minimize the largest absolute residual to protect the worst row. Alternatively minimize the sum of absolute residuals to limit total movement. The units, row selection and any weights matter. Duplicating one line amounts to extra weight in the sum.

A useful check starts with two parts printing six and five and a whole printing ten. The residual of the whole minus the two part residuals must equal one. The triangle inequality puts the largest absolute deviation at or above one third. Subtract a third from each printed part and add a third to the printed whole. Their exact values now add up and remain in their reporting intervals. The lower bound is attained. If one part can be freely split into two subcells, every split keeps that optimum.

For a case where the objectives disagree, let three residuals be t, 0.75t and 0.4 − t with 0 ≤ t ≤ 0.4. Every residual stays within the half-unit allowance. The largest is max(t, 0.4 − t). The sum is 0.4 + 0.75t.

| Criterion | Best t | Largest deviation | Total deviation |
| --- | --- | --- | --- |
| Smallest maximum | 0.2 | 0.2 | 0.55 |
| Smallest sum | 0 | 0.4 | 0.4 |

One can also minimize the maximum first, keep that cap and then minimize the sum. Here the cap alone fixes t = 0.2. Relaxing the cap for a subsequent comparison changes the problem. A computational representation can introduce a nonnegative amount d for each residual r with d ≥ r and d ≥ −r. Minimizing their sum makes each d tight in this construction. An upper bound on every d that is itself free to grow need not report the actual maximum. Recompute the maximum from the witness.

## 3. Variation among optimal assignments

Extend the example with an independent variable u from zero to 1.2 and a quantity y = 47t + u. At the smallest maximum, t = 0.2, so y ranges from 9.4 to 10.6. A report of ten at the midpoint is entirely consistent. Both 9.4 and 10.6 are equally optimal. They print nine and eleven. The optimum of the objective is unique as a number. The target varies across its optimizers.

For a new target one can minimize and maximize that expression over the common optimal set. Keep endpoints and their attainment. A supremum of 10.5 excluded can still be compatible with a unique ten. An attained 10.5 prints eleven. If the set is disconnected, extrema spanning three buckets need not supply a witness in the middle one. The continuous interval here follows directly by varying u.

Allowing an extra 0.01 on the maximum gives 0.19 ≤ t ≤ 0.21 before any further sum cap. The target then spans 8.93 through 11.07. Even when the same three prints remain, the underlying bounds have changed. A second cap on the sum may narrow them again. Conversely the tiny interval [5.4999998, 5.5000002] crosses a printing threshold. A numerical tolerance larger than its width cannot certify a unique print. Keep an approximation to an optimum distinct from a decision to accept nearby alternatives.

## 4. A cheaper value outside the list

Take the three prints found at the smallest maximum. For each, ask how little total deviation is possible **without** the maximum cap. For print j the first eligible y is j − 0.5. Setting u to 1.2 reaches it at the smallest possible t, namely (j − 0.5 − 1.2) / 47. The sum increases with t.

| Print j | Smallest t | Excess over the free minimum of 0.4 |
| --- | --- | --- |
| 9 | 7.3 / 47 | 5.475 / 47 |
| 10 | 8.3 / 47 | 6.225 / 47 |
| 11 | 9.3 / 47 | 6.975 / 47 |

Nine wins this contest by 0.75 / 47 over ten. Yet t = u = 0 gives y = 0 at the free minimum. Even one is possible at that minimum by changing u to one. A check that zero never appears on the list succeeds. A check that zero is impossible fails. Choosing the list by one criterion and ranking it by another can be appropriate when the first is an explicit admission rule for candidates. The scope of the comparison must travel with the answer.

An unfinished calculation for nine could make ten look best among completed results. The unresolved rival can be excluded if a valid lower bound on its cost already puts it beyond the threshold for changing that conclusion. A time limit by itself provides no such bound. Each additional target can require two extremum calculations and a separate cost comparison for each competing bucket. Limiting the search saves work at the cost of a narrower answer.

### When an unfinished comparison is enough

In a separate example only prints ten, eleven and twelve compete. The least costs for ten and twelve are 4 and 7. The calculation for eleven stopped with a feasible choice costing 5 and a proved lower bound of 3. Ten is cheapest among completed results. Eleven could still win. The same record fits a case where 5 is its minimum and one where another way to obtain eleven costs 3.

If the lower bound for eleven rises to 4.2, ten wins by **at least** 0.2 even if the exact cost for eleven remains unknown. Equality is possible. The point costing 5 alone could never establish that margin. It gives an upper bound on the minimum.

The direction of the bound also matters for a budget. A choice costs 4 and may exceed the unrestricted minimum by at most 1. A proved lower bound of 3 on that minimum suffices. Another feasible choice costing 3 leaves open an unrestricted minimum of 2. In that case the first choice would exceed the allowance.

### When only the two neighboring prints need checking

Suppose an assignment printing eleven costs 3. Every assignment printing ten costs at least 3.2 and every one printing twelve costs at least 3.4. Nothing has been reported for thirteen. Consider three additional conditions.

1. Any two feasible assignments can be mixed in any proportion and the mixture remains feasible.
2. The target amount in a mixture is the same weighted average of the two target amounts.
3. The cost of the mixture is at most the weighted average of the two costs.

Divisible amounts subject to linear constraints, a linear target and a sum of absolute deviations from fixed amounts satisfy these conditions. The third follows from the triangle inequality. These are convexity conditions on the full comparison. All bounds must cover the entire print interval under the same constraints and cost.

Take any feasible assignment printing thirteen or more. Move from the example printing eleven toward that assignment. Some fraction q of the move, strictly between zero and one, gives a target printing twelve. If the distant assignment costs F, then

**3.4 ≤ (1 − q) × 3 + qF**, so **F ≥ 3 + 0.4/q**.

The same argument going down through ten uses 0.2 in place of 0.4. Thus no distant alternative can beat eleven. If a neighboring print is proved impossible, the same mixing argument excludes every farther print on that side. A failed search for it gives no such proof.

For a sharper check, take the initial hidden amount to be exactly 11. Moving a quarter of the way to 13 reaches 11.5, which prints twelve. The cost at 13 is at least 4.6. A quarter of the way to 9 reaches 10.5, which still prints eleven. Use fractions just **above** a quarter. Each gives the lower bound 3 + 0.2/q for the cost at 9. Taking q down to a quarter gives a bound of 3.8.

Both bounds can be attained. Charge 3 plus 0.4 per unit below 11 or 0.8 per unit above 11. As the amount approaches 10.5 from below, its cost approaches 3.2. Every amount printing ten costs strictly more than 3.2, yet no larger uniform lower bound works.

Now keep all amounts below 12.5 and replace the rest by a single indivisible alternative of 13 costing 2. The evidence for ten, eleven and twelve is unchanged. Thirteen wins. The move to 13 is no longer available in every proportion. A fee that jumps with the printed result can also break the cost condition. A comparison that excludes part of a neighboring interval needs separate evidence for that gap.

These checks can establish a winning print while leaving the cheapest assignment inside it unknown. The exact amount, the cost allowance and the ability to use several winning prints together remain separate questions.

## 5. A common budget

Take two independent copies of the example, each with its own t and u and six equally weighted copies of the three penalties. The free joint minimum is 2 × 6 × 0.4 = 4.8. Allow one extra unit **in total**. Requiring nine on either target while the other remains free costs an extra

6 × 0.75 × 7.3 / 47 = 657 / 940, approximately 0.699.

Each choice passes alone. Requiring both costs an extra 1,314 / 940, approximately 1.398. The two targets share no variables, yet the joint choice exceeds the budget. A fresh check of the underlying balance equations would still succeed. The missing check concerns the cap.

There is a useful sufficient condition for composition. Suppose every target is compared on exactly the same nonempty domain with exactly the same cost function. A global minimum is attained. Every possible bucket for each target competes and one bucket per target is strictly cheapest, with all ties and boundary issues settled. Pick any global minimizer. For each target its bucket must achieve the global minimum cost. A different uniquely cheapest bucket would contradict global optimality. Thus this same assignment realizes **all** the winners. The argument fails for separate shortlists, different costs or a comparison that admits several near winners.

## 6. The meaning of an inherited grade

Suppose an earlier legend used grade three for a selected allocation. A later one reserves three for a preferred value after cost comparison and moves selection to four. A policy accepting grades through three now treats an identical act differently. Without a legend or recorded method, an isolated three cannot recover which evidence was available. Even a strongest grade could group a direct observation with an inference forced by the equations.

If a selected amount becomes an input to a second calculation, a proof conditional on the selection inherits that dependency. Solving the second problem more accurately does nothing to remove it. A fresh proof using only the original observations can justify the very same number on stronger grounds. Recovering a changed justification matters when a reader wants to assess a prediction against an observed amount instead of a chosen estimate.

## Related articles

Compare [the range before imposing a selection](02-Reconstruction-from-intersecting-totals.md) with [a forecast assessed against partial evidence](../../02-Forecast/01-Assumptions-and-information-sets/02-Scoring-forecasts-with-partial-outcome-evidence.md).
