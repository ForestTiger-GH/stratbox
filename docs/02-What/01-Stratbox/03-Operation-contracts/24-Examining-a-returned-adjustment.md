# Examining a returned adjustment

Yesterday's estimate contains all 82 dates and looks plausible. Today's request used a corrected source. **The old table can pass every shape check and still be the wrong answer.**

**Target definition ZI-1.** Proposed evidence for receiving an estimate, diagnosing a supplied result or collecting a table of outcomes. Technical acceptance makes the result available for a distinct statistical decision.

## Contents

1. Whose result is this?
2. Did the method finish?
3. What do the returned values represent?
4. What may the caller retain?

## 1. Whose result is this?

**ZI-01 · Association.** Bind the submitted series, [actual input occurrence](07-Inputs-outputs-and-required-checks.md), effective settings, provider, attempt and requested output role to the actual return and diagnostic material. Require agreement with the caller's submission as well as internal agreement among returned objects. A revised March within the same dates must distinguish the two attempts.

**ZI-02 · Diagnosis alone.** For an adjustment supplied for inspection, state which evidence came with it, which original request is available and which checks were performed again. Without original request evidence, limit the verdict to the supplied material. Reading two favourable flags twice adds no independent statistical observation.

## 2. Did the method finish?

**ZI-03 · Completion.** Require a resolved execution outcome and the required new outputs. Preserve reported errors, warnings, termination, timeout and missing or contradictory evidence separately. A normal process exit with an explicit estimation error fails. A leftover table, however well formed, cannot satisfy a later attempt. Preserve the [association of each reply](../../06-Plugins/03-Resource-obligations/05-Which-attempt-a-reply-covers.md) when results arrive out of order.

**ZI-04 · Output roles.** Require the actual output convention for the chosen profile. For X-13 profiles that designate D11 for X-11 or S11 for SEATS as the final adjusted series, require that particular role and its supporting evidence. Distinguish seasonal, trend and irregular tables, preliminary values and extensions. An adjacent table of 82 trend values does not answer the request for adjusted levels.

## 3. What do the returned values represent?

**ZI-05 · Coordinates.** Check actual labels against the [independently required positions](../01-Statistical-objects/39-History-for-a-seasonal-estimate.md), including order, uniqueness, period meaning, exact membership and endpoint. Require matching economic scope, frequency, basis, units, missing mask and valid finite numbers where due. Reject a shifted or compressed grid even when the displayed last value looks familiar. Evaluate any separately modelled gap under its declared role.

**ZI-06 · Numerical meaning.** Require actual transformations, fitted choices, component roles, scaling, precision, residuals of the [reconstruction](../01-Statistical-objects/42-X-11-and-SEATS-estimates.md) and any applicable tolerance. A factor stored as 125 on a base of 100 means 1.25. Dividing 120 by 125 instead gives 0.96 in place of 96. Preserve the failure even if both results are finite and positive.

## 4. What may the caller retain?

**ZI-07 · Evidence status.** Compare expected checks with actual outcomes and reasons, including absence and unavailability. Two empty lists provide no evidence for a required seasonal test. A declaration of completion cannot promote a candidate awaiting [statistical review](../05-Product-and-release-obligations/20-Statistical-review-of-an-adjustment.md) into an accepted result. An unchanged adjusted series requires justification on the same terms as a changed one.

**ZI-08 · Recovery.** Preserve any permitted candidate, validated members, warnings, failed roles and evidence losses under their actual terms. Bind the outcome to the intended member despite duplicates, interruption or substitution. If retention failed after a successful fit, report both facts. Distinguish a surviving inspectable copy, a reproducible request and an [estimate still fit for reuse](../04-Data-identity-and-reuse/24-Refitting-and-reusing-seasonal-estimates.md).
