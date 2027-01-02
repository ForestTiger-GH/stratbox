# LLD-SBX-A01-002210 · Extensions and component reconstruction

**Two decompositions can reproduce the same observed and adjusted levels with different components.** This proposed [reconstruction decision](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#3-which-values-support-the-endpoint) identifies [the true extent of support and the identity on the selected scale](../../../03-How/01-Stratbox/04-Integration-and-calculation/44-Comparing-X-11-and-SEATS-estimates.md). A matching headline alone cannot validate a component claim.

[Direct dependencies](112-Component-identity-dependencies.md#lld-sbx-a01-002210) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R02](#lld-sbx-a01-002210r02). Establishes the actual component equations and effective scale.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002210r01). Resolves the observed and auxiliary support on their respective dates.

## Contents

1. Recover the actual extensions.
2. Establish the component identity.
3. Reconstruct in both directions.
4. Assess endpoint dependence.

## 1. Inspect the estimation extent

### LLD-SBX-A01-002210#I01

**FIXED.** The seasonal analysis owner qualifies the reported history and extensions against the approved design. Auxiliary estimates cannot be counted as observed dates, imputed observations inside the sample or issued forecasts.

### LLD-SBX-A01-002210#R01

Freeze requested, permitted and actually used starts and ends of the observation, estimation, output, backward and forward spans. Record every extension position, generating model, information basis, future regressor assumptions, [calendar availability](101-LLD-SBX-A01-002160-Operating-calendar.md#lld-sbx-a01-002160r04), status, unit and dependent components. Resolve gaps and changed model choices. An unanticipated longer span requires renewed coverage, authority, resource and evidence checks before reliance. A request to draw fewer periods cannot make an excessive estimation horizon acceptable.

Compare the exact period sequences. Check first and last endpoints, duplicates, frequency and whether a nominal extension count includes any estimated gap in the middle. Preserve missing dates in the proper category. Keep actual dates needed by a filter or model even when the provider supplies only a reduced visible result.

## 2. Establish the equations

### LLD-SBX-A01-002210#R02

Bind the actual decomposition mode, component roles, scales, reference, transformation and inverse, corrections before and after decomposition, restoration order, target and precision terms. Identify the relation for each output position. In the following simplified cases trend-cycle is T, irregular is I, seasonal is S, adjusted is A and observed is O.

| Mode with no other effects | Adjusted | Observed |
| --- | --- | --- |
| Additive | A = T + I | O = A + S |
| Multiplicative | A = T × I | O = A × S |

For actual treatments identify each further term, whether retained or removed at the requested stage, and the [restoration equation](107-LLD-SBX-A01-002190-Event-treatment.md#lld-sbx-a01-002190r02). Require every necessary inverse and positive factor on its actual domain. Use the specified retransformation and any explicit bias treatment. A nonseparable or mixed mode requires its own equations. Applying a convenient additive identity to a multiplicative factor is invalid.

## 3. Check both readings

### LLD-SBX-A01-002210#R03

For each eligible position compute the adjusted reading from the contributing components and compare to the supplied adjusted value. Reconstruct the observed series through the actual inverse sequence and compare to the independent corresponding input. Where invertible also remove the appropriate effects from that input and compare with the claimed adjusted reading. A component derived as a balancing term cannot independently check the equation that defined it.

Fix the numerical rule before inspection on the applicable scale. For a profile with absolute allowance a and relative allowance r, both nonnegative, use the stated reference y and test |calculated − y| ≤ a + r|y|. Require units of y for a and dimensionless r. With both zero require equality. Record exact or bounded discrepancies, stage, reference, precision and applicability. Apply [joint reporting constraints](67-LLD-SBX-A01-001860-Residual-feasibility.md#lld-sbx-a01-001860r03) separately where relevant. A numerical tolerance and reporting uncertainty answer different questions.

### LLD-SBX-A01-002210#R04

**BOUNDED_OPEN.** Use the exact supported influence set or a conservative wider extent. Include effects of re-estimation as well as a local filter's use of future terms. Compare eligible alternatives on the same target and issue, recording movements, affected dates and remaining limitations. A missing decisive term leaves that reconstruction open. A failed component check cannot be repaired by selecting the closest auxiliary value.

Bound spans, products, numerical evidence and comparisons. Preserve the observed series where independently qualified. On interruption report unfinished dates and stages. A changed model, extension assumption, calendar or added observation requires a new support assessment.

## 4. Distinguish modes and horizons

### LLD-SBX-A01-002210#V01

A multiplicative account with 100, 0.96 and 1.25 gives A = 96 and O = 120. An additive account with 100, −4 and 24 gives the same readings. Supplying 1.25 as an additive seasonal amount would reconstruct only 97.25.

### LLD-SBX-A01-002210#V02

The order requests twelve future months and the run uses 36. Even with unchanged printed levels the extra 24 require review. Under a twelve-month authorization, the requested estimate remains unsupported by that run. None of the 36 extends the observed sample.
