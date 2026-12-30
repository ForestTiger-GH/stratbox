# Rounding a rate twice

**The same exact counts can give 1.00% in one report and 1.01% in another.** Both readers can round ties to the nearest even digit. The disagreement arises because one of them also rounds the ratio before converting it to a percentage change.

An analyst checks a single growth rate and then the same line in a larger table. The following examples use invented integer counts, exact dates and a fixed population. They show how to isolate the numerical effect of a change in procedure. No particular precision is assumed for other reports.

## Contents

1. Reproduce the discrepancy from two counts.
2. Locate all the cases where an intermediate rounding changes the result.
3. Test a bound on numerical error against an actual decision.
4. Distinguish an arithmetic difference from a source revision.

## 1. A single additional count

There were 10,000,000 items in the earlier month and 10,100,501 in the later one. Growth in percent is 100 times the increase divided by the earlier count. The report asks for two decimal places. At a tie, choose the result with an even last retained digit.

| Step | Exact ratio until the last step | Ratio rounded first to five decimal places |
| --- | ---: | ---: |
| Later count divided by earlier | 1.0100501 | 1.01005 |
| Subtract one and multiply by 100 | 1.00501% | 1.005% |
| Round growth to two decimal places | **1.01%** | **1.00%** |

At 1.005% the neighbours are 1.00% and 1.01%. The even final digit is 0. The exact percentage lies just above the tie. An increase of 100,500 items would have landed exactly on it. The next item changes the correct final digit under a rule requiring one rounding.

With 10,101,499 items the exact change is 1.01499%, rounded to 1.01%. Rounding the ratio to 1.01015 first gives 1.015%, halfway between 1.01% and 1.02%. Now the even final digit is 2. Early rounding can move the result in either direction.

## 2. The two bands of disagreement

Keep the earlier count fixed. In each row below vary the later count by an integer h between −100 and +100 inclusive. One unit of h changes the ratio by 0.0000001 and the growth rate by 0.00001 percentage points.

| Later count | Exact growth at h = 0 | Disagreement for h | Early result | Single rounding |
| --- | ---: | ---: | ---: | ---: |
| 10,100,500 + h | 1.005% | +1 to +49 | 1.00% | 1.01% |
| 10,101,500 + h | 1.015% | −49 to −1 | 1.02% | 1.01% |

Here is how to recover the endpoints. One step at the fifth decimal place of the ratio corresponds to 100 items. Within 49 items either side of the centre the first rounding returns the centre ratio. At exactly 50 items the two possible intermediate ratios are equally close. The centre ends in 5. The neighbouring ratio ends in 4 or 6 and wins the even tie. At distances from 51 to 100 the neighbour is closer.

At the centre itself both procedures agree. Of the 98 positions strictly inside the first rounding interval and away from the centre, only the half on the opposite side of the final tie gives a discrepancy. The neighbouring ratios lie on the appropriate sides of the final boundary. That gives 49 disagreements in each band and **98 in 402** comparisons. The counts describe these deliberately selected bands. They are no estimate of the frequency in an ordinary table.

## 3. A numerical bound and a decision boundary

Rounding the ratio to five decimal places introduces an error of at most 0.000005 in the ratio, or **0.0005 percentage points** in growth. That is one twentieth of the final display step. In the first example the true growth is just 0.00001 percentage points above the boundary. The bound is too large to certify the final digit.

For a proposed shortcut, place the possible exact values in an interval around the approximation using a justified error bound. Round both endpoints by the required final rule. If both give the same result and rounding is monotone, every value between them gives it too. If they differ, the interval alone is inconclusive. Use a tighter bound, exact arithmetic or direct evidence about the position relative to the tie. A rounded endpoint that is actually excluded may require a separate check.

For 1.007% with an error bound of 0.0005 percentage points, the whole interval from 1.0065% to 1.0075% rounds to 1.01%. For 1.005% with the same bound, values in the interval can round to either 1.00% or 1.01%.

With integer counts the first example has a short exact check. The threshold is 1.005% of 10,000,000, or 100,500 extra items. Compare the increase directly to that integer before deciding the last digit. The permitted ties and the sign of the denominator matter when extending this argument.

## 4. A changed batch or a changed source?

A procedure may choose intermediate precision from the longest number in its input. Suppose one input alone leads to the five-place ratio above and adding a second series leads to seven places. The first monthly comparison changes even though its operands remain untouched. Reordering the same set would miss that defect. Add an unrelated series or split a batch and compare the affected member again under the same evidence and precision requirements.

Three claims need different evidence.

- **Source revision.** Identify the input occurrence and compare the relevant original fields and qualifications. A different last digit in a calculation is insufficient.
- **Equivalent computation.** Fix the formula, operation order, permitted intermediate error, required result precision, tie rule and exceptions. If the agreed method deliberately uses a published rounded ratio, that ratio is an input. Replacing it by a more precise estimate changes the method.
- **Equivalent message.** Specify whether the decision uses an unrounded rate or its printed value. A threshold of strictly above 1.00% applies to the exact 1.005% and fails for its printed 1.00%. A reader given only the printed value cannot recover that decision in general.

Longer arithmetic can change trailing digits with no effect on a promised answer. Conversely agreeing on a displayed percentage can conceal different periods, baselines or revisions. Compare the requested quantity and evidence before deciding whether to issue a correction.

## Related reading

- [Check what a rounded source value establishes](../04-Inference-and-reconstruction/01-Identification-from-rounded-values.md)
- [Compare the claims made by two readers](05-Equivalent-answers-from-different-readers.md)
- [Find which members belong in a table of changes](../08-Goals-and-result-evidence/06-One-figure-and-a-table-of-changes.md)
