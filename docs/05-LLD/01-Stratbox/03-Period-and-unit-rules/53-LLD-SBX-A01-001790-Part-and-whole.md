# LLD-SBX-A01-001790 · Contained shares and complete period amounts

**A 14% quarterly share can coexist with a monthly average above 36%.** This proposed [part and whole decision](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#1-is-this-a-share) qualifies [the relationship, time aggregation and movement](../../../03-How/01-Stratbox/04-Integration-and-calculation/35-Calculating-shares-and-amounts-per-unit.md) before division.

[Direct dependencies](54-Part-and-whole-dependencies.md#lld-sbx-a01-001790) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001790r03). Forms the share from corresponding eligible totals over the intended period.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001790r01). Checks the economic correspondence, valuation, roles and coverage of both amounts.
- Contributes [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R01](#lld-sbx-a01-001790r01). Qualifies the specific banking observations used in the overdue calculation.

## Contents

1. Establish the economic subset.
2. Check a partition separately.
3. Aggregate the two amounts.
4. Calculate movement at the supported level.

## 1. Bind the pair

### LLD-SBX-A01-001790#I01

**FIXED.** The contribution evaluator qualifies the part P and whole T as a pair. A purely numerical quotient cannot establish economic inclusion. The relevant source owner retains its stricter controls.

### LLD-SBX-A01-001790#R01

Resolve both [roles](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) including actual dated population, classification, valuation, definition, currency, adjustments, unit, reference window, selection cutoff and revision. Require evidence that every counted part belongs in the corresponding whole on that basis. Apply the [overdue decision](../02-Source-methods/37-LLD-SBX-A01-000900-Overdue-share.md#lld-sbx-a01-000900r02) to the appropriate bank pair. Retain all established defects and the reason a disputed observation cannot be used.

For supported nonnegative measures align exact units. A negative term or P > T is a conflict. With P = T = 0 the amounts are consistent and the share undefined. For T > 0 and 0 ≤ P ≤ T retain 100P/T percent with its exact operands. P = 0 is a valid zero. Missing or restricted amounts cannot be replaced by zero. A signed quotient requires its own [applicable interpretation](../02-Source-methods/123-LLD-SBX-A01-001330-Fiscal-ratios.md#lld-sbx-a01-001330r03).

## 2. Establish what adds up

### LLD-SBX-A01-001790#R02

For a partition enumerate the independent target membership and compare actual incidence. Require every eligible unit once, no outside units and the agreed treatment of unallocated amounts. Test disjointness and completeness before calculating a grouped share by addition. A single supported share can survive an unresolved overlap involving a second share. An exact sum of 100% alone cannot prove a partition.

For two known nonnegative parts A and B in T, on a common additive basis, their overlap lies between max(0, A + B − T) and min(A, B). Their union lies between max(A, B) and min(T, A + B). Additional structure can narrow the range. For 30 and 45 in 120 the possible union is bounded by 45 and 75. Attributing 75 requires disjointness.

## 3. Form a period share

### LLD-SBX-A01-001790#R03

For additive flows establish the same [complete time coverage](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r03) for both roles. Match each term and its controls before summing P and T separately. Divide once on those sums under R01. A month with both amounts zero contributes zero to each sum. Its monthly share remains undefined. Require every prescribed component even when a period amount is separately available.

**BOUNDED_OPEN.** Use a qualified pair of published totals where the question allows it. Preserve that origin independently of any monthly breakdown. For a requested mean of monthly shares qualify each selected share and the requested weighting separately. When each T is positive, weighting exact monthly shares by their own T reproduces the ratio of sums by cancellation. Equal weighting generally does not.

## 4. Compare the shares

### LLD-SBX-A01-001790#R04

Establish both eligible shares and common coverage or a justified bridge. Apply the [requested change unit](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r02). For a movement in points subtract the earlier exact percentage from the later. Dividing the two changes is a different calculation. Preserve source precision and any underlying uncertainty before rounding. Bound membership, intervals, exact arithmetic and time. On interruption leave unproved coverage open. Preserve an independently supported quotation under its own authority.

### LLD-SBX-A01-001790#V01

For wholes 2, 8 and 90 and parts 1, 4 and 9 the quarter share is 14%. The arithmetic mean of 50%, 50% and 10% is 110/3 percent. Change the parts to 2, 3 and 9. The quarter stays at 14% while the mean becomes 295/6 percent. Retain the quarter alone if the first two parts are missing and the quarterly amounts independently qualify.

### LLD-SBX-A01-001790#V02

The part moves from 30 to 36 within 120. The share moves from 25% to 30%, a gain of five points. The ratio of changes would require 6/0. For a reported overdue amount of one with a zero principal retain the disputed relationship even though division is also unavailable.
