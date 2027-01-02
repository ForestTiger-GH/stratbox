# Checking a returned adjustment

**Compare the result with what was submitted.** Yesterday's internally consistent estimate can contain all 82 requested dates and still use an obsolete March observation.

**Target Stratbox procedure.** For collecting results, inspecting an existing adjustment or investigating an incomplete return. Technical checks precede [statistical review](18-Reviewing-a-seasonal-fit.md).

## Contents

1. Bind the evidence to the submission.
2. Establish completion and the intended output.
3. Reconcile coordinates, numbers and tests.
4. Report recovery and reuse limits.

## 1. Which attempt does this evidence describe?

**A1 · Under [ZI-01](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#1-whose-result-is-this) match the submitted series, actual input occurrence, effective settings, provider, attempt and requested output role to both the answer and diagnostics.** Change March in the submission while keeping the dates and method. The former table and former diagnostics can agree perfectly with each other. Require agreement with the caller's new selection as well.

For [ZI-02](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#1-whose-result-is-this) identify material supplied for inspection, any original request evidence and the checks actually repeated. If the original is unavailable, limit the conclusion to the supplied material. Reading two favourable flags twice adds no independent statistical evidence.

## 2. Did this method finish?

**A2 · Apply [ZI-03](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#2-did-the-method-finish) to each [identified attempt](../../06-Plugins/03-Replacement-and-cleanup/01-Settling-an-uncertain-effect.md) regardless of reply order.** Require a resolved execution outcome and newly produced required outputs. Preserve warnings, estimation errors, abnormal termination, timeout and missing or contradictory evidence distinctly. A normal exit with a reported estimation error fails. Prevent leftovers from an earlier attempt satisfying the new one.

Under [ZI-04](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#2-did-the-method-finish) use the actual [profile convention](../04-Integration-and-calculation/44-Comparing-X-11-and-SEATS-estimates.md). Where the requested final adjusted series is D11 for X-11 or S11 for SEATS, require that particular role and supporting evidence. Distinguish preliminary iterations, seasonal factors, trend, irregular terms and extensions. An adjacent trend table with all 82 dates answers another question.

## 3. What do the values represent?

**A3 · Under [ZI-05](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#3-what-do-the-returned-values-represent) compare to the [independently required positions](../03-Interpretation-and-alignment/25-Qualifying-history-for-seasonal-adjustment.md).** Check label meaning, order, uniqueness, exact membership and endpoint, economic scope, frequency, basis, units, missing mask and valid finite numbers where due. Reject a shifted or compressed grid. Identify a separately estimated gap under its declared treatment.

For [ZI-06](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#3-what-do-the-returned-values-represent) reconstruct the levels under the actual transformations, fitted choices, component roles and precision. Compare residuals with the applicable tolerance. A factor of 125 on base 100 means 1.25. Dividing 120 by 1.25 gives 96. Dividing by 125 gives 0.96. Both are positive and finite. Only one respects the scale.

For [ZI-07](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#4-what-may-the-caller-retain) compare the required checks established before submission with actual evidence and reasons for absence. Two empty lists supply no seasonal test. Require evidence even when the adjusted series exactly repeats the input. Preserve candidate status pending the separate decision.

## 4. What can be recovered?

**A4 · Under [ZI-08](../../../02-What/01-Stratbox/03-Operation-contracts/24-Examining-a-returned-adjustment.md#4-what-may-the-caller-retain) preserve permitted candidates, validated members, warnings, failures and evidence losses against the original [order](../01-Discovery-and-preparation/31-Ordering-a-seasonal-estimate.md).** Resolve duplicate, interrupted or substituted replies by association. If the fit succeeded and retention failed, report both. Identify the surviving inspectable copy, evidence for reproduction and any remaining [fitness for reuse](../07-Monitoring-and-recovery/20-Refitting-and-reusing-seasonal-estimates.md) separately.

**FIXED.** Require the correct occurrence, role, scale and coverage for each technical finding.

**BOUNDED_OPEN.** Examine a fresh return or a supplied copy within its limits. Test an earlier complete table, a changed March and a missing diagnostic.
