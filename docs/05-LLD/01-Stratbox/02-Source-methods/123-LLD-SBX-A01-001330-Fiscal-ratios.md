# LLD-SBX-A01-001330 · Annual fiscal changes and signed ratios

**A negative denominator can give a defined ratio. A zero denominator cannot.** This proposed [fiscal comparison](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#3-absolute-change-over-a-year) separates the [annual change in a reported flow](../../../03-How/01-Stratbox/04-Integration-and-calculation/23-Calculating-budget-increments-and-ratios.md) from a ratio of two measures in one release. Preserve signed exact values independently of the preview.

[Direct dependencies](124-Fiscal-ratios-dependencies.md#lld-sbx-a01-001330) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m02) · [R03](#lld-sbx-a01-001330r03). Establishes the signed quotient and explicit missing or undefined status.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001330r01). Confirms matching windows and definitions on an annual lag.
- Contributes [ARC-SBX-A01-000080#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01) · [R02](#lld-sbx-a01-001330r02). Supplies the reported terms of one evidenced edition.

## Contents

1. Establish comparable windows.
2. Pair reported roles.
3. Compute the quotient and its preview.
4. Bound uncertainty and later use.

## 1. Compare actual reported windows

### LLD-SBX-A01-001330#I01

**FIXED.** The fiscal calculation owner determines each match and its numerical scope. Changes concern one reported line over time. Ratios concern two ordered reported roles over the same interval. A shared column name cannot prove either relationship.

### LLD-SBX-A01-001330#R01

For a like-window change require [qualified reported flows](121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r01) on one perimeter, line, effective definition, frequency, measurement convention, currency and compatible revision basis. Select the actual two releases at the required cutoff. Require full intervals whose start and end years each advance by exactly one, with corresponding month and day unchanged. Match both endpoints. A substitution using the last day of the corresponding month is a different contract.

Align signed decimals exactly and subtract the earlier amount from the later. Return both windows, selected editions, signed nominal difference and sum of supported absolute error limits under [the precision rule](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r02). If a necessary limit is unknown retain the nominal answer with that qualification. This operation gives an absolute change. No relative growth or individual period contribution follows.

## 2. Establish paired membership

### LLD-SBX-A01-001330#R02

For a ratio freeze the intended output keys and the two ordered roles. Require one counterpart per role and key from one evidenced source edition. Match actual interval, frequency, perimeter, definition context, valuation, currency and scale. Preserve the selected [economic line identities](111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r02) separately. Reject a mixed reported and calculated pair. Two similar release names cannot prove a common edition.

Check the required population before matching. Missing, extra, duplicate, ineligible or unresolved terms prevent a complete set. Preserve the actual findings per key, including independent unsupported operands. Bound the number of keys, candidate multiplicity and evidentiary reads. A reader permitting partial work may use the qualified pairs only at the verified extent.

## 3. Calculate in exact arithmetic

### LLD-SBX-A01-001330#R03

For comparable amounts align to a common integer scale. Retain the original signed numerator N and denominator D. Report unavailable for missing support and undefined for a verified zero denominator, including 0/0. If the denominator alone is known zero, preserve that finding alongside any unavailable numerator. For nonzero D give the exact dimensionless quotient with a positive denominator in its normalized fraction. Preserve the original sign evidence separately. A verified zero numerator yields zero. A quotient alone establishes no subset or share.

**BOUNDED_OPEN.** Return the exact fraction alone or also a six-place decimal. Divide 1,000,000 × |N| by |D| to get integer q and remainder r. Increment q if twice r exceeds |D| or equals it with odd q. Restore a negative sign for opposite signs and a nonzero rounded magnitude. Render six fractional places and retain the original value even when the preview shows zero. Check width before multiplication and preserve unknown precision separately from unavailable arithmetic.

## 4. Establish a conservative enclosure

### LLD-SBX-A01-001330#R04

For supported closed numerator and denominator intervals and a denominator interval wholly above or below zero, divide every numerator endpoint by both denominator endpoints. Return the least and greatest of the four exact fractions. For fixed denominator the quotient varies linearly with the numerator. For each fixed numerator it is monotone or constant over the single denominator sign. This supports an enclosure even if all four corners cannot jointly occur.

If the denominator can be zero or a required bound is missing, withhold this finite guarantee independently of a defined nominal ratio. A range containing zero cannot establish a strict direction from that evidence alone. Recheck [exposure and affected uses](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r04) on revision. Preserve prior answers. Bound arithmetic width, time, evidence and output before returning a set. A stopped pair supplies no new value.

### LLD-SBX-A01-001330#V01

January through June 240 and 260 in successive years give +20 for the first halves. February endpoints on the 28th and 29th fail this comparison. Two complete calendar years including a leap day inside one year can still qualify.

### LLD-SBX-A01-001330#V02

One divided by −3 previews as −0.333333. The fraction 1/128 gives 0.0078125 and previews as 0.007812. For 3/128 the preview is 0.023438. For [2, 3] over [−4, −2] the four quotients give [−1.5, −0.5]. An interval [−2, 0] around a nominal denominator of −1 leaves a nominal quotient possible but defeats the finite test.
