# LLD-SBX-A01-001490 · Population change and resident denominators

**A rate can change when only its population estimate changes.** This proposed [population comparison](../../../02-What/01-Stratbox/01-Statistical-objects/17-Population-counts-means-and-estimates.md#4-change-and-intensity) qualifies the [actual component, denominator and time relationship](../../../03-How/01-Stratbox/04-Integration-and-calculation/26-Reconciling-population-and-per-resident-measures.md) before the statistical evaluator computes any quotient.

[Direct dependencies](156-Resident-ratios-dependencies.md#lld-sbx-a01-001490) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R03](#lld-sbx-a01-001490r03). Qualifies the resident denominator for its requested numerator.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001490r01). Establishes comparability of both native populations.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001490r02). Resolves the difference or relative change under its declared time basis.
- Contributes [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R02](#lld-sbx-a01-001490r02). Applies the corresponding total and component to the requested share.

## Contents

1. Decide which populations can be compared.
2. Calculate a change or share.
3. Establish the denominator of a different quantity.
4. Retain the fraction behind the display.

## 1. Match the questions

### LLD-SBX-A01-001490#I01

**FIXED.** The population interpreter identifies each resident count and its permitted use. The statistical evaluator owns the requested difference or fraction. Preserve both the status of the underlying observations and the separate outcome for the comparison.

### LLD-SBX-A01-001490#R01

Freeze the [requested operands](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) and comparison direction. For each operand require the [eligible choice](143-LLD-SBX-A01-001430-Population-selection.md#lld-sbx-a01-001430r03), [source quantity](151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r01) and applicable controls. Match resident definition, territorial extent, component, stock or mean, calendar and person units. Establish comparability across any census, classification or [boundary change](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r04). Expose a break where correspondence is incomplete. A requested comparison of different perimeters must identify that separate question.

Order different dates by actual time. For two versions of one position require the intended older and newer selection, even where publication and observation order differ. Call the latter a revision. Where date and issue choices both change, preserve both changes. A direction alone gives no attribution to migration.

## 2. Derive a change or share

### LLD-SBX-A01-001490#R02

For earlier E and later F on compatible bases return F − E persons. For a requested relative change require E > 0 and form 100(F − E)/E percent. These operations apply to published representatives. Keep mean precision qualifications. A zero base leaves the absolute difference intact and the percentage undefined.

For a reported share take C and T of one edition, date, basis, perimeter and population. Require reported C, T > 0, 0 ≤ C ≤ T and a supported [stock](151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r02) or [mean check](151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r03) when all three fields exist. A missing other component must leave this use eligible. Return 100C/T percent. If independently reconstructed, name that origin and its separate support before computing a derived share. Never backfill the reported component. For a change in shares subtract the two exact percentages and label percentage points.

## 3. Match an outside numerator

### LLD-SBX-A01-001490#R03

For stationary offices give the banking interpreter only a positive qualified reported January total on the same day and perimeter. Include the channel and provisional status where the operational publication qualifies. A local reconstruction of an intervening month cannot substitute. The [banking coverage check](25-LLD-SBX-A01-000840-Office-density.md#lld-sbx-a01-000840r02) owns any separate combination of reported territorial operands.

For a different numerator require its own eligible issue, definition, scale, unit and date, plus an explicit relation to this resident population. Record any approved lag, exposure or normalization. For amount N in source units worth s rubles each and P positive persons compute sN/P rubles per resident. Carry the lag in the result. A first-day stock shown at a prior close retains its original date. A missing or unresolved denominator blocks the rate without converting a qualified numerator into a gap.

## 4. Present once

### LLD-SBX-A01-001490#R04

**BOUNDED_OPEN.** Retain exact integers or rational amounts. Use the specified nonnegative integer display places, two by default for percentages. For a signed numerator a over positive b divide |a| × 10 to the requested power by b. Increment the integer quotient for a remainder above half of b, or at half when the quotient is odd. Restore the sign, place the decimal point and suppress a minus on displayed zero. Keep the exact sign and magnitude available. A monetary display requires its stated unit and precision.

Bound operand counts, digits, scale expansion and the display length. On exhaustion return only the established scope with the limitation. Recompute on a new denominator choice under a new comparison identity. The rate decision has no authority to alter the original series.

### LLD-SBX-A01-001490#V01

From 0 to 4 the change is +4 persons. The relative change remains undefined. At 1 and 3 out of 32 the exact shares 3.125% and 9.375% display 3.12% and 9.38%. Their change is 6.25 percentage points, despite a displayed subtraction of 6.26.

### LLD-SBX-A01-001490#V02

For 120 billion rubles of June debt and a specified January denominator, 2,000,000 and 1,920,000 give 60,000 and 62,500 rubles per January resident. Keep the same debt position. Removing the approved time relationship prevents both rates while leaving the debt unchanged.
