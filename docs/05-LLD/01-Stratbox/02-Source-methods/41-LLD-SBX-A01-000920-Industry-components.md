# LLD-SBX-A01-000920 · Agribusiness and forestry in a credit matrix

**A four-term agribusiness total can be correct while the regional breakdown is impossible.** This proposed [industry decision](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#1-one-observation-at-a-time) qualifies [agribusiness (APK) and forestry (LPK)](../../../03-How/01-Stratbox/04-Integration-and-calculation/14-Calculating-agribusiness-and-forestry-aggregates.md) separately for each reported credit role.

[Direct dependencies](42-Industry-components-dependencies.md#lld-sbx-a01-000920) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R03](#lld-sbx-a01-000920r03). Establishes the required industry members and nested controls on both levels.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000920r01). Supplies the native matrix release and temporal eligibility.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-000920r01). Verifies common activity definitions and comparable operands.

## Contents

1. Bind the native observation and activities.
2. Select the required evidence before addition.
3. Check overdue debt inside the difference.
4. Distinguish an invalid reading from a claim about unrounded debt.

## 1. Bind one calculation

### LLD-SBX-A01-000920#I01

**FIXED.** The banking interpreter qualifies the components and the internal split. The industry groupings are calculated positions. A term with a zero final arithmetic coefficient can still be a required control. Preserve the limited sum and the stronger breakdown under different identities.

### LLD-SBX-A01-000920#R01

Resolve one [matrix position](27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r03) per activity using the same publication, occurrence, revision, classifier and definition, actual geographic role and perimeter, date or interval, measure, valuation and denomination. C07 reports principal and its overdue part on the actual first day of the month. C08 gives issuance in the preceding full calendar month. For each measure keep total, ruble and foreign currency including precious metals distinct. Qualify the actual source issue and cutoff independently of any displayed close.

Use exact finite nonnegative reported amounts in millions of rubles. Keep the original scales, precision, status, coordinates and all applicable controls. Dispute a negative lending amount. Record absent rows, missing cells, unread values and withholding distinctly.

| Key | Published activity |
| --- | --- |
| A | Agriculture, hunting and related services |
| B | Corresponding broader group including forestry |
| F | Manufacture of food products, beverages and tobacco |
| M | Manufacture of machinery for agriculture and forestry |
| W | Manufacture of wood products |

Establish from the effective definitions that B, F, M and W are mutually disjoint for either APK. For forestry require A contained in B and W disjoint from B. A numerical inequality alone proves no membership.

## 2. Establish the claim

### LLD-SBX-A01-000920#R02

**BOUNDED_OPEN.** Select the promise first. Expand the following input roles before examining any gaps. Use exact arithmetic with no intermediate display rounding.

| Claim | Mandatory support | Calculation |
| --- | --- | --- |
| Limited arithmetic APK | Qualified F, M, W and B | F + M + W + B |
| LPK | W, B and A with 0 ≤ A ≤ B and applicable nesting checks | W + (B − A) |
| Regional APK | All five and a qualified LPK | A + F + M + LPK |

Preserve the limited sum when A fails only if all four remain independently qualified. Never promote it to a breakdown. If both APK decisions pass on identical inputs their amounts must agree. Adding A again to the limited sum would duplicate it. Keep the control dependency on A even when its signed coefficient cancels for the regional value.

## 3. Check the hidden population

### LLD-SBX-A01-000920#R03

For an overdue request bind the [corresponding principal](37-LLD-SBX-A01-000900-Overdue-share.md#lld-sbx-a01-000900r01) for **every** required term including controls. Apply the [subset bounds](37-LLD-SBX-A01-000900-Overdue-share.md#lld-sbx-a01-000900r02) to each and to the final grouping. For limited APK use the four mandatory pairs. For LPK and regional APK also check the implied difference before adding W.

Use uppercase for principal and corresponding lowercase for overdue. After qualifying both nested populations and 0 ≤ A ≤ B, require

**0 ≤ b − a ≤ B − A.**

The remainder's current debt is (B − b) − (A − a). A negative value defeats the split. So does negative overdue in the remainder. For B = A only b = a qualifies. No local share is required to establish a zero monetary remainder. Evaluate W and the final additions only after this check. A separate [currency finding](39-LLD-SBX-A01-000910-Currency-components.md#lld-sbx-a01-000910r03) neither substitutes for this test nor supplies a missing amount.

### LLD-SBX-A01-000920#R04

Apply the bounds to exact reported values at their native precision. On failure mark the reported split disputed. Distinguish possible underlying values under a specified rounding model from the figures actually published. A compatible hypothetical population only limits what the dispute proves. It cannot replace an observation.

Bound the evidence per role, precision, conversions and supporting controls. At most five source activity amounts and their five matching principals enter a regional overdue calculation at one position after selection. Retain all competing evidence separately. A stopped check leaves that claim open. Preserve other roles only under independently satisfied terms.

### LLD-SBX-A01-000920#V01

For B = 100, F = 30, M = 10 and W = 20 the limited result is 160. With A = 70 the forestry value is 50 and regional APK is 160. Remove A and only the limited result can survive. Replace A with 101. The positive expression 19 cannot validate forestry because A exceeds B.

### LLD-SBX-A01-000920#V02

B = 10, A = 9, b = 8 and a = 0 imply eight overdue within one outstanding. Adding ten of wood principal with zero overdue would show eight within eleven. Reject the hidden current amount of −7. Now take reported 4, 3, 2 and 0 at nearest unit. That split fails as well. The possible underlying amounts 4.4, 2.6, 1.6 and 0.4 would give 1.2 overdue within 1.8 outstanding and still round to those reports.
