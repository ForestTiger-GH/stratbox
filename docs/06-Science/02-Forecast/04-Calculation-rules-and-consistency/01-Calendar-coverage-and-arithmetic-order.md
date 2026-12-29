# Calendar coverage and arithmetic order

Two authors agree on the monthly amounts in a forecast and on every day covered by the quarter. One obtains a quarterly flow of one unit. The other obtains zero. **Even a perfect match on period membership leaves the arithmetic order open.** A reviewer also needs to know whether the computation supplies an amount or checks a separately entered one.

The examples use calendar periods, additive flows and decimal arithmetic. They compare possible calculation rules. A choice between them depends on the economic definition, accuracy needed and authority over the forecast.

## Contents

1. Separate period eligibility from the availability of an amount.
2. Count the possible covers of a year.
3. Locate a lost unit in a three-month sum.
4. Distinguish exact conversion from early rounding.
5. Apply a consistency test without changing its mandate.

## 1. Period eligibility and available amounts

Take one indicator in one scenario and a quarter running from April through June. Each monthly flow covers its own full month, in the same unit and on the same basis. April 4, May 5 and June 6 give 15. A recorded zero in May gives 10. A missing May amount leaves the complete sum unknown, even if a place for May exists in the table. A separate estimate for May would change the evidential basis.

A more basic error is to supply April, June and June again. There are three amounts, but one interval occurs twice and another is absent. A calendar check can sort the intervals, start at 1 April and require each interval to begin at the first day still uncovered. It must end exactly at the close of June. A full quarter together with its three months also fails that test as a single set of contributions. The two representations can be compared separately.

Changing the kind of measure changes this argument. For a closing stock a compatible June close alone might answer the question. For an average the periods can cover the quarter perfectly while the required weights are missing. A label for a month does not establish whether an amount covers that month alone or every month since January.

## 2. Sixteen ways to cover a year

Allow a calendar year to be assembled from complete calendar quarters and individual months. No other lengths are eligible. At the beginning of each quarter either take the whole quarter or take all three months. Taking the first month excludes the overlapping quarter and leaves two months to finish it. This gives two choices independently for each of four quarters.

| Quarters replaced by months | Terms | Distinct covers | Ordered lists |
| --- | ---: | ---: | ---: |
| 0 | 4 | 1 | 24 |
| 1 | 6 | 4 | 2,880 |
| 2 | 8 | 6 | 241,920 |
| 3 | 10 | 4 | 14,515,200 |
| 4 | 12 | 1 | 479,001,600 |

Choose which quarters to replace. For each cover multiply by the factorial of the number of terms because their dates distinguish them, even if several amounts agree. All sixteen covers together give 493,761,624 ordered lists when order is free. Requiring chronological input reduces the list count to sixteen. Sorting only for the coverage check leaves the original addition order available.

These are calendar alternatives. For example, a revised quarterly forecast of 16 can coexist with three earlier monthly inputs summing to 15. Before comparing arithmetic, fix the edition and determine whether the quarter is an independent forecast, an adjustment or a total meant to agree with the months.

## 3. A lost unit before display

Let H equal 10,000,000,000,000,000. Assign H, 1 and −H to three different months of a signed flow. Add from zero in the supplied order. Round after each addition to 16 significant decimal digits, nearest with even last digit on a tie. Assume sufficient exponent range. All three inputs can be represented exactly.

| First two terms, either order | Rounded subtotal | Final result after the third term |
| --- | ---: | ---: |
| H and 1 | H | 0 |
| −H and 1 | −9,999,999,999,999,999 | 1 |
| H and −H | 0 | 1 |

Immediately above H the next representable number is H + 10. Adding one rounds back to H. Immediately below H the integer H − 1 has just sixteen digits. This asymmetry explains why two orders lose the unit and four retain it. With 17 or 50 digits all six orders give one. Sorting into one fixed order makes the result repeatable but can select either answer.

The effect also occurs for nonnegative flows. Give two different months 4 each and the third H. At the same precision, adding the two fours first gives eight and then H + 10 after rounding. Adding four to H twice gives H both times. Two orders produce the higher value and four the lower. The exact H + 8 is available in every order at 17 digits. These examples establish no universal sufficient precision for larger values, finer fractions or longer series.

## 4. Conversion and early rounding

With exact arithmetic, multiplying each contribution by a common scale and then adding gives the same answer as scaling the sum. The premise fails if the displayed amount becomes the next input. Three flows of 438 million are 0.438 billion each. Rounding each to whole billions gives three zeros. Adding first gives 1.314 billion, which rounds to one billion.

More precision in the final display cannot restore discarded fractions. Recompute from the original terms, recording their individual units, their order, the intermediate precision and each rounding point. For fixed decimal inputs an independent check can express every amount in the same sufficiently fine integer unit and sum exactly within an adequate range. This costs storage for the aligned digits and requires bounds on the inputs. A second calculation using the first rounded subtotals cannot serve that purpose.

## 5. Consistency and authority

Compare an entered one with a computed zero. Let the acceptable absolute difference be the greater of an absolute allowance in the output unit and a relative factor times the magnitude of a reference. Use zero absolute allowance, a relative factor of one and an inclusive limit.

- With the computed amount as reference the limit is zero. The difference of one exceeds it.
- With the entered amount as reference the limit is one. The same difference is exactly acceptable.

This deliberately large factor exposes the dependence on the reference. Changing units also requires converting any nonzero absolute allowance. A failed comparison identifies a discrepancy under the selected rule. It cannot say which author is right.

In a validation alone the entry remains one. A calculation authorized to supply the value can instead give zero and preserve one as an alternative. An entry with priority can stay effective even when a missing operand prevents a check. If the total must come from the calculation, the same missing operand prevents supplying it. An independent condition can block release in any of these cases. Ask separately what was entered, what could be calculated, what was used and what a reviewer accepted.

For differences involving a moved row or a changed quotation, see [Comparison of forecast tables](../02-Table-interpretation/01-Comparison-of-forecast-tables.md).
