# Levels, growth and compounding

A single change to the middle of a three-year path lowers one annual growth rate and raises the next. **The author changed one level. The two rates are consequences of that edit.**

**Target definition GL-1.** Proposed calculation of changes and levels on a [specified calendar](03-Closes-flows-and-period-coverage.md). The examples use comparable closing balances in millions, positive bases and ordinary relative growth unless stated otherwise.

## Contents

1. Which two positions are compared?
2. What is held fixed?
3. Which effects follow one edit?
4. When may rates be compounded?

## 1. Which two positions are compared?

**GL-01 · Reference.** Establish the target, base, direction and eligible corresponding date or interval. Previous month, preceding year-end, same month a year ago and preceding forecast for the same month answer different questions. Preserve the comparison basis after filtering or removing intermediate dates. A missing year cannot make its predecessor the previous year.

**GL-02 · Change.** For a level moving from B to L in the same unit, absolute change is L − B. Ordinary relative growth is L/B − 1 as a fraction. State whether a rate is a fraction or percent. From zero to 105 the absolute change is 105 and that relative rate is undefined. For negative or sign-changing levels require an economically supported interpretation before using or describing a rate as growth.

## 2. What is held fixed?

**GL-03 · Assumption.** Under an ordinary growth assumption g in fractions the implied level is B × (1 + g). If the level governs, calculate the compatible rate instead where defined. Expose which direction applies, the basis for B and whether it is historical, independently assumed or the effective output of an earlier forecast period. A prescribed rise of ten units differs from a ten percent increase.

**GL-04 · Competing inputs.** Preserve any independently supplied levels and rates and the applicable [selection](01-Which-number-governs.md). A change of base can suggest a different level at constant growth or a different rate at constant level. If a sequence takes each resulting level as the next base, an early edit can affect the entire path. An explicitly fixed later level can end that dependence.

## 3. Which effects follow one edit?

**GL-05 · Shared position.** In this table rates are shown to two decimal places. Compute from the full supplied balances.

| Version | 2027 | 2028 | 2029 | 2028 growth | 2029 growth |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier | 105 | 117 | 130 | 11.43% | 11.11% |
| Revised | 105 | 115 | 130 | 9.52% | 13.04% |

Show 2028 as the changed numerator for the first comparison and the changed denominator for the second. An unavailable 2026 base leaves 2027 growth open without invalidating the two later rates.

**GL-06 · Consistency.** Both ratios must use the same middle position when the claim concerns one coherent path. With unrounded positive levels the product of the two factors equals 130/105 in both versions. Combining the first year's old rate and the second year's new rate describes neither path. Separate assessments using different vintages require an explicit account of that choice.

## 4. When may rates be compounded?

**GL-07 · Factors.** Combine consecutive growth factors over compatible, contiguous, non-overlapping intervals whose definitions and bases permit chaining. Subtract one from the product for the full-period fractional change. Four consecutive quarterly increases of 10% give 1.1⁴ − 1 = 46.41%. Four quarterly readings of overlapping year-on-year changes cannot support that calculation.

**GL-08 · Conditions.** Identify discontinuities, rebasing, changes of perimeter, missing intervals and any treatment of annualised rates. Preserve the difference between cumulative change, a mean rate and an equivalent constant compounded rate over a stated count of periods. A chain through a zero denominator requires separate support. Round under the selected [precision rule](07-Arithmetic-and-precision.md).
