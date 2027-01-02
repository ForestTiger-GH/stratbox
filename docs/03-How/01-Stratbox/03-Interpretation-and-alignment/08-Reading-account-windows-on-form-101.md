# Reading account windows on form 101

**Identify the bank's own reporting interval before using an opening balance or turnover.** A verified closing stock can survive a missing interval.

**Target Stratbox procedure.** For B1 amount fields and N1 reporting evidence under the reference reading of form 101. Check the actual layout and disclosure conditions on every issue.

## Contents

1. Locate the exact account.
2. Select a channel and unit.
3. Derive the reporting window.
4. Apply the disclosure limits.
5. Qualify a closing formula term.

## 1. Which account position?

**A1 · Match the full coordinate.** For [AB-01](../../../02-What/01-Stratbox/02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md#1-account-identity) use the [selected bank](../01-Discovery-and-preparation/23-Selecting-reporting-forms-banks-and-groups.md) REGN and occurrence, reporting date, chapter PLAN, account NUM_SC, side A_P, movement and denomination. Reconcile any date in the records with the requested report. A contradictory date blocks the affected use. Preserve punctuation and meaningful zeros. Treat 45.2 as an identifier. Require a supported correspondence across versions.

Recognize Latin A and its reviewed Cyrillic counterpart for the balance-sheet chapter while preserving the original spelling. Keep other chapters separate. Distinguish asset side 1 and liability side 2. A missing chapter or side leaves a model variable unresolved. Two rows for one required variable conflict even if the amounts agree.

## 2. Which channel?

**A2 · Match movement and denomination together.** Under [AB-02](../../../02-What/01-Stratbox/02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md#2-amounts-and-time) use the following B1 positions. Confirm the money unit of thousands of rubles. Older depositary-plan quantities in pieces cannot supply monetary terms.

| Movement | Total | Rubles | Foreign and precious metals | Time |
| --- | --- | --- | --- | --- |
| Opening | VITG | VR | VV | Stock on first day of window |
| Debit | OITGA | ORA | OVA | Turnover in window |
| Credit | OITGP | ORP | OVP | Turnover in window |
| Closing | IITG | IR | IV | Stock on report date |

Keep the independently reported total. Require separate grounds for a reconciliation. Turnover alone cannot establish loan disbursements.

## 3. Whose window is it?

**A3 · Find the register evidence.** For [AB-03](../../../02-What/01-Stratbox/02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md#2-amounts-and-time) match N1 to the same bank and occurrence. Preserve the actual period field. For PRIZ_P accept the reviewed Cyrillic spelling of the final letter when unambiguous. For a first-day report end the interval on the preceding day. Count the specified complete months back from that report day to obtain the opening day.

| Report day | Flag | Months | Opening | Last turnover day |
| --- | --- | --- | --- | --- |
| 1 April 2020 | 1 | 1 | 1 March 2020 | 31 March 2020 |
| 1 April 2020 | 2 | 3 | 1 January 2020 | 31 March 2020 |
| 1 April 2020 | 3 | 6 | 1 October 2019 | 31 March 2020 |

Under [AB-04](../../../02-What/01-Stratbox/02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md#2-amounts-and-time) a supported explicit interval can supply the missing evidence if it meets the same length and endpoint tests. Require all applicable assertions to agree. A monthly-looking name cannot settle the issue. Distinguish absent, invalid and conflicting windows. Withhold affected openings and turnover. Preserve a qualified close only when the conflict leaves the wider identity intact.

## 4. Which fields may be used?

**A4 · Apply the effective restriction.** Under [AB-05](../../../02-What/01-Stratbox/02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md#3-disclosure) apply the earlier supported layout's closing-only rule when PRIZ equals 2. Other eligible earlier entries allow the supported channels. From 1 January 2024 limit the reference reading to opening and closing totals with the opening still dependent on its window. Preserve stronger restrictions. Check a later layout independently.

For [AB-06](../../../02-What/01-Stratbox/02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md#3-disclosure) separate a reported zero from a missing field, blank, deliberate withholding and an unresolved reading. A coded zero in an undisclosed turnover or denomination column establishes no amount. Protect supporting records and diagnostic messages. Do not recover restricted values indirectly through differences or other channels.

## 5. Which amount enters the model?

**A5 · Reopen the chosen row.** For [AB-07](../../../02-What/01-Stratbox/02-Publisher-coverage/09-Account-chapters-and-reporting-windows.md#4-closing-balance) require the eligible monetary chapter A closing total IITG on the specified side and date. Require the same evidence from a [reconstructed conversion](../02-Collection-and-decoding/10-Converting-and-reopening-DBF-issues.md). A usable close can enter the [statement calculation](../04-Integration-and-calculation/15-Evaluating-bank-statement-formulas.md) independently of an unsupported opening.

For one bank and date account 45.2 shows 65 on chapter A side 1, 8 in another chapter and 4 on the other side of A. The required term is 65 thousand rubles. Swapping the first two values leaves the undifferentiated sum 77 and changes the correct term to 8. If the required field is blank, neither neighbour can fill it.

**FIXED.** The account, side, time basis, disclosure and channel determine eligibility together.

**BOUNDED_OPEN.** Use register evidence or a separately supported interval. Change the flag for one bank only, then restrict the opening and check the independent closing result.
