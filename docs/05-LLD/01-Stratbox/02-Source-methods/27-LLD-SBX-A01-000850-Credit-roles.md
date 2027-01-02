# LLD-SBX-A01-000850 · Lending and funding publication roles

**A workbook with the expected number of sheets can still omit the requested quantity.** This proposed [Bank of Russia directory decision](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#1-publication-and-roles) establishes [which lending and funding roles](../../../03-How/01-Stratbox/02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md) a selection owes, including supporting reads that the caller did not ask to save.

[Direct dependencies](28-Credit-roles-dependencies.md#lld-sbx-a01-000850) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R01](#lld-sbx-a01-000850r01). Expands the applicable lending and funding publication roles.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000850r01). Supplies the approved historical or dated issue.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-000850r03). Verifies comparable terms across matrix positions.

## Contents

1. Expand the forty publications.
2. Match actual roles and corporate populations.
3. Check industry matrices and district grids.
4. Qualify counts and rate categories.

## 1. Derive the order

### LLD-SBX-A01-000850#I01

**FIXED.** The banking interpreter derives expected roles before inspecting workbook names. A role identifies a native table by subject, population and split. A role can require many fields or periods. Reading a control, returning a position, calculating a result and saving a copy are separate operations.

### LLD-SBX-A01-000850#R01

Freeze one role, a named set or the full applicable set within each selected publication. Require the exact issue date for C07, C08, C17 and C18. For the other 36 identify the actual rolling history. For both bind the [eligible release](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04), physical occurrence, revision, effective layout and availability cutoff. Keep an earlier issue identifiable through an in-place update.

A triple means reported total, ruble group and publisher's foreign group, including precious metals where specified. Keep that split even for a common ruble valuation. Expand D6 as two triples for outstanding and overdue debt. Expand I3 as one issued-amount triple, Q3 as one issued-count triple, B3 as one balance triple and M3 as three mixed tables by denomination. MR12 adds acquired claims and inclusive debt triples to D6. P1 is one mixed table. B1 is one ruble balance.

| Publication order | Expansion |
| --- | --- |
| C01–C12 | Six pairs, D6 then I3 in each |
| C13–C16 | D6, D6, D6, I3 |
| C17, C18 | Each tests total debt, total overdue and total issuance separately |
| C19, C20 | P1 each |
| H01–H04 | D6, I3, MR12, MR12 |
| H05–H11 | I3 twice, Q3 twice, M3 three times |
| F01–F09 | B3 except B1 at F07 |

This yields 77 fixed corporate roles, 54 household and 25 funding, plus six conditional district candidates. Add the required support for the requested use, such as a matching principal check for arrears. Preserve the requested subset separately from the work roster. A district candidate becomes applicable on evidence of the actual issue. Record an unsupported requested measure even if the remaining roles pass.

## 2. Establish the economic subject

### LLD-SBX-A01-000850#R02

Match each [actual coordinate](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03) to its heading chain, notes, period, population, fields and source checks. For each expected role require a single supported assignment. Track ambiguity, absence, unread parts, contradictions and control failures independently. Restrict defects to their [demonstrated reach](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r04). Do not select by sheet order. Retain the source amount and its own status if a required calculation fails.

For the first six corporate pairs in order distinguish regional corporate, regional small and medium enterprises (SMEs), regional entrepreneurs within SMEs, dated territorial industry matrices, source activity groups and OKVED2 activities. The corporate population includes legal entities and individual entrepreneurs. Establish the [geographic role](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) for borrower, qualifying branch or other attributed party. Resolve classifier edition and correspondence before comparing activities. In C13 preserve SME history by published category with parents and children separate. C14 and C15 cover SME and entrepreneur-within-SME debt by OKVED2. C16 needs the SME issuance heading and actual interval. A June end alone cannot qualify June issuance.

## 3. Establish matrix coverage

### LLD-SBX-A01-000850#R03

For each C07 or C08 role resolve the approved 96 geographic rows and 26 published activities by identity independently of order. Cross them for 2,496 expected positions. Preserve overlapping territorial presentations. Match both axes and every expected intersection including the source status of nonvalues. A calculated industry aggregate cannot replace a source column. A changed layout requires new qualification.

For C17 corporate and C18 SME establish population, issue, heading and the actual point or interval for each candidate. For each complete role cross Central, Northwestern, Southern, North Caucasian, Volga, Ural, Siberian and Far Eastern with sections A through M, P, R and other. Require all 128 distinct pairs and their controls.

**BOUNDED_OPEN.** Use a bounded indexed roster or ordered merge. For one role initialize every slot as unseen. On encounter distinguish first assignment, repeated evidence, competing assignment and unexpected identity. After traversal check gaps, controls and applicable exceptions. With indexed unique keys visit each expected and encountered position once after mapping. Bound mapping, inspected cells, evidence and elapsed work separately. A stopped traversal cannot certify complete coverage. Preserve qualified independent readings.

### LLD-SBX-A01-000850#R04

For C19 identify the unit for each field. Distinguish borrowers with debt at a point, recipients during an interval and loans made. For C20 require a dated monetary balance including acquired claims. Resolve the rate category under the actual parent. A fixed portfolio has no benchmark. A named benchmark requires support within variable-rate balances. Preserve money under a rate heading. Apply the [household](29-LLD-SBX-A01-000860-Portfolios-and-funding.md#lld-sbx-a01-000860r01) and [funding](29-LLD-SBX-A01-000860-Portfolios-and-funding.md#lld-sbx-a01-000860r03) tests to those populations.

### LLD-SBX-A01-000850#V01

Replace Volga P by another Central A. The 128 rows still fit the expected count. One required pair is absent and one appears twice. Moving the original Volga P row to the first position instead preserves the assignment.

### LLD-SBX-A01-000850#V02

Two June C16 readings share an end date. One covers June and one covers the first half. Neither sheet order nor the presence of all three denominations can select the monthly observation. A qualified first-half amount remains usable on its own interval.
