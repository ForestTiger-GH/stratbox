# LLD-SBX-A01-002240 · Imposing a benchmark on adjusted flows

**A six-unit gap can be closed by adding two per month only if all three months may change.** This proposed [benchmark decision](../../../02-What/01-Stratbox/01-Statistical-objects/43-Adjusting-an-aggregate.md#4-what-may-be-reconciled) makes [a required aggregate identity](../../../03-How/01-Stratbox/04-Integration-and-calculation/45-Adjusting-an-aggregate-or-its-components.md) a separate authorized operation. It preserves the unconstrained estimates.

[Direct dependencies](118-Seasonal-benchmark-dependencies.md#lld-sbx-a01-002240) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R03](#lld-sbx-a01-002240r03). Determines the admissible finite allocation and tie order under a discrete benchmark.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-002240r01). Resolves the applicable edition of the target total.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002240r01). Checks the units, coverage and actual constrained positions.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-002240r04). Traces the consequences of a revised constraint through the supported claims.

## Contents

1. Bind the target and permitted changes.
2. Allocate an exact difference.
3. Enforce a fixed numerical grid.
4. Check the constrained result.

## 1. Establish the authority and domain

### LLD-SBX-A01-002240#I01

**FIXED.** The seasonal analysis owner qualifies an imposed identity separately from a fitted result. Only the authorized positions can absorb the required difference. A mathematical solution confers no authority to alter the original fit, an observed series or a release.

### LLD-SBX-A01-002240#R01

Freeze the target total B, benchmark issuer and edition, actual economic interval, available information, purpose, permitted precision, selected amounts x, complete affected roster, locked positions, allowed changes, weights, tie order, constraints and response to infeasibility. Establish common units, disjoint dated coverage, eligible inputs and any domain restrictions. Keep the original discrepancy D = B − sum of x in exact units. A benchmark in a different valuation or population needs a supported bridge.

This profile covers one additive equality with the approved starting values inside their allowed intervals. Set each locked change to zero. A mandatory nonzero correction at a specified position must be resolved separately before using this profile. Intersect all remaining allowances with the applicable domains. Unknown permission cannot be treated as an unlimited allowance.

## 2. Establish continuous changes

### LLD-SBX-A01-002240#R02

For an explicitly authorized proportional split with positive flexibility weights w on the free positions, assign each change d = Dw/W for total free weight W. Require W positive when D differs from zero. Equal weights give equal adjustments. The changes sum to D. Test every bound and lock. A fixed proportional rule with a failed bound is infeasible under that rule. A different allocation needs its own authority. At D = 0 retain the original eligible readings.

## 3. Establish discrete changes

### LLD-SBX-A01-002240#R03

For a separately authorized grid profile require one positive step, integer change limits in steps, D exactly divisible by the step and positive rational flexibility weights. Let K be the signed number of steps needed. Minimize the sum of squared step changes divided by their respective weights. Check that the free capacities in the required direction suffice. With an admissible zero change at each position, any opposite movements can be reduced together toward zero, preserving the total and reducing this objective.

Starting from zero, assign each required step in the sign of K to a position with remaining capacity and the smallest (2j + 1)/w, where j is its number of already assigned steps. Break exact ties by the approved stable order. This expression is the extra cost of the next step. Each position's sequence is increasing, so taking the cheapest available steps selects a minimum-cost feasible set respecting every prefix. Use exact comparisons. Record ties and the chosen order. Check step and comparison budgets before expansion.

### LLD-SBX-A01-002240#R04

**BOUNDED_OPEN.** Use only the authorized allocation. For linked benchmarks, different grids or other objectives require a separate qualified decision. Verify every original term plus change, bounds, locked positions, units and the final exact sum against the actual target. Preserve differences after presentation rounding separately. At infeasibility, interruption or excessive cost return the original estimates where supported with the unresolved constraint. Never commit a partial allocation as a reconciled total.

Return both series with their basis, discrepancy, authority, selected method, treatment of ties and any affected movement. Identify the primary series for each use. Reassess dependent claims on revised benchmarks, observations, membership or effective adjustment terms.

## 4. Distinguish solutions

### LLD-SBX-A01-002240#V01

For 100, 103 and 101 with target 310 the difference is six. Equal unrestricted weights give 102, 105 and 103. If the third must remain 101, an authorized equal split over the other two gives 103, 106 and 101. If each free increase is limited to two, the maximum total is 308.

### LLD-SBX-A01-002240#V02

On a one-unit grid, a gap of one across equal free weights has several equally good assignments. Require the approved tie order. A target gap of half a unit admits no exact assignment on that grid even when the continuous split is feasible.
