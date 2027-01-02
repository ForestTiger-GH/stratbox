# LLD-SBX-A01-002190 · Event search and restoration

**Excluding a closure while estimating ordinary seasonality can still leave the actual loss in the reported activity.** This proposed [event decision](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#3-which-shock-should-the-answer-retain) specifies [what is isolated, removed and restored](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/27-Handling-breaks-and-exceptional-events.md). It distinguishes a prior event hypothesis from a date selected after seeing the series.

[Direct dependencies](108-Event-treatment-dependencies.md#lld-sbx-a01-002190) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R02](#lld-sbx-a01-002190r02). Decides which effects are removed for fitting and restored for actual use.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002190r01). Matches event, segment, measurement and exposure.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R03](#lld-sbx-a01-002190r03). Establishes the information used for candidate selection at each origin.

## Contents

1. Bind event identity and effect.
2. Reconstruct the intended output.
3. Account for the search.
4. Challenge the selected treatment.

## 1. Bind the economic event

### LLD-SBX-A01-002190#I01

**FIXED.** The seasonal analysis owner gives each supported exceptional effect an explicit role during estimation and in every requested output. Any response that removes realized exceptional activity identifies the counterfactual it represents.

### LLD-SBX-A01-002190#R01

For each candidate event freeze the underlying occurrence, affected economic activity, dates and precision of dating, evidence available at the cutoff, eligible scale, amplitude, [persistence](105-LLD-SBX-A01-002180-Seasonal-break.md#lld-sbx-a01-002180r03), imposed or estimated status and admissible purpose. Resolve any overlap with the [operating calendar](101-LLD-SBX-A01-002160-Operating-calendar.md#lld-sbx-a01-002160r02), other events and earlier source corrections. A single loss with two labels must have one economic allocation or an explicit joint treatment.

Distinguish a known action and date from its estimated effect. A known holiday alone cannot establish the amount of lost activity. If two proposed effects cannot be separated, restrict any individual attribution and preserve the supported joint effect. Hold a historical use that needs an announcement absent at the decision date.

## 2. Establish the reconstruction

### LLD-SBX-A01-002190#R02

For an additive account write the actual observation as underlying activity U plus ordinary seasonal effect S, calendar effect C and the sum of exceptional contributions E, with any further components explicitly identified. Keep the signs on the scale where the relationship holds. For an event isolated before fitting, remove its signed effect from the estimation input. Restore it exactly once to every output intended to retain it. If it was never removed, do not add it again. Verify both reconstructed input and intended output.

For a separable multiplicative account with supported positive factors use products and division on that basis. Where terms are on a transformed scale require the applicable inverse sequence, bias treatment and unit before combining amounts. An additive loss on the observed scale cannot be restored by adding the same number on a logarithmic scale. Record any residual beyond the stated numerical tolerance.

## 3. Establish what was searched

### LLD-SBX-A01-002190#R03

Record the eligible event types, date ranges, exclusions, competing combinations, order, criterion, numerical limits, stopping rule and handling of ties before an authorized search. Separate decisions set from independent evidence from those chosen after inspecting the observed series. Preserve proposed, tried, unavailable, disqualified and selected cases with reasons. Count a tested change of date or decay as another opportunity where it can change selection.

For each historical origin regenerate the admissible opportunities and selection from the information then available. A date chosen on the full sample can be a later retrospective alternative. It cannot establish that an earlier analysis selected that date. Bound combinations before enumeration. If work stops early, retain the actual search extent and hold a claim of best over the whole set.

### LLD-SBX-A01-002190#R04

**BOUNDED_OPEN.** Use a specified event, an authorized bounded selection or a comparison without an event term. Hold history and eligible information fixed across the rival treatments. Compare effective scales, adjusted levels, signed movements, uncertainty, residual evidence, revisions and later performance where available. Review every material difference against the stated use. A desired direction cannot select the date, treatment or exclusion.

Carry the exact restoration decision and any unresolved sensitivity into the statistical review. Revisit overlapping effects together when the calendar, measurement basis, sample or event evidence changes. Preserve historical choices and the assumptions that justified them.

## 4. Distinguish estimands

### LLD-SBX-A01-002190#V01

Normal activity 100, seasonal addition 12 and genuine loss 30 give observed 82. Removing seasonality alone leaves 70 and adding 12 recovers 82. Removing the loss as well gives a counterfactual 100. Adding 12 and subtracting 30 again recovers 82. Allocating that loss twice would instead reconstruct 52.

### LLD-SBX-A01-002190#V02

The same final jump is a candidate on six dates under three event forms. If all combinations are admissible, there are eighteen single-event opportunities and a separate no-event alternative. Reviewing only the selected final date cannot establish that the decision was fixed in advance.
