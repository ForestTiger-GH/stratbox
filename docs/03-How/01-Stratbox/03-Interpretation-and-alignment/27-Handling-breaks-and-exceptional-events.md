# Handling breaks and exceptional events

**Check continuity before fitting a shift.** A rise from 100 to 130 can reflect a new reporting population, a price change or newly recurring activity.

**Target Stratbox procedure.** For an analyst deciding the scale, comparable history and treatment of an exceptional movement in a seasonal estimate.

## Contents

1. Choose a scale the observations support.
2. Assess continuity and persistence.
3. Decide what to restore.
4. Challenge the decision at the original end.

## 1. What should remain stable?

**A1 · Under [ZD-01](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#1-which-variation-should-be-stable) compare absolute and relative variation at different underlying levels.** A regular addition of 10 at 100 and 200 gives 10% and 5%. A factor of 1.1 instead gives additions of 10 and 20. Examine where the two explanations separate and whether variability changes over time.

For [ZD-02](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#1-which-variation-should-be-stable) check strict positivity across the actual domain before taking logarithms. Preserve legitimate zeros and negative observations when that profile fails. A signed flow can enter a separately qualified additive treatment. Adding a convenient constant changes relative variation and requires separate justification of the new quantity.

## 2. Did measurement or behaviour change?

**A2 · Under [ZD-03](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#2-what-changes-the-usable-history) check boundaries, coverage, valuation, classification, source and collection changes.** Locate any documented comparable overlap or accepted bridge and identify exactly which dates and concepts it reconciles. If absent, keep separate histories and [count admissible support again](25-Qualifying-history-for-seasonal-adjustment.md). A good statistical fit cannot repair a missing economic link.

Apply [ZD-04](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#2-what-changes-the-usable-history) at the last observation. A single shock of +30 and a permanent shift of +30 can fit equally well. On a stable baseline of 100 their next contributions would be zero and 30 respectively. A temporary effect with a declared half decay per period would give 15. Check for an evolving seasonal pattern as well. Identify which later observation or independent event evidence would distinguish the treatments.

## 3. Which loss belongs in the adjusted level?

**A3 · For [ZD-05](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#3-which-shock-should-the-answer-retain) specify each event, dates, evidence available then, magnitude, scale, admissible purpose and role during estimation and in the final series.** Isolating a closure while estimating the ordinary seasonal factor can still leave its genuine loss in measured activity.

For [ZD-06](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#3-which-shock-should-the-answer-retain) take ordinary activity of 100, a seasonal addition of 12 and a one-time loss of 30. The observed level is 82. Removing seasonality alone leaves 70. Removing the loss as well gives a counterfactual 100. Reconstruct the observed level as 70 + 12 or 100 + 12 − 30 respectively. Check the [calendar treatment](26-Testing-calendar-exposure.md) for a closure already accounted for before restoring any effect.

## 4. Was the treatment chosen after seeing the sign?

**A4 · Under [ZD-07](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#4-what-evidence-would-change-the-treatment) distinguish preselected events from a search after inspection.** Record eligible events and dates, exclusions, selection criterion, candidate count, actual choices and stability on new evidence. For an earlier endpoint repeat the decision with information available then. A date selected on the full sample cannot stand in for it.

For [ZD-08](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#4-what-evidence-would-change-the-treatment) compare supported scales and interventions on like history including a plausible case without the event term. Check [levels and movement](24-Identifying-the-movement-after-adjustment.md), uncertainty, residual evidence and historical revisions. Carry unresolved material differences into review. A preferred direction supplies no grounds for choosing or dating a shock.

**FIXED.** Establish comparability and identify each effect removed, retained or restored.

**BOUNDED_OPEN.** Compare admissible scales and event treatments. Test a final shock and a closure already present in the calendar.
