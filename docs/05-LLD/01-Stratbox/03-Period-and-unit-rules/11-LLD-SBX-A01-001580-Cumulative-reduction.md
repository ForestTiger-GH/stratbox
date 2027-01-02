# LLD-SBX-A01-001580 · Extracting an interval from cumulative evidence

**Subtract only the prefix actually included in the later cumulative amount.** This proposed [interval extraction](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#3-can-i-extend-or-shorten-a-cumulative-amount) resolves the [two required boundaries](../../../03-How/01-Stratbox/04-Integration-and-calculation/30-Measuring-activity-since-reset.md), including a special handoff for a selected calendar quarter.

[Direct dependencies](12-Cumulative-reduction-dependencies.md#lld-sbx-a01-001580) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-001580r03). Determines the general increment from the qualified prefix and close.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001580r02). Resolves coverage and the economic identity of the included earlier contribution.
- Contributes [ARC-SBX-A01-000030#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m01) · [R04](#lld-sbx-a01-001580r04). Decides the closed QI-1 selection and returns that invocation alone.

## Contents

1. Select the applicable contract.
2. Recover the included prefix.
3. Calculate the interval and support.
4. Preserve the refusal boundary.

## 1. Select before evaluating

### LLD-SBX-A01-001580#I01

**FIXED.** The comparison evaluator chooses the commissioned operation. A more permissive generic subtraction cannot replace a refused specialist result. The direct quarter owner remains responsible for the complete decision on its closed input.

### LLD-SBX-A01-001580#R01

Freeze interval start A and excluded end B with A < B, calendar, basis, reset S, sign and domain, information cutoff, requested precision and required history. Resolve [the cycle](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r01). Require S ≤ A < B and B no later than its next reset. B can equal that reset when the closing amount belongs to the old cycle. Preserve the last included date. Split intervals spanning a change of reset only for an explicitly authorized composition.

For a requested [QI-1 calendar quarter](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) pass the immutable selection to the direct owner, including a submitted defect. Use R04 for this route. For fiscal breakdowns apply the [line and calendar rule](../02-Source-methods/121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r02). For a required gross disbursement term use the [monthly selection](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r02). Where several conditions apply, preserve each decision for its own claim. An independently issued quarterly amount cannot establish every native month.

## 2. Establish inclusion for general reduction

### LLD-SBX-A01-001580#R02

For the general additive case resolve C for S through the last instant before B. At A = S require a verified zero reset before using O = 0. Otherwise resolve O for S through the last instant before A. Use actual coverage, independent release eligibility, compatible perimeter, valuation, method and effective classification. Require the [two dated operands](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02) at the correct boundaries. A gap at A cannot be bridged by an earlier release.

Establish the earlier contribution embedded in C, call it P. Accept a common declared coherent basis with no contrary evidence, or explicit reconciliation establishing the same represented prefix before publication rounding. A repeated title, an equal rounded amount or later timestamp alone cannot prove this. If P differs from O, C − O combines new activity C − P with revision P − O. Report these parts separately only with qualified evidence for P. A replacement P requires an authorized new selection for a restated interval. Otherwise retain the conflict or unknown inclusion and withhold the requested isolated flow.

## 3. Recover one amount

### LLD-SBX-A01-001580#R03

For qualifying general terms align exact coefficients in the common unit and compute C − O. Check the original and derived signs against the quantity domain. Preserve a permitted negative balance and reject a negative gross amount. For known absolute reporting error bounds e and f return the conservative allowance e + f on the difference. Preserve actual dependence and endpoints for a stronger claim. Unknown precision leaves the applicable underlying range open. Never trim a reporting allowance to imply a supported sign.

Keep the ordered contributions, selected versions, coverage, inclusion witness, reset, amount, limits and all independently required history. Bound checks, arithmetic width and inspection work. An interrupted or unverified component leaves the dependent result incomplete. A full subtraction cannot certify the individual months inside it.

## 4. Receive a closed quarter

### LLD-SBX-A01-001580#R04

**BOUNDED_OPEN.** The caller may request the named quarter alone or as one operand of a larger comparison. Preserve the [direct decision order](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02), [exact grid](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r03), [qualification](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r04) and [isolated return](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r05). Accept only the completed result associated with this invocation. Propagate its refusal within its disclosure terms. No subsequent comparison can recover a numeric value from a refusal. Interruption leaves no completed direct answer. A generic computation on related operands needs separate authorization and cannot satisfy this obligation.

### LLD-SBX-A01-001580#V01

The earlier published prefix is 80. The later cumulative is 101 and explicitly includes a restated prefix of 82. The observed difference 21 consists of activity 19 and revision +2. Delete the evidence for the restated prefix. The printed endpoints remain 80 and 101 while the isolated activity becomes unresolved.

### LLD-SBX-A01-001580#V02

March and June cumulative closes of 100 and 260 can support Q2 of 160 on the confirmed common basis. A missing May still blocks a June increment requiring that close. Submitting July as the opening of a calendar Q1 selection fails the direct contract even if July begins a separate fiscal cycle.
