# LLD-SBX-A01-001020 · Bank workbook coverage

**A workbook with two visible months can cover two or three processed issues.** This proposed [reporting workbook decision](../../../02-What/01-Stratbox/05-Product-and-release-obligations/01-Banking-form-workbooks.md#1-what-the-reader-requested) establishes [which models and positions may appear](../../../03-How/01-Stratbox/06-Edition-and-delivery/12-Producing-and-checking-a-bank-form-workbook.md). Keep the requested population and each shortfall recoverable with the book.

[Direct dependencies](62-Form-workbooks-dependencies.md#lld-sbx-a01-001020) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R04](#lld-sbx-a01-001020r04). Determines the expected reporting positions and eligibility of each requested model.
- Contributes [ARC-SBX-A01-000210#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m01) · [R02](#lld-sbx-a01-001020r02). Preserves identities and gaps in each authorized view.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R03](#lld-sbx-a01-001020r03). Supplies the actual subject, position and status for coverage.
- Contributes [ARC-SBX-A01-000250#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m03) · [R05](#lld-sbx-a01-001020r05). Prepares the file and checks the requested representation.

## Contents

1. Generate the expected book and views.
2. Count issues, subjects and figures separately.
3. Select the permitted result.
4. Check the prepared representation.

## 1. Establish the exact order

### LLD-SBX-A01-001020#I01

**FIXED.** The banking interpreter derives the required economic positions for each form. The presentation owner maps them to views. The file boundary prepares the authorized representation. A reference banking book has its own form and model identity. A successfully rendered file is insufficient evidence of financial coverage.

### LLD-SBX-A01-001020#R01

Freeze one book per selected form. For 101, 102 and 123 use the [statement definitions](55-LLD-SBX-A01-000990-Statement-expressions.md#lld-sbx-a01-000990r01). For 135, 802 and 805 use the [direct readings](57-LLD-SBX-A01-001000-Reported-indicators.md#lld-sbx-a01-001000r01). Keep one compatible definition edition within a book and one resolved model per included reporting date, with the actual revision and scope. No 134 or 803 adjustment can fill a reference slot. Derive dates from the [original order](45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r01) and the effective [subject selection](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r01) independently of supplied positions. Retain the requested order, labels and measurement basis.

For each applicable subject and date expand 11, eight, three, 13, 86 or seven required indicators respectively on the full reference models in the order above. For each expected position retain form, typed registration, actual reporting date or interval, indicator identity, reported or calculated role, definition, unit, value or gap, qualifications and controls. Reject an unresolved duplicate assignment. A common title can belong to distinct positions.

### LLD-SBX-A01-001020#R02

For 802 construct three views from one effective selection. Keep the [34-root overview](57-LLD-SBX-A01-001000-Reported-indicators.md#lld-sbx-a01-001000r04), the 86-position hierarchy and the tabular observations for analysis distinct. Compare the same identified observations in each applicable view. Preserve ordered parent relations and show missing descendants in the full reference. A deliberate overview omission is neither a missing root nor evidence for a descendant. For a detached table retain [recoverable context](05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r04) after sorting or filtering.

## 2. Establish independent coverage

### LLD-SBX-A01-001020#R03

For each form derive the following populations before filling cells. Assign each position a status with the actual observations or remaining grounds. Count once per expected key even if an observation contributes to several outputs.

| Population | Required evidence |
| --- | --- |
| Publications | Every required form and date processed on its selected revision under a closed request |
| Subjects | Actual membership and [scope of absence](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r04) by applicable day, including excluded, unresolved and contributing subjects |
| Figures | Supported value and all applicable controls at every required indicator for the requested subjects and dates |

A valid empty issue can be processed. An observed subject need not have every disclosed field. A model date requires actual eligible model input for the selected population. A subject with a model can have a blank required amount. A book with three models can therefore have three different counts. Keep each reason tied to its denominator even when the visible view has no column for that date.

### LLD-SBX-A01-001020#R04

**BOUNDED_OPEN.** Resolve one return condition per form.

1. Withhold the form on corruption or contradiction that invalidates its basis. Do not recast such a defect as a missed download. With no eligible model return no book under any condition.
2. Under permitted partial use keep independent eligible models with their exclusions, gaps, rights and outstanding checks.
3. Under complete publication coverage require the closed, fully processed selection. An isolated unattempted, denied or unavailable issue defeats this condition. Subject absence and numerical limitations remain explicit.
4. Under complete numerical coverage require full publication coverage, the actual required subject coverage and qualified values and controls at every applicable position.

A form-local failure leaves other independently supported books eligible. A combined order requiring both remains incomplete. No fallback from a stronger to a weaker policy without a new choice.

## 3. Check what will travel

### LLD-SBX-A01-001020#R05

Compare the prepared representation against the independently expanded roster, source selections, signs, units, labels, hierarchy, omissions, exact amounts and specified display treatment. Verify the [actual table extent](../07-Delivery-and-reader-evidence/45-LLD-SBX-A01-000640-Table-evidence.md#lld-sbx-a01-000640r02) and all linked evidence. Preserve a visible gap when zero would change the claim. Bound the cross-product of dates, subjects, positions and views before allocation. With indexed assignments check each required and observed cell once per view after matching. Bound supporting evidence and work separately. An interrupted rendering cannot discharge a book obligation. Keep already qualified models separate for [a requested new rendering](63-LLD-SBX-A01-001030-Form-handover.md#lld-sbx-a01-001030r01).

### LLD-SBX-A01-001020#V01

Request April, May and June for bank 7. April and June are complete. A valid May with only bank 8 gives three processed issues and two model dates. An unavailable May gives two processed issues and the same two dates. A deliberate request for April and June alone gives two of two. Only the first and third meet full publication coverage.

### LLD-SBX-A01-001020#V02

Restore May with a model for bank 7 and a required blank. The third model date appears. Full numerical coverage fails until all required positions qualify, including any genuine zero. Damage invalidating the form instead defeats even a partial book. On 802 remove 6.2.1 while leaving every root. The overview amounts can agree while the full reference still exposes the gap.
