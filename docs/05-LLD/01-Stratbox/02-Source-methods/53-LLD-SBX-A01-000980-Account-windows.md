# LLD-SBX-A01-000980 · Form 101 accounts and reporting windows

**A closing balance can be eligible even when the opening date is unknown.** This proposed [form 101 account decision](../../../02-What/01-Stratbox/02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md#1-account-identity) resolves the bank's own [reporting window and disclosed channel](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/08-Reading-account-windows-on-form-101.md). Keep frequency evidence separate from permission to read an amount.

[Direct dependencies](54-Account-windows-dependencies.md#lld-sbx-a01-000980) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R03](#lld-sbx-a01-000980r03). Resolves the period and disclosure conditions for each account channel.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-000980r01). Binds the chapter, bank, account and side to the real observation.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R03](#lld-sbx-a01-000980r03). Establishes the N1 register occurrence and decoded period evidence.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-000980r04). Controls combined application exposure of limited fields.

## Contents

1. Bind the account and channel.
2. Recover the opening and turnover period.
3. Enforce disclosure on each use.
4. Select a statement term.

## 1. Identify the position

### LLD-SBX-A01-000980#I01

**FIXED.** The reporting interpreter owns the match of an active B1 amount with its bank and, where needed, the relevant N1 period evidence. The unit, source coordinate, reporting interval and permission must all support the requested use. An account identifier is text.

### LLD-SBX-A01-000980#R01

Resolve a [verified active position](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r03) on the selected form 101 occurrence and revision. Require bank `REGN`, reporting day, chapter `PLAN`, account `NUM_SC`, side `A_P`, movement and denomination. Reconcile any date in the records with the issue. Preserve punctuation and meaningful zeros including `45.0`. Require a supported correspondence before using a different account-plan version.

Map Latin A and its reviewed Cyrillic counterpart to the balance-sheet chapter under the applicable layout. Keep the original token. Retain every other chapter separately. Distinguish side 1 assets from side 2 liabilities. Treat missing chapter or side as an unresolved model identity. Two rows for the same required variable are a conflict even when their amounts agree.

### LLD-SBX-A01-000980#R02

Match the requested movement and denomination to exactly one B1 field in this matrix. Establish a monetary unit of thousands of rubles. Older depositary-plan observations in pieces cannot supply a money term.

| Movement | Total | Rubles | Foreign and precious metals | Time |
| --- | --- | --- | --- | --- |
| Opening | VITG | VR | VV | Stock on first day of window |
| Debit | OITGA | ORA | OVA | Turnover over the window |
| Credit | OITGP | ORP | OVP | Turnover over the window |
| Closing | IITG | IR | IV | Stock on reporting day |

Keep the independent total. A component reconciliation requires its own compatible observations. Neither turnover channel alone identifies loan disbursements.

## 2. Establish the bank's time basis

### LLD-SBX-A01-000980#R03

**BOUNDED_OPEN.** Use the matched N1 register entry for the same bank and occurrence or a separately established explicit interval. Preserve the observed period field `PRIZ_P`. Recognize a reviewed Cyrillic equivalent of the final letter only on an unambiguous layout. The flags 1, 2 and 3 mean one, three and six complete months respectively.

For a first-day report D with year y and month m, let k be the applicable number of months. Set j = 12y + m − 1 − k. The opening is day one of year floor(j/12) and month 1 + (j modulo 12). Turnover includes the opening day through the calendar predecessor of D. Require the exact endpoints of an explicit interval to match one allowed window. A frequency inferred from the file name is insufficient.

All applicable assertions must agree. Distinguish absent, invalid and conflicting evidence. An independent interval can supply missing evidence. It cannot erase a contradictory applicable flag. Hold affected openings and turnover when the window fails. Retain the close only if the issue and its identity remain qualified.

## 3. Admit a reading

### LLD-SBX-A01-000980#R04

Apply the effective disclosure limits **before interpreting values**. In the supported earlier layout the category `PRIZ` equal to 2 limits interpretation to closing channels. This field is distinct from the period flag. For other eligible earlier entries allow the supported channels. From 1 January 2024 under the reference treatment restrict use to opening and closing totals with the opening still dependent on R03. Check actual layout applicability and intersect with stronger restrictions.

A coded zero outside the permitted channels supplies no amount. Separate verified zero, missing field, blank, deliberate withholding and unreadable content. Protect the same information in supporting rows, combinations, differences and diagnostics. Require a combined application disclosure decision. Hold an inference that would recover a protected field.

### LLD-SBX-A01-000980#R05

For a statement term select exactly the chapter A money amount in `IITG` at the required side and date. Require the same controls on [reconstructed records](51-LLD-SBX-A01-000970-Form-replay.md#lld-sbx-a01-000970r04). Bound issue size, account keys, candidate multiplicity, inspected fields and evidence. With an index on the complete key visit each candidate once and inspect the applicable register evidence. A stopped scan cannot establish uniqueness. A changed window reopens dependent positions. A changed bank identity reopens every affected channel.

### LLD-SBX-A01-000980#V01

For 1 April 2020 flags 1, 2 and 3 open on 1 March 2020, 1 January 2020 and 1 October 2019. All windows end on 31 March. Change only the second bank's flag. The other banks retain their own windows. Under the later totals-only treatment a supported period still cannot release debit turnover.

### LLD-SBX-A01-000980#V02

The eligible side 1 balance at `45.2` is 65 thousand rubles. Another chapter reports 8 and side 2 reports 4. Exchange the first two. The undifferentiated sum stays 77. The eligible term changes to 8. An empty required field leaves no substitute.
