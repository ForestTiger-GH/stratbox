# Combining rates, shares and averages

**One event in two exposures and one in eight give a mean opinion of 31.25% and a pooled share of 20%.** Establish what is being averaged and which exposures belong together.

**Target Forecast procedure.** Build a time average, summary of contributors, scenario expectation or pooled ratio with an explicit population and weighting rule.

## Contents

1. Define the population and observation times.
2. Preserve each value and its own weight.
3. Choose between averaging and pooling.
4. Distinguish missing members and zero weights.
5. Explain a revised mean.

## 1. What does one observation represent?

**A1 · Define the question.** Under [AW-01](../../../02-What/02-Forecast/02-Facts-and-calculations/05-Averages-ratios-and-weights.md#1-what-is-being-averaged) choose one path over time, a set of competing contributors, a population of transactions or an eligible scenario set. Identify the measurement rule, common unit, information basis and time coverage. A designated central scenario can carry a different meaning from an expectation. For an expectation establish the states, probability meaning, coverage and weights before using the [scenario paths](../01-Import-and-comparison/04-Comparing-horizons-and-scenarios.md).

For [AW-02](../../../02-What/02-Forecast/02-Facts-and-calculations/05-Averages-ratios-and-weights.md#1-what-is-being-averaged) choose required observation points or duration. Suppose daily means in a 30-day month and a 31-day month are 100 and 200 on the same definition with complete coverage. The daily mean over both is (3000 + 6200)/61, about 150.82. Giving the months equal weight gives 150. Knowing only two monthly closes would support neither claim about daily means without further grounds.

## 2. Which weight belongs to each value?

**A2 · Bind before calculating.** For [AW-03](../../../02-What/02-Forecast/02-Facts-and-calculations/05-Averages-ratios-and-weights.md#2-which-weights-count) identify each period, contribution, version, member, eligible amount and its corresponding weight. Require compatible units and, for an ordinary weighted mean, nonnegative weights with a positive total. Divide the sum of products by that total. A signed combination needs a separately supported interpretation.

For [AW-04](../../../02-What/02-Forecast/02-Facts-and-calculations/05-Averages-ratios-and-weights.md#2-which-weights-count) take values 10, 20 and 30 with weights 1, 2 and 3. Their weighted sum is 140. Reversing only the weights gives 100. Both have total weight six. Check the original pairings and retain the normalized weights, here 1/6, 2/6 and 3/6. Sorting values must carry the weights with their members.

## 3. Should two shares be pooled?

**A3 · Reconstruct both denominators.** Under [AW-05](../../../02-What/02-Forecast/02-Facts-and-calculations/05-Averages-ratios-and-weights.md#3-which-ratio-does-the-reader-need) check the numerator's inclusion in the stated base for a share, perimeter, timing, units and direction of division. A rate with unlike numerator and denominator requires its own relationship. A zero denominator leaves ordinary division undefined even for zero over zero.

Under [AW-06](../../../02-What/02-Forecast/02-Facts-and-calculations/05-Averages-ratios-and-weights.md#3-which-ratio-does-the-reader-need) the shares 1/2 and 1/8 give 50% and 12.5%. Their equal-weight mean is 31.25%. For two disjoint compatible populations, adding events and exposures gives 2/10 or 20%. This equals the mean weighted by two and eight exposures. If two authors are predicting the same population under rival assumptions, combining the denominators can count the same exposure twice. Report the comparison of opinions on its own terms.

## 4. What if one member is absent?

**A4 · Reconcile the full population.** Under [AW-07](../../../02-What/02-Forecast/02-Facts-and-calculations/05-Averages-ratios-and-weights.md#4-which-gaps-change-the-result) distinguish exclusion, missing value, missing weight and an explicit weight of zero. Check any separate duty to submit. A missing required value carrying positive weight blocks the promised mean. For the example in section 2, removing the 30 and renormalizing the others gives 50/3. Identify this as a subset mean. Keeping six in the denominator would implicitly assign a zero contribution to the absent member.

## 5. What can change on reopening?

**A5 · Repeat the comparison on known terms.** For [AW-08](../../../02-What/02-Forecast/02-Facts-and-calculations/05-Averages-ratios-and-weights.md#4-which-gaps-change-the-result) recover the selected identities, values, units, weights, exclusions and transformation on each version. Reuse earlier weights only while their basis remains applicable. If weights are lost, preserve a supported unweighted comparison separately. Inspect [changes in panel membership](26-Explaining-a-change-in-panel-results.md) and test [consistency across components](27-Testing-a-table-of-component-means.md) before interpreting a new mean as a combined total.

**FIXED.** The denominator and value-weight correspondence are part of the result. A total weight alone cannot reproduce a weighted mean.

**BOUNDED_OPEN.** The analyst may use a declared equal-weight mean, exposure weighting or a permitted pooled ratio. Compare the disjoint case with two estimates of the same population.
