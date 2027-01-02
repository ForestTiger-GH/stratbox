# LLD-SBX-A01-001540 · Calendar neighbours and elapsed intervals

**The previous calendar period can be absent even when the previous stored row is known.** This proposed [calendar decision](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#1-what-does-“previous”-mean) determines the [required intervals](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/23-Matching-the-bounds-of-a-comparison.md) of a statistical comparison. It also distinguishes a full February from a fixed anniversary.

[Direct dependencies](04-Comparison-bounds-dependencies.md#lld-sbx-a01-001540) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001540r02). Determines requested calendar slots and corresponding intervals.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001540r01). Identifies actual date roles and effective measurement bases.

## Contents

1. Bind the calendar to the economic question.
2. Generate exact reference periods.
3. Test elapsed coverage and calendar exceptions.
4. Return the required bounds.

## 1. Bind the relation

### LLD-SBX-A01-001540#I01

**FIXED.** The comparison evaluator generates the required periods before matching any observations. Membership in the returned rows cannot set the calendar. A candidate from another period can answer a separate question.

### LLD-SBX-A01-001540#R01

Freeze the [roles](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) of the earlier and later quantities, requested direction, population, actual time basis, frequency, calendar version, measurement rule, domain adjustments, comparison relation, information cutoff and required exposure. Preserve the role of an instant, a session close, a complete period or an amount since reset. For an intraday boundary require the time zone, applicable offset and resolution of a repeated local instant. Hold a nonexistent local instant without an applicable mapping.

For a period identify the included first and last units and the successor boundary. Compare internally from the included start to the excluded successor. Require a supported conversion of any inclusive end, preserving the original endpoints for domain tests. A closing stock remains an instant with the stated close convention.

## 2. Generate the earlier slot

### LLD-SBX-A01-001540#R02

For regular Gregorian periods use p = 12, 4 or 1 for months, quarters or years. Map year y and slot j in 1 through p to ordinal p × y + j − 1. For the immediately prior slot subtract one. For the same period a year earlier subtract p. For a requested positive integer lag k in that frequency subtract k. Recover year and slot by floor division and nonnegative remainder plus one. For a quarter the first month is 3j − 2. Derive each end from the next period start. Check the supported date range on both boundaries before use.

For explicitly named endpoints keep both even when their distance differs from one period. For shifted instants require the day and end-of-month policy. For elapsed days step in the specified day basis. A calendar day and a fixed duration need their own time assumptions. For other calendars use the admitted ordered directory of starts, ends and corresponding periods, checking continuity and uniqueness. For a preceding eligible reading send the required search horizon instead of inventing a lag.

## 3. Decide comparability

### LLD-SBX-A01-001540#R03

For full calendar periods match complete positions at the specified frequency. Carry each actual exposure. No division by days without a separate normalization order. For an anniversary of 29 February with a missing target day require an explicit correspondence. Apply the [fiscal rule](../02-Source-methods/123-LLD-SBX-A01-001330-Fiscal-ratios.md#lld-sbx-a01-001330r01) to its original inclusive endpoints. Moving to a common exclusive end can otherwise hide an unequal last day.

For an elapsed comparison derive both cycle starts independently and verify the corresponding position and all required coverage from each start. Compare the number and roles of completed units and the state of any partial unit. Check shortened cycles, breaks, extra weeks and changed calendars against the stated convention. Require an explicit allowance for a 53-week cycle against 52. Two equally labelled annual figures alone cannot settle it.

### LLD-SBX-A01-001540#R04

**BOUNDED_OPEN.** Use an exact neighbour, fixed lag, named pair or a separate previous-eligible order. Return the requested period keys, economic boundaries, closing rule, permitted correspondence, actual exposure, cutoffs and hidden support requirements. Keep missing, unresolved and inapplicable roles distinct. Bound calendar expansion, lookback, observations and time before search. An incomplete construction leaves affected comparisons open. Preserve the earlier calendar and answer when a corrected schedule permits a new run.

### LLD-SBX-A01-001540#V01

From Q1 of 2025 the prior quarter is Q4 of 2024. The year-earlier one is Q1 of 2024. From 31 March 2024 an end-preserving twelve-month lag gives 31 March 2023 while 365 calendar days gives 1 April 2023. A missing required endpoint is still due outside the displayed history.

### LLD-SBX-A01-001540#V02

The complete Februaries of 2024 and 2023 have 29 and 28 days. They can qualify as calendar months while failing the matching fiscal end-day rule. Both end just before 1 March. Comparing only the exclusive endpoints would lose this distinction.
