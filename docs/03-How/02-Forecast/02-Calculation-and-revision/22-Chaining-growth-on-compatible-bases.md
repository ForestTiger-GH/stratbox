# Chaining growth on compatible bases

**Revising the middle balance can lower the first growth rate and raise the next while leaving growth over both years unchanged.** Trace the shared position before attributing the two changes to separate decisions.

**Target Forecast procedure.** Derive a level or rate on a named reference and verify a linked sequence. Use exact balances in millions and ordinary growth on positive bases for the examples.

## Contents

1. Select the comparison date and direction.
2. Determine whether the rate or level governs.
3. Reconcile the shared middle position.
4. Chain compatible factors.
5. Preserve the result through a later correction.

## 1. What is the reference?

**A1 · Match the actual intervals.** For [GL-01](../../../02-What/02-Forecast/02-Facts-and-calculations/04-Levels-growth-and-compounding.md#1-which-two-positions-are-compared) identify measure, scenario, target, required base, currency, direction and [time convention](21-Choosing-closes-and-covering-flows.md). A preceding month, preceding year-end, corresponding month a year earlier and preceding forecast for this same month answer four questions. Resolve before filtering rows. A missing 2026 close cannot turn 2025 into the preceding year for 2027.

Under [GL-02](../../../02-What/02-Forecast/02-Facts-and-calculations/04-Levels-growth-and-compounding.md#1-which-two-positions-are-compared) subtract base B from level L for the absolute change. For fractional growth divide L by B and subtract one. Multiply by 100 for percent. From zero to 105 the absolute change is 105 and the relative rate is undefined. With negative or sign-changing amounts establish the intended economic interpretation before reporting a growth rate.

## 2. Which way does the calculation run?

**A2 · Follow the declared choice.** Under [GL-03](../../../02-What/02-Forecast/02-Facts-and-calculations/04-Levels-growth-and-compounding.md#2-what-is-held-fixed) with growth g in fractions use B times (1 + g). If the level governs, recover the implied growth where defined. Identify whether the base is an observation, an assumption or the previous effective prediction. A rise of ten units on 105 gives 115. A 10% rise gives 115.5.

For [GL-04](../../../02-What/02-Forecast/02-Facts-and-calculations/04-Levels-growth-and-compounding.md#2-what-is-held-fixed) preserve both independently supplied amounts and rates with their [selection rule](17-Selecting-and-recalculating-a-forecast-value.md). Follow the actual dependencies from each changed level. A later fixed level can stop propagation of levels even though the rate leading into that level still changes.

## 3. Which rates must move together?

**A3 · Use each middle amount twice.** Under [GL-05](../../../02-What/02-Forecast/02-Facts-and-calculations/04-Levels-growth-and-compounding.md#3-which-effects-follow-one-edit) calculate from full balances, rounding only the displayed percentages.

| Basis | 2027 | 2028 | 2029 | 2028 growth | 2029 growth |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier | 105 | 117 | 130 | 11.43% | 11.11% |
| Revised | 105 | 115 | 130 | 9.52% | 13.04% |

Under [GL-06](../../../02-What/02-Forecast/02-Facts-and-calculations/04-Levels-growth-and-compounding.md#3-which-effects-follow-one-edit) verify that the product of the two unrounded growth factors is 130/105. The 2028 numerator cancels the 2029 denominator because both use the same balance. Combining 117/105 with 130/115 leaves an extra factor of 117/115. Label comparisons using separately released rates accordingly. They cannot establish this [coherent path](12-Scoring-a-path-on-one-history.md). A missing 2026 base leaves the 2027 rate unresolved while both later rates can stand.

## 4. May the factors be multiplied?

**A4 · Test the chain.** For [GL-07](../../../02-What/02-Forecast/02-Facts-and-calculations/04-Levels-growth-and-compounding.md#4-when-may-rates-be-compounded) verify that consecutive periods cover the intended span exactly once and use compatible endpoint definitions. Multiply consecutive factors, then subtract one. Four consecutive quarterly increases of 10% yield 1.1⁴ − 1 = 46.41%. Four quarterly observations of growth over the preceding year overlap. They cannot supply that chain.

For [GL-08](../../../02-What/02-Forecast/02-Facts-and-calculations/04-Levels-growth-and-compounding.md#4-when-may-rates-be-compounded) check for gaps, changes of scope, rebasing, zero denominators and annualisation. An annual effective factor applied under a constant compound convention over four equal quarters needs its fourth root for one quarter. A simple annual quotation can require a different convention. With a positive cumulative factor over n equal periods, the equivalent constant rate is its nth root less one. Keep this distinct from the arithmetic mean of the period rates.

## 5. How far does an edit reach?

**A5 · Recheck the surviving path.** On a changed base repeat the checks in sections 2 through 4 at the declared [precision](18-Reproducing-the-arithmetic-of-a-forecast.md). Retain the exact source occurrences in both roles. If one operand is lost, mark the affected links and keep supported comparisons of outer balances. Reopening an older version must recover its own rates and basis. Carry a new result only through an authorized draft change.

**FIXED.** A common balance has one value wherever that same occurrence is required. A filtered display cannot supply a missing reference date.

**BOUNDED_OPEN.** The calculation owner may select a fixed level or a linked rate on a specified base. Move only 2028 and verify both adjacent rates and the full horizon.
