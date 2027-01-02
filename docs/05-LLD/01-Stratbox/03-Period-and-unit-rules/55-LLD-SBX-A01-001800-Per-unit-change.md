# LLD-SBX-A01-001800 · Per-unit readings under two revisions

**A 4% fall in the denominator raises an unchanged amount per unit by 4⅙%.** This proposed [intensity decision](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#3-what-is-the-reference-population) separates [a change in the amount from a change of exposure](../../../03-How/01-Stratbox/04-Integration-and-calculation/35-Calculating-shares-and-amounts-per-unit.md), including a revision on the same measurement date.

[Direct dependencies](56-Per-unit-change-dependencies.md#lld-sbx-a01-001800) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001800r03). Decides which mixed numerator and exposure terms can support each attribution.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001800r01). Resolves the justified relationship of the reference population and the amount.
- Contributes [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R01](#lld-sbx-a01-001800r01). Supplies the applicable dated population with its original status.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001800r04). Controls release of details revealing a denominator.

## Contents

1. Bind amount and reference population.
2. Calculate and compare the two readings.
3. Attribute movement in a specified order.
4. Reconcile the selected explanation.

## 1. Establish the reference

### LLD-SBX-A01-001800#I01

**FIXED.** The contribution evaluator qualifies the intended relationship and the allocation of movement. A density can exceed 100. Its denominator need not be a population of direct recipients of the amount.

### LLD-SBX-A01-001800#R01

For each reading identify amount A, its measurement and valuation basis, a positive reference exposure N, exact positive multiplier k, unit, native dates, population, eligible versions, evidence cutoff and intended use. Require compatible exposure units and a justified mapping to the numerator including any lag. Name the output per k reference units. For a debt per opening resident use the [actual eligible population](../02-Source-methods/155-LLD-SBX-A01-001490-Resident-ratios.md#lld-sbx-a01-001490r03). For offices require the [simultaneous January readings](../02-Source-methods/25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r01) and the applicable coverage check. The cross-date debt convention cannot change that date rule.

A zero denominator leaves the result undefined. A negative exposure violates the definition. A missing amount or population prevents this reading. A signed numerator needs an explicitly suitable interpretation. Preserve any independently supported operand.

## 2. Compare the ratios

### LLD-SBX-A01-001800#R02

Normalize the amount scale and exposure once. Compute Q(A,N) = kA/N in exact units. Keep the underlying fraction and origin. For comparable pairs indexed 0 and 1 retain Q00 and Q11, where Qij uses amount i and exposure j. Compare on the same k and unit. Calculate movement Q11 − Q00. For separately eligible relative growth use the [earlier ratio as the base](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03). Keep date movement distinct from replacement of a denominator at the original date.

Where only N changes and both measured amounts are identical and positive, the ratio of readings equals N₀/N₁. If N falls by a fraction f strictly below one, relative growth equals f/(1 − f) as a fraction. The difference in rates cannot by itself show additional borrowing.

## 3. Establish meaningful substitutions

### LLD-SBX-A01-001800#R03

For a requested explanation qualify every mixed pairing independently on coverage, definition, time and rights. A mixed case is a stated hypothetical, even where both original quantities were observed. Require its compatibility and authorized use. If Q10 is admissible, changing the amount first gives an amount effect Q10 − Q00 then an exposure effect Q11 − Q10. For Q01, changing exposure first gives an exposure effect Q01 − Q00 then an amount effect Q11 − Q01. Use the same effect names in both outputs.

An unsupported intermediate prevents the corresponding attribution without necessarily changing either endpoint. Never choose the other order just because its inputs are available under a different mandate.

## 4. Close the bridge

### LLD-SBX-A01-001800#R04

**BOUNDED_OPEN.** Use the commissioned order or average each named effect across the two orders only if both are meaningful and equal weighting is authorized. Verify the sum against Q11 − Q00 before preview. Keep any interaction already assigned inside the effects. Preserve source uncertainty, alternative interpretations and the actual version of each operand. Assess disclosure of a hidden exposure from the amount and rate together.

For four candidate positions bound revision combinations, cross-scope checks and rational widths. A failed substitution or interrupted investigation leaves its effect unproved. Revisit all four roles when a mapping or definition changes. Keep the original result under its original authority.

### LLD-SBX-A01-001800#V01

At k = 1, 120 billion rubles in June over two million January residents yields 60,000 rubles per opening resident. Revising residents to 1.92 million yields 62,500. Population fell 4% and the quotient rose by 25/6 percent. Neither amount applies to borrowers alone.

### LLD-SBX-A01-001800#V02

Also change the amount to 126 billion. Q10 is 63,000 and Q11 is 65,625. Amount first assigns 3,000 and 2,625. Exposure first assigns 2,500 to population then 3,125 to debt. Equal weighting assigns 3,062.50 to debt and 2,562.50 to population. Remove authority for Q10 and withhold the symmetric account.
