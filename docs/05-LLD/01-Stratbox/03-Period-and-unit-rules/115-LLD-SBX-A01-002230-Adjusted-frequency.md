# LLD-SBX-A01-002230 · Monthly and quarterly adjustment paths

**A difference between a quarterly estimate and three adjusted months can combine frequency and new information.** This proposed [frequency comparison](../../../02-What/01-Stratbox/01-Statistical-objects/43-Adjusting-an-aggregate.md#3-at-which-frequency-was-the-estimate-made) establishes [the intermediate reading that separates those changes](../../../03-How/01-Stratbox/04-Integration-and-calculation/45-Adjusting-an-aggregate-or-its-components.md). It preserves any difference that cannot be assigned uniquely.

[Direct dependencies](116-Adjusted-frequency-dependencies.md#lld-sbx-a01-002230) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R02](#lld-sbx-a01-002230r02). Qualifies the two fit frequencies and observed scope of the comparison.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002230r01). Confirms matching raw measurement and actual calendar-quarter support.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-002230r02). Supplies eligible evidence at each named origin.

## Contents

1. Recover the same raw quarter.
2. Build the two estimates at one origin.
3. Move the information boundary.
4. Limit the attribution.

## 1. Establish the economic quarter

### LLD-SBX-A01-002230#I01

**FIXED.** The seasonal analysis owner identifies the raw quarter, the frequency of each fit and the information available to it. An estimated future month cannot turn two observed months into a complete observed quarter.

### LLD-SBX-A01-002230#R01

Freeze the calendar quarter, exact three constituent months, economic quantity, aggregation rule, units, source selections, measurement dates, actual information end and applied seasonal target. Establish each [required interval](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r03) and the relevant cumulative increments or monthly controls. Record the direct raw quarterly observation and its own evidence where applicable. Independently reconstruct the quarter from complete compatible monthly flows when required. Reconcile under the actual raw control rule.

An independently supported quarterly amount may survive a missing monthly publication. Preserve that qualification. The missing month still blocks the complete observed monthly account. If an alternative estimate is requested, retain the affected month, basis, assumptions and status and reassess the result under that separate question.

## 2. Compare frequency on matched information

### LLD-SBX-A01-002230#R02

At origin a resolve the actual information set for each required source and calendar. Fit or recover the supported quarter-frequency reading Q(a) on complete raw quarters. Separately recover each monthly adjusted flow from one coherent eligible monthly treatment and sum the three as M(a). Retain the [actual seasonal cycles](99-LLD-SBX-A01-002150-Seasonal-span.md#lld-sbx-a01-002150r02) and the intended last observations at each frequency. Require the complete corresponding quarter even when the monthly fit includes a later supporting observation.

For a controlled comparison match origin, actual availability, definitions, treatment and output roles. Preserve differences in aggregation, preprocessing, extensions, historical reach and candidate selection. Calculate M(a) − Q(a) in common exact units. Identify all changed conditions. A joint method contrast cannot justify assigning the full difference to a single filter.

## 3. Change the origin

### LLD-SBX-A01-002230#R03

For later information b qualify a new monthly result M(b) for the same measured quarter. Hold the declared procedure and required scope fixed or name any additional changes. Compute M(b) − M(a) on that comparison. Add the first contrast to recover M(b) − Q(a). The common M(a) must be the same actual reading on both steps. Rounding each difference independently can spoil the displayed sum.

For the other order require Q(b) on the supported later information. Then use Q(b) − Q(a) followed by M(b) − Q(b). A later month without a new quarterly publication may still affect a fresh calculation if that calculation is supported and authorized. A copied Q(a) cannot establish that the renewed quarterly method gives the same answer.

### LLD-SBX-A01-002230#R04

**BOUNDED_OPEN.** Use either [evidenced path](89-LLD-SBX-A01-001970-Issue-substitutions.md#lld-sbx-a01-001970r03) or a supported combined remainder. State the actual comparison of vintages and the effect of any failed intermediate. If a method requires a benchmark, resolve the constraint separately and retain the unconstrained estimates. Check authorized precision, both endpoints and the selected role for each quotation.

Bound input spans, candidate fits, availability history, numeric comparisons and evidence. Keep uninspected distinctions open after interruption. Recompute only on a fresh qualified basis after adding a month, replacing a quarterly total or changing the approved calendar.

## 4. Distinguish the effects

### LLD-SBX-A01-002230#V01

On September information Q(a) = 310 and the adjusted months are 100, 103 and 101. Their sum 304 gives −6. On October information M(b) = 301. The later change is −3. The combined −9 is fixed by the endpoints.

### LLD-SBX-A01-002230#V02

If a supported later quarterly estimate is 307, the second path gives −3 then −6. If it is instead 312, the same endpoint difference gives +2 then −11. Without Q(b) the first path can remain valid while the reverse allocation stays open.
