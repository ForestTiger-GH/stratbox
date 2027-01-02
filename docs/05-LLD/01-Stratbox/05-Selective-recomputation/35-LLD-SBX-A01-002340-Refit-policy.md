# LLD-SBX-A01-002340 · Specification and refit policy

**A fixed adjustment specification can yield different coefficients and reverse an earlier interpretation twice.** This proposed [renewal decision](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/24-Refitting-and-reusing-seasonal-estimates.md#1-what-changes-on-a-routine-update) compares [policy changes and information changes](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/20-Refitting-and-reusing-seasonal-estimates.md) without rewriting the original evidence.

[Direct dependencies](36-Refit-policy-dependencies.md#lld-sbx-a01-002340) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m03) · [R01](#lld-sbx-a01-002340r01). Determines which terms can vary and which specification the reference holds fixed.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-002340r02). Supplies eligible historical information and the applicable projected terms.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-002340r03). Establishes the transition ratio, excess and exact change in comparison units.

## Contents

1. Establish what stays fixed.
2. Select the permitted update.
3. Cross two reference rules with three information ends.
4. Attribute a revised contrast.

## 1. Freeze the renewal rule

### LLD-SBX-A01-002340#I01

**FIXED.** The seasonal analysis owner applies the effective revision policy before examining the new sign. The permitted changes to a specification, its numerical estimates, the history and the published span are separate terms.

### LLD-SBX-A01-002340#R01

Resolve product, purpose, decision owner, approved policy and revision, effective interval, review dates, permitted choices at each issue, exceptional triggers and scope of any protected historical observations. Bind the input selection, model structure, calendar construction, intervention treatment, estimation span, parameters, origin, auxiliary assumptions, protected periods and output evidence. Record which items can change on each route.

For a recurring reviewed product the proposed starting point is scheduled specification review with exceptional triggers and concurrent estimation between reviews. At each eligible end take the approved specification, admit the new evidence and estimate the permitted parameters again. Keep a fixed-specification reference with re-estimated parameters for investigating deviations. Freezing coefficients as well is a different constraint. A published period held fixed by policy need not equal its newest unrestricted estimate.

## 2. Establish alternatives

### LLD-SBX-A01-002340#R02

For automatic reselection preserve the eligible candidate set and actual model, calendar terms and [event choices](../03-Period-and-unit-rules/107-LLD-SBX-A01-002190-Event-treatment.md#lld-sbx-a01-002190r03) for each end. Reproduce the effective selection rule, exceptions and exclusions in force then. An unchanged winning label cannot prove identical search or identical estimates. A method changed outside the approved review scope needs a separate decision before recurrent use.

For projected factors bind the originating fit, target periods, scale, intended recipients, validity interval, revision condition and re-estimation rule. Require exact period coverage and current authority. On expiry hold the affected forward use. Compare earlier projections with the subsequent estimates under the retained terms and assess dependent readings. An unchanged June factor permitted through June cannot automatically supply July.

## 3. Establish an exact contrast

### LLD-SBX-A01-002340#R03

For the [reference transition](../03-Period-and-unit-rules/95-LLD-SBX-A01-002130-Seasonal-transition.md#lld-sbx-a01-002130r03) example fix the observed target at 103 per 100, zero underlying growth and comparable exposures. Use equal weighting within each selected reference group. Exclude the target throughout. The original comparison transitions are 98, 98, 106 and 106. The alternative requires an established break before the final two. For retrospective use alone add 113 and then 95. Use exact fractional excess 103/b − 1 at each mean b.

| Available comparisons | Pooled mean | Pooled excess | After-break mean | After-break excess |
| --- | ---: | ---: | ---: | ---: |
| Original | 408/4 | +1/102 | 212/2 | −3/106 |
| Add 113 | 521/5 | −6/521 | 325/3 | −16/325 |
| Also add 95 | 616/6 | +1/308 | 420/4 | −2/105 |

Multiply each excess by 100 for percent. The two sign changes in the pooled column arise under one rule. The alternative stays negative. These few transitions illustrate a comparison of assumptions. They do not establish eligibility of a seasonal fit.

### LLD-SBX-A01-002340#R04

**BOUNDED_OPEN.** Change the rule at a fixed information end or advance the information under a fixed rule. To explain a combined difference select a [supported path](33-LLD-SBX-A01-002330-Revision-evidence.md#lld-sbx-a01-002330r03) through one of the intermediate cells. Subtract the corresponding excesses in points on the same percent scale. Give missing cells and any unsplit effect explicitly. Preserve both the original and the revised rule in the comparison.

Bound fits, candidates, origins, transitions and original evidence. An interrupted update cannot extend an expired term or make a later mean into an earlier decision. Reopen on a changed break, chronology, specification or allowed purpose.

## 4. Distinguish the effects

### LLD-SBX-A01-002340#V01

At the original end the shift to the after-break rule changes the excess by 100(−3/106 − 1/102), about −3.81 points. With the next transition it changes by 100(−16/325 + 6/521), about −3.77 points. Holding the estimated rule effect fixed at its first value would lose the interaction.

### LLD-SBX-A01-002340#V02

The first and last pooled answers are positive. Omitting the middle answer would hide the negative comparison and both reversals. Treating the later 113 as known at the original end changes the evidence boundary.
