# Confirming a selected relationship

Three candidates tie in the first interval. Only the second repeats the result. **If the analyst chose the first before looking ahead, the chosen result failed.** A search for any survivor has a different outcome.

**Target definition XI-1.** Proposed challenge to a selected association on later evidence. Confirmation of a specific result and assessment of a selection rule each need an explicit subject.

## Contents

1. What must be fixed in advance?
2. Which evidence is still untouched?
3. How does changing the winner affect the count?
4. Which finding may be retained?

## 1. What must be fixed in advance?

**XI-01 · Subject.** Preserve the [selection family](25-Searching-for-related-indicators.md), chosen candidate and target, measurement, transformations, timing, lag, statistic, sign, cutoff, tie rule, minimum meaningful magnitude, stability checks and failure conditions. Identify any parameters permitted to be refitted and what they can use. A different lag is a different result even for the same pair.

**XI-02 · Procedure.** If the question concerns a rule that can change candidates, define how that rule selects, abstains or replaces a winner at each origin. Score the rule including its abstentions. Report separately whether a specific earlier selection survived. Do not silently substitute the best later candidate for a failed initial one.

## 2. Which evidence is still untouched?

**XI-03 · Separation.** Set evaluation dates in economic and information time. Account for [lags and release delays](../01-Statistical-objects/48-Lead-lag-and-release-time.md), overlapping horizons, smoothing, changes calculated from earlier points and serial dependence. Provide a reason for any separation between blocks. A chronological split after selecting a model on the full sample is retrospective.

**XI-04 · Consumption.** Record every use of a later block, including choosing a sign, cutoff, calendar, transformation, stopping time or display order. Once a block helps select the published winner it cannot be its untouched confirmation. A new judgement requires new evidence or a separately justified assessment of the whole rule.

## 3. How does changing the winner affect the count?

**XI-05 · Constructed control.** In each of two independent blocks fix a target of three rises and three falls. Each of three labelled candidates independently chooses uniformly from the 20 balanced six-move patterns. A perfect absolute association needs the target or its opposite. There are 20³ = 8,000 possible first panels. A repeat with the selected sign has just one favourable pattern out of 20 for a given candidate.

**XI-06 · Two claims.** Take the first perfect candidate in a fixed order. With 2,168 panels having at least one match, each admits 400 later panels for that candidate. If any earlier perfect candidate may survive, the count depends on how many were perfect.

| First matches m | First panels | Later panels for fixed winner | Later panels for any survivor |
| ---: | ---: | ---: | ---: |
| 0 | 5,832 | 0 | 0 |
| 1 | 1,944 | 400 | 400 |
| 2 | 216 | 400 | 780 |
| 3 | 8 | 400 | 1,141 |

For m above zero the final column equals `8,000 − 19^m × 20^(3 − m)`. In 64,000,000 panel pairs the fixed rule passes 867,200 and the survivor rule 955,208. The additional 88,008 cannot confirm a previously fixed winner. The counts rely on the stated artificial independence and balanced patterns.

## 4. Which finding may be retained?

**XI-07 · Outcome.** Report the repeated sign and size, effective pairs, exclusions, instability, influence of single episodes and outcomes under prespecified alternatives. Distinguish a wrong sign, insufficient support, correct direction below the required size, unassessed evidence and failure of the work. Preserve the original finding under its original scope.

**XI-08 · Limits.** Keep [uncertainty about the search](../01-Statistical-objects/49-Uncertainty-after-a-search.md) separate from the observed repeat. Passing a later check can support a bounded stability statement. Establish [predictive value](../01-Statistical-objects/50-Predictive-value-against-a-baseline.md) through its own comparison. A new eligibility rule, repeated reinspection or changed candidate reopens the selection claim.
