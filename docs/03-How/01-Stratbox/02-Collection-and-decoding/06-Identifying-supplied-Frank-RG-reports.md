# Identifying supplied Frank RG reports

**Inventory the offered material before asking which figures it proves.** A May issue can contain a March balance. A report called Q2 can contain a flow beginning in January.

**Target Stratbox procedure.** For a workbook supplied directly, the contents of a specified local directory or a retained holding. This procedure grants access to no further source.

## Contents

1. Set the limits of the inventory.
2. Select a family and monetary role.
3. Examine the name and issue evidence.
4. Reconcile attribution and return the assessment.

## 1. Which material is in scope?

**A1 · Record the offer.** Under [DR-01](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#1-what-the-supplier-provided) fix supplier, caller, location or exact occurrence, families, purpose, permitted uses and observation window. For an ordinary directory examine its direct files only. A child collection, supplier search, redistribution and changes to an original each require their own scope and authority. The assessment can stop before import.

For [DR-02](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#1-what-the-supplier-provided) account for each permitted occurrence, including repeats, unrecognized names, exclusions, failed inspections and unresolved claims. Report any cut in count, size, access or time. Zero candidates after a complete inspection supports an empty selection within that scope. A denied child outside the scope has no bearing on it. A denied entry inside it can defeat the same conclusion. Avoid revealing a restricted entry.

## 2. What is the analyst looking for?

**A2 · Match the first axis and the quantity.** Use the [DR-03](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#2-fourteen-readings) report codes. Start each name below with the collection prefix and a dot. Test ruble amounts at the evidenced scale. For a flow look for both interval boundaries. For a balance look for the observation day.

| Prefix | First axis | Flow suffix and meaning | Stock suffix and meaning |
| --- | --- | --- | --- |
| `frg.express` | Bank | `issuance` loans, `issuance_cards` cards, `issuance_weekly` weekly issuance | `passives` liabilities, `portfolios` loan portfolio |
| `frg.rbm` | Bank | `volumes_q` loan issuance, `volumes_cards_q` card issuance | `portfolios_q` loan portfolio |
| `frg.regional` | Region | `issuance` loans, `issuance_cards` cards, `issuance_mortgage` mortgages | `portfolios` loans, `portfolios_mortgage` mortgages |
| `frg.special` | Bank | `mortgage_refinancing` refinanced mortgages | None here |

Under [DR-04](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#2-fourteen-readings) expand a broad request such as cards into its competing subjects, products, perimeters and quantities. A count of 200 cards, a limit of 200 thousand rubles and issuance of 200 thousand rubles have separate meanings. Keep any supported additional measure under its own name. Require the actual table to establish extra dimensions and totals.

## 3. Is the label usable?

**A3 · Read the native issue.** For [DR-05](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#3-issue-labels) check one valid day for a dated report. For weekly Express require the year, month and a supplier week from one through six. April week six precedes May week one of the same year. Neither gives the actual daily span. Treat Q in Retail Banking Market as a naming clue. Resolve its period in the table.

Under [DR-06](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#3-issue-labels) retain the observed name and identify each allowed spelling, case and separator change. Compare the supplier wording and a standardized issue plus family name independently. Keep XLSX, XLSM, XLS and XLSB candidates separate pending [file qualification](../01-Discovery-and-preparation/21-Choosing-a-file-operation.md). Check the regional naming convention against the issue day beginning 1 April 2026 inclusive. Retain a 31 March issue outside that convention. A March observation in a supported May issue passes this date test.

If the title combines Retail Banking Market volumes and portfolios with Q2, retain both candidates. A first match or preferred spelling cannot establish which economic question the supplier meant.

## 4. Can the caller use this occurrence?

**A4 · Reconcile the independent evidence.** For [DR-07](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#4-evidence-for-a-given-entrance) check supplier, family, issue, specific material and the conditions of this entrance. An exact original with a nonstandard name can support an expressly attributed reading on independent evidence. State that evidence and the failed name test. With unresolved competing evidence hold the attribution. For retained or decoded material require a trace to the original and the applicable controls.

Under [DR-08](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#4-evidence-for-a-given-entrance) return separate findings for name, available bytes, structure, [workbook interpretation](07-Reading-a-Frank-RG-workbook.md) and numerical coverage. Preserve a permitted exact transfer where only reading fails. Keep the prior accepted result in place until the [choice between deliveries](../01-Discovery-and-preparation/22-Choosing-between-Frank-RG-deliveries.md) is established.

**FIXED.** The inventory concerns supplied material only. A family match identifies a question for the actual workbook.

**BOUNDED_OPEN.** Use direct attribution or recognized naming within the accepted entrance. Challenge both with a nonstandard name, conflicting titles and a correct family containing the wrong quantity.
