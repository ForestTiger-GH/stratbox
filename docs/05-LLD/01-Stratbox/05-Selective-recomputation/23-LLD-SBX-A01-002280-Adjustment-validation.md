# LLD-SBX-A01-002280 · Returned seasonal coverage and reconstruction

**A positive finite adjusted amount can still be wrong by a factor of one hundred.** This proposed [technical decision](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#3-what-do-the-returned-values-represent) checks [the expected grid, reconstruction and missing evidence](../../../03-How/01-Stratbox/08-Recipient-verification/17-Checking-a-returned-adjustment.md). It leaves statistical acceptance and release for separate decisions.

[Direct dependencies](24-Adjustment-validation-dependencies.md#lld-sbx-a01-002280) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m02) · [R03](#lld-sbx-a01-002280r03). Determines required evidence coverage and the technical candidate status.
- Contributes [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R01](#lld-sbx-a01-002280r01). Supplies the original input grid, gaps and applicable extensions.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002280r01). Checks actual economic position and unit correspondence on the returned grid.

## Contents

1. Reconcile positions and masks.
2. Recover the numerical convention.
3. Check required diagnostic roles.
4. Preserve candidate and recovery status.

## 1. Recover every required position

### LLD-SBX-A01-002280#I01

**FIXED.** The seasonal analysis owner tests each associated return against the independent order. A successful provider response establishes no decision about the economic interpretation, the adequacy of the diagnostics or the publication of a series.

### LLD-SBX-A01-002280#R01

For each [actual output role](21-LLD-SBX-A01-002270-Adjustment-association.md#lld-sbx-a01-002270r03) recover the ordered positions expected for that role. Distinguish input observations, adjusted history, fitted components, unavailable edges, backcasts and forward extensions. Use the original [calendar match](../03-Period-and-unit-rules/97-LLD-SBX-A01-002140-Seasonal-roster.md#lld-sbx-a01-002140r03). Compare the returned labels, actual periods, frequency, order, scope, units, basis and full occurrence membership in both directions. Require the exact final date and each mandatory intermediate position. A missing first month followed by an extra last month is a shifted series.

For a numerical role require a valid finite value within its permitted domain at each required position. Identify any missing marker from its actual representation. Reject a marker passed as an amount. Match the original observed mask and permitted modeled gaps, with their reasons and supporting terms. Preserve the difference between an unavailable edge and a fabricated zero. Never repair a compressed sequence by assigning consecutive dates.

## 2. Establish the numerical meaning

### LLD-SBX-A01-002280#R02

Resolve the effective transformation, reported decimal scale, additive or multiplicative convention, reference index, selected model and filters, precision, restoration steps and applicable [component identity](../03-Period-and-unit-rules/111-LLD-SBX-A01-002210-Component-identity.md#lld-sbx-a01-002210r02). Apply scale conversion exactly once per role before calculation. Reconstruct the observed and adjusted readings under the [declared tolerance](../03-Period-and-unit-rules/111-LLD-SBX-A01-002210-Component-identity.md#lld-sbx-a01-002210r03). Check the actual reference used for relative error. Keep any disputed component, unexplained discrepancy and rounded boundary.

If a reported factor equals 125 on base 100, its multiplier is 1.25. For an observed amount of 120 and no other removal the adjusted result is 96. A candidate of 0.96 is also positive and finite. Multiplying it by the actual factor gives 1.2 and fails reconstruction against 120 under an exact identity.

## 3. Establish the diagnostic inventory

### LLD-SBX-A01-002280#R03

Recover the independent required checks from the agreed method, purpose and actual applicable options before inspecting favourable findings. For each check match the intended effect, series role, procedure, period, stage, statistic, units, settings and expected evidence. Register a supplied result, documented inapplicability, unavailable evidence with reason, failed operation, unresolved duplicate or unsupported claim of completion. Preserve additional material warnings and adverse findings even outside the expected minimum.

Compare expected and supplied checks both ways. Two empty lists cannot support a fit requiring a seasonal test. An absent mandatory item blocks the dependent technical finding and statistical acceptance. An unchanged adjusted series needs the same evidence as any other estimate. A complete technical inspection returns a candidate for [statistical review](25-LLD-SBX-A01-002290-Seasonal-diagnostics.md#lld-sbx-a01-002290r01).

### LLD-SBX-A01-002280#R04

**BOUNDED_OPEN.** Return the complete technical finding or the permitted subset with its explicit gaps. Reconcile each estimate, component, warning, diagnostic, failure and pending role against the original request. Preserve the exact inspectable material separately from any repeat or continued-use promise. A failed save can leave the present copy intact while defeating reproduction after a restart.

Bound dates, report size, numerical work, diagnostic matching and retained copies. Resume only on the same established association or begin a new comparison with its own status. Preserve earlier technical findings within their actual evidence limits.

## 4. Distinguish failures

### LLD-SBX-A01-002280#V01

An 82-month order receives 82 values with the first month missing and one auxiliary month presented as observed. The count matches while membership and the evidence boundary both fail.

### LLD-SBX-A01-002280#V02

The supplied estimate, corrected multiplier and all dates agree. The evidence says the residual diagnostic could not be calculated. Retain the successful reconstruction and the missing diagnostic separately. Another reviewer reading that same explanation cannot produce the missing result.
