# LLD-SBX-A01-001660 · Rounding a positive compound factor

**A rounded root is unnecessary for deciding the last digit of a compound percentage.** This proposed [precision decision](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#4-what-evidence-must-travel-with-the-answer) uses [the original ratio and annual horizon](../../../03-How/01-Stratbox/04-Integration-and-calculation/33-Calculating-annual-equivalents-and-compound-rates.md) for a positive rational base and exponent.

[Direct dependencies](28-Compound-precision-dependencies.md#lld-sbx-a01-001660) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-001660r03). Resolves the final digits directly from the preserved expression.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001660r01). Preserves the underlying pair and time basis.

## Contents

1. Preserve the defining expression.
2. Compare an exact candidate.
3. Locate the rounded result.
4. Bound the calculation and its evidence.

## 1. Bind the calculation

### LLD-SBX-A01-001660#I01

**FIXED.** The comparison evaluator owns each threshold and rounding decision. The original expression remains authoritative even after a supported preview. A numerical work limit cannot establish a tie.

### LLD-SBX-A01-001660#R01

For the [actual spacing](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r03) take a positive exact ratio a/b and exponent p/q with positive integers, reducing both fractions to lowest terms. Define F as the unique positive solution to F^q = (a/b)^p. The output is G = 100(F − 1) percent. Keep the originating amounts, sign requirements, calendar and source precision. This decision applies also when a quotient of two finite decimals produces a repeating decimal. A different exponent domain requires its own accuracy evidence.

## 2. Compare without taking the root

### LLD-SBX-A01-001660#R02

To compare G to a rational percentage t, form the exact factor candidate 1 + t/100 = c/d with d positive. If c ≤ 0 then G exceeds t. Otherwise compare a^p × d^q against b^p × c^q. The sign of left less right, equality or left greater gives the same order as G relative to t. Both powers are taken on the positive half-line where raising to q preserves strict order. This also handles a negative rate above −100%.

For a known exact equality report a tie before applying the requested predicate. For actual measured quantities require a [joint precision decision](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) in addition to this arithmetic on the printed inputs. For constant positive p/q, monotonicity permits checking a justified ratio interval at its two ends with actual inclusion. Unknown eligibility cannot be repaired through additional root digits.

## 3. Choose the display cell

### LLD-SBX-A01-001660#R03

For ordinary display choose nonnegative integer k, default two, and scale s = 10^k. Work in signed integer display units. Find consecutive integers L and H with L/s ≤ G < H/s. Start with L = −100s and H = 0. If G is nonnegative instead set L to zero and H to one. In the nonnegative case double H while G ≥ H/s, retaining the previous H as L. For finite F the doubling must eventually cross the target if resources suffice.

While H − L exceeds one, take J = floor((L + H)/2). Use R02 to replace H with J when G < J/s and otherwise replace L with J. This maintains the bracket and strictly reduces its length. At adjacent integers compare G to (2L + 1)/(2s). Take L below, H above, and the even integer on equality. This handles negative ties directly. Show the selected integer in k places with zero unsigned and retain the actual sign from R02 at zero. Never use the rounded result as the input to another annual comparison.

## 4. Set work and replay limits

### LLD-SBX-A01-001660#R04

**BOUNDED_OPEN.** Use exact powers or another certified bound resolving the same decision. For positive integer z of bit length w, z^r requires at most rw bits. Check the estimated sizes of both products, temporary storage, comparison budget, display length and time. Repeated squaring by the bits of r takes at most twice its bit length in multiplications. Check actual intermediate limits. No method is required to materialize a power beyond its allowance.

When interrupted return only proved comparisons and authorized bounds with the extent unresolved. Retain the reduced inputs, candidate, decisive side or equality, final bracket and parity for the claimed rounding. A verified threshold can survive failure to certify a finer display. A new endpoint, horizon or requested scale requires its own decision.

### LLD-SBX-A01-001660#V01

For doubling in two years compare 1.41415 and 1.41425 to the positive square root of two by squaring. Their squares straddle two. The result is 41.42%. Squaring 1.4142 yields 1.99996164, so that decimal cannot replace the original relationship.

### LLD-SBX-A01-001660#V02

Take an exact two-year ratio of (1.01005)^2. The annual percentage is exactly 1.005 and rounds to 1.00. Increase only the numerator of that ratio by one on the same ten-decimal scale. The strict comparison now passes 1.005 and the preview becomes 1.01. A ratio of (0.98995)^2 gives −1.005 and displays −1.00.
