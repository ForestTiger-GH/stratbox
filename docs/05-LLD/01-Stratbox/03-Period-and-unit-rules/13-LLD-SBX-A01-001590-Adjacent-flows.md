# LLD-SBX-A01-001590 · Two monthly flows and their shared boundary

**December and January can be adjacent economic months in two different accumulation cycles.** This proposed [monthly comparison](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#1-which-observations-are-required) derives [two separate flows](../../../03-How/01-Stratbox/04-Integration-and-calculation/31-Comparing-months-from-cumulative-closes.md) before deciding change, growth or what support is missing.

[Direct dependencies](14-Adjacent-flows-dependencies.md#lld-sbx-a01-001590) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-001590r03). Calculates both amounts and the permitted monthly movement.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001590r02). Distinguishes a shared closing position from a new cycle opening.

## Contents

1. Build the two monthly roles.
2. Share a close only on a common basis.
3. Compute the requested movement.
4. Retain the evidence of each flow.

## 1. Find the months

### LLD-SBX-A01-001590#I01

**FIXED.** The comparison evaluator owns the pair. Each flow has its own admission decision. No subtraction across a reset, approximation of a missing boundary or cancellation inside an incomplete history can satisfy both.

### LLD-SBX-A01-001590#R01

For the requested later month generate its [strict predecessor](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02). Bind both full intervals, effective cycles, stock or flow classification, native units, sign domain, issue and information rule. For this method require time-additive cumulative flow support. A monthly amount reported directly belongs to a separately permitted route. Preserve any mandatory breakdown or complete preceding history in addition to the arithmetic endpoints.

For each month resolve the [applicable extraction contract](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r01). Reject a partial first or last month for a full-month comparison. Match the nominal close to the actual covered interval. A September close following a missing August cannot replace August as the opening of September.

## 2. Establish two openings

### LLD-SBX-A01-001590#R02

In one cycle let a close the preceding interval, b the first month and c the second. Resolve one b occurrence or one proven equivalent selection with all its supports. Establish [prefix agreement](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r02) at a for b and at b for c. When the first month starts the cycle take the verified opening zero as a. Recover earlier d = b − a and later m = c − b. Do both checks even when only their difference is wanted.

At a reset between the months use a and b from the old cycle and an independent zero z at the new start with c from the new cycle. Recover d = b − a and m = c − z. Require the zero evidence explicitly. Neither b nor its revision appears in m. Use these same two role pairs in any further recalculation. A change of measurement within the break requires separate proof of economic comparability.

## 3. Decide the movement

### LLD-SBX-A01-001590#R03

For each flow apply the [actual domain and precision checks](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r03) or the applicable specialist result. Preserve the [required fiscal chain](../02-Source-methods/121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r03) and [lending obligations](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) when applicable. Distinguish invalid gross flow from permitted signed balance. Where both flows qualify on a comparable basis return m − d. For [eligible growth](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) require d positive and form 100(m − d)/d percent. Preserve an eligible difference when a zero base prevents a percentage.

Only within the common cycle may the difference be expressed as a + c − 2b and the percentage as 100(a + c − 2b)/(b − a). Verify the expanded expression by substitution into the two accepted flows using exact integers or rationals. Preserve the original precision and round only after the requested comparison. Never divide the later increment by the earlier cumulative and call it monthly growth.

## 4. Return the two decisions

### LLD-SBX-A01-001590#R04

**BOUNDED_OPEN.** Return the ordered amounts, difference, rate or an authorized subset, with actual roles, common boundary or independent reset, revisions, checks and all unresolved terms. A separately admissible single flow can survive its neighbour's failure. Keep the requested pair incomplete. An explicitly commissioned statement may apply its own publication rounding rule only after the underlying comparison is determined.

Before inspection allow for three closing roles in one cycle or four including the second opening across reset, plus all alternative and control evidence. Limit digits, occurrences, retained detail and time separately. Resume a partial inquiry only against the same fixed conditions and rights. A new basis requires a new comparison.

### LLD-SBX-A01-001590#V01

For September 100, October 140 and November 178 in millions obtain 40 and 38. Difference −2 million, growth −5%. The change relative to the cumulative base is 190/7 percent. If only September is unavailable, November can still qualify at 38 while monthly growth remains unavailable.

### LLD-SBX-A01-001590#V02

November 900 and December 960 imply December 60. January 66 after a confirmed zero implies January 66 and growth +10%. Treating December as the opening of January produces −894 and fails the cycle test. With February 120 in the new cycle, January and February amounts are 66 and 54.
