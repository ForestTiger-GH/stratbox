# LLD-SBX-A01-001040 · Survey positions and debt exclusions

**A blank regional debt cell can become a required gap when only the contract count changes.** This proposed [housing project survey decision](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#1-issue-and-territory) recovers the [dated meaning and support of each field](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/09-Reading-housing-project-finance-surveys.md) before any comparison or publication.

[Direct dependencies](66-Survey-positions-dependencies.md#lld-sbx-a01-001040) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m03) · [R02](#lld-sbx-a01-001040r02). Determines applicable native survey positions on the selected day.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001040r01). Supplies the identified issue and cutoff evidence.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R01](#lld-sbx-a01-001040r01). Supplies the actual table and observed heading extent.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001040r03). Verifies time basis and scale for the intended comparison.

## Contents

1. Establish the issue, table and coordinates.
2. Select the applicable position.
3. Check interval and unit evidence.
4. Decide the narrow exclusion and its reach.

## 1. Locate the native evidence

### LLD-SBX-A01-001040#I01

**FIXED.** The banking survey interpreter establishes the actual housing development lending and related escrow population. Household settlement balances and form 101 account 408 remain separate. Equal amounts and an identical display unit do not establish equal populations.

### LLD-SBX-A01-001040#R01

**BOUNDED_OPEN.** Use an eligible dated index entry, supplied issue or retained source. Record issuer, actual occurrence, survey date, publication form and version, entrance, observation time, inspection limits, information cutoff and [selection among competing issues](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04). Require one supported table. Reconcile dates in the designation, document, headings and layout. Conflicting dates defeat identification before a monetary check.

For HTML and XLSX recover each physical row, heading path, merged extent, actual column and notes including parentheses. Match widths and each intersection to the expected meaning. Resolve the [territorial role](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) as national, federal district or ordinary region at this date. Preserve native order, identities and perimeter. Distinguish repeated text in different roles. A duplicate for one position or an unexplained heading requires review of its reach. Retain unaffected fields only with independent support.

## 2. Establish applicability

### LLD-SBX-A01-001040#R02

Generate survey dates from January 2020 through December 2026 on the first day except **3 February and 2 March 2020**. Keep those two actual days within their own survey months. Require renewed qualification beyond 1 December 2026. For each measure intersect the inclusive survey month window and applicable row roles before checking actual field evidence.

| Position | Native measure | First month | Last month | Roles |
| --- | --- | --- | --- | --- |
| 1 | Active loan contracts, count | 2020-11 | 2026-12 | All |
| 2 | Amount of active loan contracts | 2020-11 | 2026-12 | All |
| 3 | Outstanding debt | 2024-11 | 2026-12 | All |
| 4 | All open escrow accounts | 2020-12 | 2026-07 | All |
| 5 | Open accounts with a balance | 2026-02 | 2026-12 | All |
| 6 | Funds on open accounts | 2020-12 | 2026-12 | All |
| 7 | Weighted loan rate | 2023-02 | 2026-12 | District and national |
| 8 | Simple average loan rate | 2020-04 | 2023-01 | District |
| 9 | Released accounts | 2020-01 | 2026-12 | All |
| 10 | Amount transferred from released accounts | 2020-01 | 2026-12 | All |

Keep historical contract figures before November 2020 separate. In November distinguish contracts concluded from contracts active. Before December 2020 account figures can include released accounts or already transferred funds. Preserve them with their earlier definitions outside positions 4 and 6.

### LLD-SBX-A01-001040#R03

For 9 and 10 through July 2026 retain the documented accumulations with unknown starts. From 1 August 2026 require an explicit current monthly heading for **each** field independently. Match the complete preceding month including both ends. Preserve a period conflict, unknown qualifier or missing evidence on its actual column. A prospective change, year-to-date measure or quarterly observation cannot serve that interval.

Use individual whole counts, millions of rubles for amounts and percent for rates. Require finite values and preserve native resolution, status, unit, cell and formatting evidence. Convert a numeric proportion 0.04675 under verified percent formatting once to 4.675 percent. Keep a literal 4.675 in percent units unchanged. A percent format on a contract amount conflicts with the monetary unit. Establish the actual rate method separately from its displayed value.

## 3. Decide the numerical requirement

### LLD-SBX-A01-001040#R04

First test applicability. Exclude an applicable position 3 from numerical coverage only if all of these conditions hold together.

1. The row is an ordinary region. The physical row and debt column both exist.
2. The actual debt cell is blank or established as withheld.
3. Position 1 on that row and occurrence supplies a verified integer from zero through nine.

Preserve the exclusion and its evidence within rights. It supplies no estimate. An absent row or column, dash, unresolved token, unknown count, negative count, 9.5 or 10 fails this exception. A verified debt of zero remains a reported number.

Retain separate findings for absent, blank, withheld, unreadable, wrong period, inapplicable and confirmed zero. Bound expanded heading spans, positions, evidence, work and output. A stopped inspection leaves unverified cells open. Reassess [affected uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) after changed placement, role, rule or count. An extract without original formatting cannot settle a later dispute about that format.

### LLD-SBX-A01-001040#V01

An October designation conflicts with the survey day in the body. Reject that identification. Restore the date but shift one amount under the next merged heading while preserving the number of columns. A width-only check passes. The displaced coordinate fails R01.

### LLD-SBX-A01-001040#V02

The active count changes from nine to ten while the same debt cell remains blank. The earlier reading can retain the exclusion. The new one owes a number. Replacing the whole column by an omission instead defeats the exception at both counts.
