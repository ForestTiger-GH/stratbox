# LLD-SBX-A01-001630 · Exact arithmetic and final rounding

**One count above a tie can change the last displayed digit.** This proposed [calculation decision](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#1-what-is-the-numerical-promise) fixes the [exact quantity, comparison and ordinary display](../../../03-How/01-Stratbox/08-Recipient-verification/13-Verifying-precision-and-rounding.md) independently of the size and order of a table.

[Direct dependencies](22-Exact-comparison-dependencies.md#lld-sbx-a01-001630) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001630r02). Preserves exact operations and supported precision until the requested decision.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001630r01). Establishes compatible native quantities and authorized units.
- Contributes [ARC-SBX-A01-000030#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m01) · [R01](#lld-sbx-a01-001630r01). Provides the applicable direct quarter with its own limits.

## Contents

1. Recover the native numbers.
2. Keep the promised arithmetic exact.
3. Compare before rounding.
4. Select the display rule at the last step.

## 1. Interpret before converting

### LLD-SBX-A01-001630#I01

**FIXED.** The statistical evaluator owns the numerical result and each decision it claims. The representation owner applies the commissioned display. An unsupported calculation, undefined quotient and unavailable observation produce different outcomes.

### LLD-SBX-A01-001630#R01

Freeze the typed operation, operand order, native occurrences, source states, units, multipliers, measurement basis, model of precision, intended comparison and output unit. Match the [actual economic roles](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01). Require finite values and satisfy the method's own input range before arithmetic. Preserve original spelling and reporting step separately from the numerical value. For a finite decimal with signed integer coefficient c and f fractional places in its resolved representation, use c divided by 10 to the power f. Apply an explicit decimal exponent by multiplying numerator or denominator by the corresponding power of ten. Require integral results where an exact count is expected.

A selected quarter retains the [direct grid and scale rules](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r03) of that operation. Pass its completed answer and its precision status into any wider calculation. A direct refusal contributes no numeric operand.

## 2. Carry the entire result

### LLD-SBX-A01-001630#R02

Represent supported exact values as integer pairs a/b with b positive. Preserve the actual multipliers and apply each authorized unit conversion once. For a/b and c/d use (ad ± bc)/(bd), ac/(bd) and ad/(bc) respectively for addition or subtraction, multiplication and division. Require c nonzero for division and normalize the denominator sign. Reduce by a common divisor when useful. Preserve zero as 0/1 with original evidence. Keep the declared order of operations and any intermediate rounding that is itself an economic definition.

A supported carry is part of the output even beyond the input width. Estimate integer storage before scaling. For products use at most the sum of factor bit lengths and for sums one more than the maximum after alignment. Allow for denominators and comparisons as well. If a promised operation cannot be resolved within the approved resource bounds, stop that decision with an explicit precision or work limit. Never shorten the operands silently. For a non-rational result keep the defining expression and require a justified decision on it.

## 3. Decide the threshold

### LLD-SBX-A01-001630#R03

For an analytical threshold c/d in the same unit compare ad with bc. Preserve equality, direction and the required strict or inclusive predicate. A threshold on displayed values compares the actual delivered numbers after their respective authorized formatting operations. A rule about printed text also requires the commissioned spelling, signs and places. A display tie cannot decide an analytical rank.

Keep a statement about the printed inputs separate from one about the measured quantity. Use the [supported decision range](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) for the latter. If no threshold decision is established at the required scope, return that limit even when the displayed number is available.

## 4. Round exactly once

### LLD-SBX-A01-001630#R04

**BOUNDED_OPEN.** Use the specified output and unit. For ordinary growth, point changes and spreads accept a nonnegative integer k, default two. On the final a/b divide |a| × 10^k by b for integer quotient q and remainder r in [0,b). Increment q if twice r exceeds b, or equals b and q is odd. Restore the sign, place the decimal point k places from the right and preserve trailing zeros. Show zero magnitude without a minus sign, retaining the exact original sign and whether it is a rounded zero.

For a prescribed book, fiscal quotient, publisher or issued quotation keep that specific convention and identify the rounding stage. Regenerate directly from the qualified result. A prior preview cannot be a shortcut. Bound the digit count, scale, display length and time before expansion. A permitted exact fraction can survive a failed preview.

### LLD-SBX-A01-001630#V01

From 10,000,000 to 10,100,499, 10,100,500 and 10,100,501 the respective growth percentages are 1.00499, 1.005 and 1.00501. Only the last exceeds 1.005. The previews are 1.00, 1.00 and 1.01. Rounding the final ratio to 1.01005 before conversion would erase that distinction.

### LLD-SBX-A01-001630#V02

The exact changes −1.005 and −1.015 display −1.00 and −1.02. A change of −0.004 displays 0.00 and retains its negative direction. For a two-digit integer input profile, 99 + 1 still requires 100 when permitted as a sum.
