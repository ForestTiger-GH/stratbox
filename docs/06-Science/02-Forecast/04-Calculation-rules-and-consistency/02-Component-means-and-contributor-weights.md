# Component means and contributor weights

**A forecast table can add up exactly and still give a misleading impression of agreement.** If the two parts and the total come from different groups of authors, the equality may disappear as soon as one author revises a number. The converse also matters. Three correct averages can fail to add up because each describes a different group.

This article considers linear averages of compatible point forecasts. An analyst wants to know what a summary represents, whether the arithmetic will survive a revision and how far the figures could diverge. No averaging rule is presumed to deliver better predictions.

## Contents

1. Reconstruct two identical summaries from different contributors.
2. Establish the weight condition for an additive table.
3. Count accidental agreements.
4. Bound the effect of a revision.
5. Distinguish an author's submission from a derived summary.

## 1. Two summaries of the same forecasts

Three authors supply central forecasts for the same year, scenario, currency, unit and population. Each predicts two disjoint contributions X and Y covering the entire total T. All amounts are exact. Each author supplied one submission.

| Author | X | Y | T |
| --- | ---: | ---: | ---: |
| A | 60 | 40 | 100 |
| B | 30 | 90 | 120 |
| C | 90 | 30 | 120 |

Suppose the reader sees X of 60, Y of 60 and T of 120. Two ways to prepare that table are as follows.

| Rule | X | Y | T |
| --- | --- | --- | --- |
| Common panel | Mean of B and C | Mean of B and C | Mean of B and C |
| Mixed panel | A alone | Mean of B and C | Mean of B and C |

Raise A's X by 2 and its total by the same amount. All three original submissions still balance. The common panel remains unchanged. The mixed table now says 62 + 60 against a total of 120. Even the **number** of contributors can match across all rows without protecting the arithmetic. Taking both parts from B and the total from C gives 30 + 90 = 120. A one-unit increase in B's X and total breaks this equality.

An ordinary omission can have the same effect. Take just A and B. Their mean total is 110. Their first parts average 45. If B's second part is unavailable and the summary uses A alone for that part, it displays 45 + 40 = 85. The discrepancy of 25 is entirely possible with two internally consistent submissions. Rounding and an error in the original additions are unnecessary explanations.

## 2. Condition for a general guarantee

A panel is the set of authors contributing to a calculation. Give each author i three nonnegative weights, xᵢ for the first part, yᵢ for the second and tᵢ for the total. For each column the weights sum to one. An excluded author has weight zero there. Suppose the weights stay fixed as the figures move and each author supplies Tᵢ = Xᵢ + Yᵢ.

Define the gap as the mean total less the sum of the mean parts. Substituting for each author's total gives

$$
G = \sum_i (t_i-x_i)X_i + \sum_i (t_i-y_i)Y_i.
$$

If the three normalized weights agree **for each author**, every coefficient vanishes. The table balances for all submissions. To see the reverse, let one author change only the first part and its own total by one. The gap changes by that author's total weight less the first-part weight. If every such change preserves equality these weights must match. Repeat for the second part and for every author.

This argument needs room to change each coordinate independently. A smaller admissible family might always balance with different weights. For instance, if all authors must forecast the same first part, its weighted mean stays fixed under any normalized weights. If the remaining weights for the second part and total agree author by author, the gap stays zero. A choice of weights based on the submitted figures also requires a fresh analysis.

The same expansion works for more additive parts. It does not turn a ratio into an additive quantity. Two authors predicting 1 out of 2 and 1 out of 8 give a mean of the two shares of 31.25%. Dividing the combined numerators by the combined denominators gives 20%. The second calculation weights the shares by their denominators. A reader needs to know which quantity the forecast is about.

## 3. Accidental agreements

Return to A, B and C. Choose any nonempty panel for each column independently and give each selected author equal weight in that column. There are seven panels and 7³ = 343 ordered triples. The following table lets a reader count the numerical matches without rounding.

| Panel | Mean X | Mean Y | Mean T | Balanced triples with this total panel |
| --- | ---: | ---: | ---: | ---: |
| A | 60 | 40 | 100 | 3 |
| B | 30 | 90 | 120 | 5 |
| C | 90 | 30 | 120 | 5 |
| A and B | 45 | 65 | 110 | 2 |
| A and C | 75 | 35 | 110 | 2 |
| B and C | 60 | 60 | 120 | 5 |
| A, B and C | 60 | 160/3 | 340/3 | 3 |

Fix one entry in the T column and take X and Y independently from any row. For 120, three choices of X giving 60 can pair with Y of 60. The other two matches are 30 with 90 and 90 with 30. For 100 only the three choices of 60 with 40 work. One can multiply all entries by six to do all these comparisons with integers.

There are **25** balanced triples, of which just **seven** use the same panel throughout. The other eighteen pass on these numbers and can fail on different ones. The most negative gap is 100 − 90 − 90 = −80. The largest positive gap is 120 − 30 − 30 = 60. These counts describe the choices in this example. They are no estimate of the probability of an error in a survey.

## 4. Exposure to a change in the figures

Allow every author's X and Y to vary independently between 30 and 90. Keep each total equal to the sum of that author's parts. Keep the three panels fixed. This is a sensitivity exercise with stated endpoints, without a probability model.

The coefficients of X in the gap sum to zero. To maximize their contribution put 90 on positive coefficients and 30 on negative ones. The result is 60 times the sum of the positive coefficients. Set the opposite endpoints for the minimum. The same calculation applies to Y. The extremes can occur together because the two parts can change independently.

For equal-weight panels of sizes a and b sharing c members, the sum of positive weight differences is

`1 − c / max(a, b)`.

To derive it, start with the unit weight of the total panel. At each author subtract the smaller of the two weights. The remaining positive differences sum to the desired quantity. Only common members contribute to the subtraction and each removes the reciprocal of the larger panel size.

| Choice on the opening table | Initial gap | Maximum absolute gap |
| --- | ---: | ---: |
| B and C for all three means | 0 | 0 |
| A for X, B and C for Y and T | 0 | 60 |
| A for X, B and C for Y, B for T | 0 | 90 |
| B for both parts, C for T | 0 | 120 |

In the third row the X panel shares nobody with the total panel. Its exposure is 60. The Y panel shares one of two, adding 30. Give B the pair (90, 90), A's X a value of 30 and C's Y a value of 30. The gap reaches 180 − 30 − 60 = 90.

The last row reaches 120 with B at (30, 30) and C at (90, 90). Exchanging the authors reverses the sign. Thus an exact match today can coexist with the largest exposure allowed by the example. If a budget fixes each author's total or prevents these joint changes, check the feasible combinations before reporting an attainable bound.

## 5. Meaning of the resulting statement

An editor can restrict the average to complete submissions. This restores a common panel at the cost of dropping information and possibly changing the group represented. A separate mean of available answers for each question may be useful for showing participation. A missing part might be inferred from a total and a companion part under exact coverage. That creates a derived value. A withheld contribution can remain outside the permitted use even when the arithmetic identifies it uniquely.

A reviewer comparing two summaries needs the author and revision behind each contribution, its scenario, the weights, the treatment of gaps and the rule governing the public statement. Replacing A's figure by a mean of B and C can be an editorial choice with unchanged numbers. It cannot be attributed to A merely because A once supplied 60. If the editor lacked permission to substitute, agreement down to the last digit cannot validate the change.

## Related reading

[Comparison of submissions](../02-Table-interpretation/01-Comparison-of-forecast-tables.md) · [Calendar coverage and arithmetic order](01-Calendar-coverage-and-arithmetic-order.md) · [Scope of a review decision](../03-Revision-and-agreement-semantics/01-Scope-of-a-review-decision.md)
