# LLD-SBX-A01-000680 · Observed, fitted and conditional roles

**Equal fitted and observed amounts retain two roles.** This proposed [dated role decision](../../../02-What/01-Stratbox/01-Statistical-objects/62-Observed-fitted-and-conditional-traces.md#1-which-series-does-each-mark-represent) reconciles [the plotted populations](../../../03-How/01-Stratbox/06-Edition-and-delivery/32-Separating-observations-fits-and-predictions.md) with the original estimation window, prediction origin and each later outcome edition.

[Direct dependencies](54-Dated-roles-dependencies.md#lld-sbx-a01-000680) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000210#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m01) · [R02](#lld-sbx-a01-000680r02). Assigns one role to each occurrence and checks the actual runs.
- Contributes [ARC-SBX-A01-000150#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m01) · [R01](#lld-sbx-a01-000680r01). Supplies the historical fit on its fixed sample.
- Contributes [ARC-SBX-A01-000150#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m02) · [R03](#lld-sbx-a01-000680r03). Supplies assumptions and eligible loss populations.
- Contributes [ARC-SBX-A01-000150#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m03) · [R03](#lld-sbx-a01-000680r03). Reopens the assessment on a changed input without erasing the earlier one.

## Contents

1. Expand dates and roles before appearance.
2. Compute the displayed population and runs.
3. Read the correct error population.
4. Preserve a restricted or revised reading.

## 1. Classify each position

### LLD-SBX-A01-000680#I01

**FIXED.** The presenter owns role visibility and correspondence. The model owner decides estimation, conditional values and scoring. An observed outcome learned later cannot change what was known at the prediction origin.

### LLD-SBX-A01-000680#R01

Bind answer and revision, observation issue, transformation, units, equation and fitting sample. For each conditional result retain scenario, origin, horizon, assumed inputs, availability and outcome basis. Mark the estimation end and origin separately even when they coincide. An assumed factor, trend or internal extension receives a separate role. None supplies a realized outcome.

Expand ordered dates against the requested roles before examining visible values. For each date and role record one of the following within rights.

| Situation | Consequence |
| --- | --- |
| Date outside that role | Retain structural inapplicability |
| Scheduled outcome not yet due or revealed | Pending on this information boundary |
| Required observation missing or unusable | Preserve absence or defect and return any affected sample for review |
| Conditional input missing | Keep prediction unresolved and its error unevaluated |
| Supported value available | Preserve its exact occurrence and eligibility |

Apply access before exposing a reason. Keep a withheld state and any permitted limits distinct from a display omission. Never infer a zero from an empty position.

## 2. Count positions before rendering

### LLD-SBX-A01-000680#R02

For every included date and role create an occurrence linked to its qualified source position. Derive role-specific runs with the [scheduled adjacency test](47-LLD-SBX-A01-000650-Dated-marks.md#lld-sbx-a01-000650r02) before and after each display restriction. Keep the represented occurrences, distinct exact date-value locations and actual rendered collisions separately. Bind a location to all permitted occupants. Preserve a route to each by series and date, including isolated values.

In the January–August 2026 [training example](../../../03-How/01-Stratbox/04-Integration-and-calculation/51-Fitting-a-line-and-reconstructing-R-squared.md) use monthly actuals 13, 13, 15, 19, 21, 21, 23 and 27 million. The fitted values are 13, 13, 16, 18, 20, 22, 23 and 27. The August scenario gives September and October predictions of 29 and 31. The later actuals are 26 and 25. For the last three months August has no prediction and the next two have no fitted amount. The three structural absences persist through reveal.

### LLD-SBX-A01-000680#R03

Keep residual and forecast error populations separate. For this convention use observed less fitted on eligible training dates and observed less conditional on eligible outcome dates. Give each a visible zero reference, sign, comparison basis, weight, eligible denominator, exclusions and outcome revision. Preserve unresolved horizons even when only an assessed subset is shown. Reject use of a previously observed result in an earlier information set.

Before reveal show the two pending outcomes and no realized score. On the first reveal the assessed population contains September only. After both reveals match each prediction to the authorized outcome on the same basis. On correction retain the earlier pairing and its score. Reopen all dependent values and claims on a separately identified assessment.

### LLD-SBX-A01-000680#R04

**BOUNDED_OPEN.** Use labelled layers or separate panels with a corresponding table. Show role, name, actual value and precision, status, scope and both time boundaries without reliance on color, hover or the presence of the original date in a crop. A line continuing past the estimation boundary needs explicit role labels on each side.

A display change only alters visible membership. Removing a training input goes to the model owner for reassessment. For a bounded traversal inspect each expected role occurrence and its predecessor. Keep the final open run and unresolved collisions on interruption. Recheck the approved extent, input revisions and rights before attaching a resumed or detached representation.

### LLD-SBX-A01-000680#V01

After reveal 10 actuals, eight fitted values and two predictions occupy 16 exact date-value locations in three runs. Actual and fitted coincide in January, February, July and August. Hide July's actual only. There are now 19 visible occurrences, still 16 locations and four runs. The fitted July value remains 23. Counting occupied pixels misses both changes.

### LLD-SBX-A01-000680#V02

August's residual is zero. September and October errors are −3 and −6 million. Their mean absolute error is 4.5 million. Including August's zero gives three and answers the wrong question. An unavailable October assumption leaves only one usable forecast error even when its actual is known.
