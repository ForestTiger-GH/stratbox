# LLD-SBX-A01-000900 · Overdue principal and its share

**Zero overdue debt can give a zero share or an undefined share.** This proposed [debt-pair decision](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#1-portfolio-and-overdue-part) first verifies the principal that contains the overdue amount. It then supplies [the two numerical presentations](../../../03-How/01-Stratbox/04-Integration-and-calculation/13-Checking-overdue-shares-and-currency-components.md) independently.

[Direct dependencies](38-Overdue-share-dependencies.md#lld-sbx-a01-000900) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R02](#lld-sbx-a01-000900r02). Resolves the eligible principal, overdue subset and division status.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000900r01). Supplies a common release and revision at the relevant cutoff.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-000900r01). Establishes the economic match and compatible scale on both sides.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-000900r04). Controls inference from the combined released amount and share.

## Contents

1. Recover the right principal.
2. Decide whether division is permitted.
3. Produce the fraction and the percentage.
4. Protect the evidence on return.

## 1. Identify the pair

### LLD-SBX-A01-000900#I01

**FIXED.** The banking interpreter qualifies the monetary pair and owns the share. Keep the two original levels and their controls even when the caller requests only the ratio. An independent currency check has its own operands and finding.

### LLD-SBX-A01-000900#R01

For each requested [D6 or MR12 debt role](27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r01) fix publication, source occurrence, revision, selection, principal basis, actual date, population, territory or full hierarchy, activity, valuation, rights treatment, denomination, unit and compatible scale. Match the [overdue portion](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r01) to the ordinary outstanding balance **already containing it**. Exclude performing amounts of borrowers who also have arrears from the numerator. The inclusive balance with acquired claims and a district total are different roles.

Use the same comparison key with a distinct side for principal and overdue. Match after reordering by meaning. Require one established occurrence on each side under the approved selection. Preserve both coordinates, source qualifications and competing evidence. A missing principal row differs from an unreported amount in a known row. An ambiguous control cannot be resolved by selecting the closest sum.

## 2. Establish the disposition

### LLD-SBX-A01-000900#R02

Resolve structural and control evidence before comparing magnitudes. Convert finite decimal coefficients to exact integers at a common supported monetary scale. Retain the native resolution on each side. Let a denote overdue and b principal. Apply the following tests in order.

| First applicable condition | Outcome |
| --- | --- |
| Missing, withheld, ambiguous or otherwise unsuitable evidence | Leave the affected calculation open with every established reason |
| a < 0, b < 0 or a > b | Disputed subset, including a positive amount over zero |
| a = b = 0 | Both levels known, share undefined |
| b > 0 and 0 ≤ a ≤ b | Exact rational a/b, including both endpoints |

Retain independently established contradictions even if another check is missing. Review other uses relying on a disputed premise. A zero principal and zero overdue pass the monetary subset test for a grouping. Their unavailable local ratio is a separate finding. Never add the overdue amount to the denominator.

### LLD-SBX-A01-000900#R03

For a qualified ratio take multiplier m and nonnegative integer places k. Divide m × a × 10^k by b for integer quotient q and remainder r in [0, b). Increase q by one on 2r > b or on 2r = b with q odd. Represent q/10^k with exactly k places.

- Give the fraction with m = 1 and k = 18.
- For percent use m = 100 and the requested display precision on the **original** a and b. Hold that display if its precision is unresolved.

Keep the exact operands for subsequent calculations. Show a rounded zero separately from a zero overdue amount. The number of digits does not improve the measurement precision. Bound input digits, exponent, intermediate width and output size. Reject an unsupported precision before expanding it. A failure to render a percentage need not invalidate the qualified pair.

## 3. Return only the permitted claim

### LLD-SBX-A01-000900#R04

**BOUNDED_OPEN.** Evaluate a selected subset or a full independent roster. Index each requested side, visit every observed occurrence and identify extras, gaps and unresolved assignments. Bound position count, evidence, comparisons and elapsed time. Preserve the supported subset on interruption within rights. Never treat missing inspection as absence of arrears.

Verify the combined release including earlier and concurrent answers. For a known positive numerator and exact positive ratio the principal is recoverable by division. A rounded interval can also isolate a unique permitted-scale amount. Protect such inferences under the applicable release decision. Recheck [affected downstream positions](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) on a change even when both issued displays survive.

### LLD-SBX-A01-000900#V01

For (a, b) equal to (1, 0), (0, 0), (0, 5) and (5, 5), return dispute, undefined share, exact zero and exact one respectively. For 25.01 over 1,250.5 million the share is 0.02. For 1 over 6 the displayed fraction is 0.166666666666666667 and the two-place percentage is 16.67%.

### LLD-SBX-A01-000900#V02

Take a = 500,000,000,000,001 and b = 10,000,000,000,000,000,000. The percentage exceeds 0.005 by 0.00000000000000001. The two-place result is 0.01%. The eighteen-place fraction is 0.000050000000000000. Using that intermediate would give a tie at 0.005 and an incorrect 0.00%.
