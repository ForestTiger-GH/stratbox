# LLD-SBX-A01-001230 · Net register movement and shares

**A monthly panel can show two counts that cannot form a share.** This proposed [stock calculation](../../../02-What/01-Stratbox/01-Statistical-objects/12-Register-subtotals-changes-and-shares.md#4-calculate-change-and-a-share) checks [the actual observation dates and populations](../../../03-How/01-Stratbox/04-Integration-and-calculation/21-Calculating-and-disclosing-register-measures.md) before computing a signed change, ratio or percentage.

[Direct dependencies](104-Register-arithmetic-dependencies.md#lld-sbx-a01-001230) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000070#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m02) · [R03](#lld-sbx-a01-001230r03). Determines ratio and share eligibility with the actual denominator status.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001230r01). Checks the operand basis including native dates and classification.

## Contents

1. Match the stock operands.
2. Calculate net movement.
3. Distinguish a ratio and a share.
4. Round once and preserve the original.

## 1. Match the observations

### LLD-SBX-A01-001230#I01

**FIXED.** The register comparison owner decides eligibility and arithmetic. Exact subject counts and their native dates govern every calculation. The presentation owner can format a qualified value and cannot create an operand from a visible preview.

### LLD-SBX-A01-001230#R01

Freeze the operation, source population, unit, intended roles and origin, level, geographic perimeter, actual endpoints, definitions and information cutoff. For each operand require a coherent unique [comparison decision](99-LLD-SBX-A01-001210-Register-profiles.md#lld-sbx-a01-001210r03), supported controls, current permitted use and [actual time correspondence](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02). Retain the issue, observation, revision and method even for identical counts. For a calculated member require the [qualified derivation](101-LLD-SBX-A01-001220-SME-calculations.md#lld-sbx-a01-001220r04) and acceptance of its comparison basis.

For an entity count require the [dated legal meaning](95-LLD-SBX-A01-001190-Legal-kinds.md#lld-sbx-a01-001190r01). Verify proceedings stages across dates for Y2. Exclude Y3. For registered SME subjects keep size, class, reported or calculated origin and population continuity explicit. A sole change in a printed field needs reassessment of the binding. Refuse an unsupported change of population or implicit previous-value fill.

## 2. Compare two endpoints

### LLD-SBX-A01-001230#R02

For movement require the ordered opening and closing observations under the intended comparable definition. Verify both releases as known to the designated participant at the applicable cutoff. For a fixed closing pair require both requested endpoints even when an earlier supported reading is available. Preserve a revision of the same endpoint separately from movement through time.

Subtract opening from closing in signed exact units. Return both operands, signed net change, dates, period interpretation and limits. Negative movement is possible with nonnegative counts. It cannot identify entries, exits or timing within the interval. Report an unresolved basis or missing endpoint independently of a calculated zero.

## 3. Establish a fraction

### LLD-SBX-A01-001230#R03

For a ratio require compatible populations, classification, geographic perimeter and scale on the same native day. Keep the roles in order as numerator N and denominator D. A common closing label alone supplies none of these. For a share require an additional supported subset relationship and N ≤ D. A failed inclusion proof leaves a share unsupported even when the ratio is below one. Do not silently downgrade the request.

Report missing or disputed operands. Preserve a separately verified zero denominator and its undefined division, including 0/0. Report a failed subset check independently. For a supported positive D retain the exact numerator and denominator, original evidence and any reduced fraction. A verified zero numerator then yields an exact zero. No suppressed count can be obtained by reversing a ratio.

## 4. Produce the reference percentage

### LLD-SBX-A01-001230#R04

**BOUNDED_OPEN.** Return the exact fraction alone or also a reference percentage. For the latter divide 10,000 × N by D into integer quotient q and remainder r with 0 ≤ r < D. If 2r > D or if 2r = D and q is odd, increment q. Interpret the resulting integer as hundredths of one percent. Do not round the fraction before multiplication. A separate workbook treatment uses the original exact value at its own precision. Confirm [reader fidelity](../07-Delivery-and-reader-evidence/41-LLD-SBX-A01-000620-Exact-and-displayed-values.md#lld-sbx-a01-000620r03) before promising numerical reuse in a spreadsheet.

Allow space for the product and signed differences and bound operand width, consulted evidence and output precision before calculation. A failed display can leave the exact fraction available to a permitted caller. On correction, recheck both inputs, their controls and all uses even after equal rounding. Preserve the earlier fraction and qualification.

### LLD-SBX-A01-001230#V01

From 100 to 104 the result is +4. Four entries alone and eleven entries with seven exits both fit. An SME count of 60 on 10 November and three proceedings on 1 December can share the November column. They cannot establish 3/60 as a share. On a matched day, five out of four fails a subset check even though the arithmetic ratio exists.

### LLD-SBX-A01-001230#V02

One out of 32 gives q = 312 and r = 16, hence 3.12%. Three out of 32 gives q = 937 and r = 16, hence 9.38%. One out of 100,000 displays 0.00% and remains positive. A missing denominator returns no fraction. A confirmed zero denominator gives undefined division.
