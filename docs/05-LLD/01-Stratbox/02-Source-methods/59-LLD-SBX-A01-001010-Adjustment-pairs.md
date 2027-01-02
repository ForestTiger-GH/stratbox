# LLD-SBX-A01-001010 · Signed field adjustments

**A positive amount of 28 and a second field of 10 or −10 can give the same adjustment.** This proposed [form-specific decision](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#3-limited-pairs) requires the actual [pair and sign convention](../../../03-How/01-Stratbox/04-Integration-and-calculation/16-Reading-direct-indicators-and-signed-adjustments.md). Even a second field of zero needs a known convention.

[Direct dependencies](60-Adjustment-pairs-dependencies.md#lld-sbx-a01-001010) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R03](#lld-sbx-a01-001010r03). Qualifies the form-specific sign convention and adjustment.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-001010r01). Resolves the two corresponding source positions.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001010r03). Verifies identity, period and scale across the adjustment pair.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001010r04). Checks possible recovery of the other amount from a released pair.

## Contents

1. Bind the two stock positions on 134.
2. Bind the two interval positions on 803.
3. Enforce the integer domain and sign convention.
4. Return the adjustment with its limits.

## 1. Identify one stock adjustment

### LLD-SBX-A01-001010#I01

**FIXED.** The reporting interpreter owns only the two stated adjustment families. A result is a field difference on the original basis. It supplies neither a complete model for its form nor a replacement for a separately reported total.

### LLD-SBX-A01-001010#R01

For 134 select the [bank registration](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r02), reporting day, original occurrence, revision, effective layout and explicit stock basis. Choose one of `104.2.2`, `106.1.2`, `111.1.2`, `112.2.2`, `203.2.2` and `207.1.2`. Build two distinct `C1` identifiers by preceding the entire root with `U` and appending `.1` for the positive member or `.2` for the negative member. Require the [actual C3 observations](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r03) at those exact positions.

Use one monetary unit and evidenced positive scale on both. Do not normalize these tokens as integer capital codes. Another root cannot supply a missing sibling.

## 2. Identify one interval adjustment

### LLD-SBX-A01-001010#R02

For 803 fix the group registration, occurrence, revision, section `RAZDEL` and full `STR` identifier including its leading zeros. Establish a common [explicit inclusive interval](45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r03) with start no later than end and both before the report date. Require the actual measurement basis, monetary unit and positive scale. Pair `KORR_P` and `KORR_M` on this exact key. Preserve any `VSEGO` independently. A statement's date cannot by itself determine the interval.

## 3. Admit and subtract

### LLD-SBX-A01-001010#R03

For either family require matching subject, perimeter, definition, time, unit and scale. Resolve one eligible observation per member. No pair present supplies no selected calculation. An absent, withheld or blank sibling leaves an unmet position. Keep all observed reasons. Two competing observations, incompatible axes or contradictory signs block the calculation even if they would yield the same magnitude.

Require finite integer amounts in the stated reporting unit with absolute values **strictly below 10^16**. Check before any conversion or rounding. The first amount P must be nonnegative. Let Q be the original second value.

**BOUNDED_OPEN.** Use the convention evidenced for the actual issue. For magnitude require Q ≥ 0. For a signed amount require Q ≤ 0. Unknown sign convention leaves the pair unproved. Never choose a convention to fit the result. After admission compute P − abs(Q) exactly in the stated unit and scale. Preserve both signed source tokens. A negative result is allowed. The difference lies between −(10^16 − 1) and 10^16 − 1 because both admitted magnitudes lie between zero and the same maximum.

### LLD-SBX-A01-001010#R04

Return form, typed registration, source positions and qualifications, stock day or interval, perimeter, unit, scale, convention and exact result or reason. Keep an independent reported field usable on its own evidence. Apply combined disclosure limits because a known adjustment and one operand can disclose the other magnitude. A new interpretation, source or selection requires [reassessment](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) before renewed reliance. No write follows from the difference.

For 134 the six roots require twelve candidate positions per bank and date before checking multiplicity. For 803 expand the exact selected group, section, row and interval keys. Bound inspected records, candidates, identifier length, scale and elapsed work. A stopped scan cannot certify a unique pair. Return only the qualified scope.

### LLD-SBX-A01-001010#V01

At `U104.2.2.1` take 28. The sibling `U104.2.2.2` gives 18 with either 10 under magnitude or −10 under signed terms. Substituting `U106.1.2.2` fails. For P = 3 and Q = 9 magnitude gives −6 and signed terms give a contradiction. Q = 0 with no convention still fails.

### LLD-SBX-A01-001010#V02

On 803 a positive field for row `007` cannot be paired with a negative field for `7` under the exact row rule. Keep `007` on both and move only the interval start. Reject again. Restore the interval. A positive integer of 9,999,999,999,999,999 can qualify. Adding one exceeds the offer even when the displayed figure would be unchanged.
