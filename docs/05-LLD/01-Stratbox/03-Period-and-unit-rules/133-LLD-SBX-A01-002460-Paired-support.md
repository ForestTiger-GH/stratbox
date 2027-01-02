# LLD-SBX-A01-002460 · Reconstructing the paired sample

**A single missing close can remove two adjacent changes from the sample.** This proposed [pair accounting rule](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#4-which-pairs-reached-the-result) recovers [the sample for each comparison](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/29-Pairing-dates-and-return-intervals.md) and the evidence lost on common support.

[Direct dependencies](134-Paired-support-dependencies.md#lld-sbx-a01-002460) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R03](#lld-sbx-a01-002460r03). Determines each supported sample and the common target intersection.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-002460r02). Qualifies economic correspondence and actual position matches.

## Contents

1. Create a position for each intention.
2. Assign outcomes to both sides.
3. Derive matched comparisons.
4. Challenge equal counts.

## 1. Create a position for each intention

### LLD-SBX-A01-002460#I01

**FIXED.** The pair owner preserves the expected roster separately from actual readings. Every requested occurrence receives an outcome. A statistical numerator and both dispersion terms use exactly the same included pairs on a particular calculation.

### LLD-SBX-A01-002460#R01

Freeze the target roster from [the commissioned schedule](129-LLD-SBX-A01-002440-Paired-closes.md#lld-sbx-a01-002440r02), direction and shifts, methods, prehistory, cutoffs, minimum support and maximum gap terms. For each intended occurrence retain a target key independent of the method, with target identity, interval or close, calendar convention and role. Below it retain one comparison position per requested arm with actual source keys, revisions, transformations, base positions, timing and matched candidate dates.

Resolve any multiplicity before joining. When several positions intentionally use the same reference history, preserve its actual identity and full multiplicity. Distinguish repeated comparison roles from independent evidence. Neither duplicate deliveries nor a many-to-many date join can create a new scheduled observation.

## 2. Assign outcomes to both sides

### LLD-SBX-A01-002460#R02

Within each arm check permission, timing and [counterpart count](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r03), economic continuity, transformation domain, supplied precision and control evidence. Record every applicable reason at its stage within the visible scope. Distinguish inapplicable session, missing observation, unavailable at origin, invalid base, conflict, failed examination and unexamined. Absence of one operand excludes both values from this pair. Do not shift later observations to fill the position.

For each required position record usable, excluded with established reason or unsettled. If one condition already excludes it, unresolved secondary reasons stay recorded. Reconcile these three counts against the original roster at the same grain. A separate exclusion count by reason may exceed the number of excluded pairs.

## 3. Derive matched comparisons

### LLD-SBX-A01-002460#R03

For a comparison across methods take the intersection of usable target keys on identical requested scope. Reconcile actual intervals and counterpart identity according to the intended contrast. Two lags may deliberately use different X dates on the same target. If a method changes target meaning, separate the questions. Recompute every arm on the common set, including transformations defined by sample, ranks and fitted controls. Preserve each arm's own supported answer for its own purpose.

For each set report expected, used and unresolved positions, first and last eligible bounds when present, longest run of unused expected positions including endpoints and elapsed uncovered spans on the original schedule. State actual duration weight per pair if relevant. Unequal weighting requires a different statistic from the equal-pair comparison.

### LLD-SBX-A01-002460#R04

**BOUNDED_OPEN.** Use a merge in target order or indexed matching with the same keys and multiplicity. For a finite roster of n positions and a arms a full dense account has n times a outcomes, in addition to prehistory and source evidence. Bound both before traversal. An interruption leaves pending positions visible at their original coordinates. Resume against the unchanged roster and evidence or rebuild affected arms and their intersection. No complete comparison follows from a prefix alone.

## 4. Challenge equal counts

### LLD-SBX-A01-002460#V01

Take seven scheduled closes and six one-step returns ending at 2 through 7. Losing close 4 invalidates ends 4 and 5, leaving 2, 3, 6, 7. The longest gap is two. Independently dropping the same close on the other side removes no further pair.

### LLD-SBX-A01-002460#V02

A second arm instead loses close 5. Its four ends are 2, 3, 4, 7. On the common target only 2, 3, 7 survive. A minimum of four qualifies each arm alone and fails for the joint comparison.
