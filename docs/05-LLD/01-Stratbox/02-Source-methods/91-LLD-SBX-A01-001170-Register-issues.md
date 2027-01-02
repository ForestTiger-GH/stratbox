# LLD-SBX-A01-001170 · Native register issues and discovery

**One monthly label selects two different statistical dates.** This proposed [register request](../../../02-What/01-Stratbox/02-Publisher-coverage/12-Federal-Tax-Service-publications.md#1-select-the-issue-behind-a-month) resolves a period to [eligible publication material](../../../03-How/01-Stratbox/02-Collection-and-decoding/11-Finding-dated-FNS-register-material.md) for legal entities, small and medium enterprises or both. It addresses statistical counts only.

[Direct dependencies](92-Register-issues-dependencies.md#lld-sbx-a01-001170) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000070#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m01) · [R01](#lld-sbx-a01-001170r01). Translates the requested time role into the native legal and register dates.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001170r01). Applies the eligible issue and observer cutoff separately to the two publications.
- Contributes [ARC-SBX-A01-000040#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m01) · [R02](#lld-sbx-a01-001170r02). Resolves the issuer item, attachment role and actual occurrence.
- Contributes [ARC-SBX-A01-000040#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m03) · [R04](#lld-sbx-a01-001170r04). Retains the extent and gaps of the observed feed.
- Contributes [ARC-SBX-A01-000170#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m01) · [R04](#lld-sbx-a01-001170r04). Enforces bounds on visits and material consumption.

## Contents

1. Bind the calendar.
2. Select a dated form item.
3. Identify the register option.
4. Qualify a negative search.

## 1. Bind the calendar

### LLD-SBX-A01-001170#I01

**FIXED.** The register interpreter owns the native issue sought. The catalogue establishes the eligible publication evidence at the participant's cutoff. A navigation result can locate a candidate but cannot certify its values, release time or retention.

### LLD-SBX-A01-001170#R01

Freeze the requested family, time role, area, subject, asset, purpose, observation cutoff, permitted routes and acquisition and retention grants. Require exactly one meaning for the date or consistent meanings established by the caller. A native order preserves the date. For a boundary require day one, with close on the preceding calendar day. For a month derive its actual last day and the following first. Reject an asserted closing day inconsistent with the calendar. Do month arithmetic before choosing either issue.

| Role | Forward selection | Inverse for a regular display |
| --- | --- | --- |
| Legal, `fns.1yur` | First following the close, from 1 January 2012 | Calendar predecessor of the first |
| SME, `fns.sme` | Tenth of the closing month from September 2016 | Last day of that same month |

Confirm the inverse on each regular assignment. Keep 1 August 2016 as an exceptional SME native date with no regular close. Reject an invented August tenth. The first regular joint boundary is 1 October 2016. The last boundary with the reference legal layouts is 1 December 2026. A later legal calendar position is discoverable in principle but needs a new binding before interpretation. Preserve the [actual availability](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) separately for each issue. A missing issue in custody leaves its calendar slot intact.

## 2. Identify the legal form

### LLD-SBX-A01-001170#R02

Use the [allowed entrance](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r02) to the forms index. For a requested first include the card year of the issue and, for January, also the preceding year. Resolve eligible cards to individual items. Require the actual form identity, unambiguous printed reporting day, permitted origin, main publication role and supported attachment. Retain the index, card, item, date and attachment evidence independently. A posting date or a year in a name is insufficient.

Group references only by verified identity at this source, issue and role. Keep each occurrence. For a given issue accept a single supported choice or a separate [qualified decision among candidates](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04). Until resolved, keep competing bodies and any discrepancy with the internal workbook date. Traversal order cannot choose a winner.

## 3. Identify the register option

### LLD-SBX-A01-001170#R03

For SME statistics read the enabled options of the intended `statDate` selector. Require a unique interpretation of the requested native date. Ignore an option in an unrelated selector or a disabled option. Bind the request to that actual option, day, authorized statistics address, read-only action and permitted response. Two days at one address are separate observations. Retain the selected date on the request and compare the admitted body with it on **every** row before accepting a single snapshot. With only saved material state which of these steps the evidence covers.

## 4. Establish the search extent

### LLD-SBX-A01-001170#R04

**BOUNDED_OPEN.** Check one issue, a declared finite set or a bounded feed history. Before each visit verify the effective origin, observation scope, allowed operations, request count, response and expansion bytes, elapsed time and remaining authority. Associate the [actual observation](../01-Issue-and-revision-selection/05-LLD-SBX-A01-000080-Observation-windows.md#lld-sbx-a01-000080r02) and incomplete pages with the candidate population. Reassess accepted recognition rules after an origin or layout change.

For a positive bounded result require the requested identities and evidence that no remaining visit can change the choice. For a negative result require exclusion of every possible match within the claimed scope. For an empty request report no requested items and only the feed evidence actually inspected. A cap, failed visit or unexamined relevant card leaves coverage open. A pending unrelated year limits the history alone. Resume against the same sources and observation basis or start another dated search.

### LLD-SBX-A01-001170#V01

February 2024 closes on the 29th. Its issues are 10 February and 1 March. Reject a close on the 28th. A December 2026 order seeks 10 December and 1 January 2027. The latter has a calendar position and no reviewed field mapping here.

### LLD-SBX-A01-001170#V02

The 2020 card lists 1 January 2020. A pending 2019 card might identify another eligible attachment for that day. Resolve the earlier card to the same attachment and preserve two references. Resolve it to a different candidate and reopen selection. A correct option in the wrong register selector cannot repair either outcome.
