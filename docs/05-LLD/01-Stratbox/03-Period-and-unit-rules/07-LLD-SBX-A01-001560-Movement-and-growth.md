# LLD-SBX-A01-001560 · Signed differences and growth on a ratio scale

**From −10 to +10 the signed movement is +20 and the change in magnitude is zero.** This proposed [statistical comparison](../../../02-What/01-Stratbox/01-Statistical-objects/22-Absolute-and-relative-movement.md#1-are-the-observations-comparable) computes [differences, relative movements and base-100 indices](../../../03-How/01-Stratbox/04-Integration-and-calculation/29-Calculating-movement-and-growth.md) under separate eligibility conditions.

[Direct dependencies](08-Movement-and-growth-dependencies.md#lld-sbx-a01-001560) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-001560r03). Decides which signed and relative operations apply to the qualified measure.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001560r01). Matches native units and economic definitions on the actual pair.

## Contents

1. Establish the economic basis.
2. Compute the signed difference.
3. Admit a growth rate or an index.
4. Qualify precision and intended use.

## 1. Bind the typed pair

### LLD-SBX-A01-001560#I01

**FIXED.** The comparison evaluator returns one disposition per commissioned operation. A valid subtraction does not establish a meaningful ratio. A known zero, unavailable amount and unqualified definition are different reasons for withholding a percentage.

### LLD-SBX-A01-001560#R01

Resolve earlier b and later x under the [requested temporal relation](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02) and [actual timing evidence](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01). Match the [economic roles](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01), coverage, population, currency, valuation, classifications, price basis, exposure and adjustment. Preserve the actual perimeter and any authorized bridge. Demand the same operative revision policy or an explicit comparison across versions. A new reconstruction gets its own attribution.

Take exact finite signed coefficients and scales with their native units, status and precision. Convert to one common unit with the stated exact multiplier for each side. Apply no currency or real-price conversion without its own valid valuation, dates and factors. Distinguish nominal, constant-price, currency-adjusted, calendar-adjusted and seasonally adjusted bases by actual treatment. Require an admissible domain for the measure before numerical calculation.

## 2. Compare in the common unit

### LLD-SBX-A01-001560#R02

Retain absence, withholding, invalidity, conflict and incomplete evidence separately for each side. Where both are usable, for amounts b = B/u and x = X/v with positive integer u and v, form d = (Xu − Bv)/(uv). Preserve the common amount unit and the exact sign. Do not lose a carry or compare rounded previews.

For a stock this measures net movement between instants. For a flow it compares two interval amounts. Loan issuance still requires its [monthly evidence](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r02). For rates and shares first establish the same convention and normalize to percent units. Subtraction gives percentage points. An index difference in index units and a change of the underlying level are separate claims.

## 3. Decide the denominator

### LLD-SBX-A01-001560#R03

For ordinary growth require an eligible nonnegative quantity on a meaningful ratio scale. A signed domain remains outside that rule even at two positive readings. Reject an arbitrary origin and a reported growth rate as ordinary growth operands. Require a separate ratio interpretation for a requested relative change of a rate or share.

With b = 0 return undefined for both growth and the corresponding relative index, even when x = 0. With b positive, x nonnegative and all other conditions met, return 100d/b percent or 100x/b index points with equality at 100. At x = 0 these are −100% and 0. Check the exact identity index = 100 + growth in percentage numbers before rounding. A known negative value violating a nonnegative definition is a source defect.

**BOUNDED_OPEN.** Where authorized use magnitudes |b| and |x| under an explicitly named magnitude comparison. Retain the original signs, any crossing or contact with zero, and distinguish |x| − |b| from |x − b|. Magnitude growth requires |b| positive. A specialized signed formula requires its own authority and definition.

## 4. Set the precision boundary

### LLD-SBX-A01-001560#R04

Apply an applicable minimum to the actual denominator in its stated units, using the specified strict or inclusive comparison. Retain a below-minimum finding independently of mathematical undefinedness. Without such a term a small exact positive base can qualify. Show the base, supported uncertainty and material sensitivity. If an underlying base could be zero, withhold unconditional underlying growth unless further evidence excludes that case. A rate on the printed operands can survive. For a threshold require one answer across all admissible linked values.

Bound input length, rational products, alternatives and elapsed work. A failed precision check leaves its own unresolved claim. Return the original pair, representations, evidence, operation, status, exact expression and any preview decision. A standard percentage preview uses [one final nearest-even rounding](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#2-how-is-a-display-decision-made). A specifically commissioned publication uses its own rule. Retain earlier comparisons when revising the evidence.

### LLD-SBX-A01-001560#V01

From 0.1 billion to 120 million of the same unit the increase is 20 million, growth 20%, index 120. From zero to ten keep +10 alone. A signed balance from 80 to 100 has difference +20. The same figures as eligible positive levels also give +25%.

### LLD-SBX-A01-001560#V02

From 0.01 to 0.02 the reported growth is 100% without a minimum. A minimum of 0.01 inclusive preserves it. A strict minimum of the same value excludes it. A separately admissible underlying base of zero defeats an unconditional underlying percentage under either reading of displayed precision.
