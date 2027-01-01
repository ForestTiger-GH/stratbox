# Account chapters and reporting windows in form 101

On 1 April two banks may report the same closing balance and cover different periods of turnover. A closing amount can still be usable when the opening date and movements cannot be established.

**Target definition AB-1.** This proposed Stratbox reading covers the B1 balance fields and accompanying N1 reporting evidence for Bank of Russia form 101. It defines the conservative disclosure treatment for the reference layouts below. A changed layout or new release needs its own qualification under [BF-07](08-Reporting-forms-and-registered-subjects.md).

## Contents

1. Place an account in its chapter and side.
2. Identify each amount and the bank's reporting window.
3. Apply the disclosure limits to the actual position.
4. Decide which observation can enter a balance formula.

## 1. Account identity

**AB-01 · Coordinate.** At a selected occurrence identify the reporting bank by its registration REGN, the reporting date, chapter PLAN, account NUM_SC, account side A_P, movement and denomination. Preserve actual spellings and any date stated in the records. A contradictory reporting date blocks the affected interpretation. Reconcile accounts across versions only with a supported correspondence. A code such as 45.2 is an account identifier. Preserve punctuation and meaningful zeros.

Keep the balance-sheet chapter A distinct from every other chapter, including any chapter with the same account number. Recognize Latin A and its reviewed Cyrillic counterpart for this chapter while retaining the source. Keep asset side 1 and liability side 2 separate. A missing chapter or side cannot identify a model variable. Two observations offered for one required variable leave a conflict, including when their values agree.

## 2. Amounts and time

**AB-02 · Amount matrix.** The analyst can distinguish these twelve source channels. The monetary values are in thousands of rubles. The third amount column includes precious metals. Older depositary-plan quantities expressed in pieces retain their unit and cannot contribute money to a balance formula.

| Movement | Total | Rubles | Foreign and metals | Time |
| --- | --- | --- | --- | --- |
| Opening | VITG | VR | VV | Stock on the first day of the reporting window |
| Debit | OITGA | ORA | OVA | Turnover throughout the window |
| Credit | OITGP | ORP | OVP | Turnover throughout the window |
| Closing | IITG | IR | IV | Stock on the reporting date |

An independently stated total keeps its source status. Demand separate support for any reconciliation. A debit or credit flow alone cannot establish loans disbursed.

**AB-03 · Evidence for the window.** Require the period belonging to this bank and this occurrence. The N1 register is supporting evidence for frequency. Match by registration and preserve the applicable period field. For the reference flag PRIZ_P, 1 means one month, 2 means three months and 3 means six months. Recognize the reviewed Cyrillic spelling of the final letter when unambiguous. A filename that looks monthly cannot determine this choice. The interval ends on the day before the first-day reporting date and starts on the first day of the earliest included month.

| Reporting date | Flag | Opening date | Last day of turnover |
| --- | --- | --- | --- |
| 1 April 2020 | 1 | 1 March 2020 | 31 March 2020 |
| 1 April 2020 | 2 | 1 January 2020 | 31 March 2020 |
| 1 April 2020 | 3 | 1 October 2019 | 31 March 2020 |

**AB-04 · Incomplete evidence.** An explicitly supported interval can supply the window when the register cannot. Require the same complete one, three or six months and exact end. Multiple assertions must agree. Distinguish an absent window from an invalid or conflicting one. Without a supported window withhold the opening and turnover interpretation, identify the affected positions and preserve any independently qualified closing stock. A conflict affecting the identity of the entire issue calls that wider use into question.

## 3. Disclosure

**AB-05 · Scope by edition.** Establish the applicable disclosure rule before using any token. In the earlier supported layout, category PRIZ equal to 2 limits the reading to closing channels. For other eligible entries the earlier layout permits the channels actually supported by the evidence. For the reference treatment from 1 January 2024 limit interpretation to opening and closing totals. Require the opening window even there. Keep stronger restrictions in force. This choice limits what Stratbox may claim and does not certify the publisher's future policy.

**AB-06 · A zero under a restriction.** A coded zero in a non-disclosed turnover or currency field cannot be used as evidence of a zero amount. Distinguish a reported zero, a missing field, a blank, deliberate withholding and an unresolved reading. Do not recover restricted values indirectly from balances or other denominations. Keep supporting and diagnostic material subject to the same access restrictions.

## 4. Closing balance

**AB-07 · Model eligibility.** Only a supported chapter A monetary closing total on the required side can supply a [form 101 term under BM-02](../01-Statistical-objects/06-Bank-statement-formulas.md). Require the correct reported date and exact source evidence. A row can qualify for the closing reading and lack a usable opening. An unqualified turnover figure cannot substitute for either stock.

For one bank and date, account 45.2 in chapter A on side 1 has 65. Another chapter shows 8 and the other side in chapter A shows 4. The eligible term is 65 thousand rubles. Ignoring both distinctions produces 77. Exchanging 65 and 8 preserves that 77 and changes the correct answer to 8. If the required field is blank, the other two observations supply no replacement. A [retained physical conversion under DP-07](../04-Data-identity-and-reuse/07-DBF-evidence-and-transfer.md) needs the same checks as newly received material.
