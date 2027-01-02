# Checking lags against release time

**January can precede February and still arrive too late.** An observation lead needs a second check against what was available at the time of the decision.

**Target Stratbox procedure.** For an analyst comparing shifted series or considering whether a measured relationship could have been used in advance.

## Contents

1. Name the direction of the shift.
2. Reconstruct the information available.
3. Compare common ends and persistence.
4. Check filtering and the claim about a lead.

## 1. What does a positive lag mean?

**A1 · Under [XF-01](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#1-what-does-the-sign-of-a-lag-mean) identify target Y, candidate X, time unit and [actual intervals](../03-Interpretation-and-alignment/29-Pairing-dates-and-return-intervals.md).** Pair Y at t with X at t − k. Positive k places X earlier. Zero gives the same period. Negative k takes X from a later period. A positive lag can have a negative coefficient.

For [XF-02](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#1-what-does-the-sign-of-a-lag-mean) reverse the sign of k when exchanging X and Y to retain the same pairs. A symmetric coefficient remains unchanged on that same support. Retaining positive k after the exchange would compare earlier Y with later X.

## 2. Could the value actually be used?

**A2 · Under [XF-03](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#2-which-values-were-available) recover publication, actual access, revision, computational availability and the decision instant.** Suppose January X is released on 20 March and February Y on 5 March. X is unavailable before the Y release. On 21 March a retrospective comparison may be possible. Expected publication dates cannot establish actual access.

For [XF-04](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#2-which-values-were-available) check [information at origin](../../02-Forecast/02-Calculation-and-revision/05-Checking-a-forecast-input-at-origin.md) for every input to transformations, adjustments, fitted parameters, population selection and any imputation. A contemporaneous X can arrive before Y even with zero lag. A centred filter using later observations can erase a nominal lead. Where intraday order is unknown, keep it unresolved.

## 3. Which dates qualify across lags?

**A3 · For [XF-05](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#3-does-the-preferred-lag-survive-challenge) take positions 1 through 144 and lags 0 through 6.** The first target common to all lags is 7. Use 7–96 for 90 pairs per lag and 103–144 for 42 per lag before exclusions. The earliest second-block X is at 97. Construct the actual pairs and missing mask at each lag. Compare on matched target dates when testing a lag difference.

Under [XF-06](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#3-does-the-preferred-lag-survive-challenge) examine neighbouring lags, [common seasons and persistence](48-Checking-common-patterns-and-controls.md), release conventions, overlap and plausible mechanisms. The two blocks share no listed level in the direct comparison. Persistence can cross the boundary. Differencing the first second-block X at 97 would use 96, also present in the earlier block. Recheck separation for each transformation.

## 4. Was the lead selected or specified?

**A4 · Under [XF-07](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#4-what-may-be-called-a-lead) if prewhitening is requested, identify the input model, estimation evidence, actual filter and lost positions.** For cross-correlation with the input's innovations apply the same justified input filter to the response. For example, a chosen first difference on X calls for the corresponding first difference on Y in this comparison. Removing separately fitted patterns answers another question. Keep the original result and uncertainty about estimated filters.

For [XF-08](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#4-what-may-be-called-a-lead) state whether lag was chosen before inspection or selected by search. Report an observed maximum with its actual lag, coefficient and support. Require later confirmation for stability and a feasible baseline comparison for prediction. Avoid directional wording when nearby lags or release timing leave direction unresolved.

**FIXED.** A historical predictive claim needs a usable information lead as well as correctly paired observations.

**BOUNDED_OPEN.** Compare named lags or a declared search with its limits. Reverse the pair, change the publication date and test the boundary after differencing.
