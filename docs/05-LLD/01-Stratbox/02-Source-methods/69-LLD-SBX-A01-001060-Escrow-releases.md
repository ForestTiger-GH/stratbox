# LLD-SBX-A01-001060 · Monthly escrow release coverage

**A quarter can have a complete count of releases and no supported transfer amount.** This proposed [monthly release calculation](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#3-monthly-and-longer-releases) binds [each measure to its own interval evidence](../../../03-How/01-Stratbox/04-Integration-and-calculation/17-Comparing-escrow-accounts-and-monthly-releases.md). A zero in one field cannot settle the timing of the other.

[Direct dependencies](70-Escrow-releases-dependencies.md#lld-sbx-a01-001060) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m03) · [R01](#lld-sbx-a01-001060r01). Determines the release measurement basis independently for each field.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-001060r02). Establishes the eligible issue for every expected month.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001060r03). Checks the common measure and disjoint intervals before summation.

## Contents

1. Establish whether the field is monthly.
2. Form the expected month set.
3. Calculate each result and its coverage.
4. Reassess a changed month.

## 1. Qualify the period independently

### LLD-SBX-A01-001060#I01

**FIXED.** The banking survey interpreter owns the actual interval for each occurrence of positions 9 and 10. Keep a count of released escrow accounts distinct from money transferred. A settlement amount, release count and change in the balance of open accounts measure different events.

### LLD-SBX-A01-001060#R01

Resolve a [selected survey](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r01) and the [actual heading](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r03) per column. Through July 2026 preserve the as-of accumulation and unknown start. Never derive the required monthly value from a change of cumulative observations. A future notice of monthly publication cannot reclassify the current figure.

From 1 August 2026 require the dated definition in force on that field, actual survey first day D and explicit whole preceding calendar month. End the interval on the calendar predecessor of D. Start on day one of that end month. Require agreement with both endpoints and the actual monthly qualifier. Hold a mismatched quarter, year-to-date expression, different month, off-calendar date or unresolved basis independently on the affected field.

## 2. Establish the month set

### LLD-SBX-A01-001060#R02

**BOUNDED_OPEN.** Select one calendar month, a calendar quarter or a calendar year for count, amount or both. For year Y and quarter q from one to four require (Y, 3q − 2), (Y, 3q − 1) and (Y, 3q). For a year require all twelve months. Bind each expected key to one measure, geography, definition, reporting perimeter, native unit, chosen occurrence and control basis. The required survey day is the first of the following month, including the following January for December.

Match every candidate to its actual interval. Require the [governing availability event](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) within the cutoff. Resolve rival issues on the authorized terms. Keep a missing issue, absent territory, unsupported heading, disputed number and unresolved choice distinguishable. Confirm a unique contribution to every month and no overlap. An issue whose publication period has changed cannot count in two months. An open request outside [the reference calendar](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r02) requires further qualification.

### LLD-SBX-A01-001060#R03

For each measure separately require the entire roster on compatible terms. Sum the nonnegative integer counts in accounts. Sum finite reported transfer amounts by exact decimal scale alignment in millions of rubles. Preserve each original amount, reporting precision, rounding qualifications and explicit zero. A zero count cannot establish a monetary zero or authorize imputation. Return the qualified total and its full supporting occurrences or the unresolved month positions and grounds. Keep the two outcomes separate even if an order requires both.

For source readings retain the native unit. A later regional presentation can convert the completed monetary amount to billions once with its own evidence. A claim about delivery remains separate from the calculation.

## 3. Reassess the selection

### LLD-SBX-A01-001060#R04

Index uses by source, field, assignment and observation period. For a changed release, heading, coverage, source identity or cutoff reassess the old and new period keys, every affected sum and the [dependent statements](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02). Retain the former history on its own evidence. Equal totals need not preserve month assignments. Do not retry an uncertain release through a recalculation.

After source selection at most 24 monthly positions per territory are needed for a one-year request covering both measures. Bind separate limits for inspected issues, rival readings, decimal widths, evidence and elapsed work. A partially completed scan can settle only an independently complete measure. A confirmed conflict remains visible on interruption.

### LLD-SBX-A01-001060#V01

For July, August and September 2026 the required issues are 1 August, 1 September and 1 October. Counts 2, 0 and 3 give five. Amounts 8, 0 and 12 give 20 million. Remove the middle amount's monthly qualification. Only the count remains complete. Remove just the middle count instead. Only the monetary result remains complete. Omit the middle issue and both fail.

### LLD-SBX-A01-001060#V02

The eligible survey dates through 1 December 2026 offer at most five monthly intervals, July through November. They permit only the third full calendar quarter and no complete year. A corrected transfer series of 7, 1 and 12 million still totals 20. Both earlier month references need review even if the workbook shows just the total.
