# Averages, ratios and weights

One author expects one event in two exposures, another one in eight. **The mean of their two shares is 31.25%. The share across all ten exposures is 20%.** Both calculations can be correct. They answer different questions.

**Target definition AW-1.** Proposed treatment of non-additive forecast quantities. A weight measures the contribution of an eligible value to a specified summary. The identity of the contributing [authors and versions](11-Comparing-panels-of-contributors.md) remains relevant even when all weights are equal.

## Contents

1. What is being averaged?
2. Which weights count?
3. Which ratio does the reader need?
4. Which gaps change the result?

## 1. What is being averaged?

**AW-01 · Subject.** Identify the population, observation rule and time basis. A mean across authors, a time average of one path, an average across transactions and an expectation over scenarios concern different populations. A central scenario is not necessarily the mean over possible outcomes. Use [SN-03 and SN-04](../01-Documents-and-scenarios/04-Scenarios-and-alternatives.md) before interpreting scenario weights.

**AW-02 · Timing.** Establish the required observation points or duration in each period. A mean of monthly closes, a mean daily balance and a duration-weighted combination of monthly averages can differ. The last of these represents the daily mean when the monthly means cover all required days on the same definition and each receives its actual day count. Monthly closes alone do not supply those means.

## 2. Which weights count?

**AW-03 · Pairing.** Bind each eligible value to the right weight, period, contributor, population and version. For an ordinary weighted mean require nonnegative weights with a positive sum and compatible units. Divide the sum of weighted values by the sum of their weights. A signed combination needs its own interpretation and conditions.

**AW-04 · Direction.** For values 10, 20 and 30 with respective weights 1, 2 and 3, the mean is 140/6. Reversing just the weights gives 100/6. The same six numbers and the same weight total cannot establish correct pairing. Retain the original and normalized weights and any transformation that affects the result.

## 3. Which ratio does the reader need?

**AW-05 · Numerator and denominator.** Identify the parts, perimeter, timing, units and direction of division. A share requires a numerator belonging to the stated base under its definition. A rate with a different measurement basis requires that relationship to be explicit. A zero denominator leaves ordinary division undefined even with zero above it.

**AW-06 · Pooling.** In the opening case, 50% and 12.5% get equal weight for the mean opinion. The ratio (1 + 1)/(2 + 8) gives exposures of two and eight their respective weights. A pooled share requires compatible amounts and an admissible combination. Rival estimates of the same population cannot be counted as disjoint exposures simply because both authors reported a denominator.

## 4. Which gaps change the result?

**AW-07 · Missing members.** Distinguish an explicit zero weight, a missing weight, an unreported value and an excluded member. State whether a zero-weight member must still report. A positive-weight value missing from a required mean leaves that mean open. Reweighting eligible answers creates a summary of that subset under a declared rule.

**AW-08 · Revisions.** Keep changes in values, weights, membership and basis distinguishable. Preserve the terms used to compare different means, including the treatment of entrants and departures. Reuse an earlier weight with a later forecast only when its scope still applies. [Component consistency](12-Consistency-of-component-means.md) needs additional evidence when several means appear in one additive table.
