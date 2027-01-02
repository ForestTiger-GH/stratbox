# LLD-SBX-A01-002120 · Reported and estimated seasonal quantities

**The word adjusted can mean several different quantities for the same month.** This proposed [seasonal target decision](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#1-what-do-the-amounts-measure) fixes [which effects to retain](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/24-Identifying-the-movement-after-adjustment.md) before comparing publications or requesting a local estimate.

[Direct dependencies](94-Adjustment-target-dependencies.md#lld-sbx-a01-002120) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R02](#lld-sbx-a01-002120r02). Resolves the target treatment, including exceptional effects retained or removed.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-002120r01). Supplies the native published reading and actual adjustment status.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002120r01). Checks correspondence of the observed quantity, period, frequency and treatment.

## Contents

1. Recover the published series.
2. Select the intended treatment.
3. Identify components and auxiliary observations.
4. Bind the evidence boundary.

## 1. Recover the original treatment

### LLD-SBX-A01-002120#I01

**FIXED.** The seasonal analysis owner identifies the economic quantity, maker, applicable treatment and support of each reading. An estimate, even when equal to a published observation, retains its own derivation and status.

### LLD-SBX-A01-002120#R01

Resolve measure, population, geography, price and valuation basis, sign, currency, unit, period or interval, frequency, [source issue and revision](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04), availability and any required precision. Preserve the reported amount and the producer's actual wording and evidence about its treatment. For every applicable class of effect distinguish retained, removed, partially treated with explicit scope, outside the question and unknown.

A request for the original unadjusted observation needs an eligible unadjusted reading. If only a producer's adjusted series exists, identify the missing input. An unspecified treatment cannot support an automatic second adjustment. For a comparison identify each maker and the actual effects applied on each side. A numerical difference may survive a gap in knowledge about calendar treatment. Exclusive attribution of that difference to seasonal extraction then remains open.

## 2. State the target

### LLD-SBX-A01-002120#R02

Capture the [effective choice](33-LLD-SBX-A01-001690-Method-choice.md#lld-sbx-a01-001690r03) and intended use before choosing an estimator. Identify ordinary seasonality, exposure differences such as moving holidays or day composition, exceptional interventions and any other preadjustment separately by occurrence. Classify each as retained in the output, removed under an identified rule or unresolved. Identify any effect removed during estimation and restored for the reader.

| Requested object | Applicable condition |
| --- | --- |
| Published reading | Preserve its actual treatment |
| Calendar-only estimate | Remove the specified exposure effects and retain ordinary seasonality |
| Seasonally adjusted estimate | Remove the ordinary seasonal component and state the separate calendar and event treatment |
| Trend-cycle or irregular term | Give its own component definition, scale and use |
| Counterfactual activity | State the events excluded and the hypothetical conditions |

Resolve ambiguity when the admitted alternatives differ materially. Check the actual input treatment before assigning another removal. Where effects overlap, require an approved separation or joint adjustment. A closure cannot be removed both as a calendar exception and as the same exceptional event.

## 3. Preserve the component roles

### LLD-SBX-A01-002120#R03

For each component identify additive amount, multiplier, transformed value or level, its original scale, dates, support and [reconstruction rule](111-LLD-SBX-A01-002210-Component-identity.md#lld-sbx-a01-002210r02). Preserve the observed and adjusted levels, trend-cycle, irregular, seasonal, calendar and event terms separately when required. An unavailable component limits the permitted claim. A trend that smooths a strike cannot stand for realized sales.

For every position classify actual input, estimated gap, fitted historical component, backcast or forward extension. Preserve its evidence time and dependency on other positions. A later observation replacing the need for an extension creates another fit. The earlier extension remains auxiliary. It cannot supply an observed close or an authored forecast.

### LLD-SBX-A01-002120#R04

**BOUNDED_OPEN.** Choose the exact historical issue, a calculation admissible at an earlier cutoff or a later reassessment. For each retain the requested end, actual observation end, full estimation and auxiliary spans, effective data and calendar issues and review status. A cropped chart cannot shorten the evidence boundary. Bound treatment comparison, span expansion and retained terms. Unresolved overlap or missing evidence holds the affected adjustment while preserving any separately supported reading.

## 4. Distinguish the quantities

### LLD-SBX-A01-002120#V01

A multiplier of 1.06 at a level of 200 gives 212 and a difference of 12. It is neither an amount of 106 nor a uniform addition of six. An output that labels the multiplier as an amount fails even if the arithmetic reproduces the observation.

### LLD-SBX-A01-002120#V02

The producer supplied calendar-adjusted October. The analyst requested a series retaining calendar effects. Returning the same labelled month cannot settle that request. An October estimate depending on actual November input also fails an October-only information boundary.
