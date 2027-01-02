# LLD-SBX-A01-001670 · Rate movements and ordered spreads

**A rate rising from 8% to 9% gains one percentage point and grows by 12.5% on an eligible relative basis.** This proposed [rate comparison](../../../02-What/01-Stratbox/01-Statistical-objects/27-Rate-movements-spreads-and-indices.md#1-what-changed-in-a-rate) preserves the [ordered instruments, reference and output unit](../../../03-How/01-Stratbox/04-Integration-and-calculation/34-Comparing-rates-spreads-and-index-readings.md) behind each answer.

[Direct dependencies](30-Rate-differences-dependencies.md#lld-sbx-a01-001670) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R04](#lld-sbx-a01-001670r04). Decides which rate difference or change of spread is supported.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001670r03). Checks the ordered instruments, terms and time support.

## Contents

1. Identify and convert the rate.
2. Select the meaning of movement.
3. Form an ordered spread.
4. Calculate its change at fixed terms.

## 1. Recover the convention

### LLD-SBX-A01-001670#I01

**FIXED.** The comparison evaluator owns the output unit and orientation. A percentage sign on two displayed positions cannot establish comparable denominators, rate conventions or eligibility for relative growth.

### LLD-SBX-A01-001670#R01

Resolve each [economic position](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) including instrument, issuer or population, date or period, currency, tenor, day count, compounding, annual convention, weighting, denominator meaning, adjustment, precision and vintage. Distinguish a rate, a share, a quoted growth rate, an index or a factor before conversion. For shares preserve the actual numerator and denominator evidence and their reference period. A change in the population requires a supported correspondence. A deliberately different treatment must be part of the stated comparison.

For a supported fractional level r convert once to 100r percent. For a percentage level use the actual value. A rate explicitly supplied in basis points converts to percent by division by 100. Preserve the native scale and any prior conversion. Resolve an unknown scale or mixed convention before arithmetic.

## 2. Establish point and relative movements

### LLD-SBX-A01-001670#R02

For comparable earlier and later levels b and x expressed in percent, compute x − b percentage points. Multiply that exact difference by 100 for basis points. A negative rate or zero base does not by itself prevent this subtraction. Keep the two dates and definitions with the result.

For an explicitly requested relative movement require a meaningful ratio scale and the [eligible growth basis](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03). Compute 100(x − b)/b percent. A known zero base leaves the relative value undefined. A growth rate printed as a percentage does not acquire a second growth interpretation by conversion. Keep each decision independent.

## 3. Establish an ordered spread

### LLD-SBX-A01-001670#R03

For each date bind left and right roles before reading the rates. Resolve the common comparison period, instrument-specific terms and every intended difference. A named lending less funding comparison can have deliberately different tenors. An unexplained change in one tenor breaks that role across dates. Require both readings under the approved scope and joint information boundary.

Take left L less right R in the common percent scale. Return L − R percentage points, negative when L is lower. Preserve both operands and orientation even at zero. A missing leg leaves the spread unresolved. Never substitute a more recent unmatched leg or reorder by magnitude.

## 4. Compare the same pair

### LLD-SBX-A01-001670#R04

**BOUNDED_OPEN.** Return the spread, its movement or both. For the movement require [matched time support](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r03) and the same ordered roles at both dates. In exact units verify (L₂ − R₂) − (L₁ − R₁) = (L₂ − L₁) − (R₂ − R₁). A selected point change in one instrument cannot substitute for the four required observations. Retain the joint dependence between any reused rates.

Apply [the ordinary preview](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r04) after scaling to the chosen unit. Test the [actual uncertainty](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) before claiming a direction of measured movement. Bound candidate pairs, rational operations, representations and time. On an incomplete comparison return the individually qualified spreads only where authorized, with the remaining role identified. Reopen on any change of orientation, convention, evidence or instrument.

### LLD-SBX-A01-001670#V01

From 0.08 as a fraction to 9% obtain +100 basis points. From −0.5% to +0.2% obtain +70 basis points. For a move from zero to 1% retain +100 basis points with the relative change undefined. A scale inferred twice on the first input would instead compare 800 with 9.

### LLD-SBX-A01-001670#V02

Take 12% less 8%, then 13% less 10%. The spread moves from 4 to 3 percentage points, a change of −100 basis points. Reversing both pairs gives +100 basis points. Reversing only the second produces a spurious −700 basis points. Hold that comparison even if the arithmetic identity was evaluated on the wrongly relabelled pair.
