# LLD-SBX-A01-000940 · Reporting form dates and intervals

**A supplied December report can have a valid income interval outside the closed search calendar.** This proposed [form selection](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#1-publication-and-question) binds [Bank of Russia reporting dates](../../../03-How/01-Stratbox/01-Discovery-and-preparation/23-Selecting-reporting-forms-banks-and-groups.md) to the measured periods and to the actual editions available to the caller.

[Direct dependencies](46-Form-calendar-dependencies.md#lld-sbx-a01-000940) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R02](#lld-sbx-a01-000940r02). Establishes the form-specific calendar and applicable reporting windows.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R03](#lld-sbx-a01-000940r03). Preserves field time support independently of reporting and encounter.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R04](#lld-sbx-a01-000940r04). Qualifies the actual issue and usable revision.

## Contents

1. Establish the exact list or search.
2. Enumerate the reference dates.
3. Derive and verify the income interval.
4. Bind an issue and keep gaps visible.

## 1. Establish the order

### LLD-SBX-A01-000940#I01

**FIXED.** The banking interpreter derives expected publication positions independently of retrieval. A reporting date, stock measurement, transaction interval, publisher event and observed availability are different facts. A physical conversion can be complete while the financial use remains unsupported.

### LLD-SBX-A01-000940#R01

For each publisher and full published form designation preserve its three-digit code, selector, subject type, role, applicable calendar, measurement basis, evidence event, cutoff and permitted scope. Identify the requested actions separately, including archive inspection, conversion, source reading, model and workbook. The modeled workbook offer covers 101, 102, 123, 135, 802 and 805. For 134 and 803 the supported extensions to source reading here are the specified [adjustment pairs](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#3-limited-pairs) only.

**BOUNDED_OPEN.** Use explicit pairs, a bounded calendar or a declared open search. Preserve a list of specified pairs exactly. For a full cross-product enumerate each selected form with each applicable date. For a calendar intersect the requested interval with the supported span and expose any remainder. For open discovery report examined locations, dates, status and outstanding searches. A listing of actual issues cannot supply its own completeness claim.

## 2. Enumerate the closed comparison

### LLD-SBX-A01-000940#R02

Generate Gregorian first days inclusively at the following cadence. Retain the form with each generated day.

| Form | Cadence and inclusive starts | Count per form |
| --- | --- | ---: |
| 101, 123, 135 | Every month from January 2024 through November 2026 | 35 |
| 102 | January, April, July and October 2024, then every month from January 2025 through November 2026 | 27 |
| 802, 805 | Every calendar quarter from January 2024 through October 2026 | 12 |
| 134, 803 | No closed calendar in this selection | Open |

The covered search spans end on 30 November 2026 for the monthly series and 31 December 2026 for 802 and 805. An interval wholly between two due starts can be covered and have zero due positions. An interval outside the span has unknown obligations there. A missing issue at an expected start is a third case.

## 3. Establish financial time

### LLD-SBX-A01-000940#R03

For 102 check the reporting day D against the interpretation domain. It includes the four quarter starts of 2024 and every first of a month in 2025 and 2026. Take the calendar predecessor E of D, crossing the year boundary when necessary. Use the inclusive interval from 1 January of the year containing E through E. Compare any supplied endpoints exactly. A mismatch defeats this reading. Outside the domain require another supported rule. Preserve a supplied issue on its own evidence even when its date is beyond the bounded calendar.

For 803 require an explicit inclusive interval [S, E] with S ≤ E < D and a stated measurement basis. Do not copy the 102 rule. For other forms retain the native point or the independently established account window. Selecting by reporting date cannot decide which channel measures a period.

## 4. Resolve the actual issue

### LLD-SBX-A01-000940#R04

For each due pair identify all actual deliveries, original members, reported revision, status and [information eligibility](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02). Retain a selected revision only by the [authorized choice](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04) among those alternatives. Preserve absence, contested issue, denied access, unreadable delivery and unattempted work separately. A later selection for a historical question requires the relevant historical event.

Bound the calendar expansion, retrieval rights, number of candidates, inspection time and material. An indexed join takes one visit per expected pair and observed occurrence after date qualification. Recheck a changed current revision before return. After interruption retain the permitted observations and unresolved scope. The expected calendar gives no authority for a new retrieval.

### LLD-SBX-A01-000940#V01

The full reference roster contains 3 × 35 + 27 + 2 × 12 = 156 pairs. Two identical reporting dates across different forms discharge two distinct positions. April 101 and May 123 cover both names and both dates while two of the four positions of a full order remain unfilled.

### LLD-SBX-A01-000940#V02

The 1 January 2024 report on 102 covers all of 2023. A supplied 1 December 2026 report can cover January through November 2026 while the December search lies outside the calendar. A 1 February 2024 item has no standard interval under R03. A 1 March 2024 item on 803 can identify an interval ending 29 February on independent evidence.
