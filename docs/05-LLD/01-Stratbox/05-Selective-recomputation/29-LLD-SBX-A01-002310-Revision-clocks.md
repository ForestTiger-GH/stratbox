# LLD-SBX-A01-002310 · Revision pairs and due origins

**Waiting for one release, one period of elapsed time and one additional observation can select three different estimates.** This proposed [revision pair](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/23-Revisions-at-a-common-horizon.md#1-which-estimates-form-a-pair) establishes [which origins are due](../../../03-How/01-Stratbox/04-Integration-and-calculation/46-Comparing-seasonal-revisions-at-matched-origins.md) before looking at completed fits.

[Direct dependencies](30-Revision-clocks-dependencies.md#lld-sbx-a01-002310) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m03) · [R04](#lld-sbx-a01-002310r04). Resolves due positions and eligible comparison stages under each waiting rule.
- Contributes [ARC-SBX-A01-000130#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m02) · [R01](#lld-sbx-a01-002310r01). Establishes the actual evidence stage of an estimate entering comparison.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-002310r02). Selects the available observation or issue satisfying the time convention.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-002310r03). Computes the permitted revision and its unit on the matched pair.

## Contents

1. Establish each origin and its clock.
2. Select the comparison opportunity.
3. Calculate a revision and a reversal.
4. Retain the full due population.

## 1. Identify the first estimate

### LLD-SBX-A01-002310#I01

**FIXED.** The seasonal comparison owner identifies the economic target, first eligible decision and comparison rule. Each estimate has its own effective sample end, actual issue, release time and evidence. A subsequent estimate is a comparator with its own limitations.

### LLD-SBX-A01-002310#R01

Freeze the target period, quantity, eligible members, information boundary, measurement, method and treatment, schedule of first opportunities, required evidence stage, time zone and direction of comparison. Identify the first qualified estimate of that exact target under the specified policy. Preserve the planned origin even if no qualifying estimate is found. A later successful fit cannot silently become the initial reading. Distinguish an original historical decision from the first simulated estimate of a sequence.

For a revision comparison used during statistical review, require the technical evidence and review stage actually specified for comparison candidates. A purpose requiring an earlier issued decision additionally needs that historical record. The current decision being assessed cannot be a prerequisite for observing its own candidate sensitivity.

## 2. Establish the eligible counterpart

### LLD-SBX-A01-002310#R02

Generate the expected origin and wait roles independently from the review schedule and [actual available evidence](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02). Define how to select at a threshold, not just how long to wait.

| Clock | Governing event |
| --- | --- |
| Additional actual observations | Count newly eligible distinct periods after the original effective end at the specified frequency |
| Elapsed calendar time | Reach the stated later date or instant under its calendar rule |
| Subsequent releases | Count distinct eligible release events under the selected issue rule |

For a wait of h new regular observations on complete history ending at ordinal N, an origin t matures when t + h ≤ N. Preserve each missed period. Revised values for the same dates are no additional observed periods. For a double release record the actual end reached. A rule requiring exactly h additional observations cannot silently use h + 1. A rule selecting the first available release at or beyond h may admit it with the overshoot visible. Apply the corresponding eligibility, exactness and tie terms for the other clocks.

## 3. Establish comparable movement

### LLD-SBX-A01-002310#R03

For each eligible pair compare the same measured position on the two selected estimates. For a level report later less earlier in the common unit. A relative level revision requires its own eligible base. For growth obtain [both adjacent levels within each fit](../03-Period-and-unit-rules/95-LLD-SBX-A01-002130-Seasonal-transition.md#lld-sbx-a01-002130r01), compute the two applicable growth percentages and subtract earlier growth from later in percentage points. Retain the actual denominators and original precision.

For each movement establish positive, negative, exact zero or unresolved sign under the [joint evidence](../03-Period-and-unit-rules/23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02). Record a strict reversal only for established opposite signs. Contact with zero, a sign indeterminate at measurement precision and missing evidence each have separate status. Display rounding cannot decide direction.

### LLD-SBX-A01-002310#R04

**BOUNDED_OPEN.** Use an actual schedule or a specifically qualified simulation with its own information rules. Preserve one outcome per planned origin, method and wait. Distinguish outside the selected cohort, not yet due, due without an initial estimate, no qualifying later result, unsettled evidence, failed evaluation and usable pair. Keep multiple applicable reasons by stage. A missing return is not proof of immaturity.

Bound schedule expansion, release search and position comparisons. An interrupted inquiry leaves unexamined opportunities in the original account. Reassess the affected roles after changed eligibility or publication history.

## 4. Distinguish the clocks

### LLD-SBX-A01-002310#V01

A release two calendar months after the origin adds two observed months in one event. The first release wait has matured once and the two-observation threshold has been reached. There need be no accessible issue at the exact one-observation end.

### LLD-SBX-A01-002310#V02

The earlier growth of +1% becomes −100/104%. The revision is −51/26 percentage points, about −1.96, and the sign reverses. A revised zero would give −1 point and contact with zero.
