# Frank RG supplied reports

A file called “Q2” may give a balance at 30 June, an amount for three months or a total since January. An analyst can identify a candidate report from the delivery before knowing which question its figures answer.

**Target definition DR-1.** These proposed Stratbox obligations specialize [PC-04](01-Publishers-and-source-capabilities.md) for Frank RG. They cover local, directly supplied and previously retained reports. The catalogue below defines the intended questions. Qualification of an actual edition is a separate judgment.

## Contents

1. What the supplier provided — scope, access and inventory.
2. Fourteen readings — family, subject and type of amount.
3. Issue labels — dates, weeks and competing titles.
4. Evidence for a given entrance — where the name stops helping.

## 1. What the supplier provided

**DR-01 · Bounded supply.** A caller can offer a specific workbook, choose a bounded local inventory or identify previously retained material. State who supplied what, the permitted source and purpose, the covered locations and the applicable observation window within the reader's rights. An ordinary directory request covers files directly in that directory. A child collection requires separate scope. No supplier website search, broader market census, redistribution or change to the original follows from this offer.

**DR-02 · Inventory result.** For the requested families account for the identified candidates, repeated occurrences, exclusions, failed inspections and unresolved names. Distinguish an accessible empty selection from an incomplete listing and an unrecognized file from an absent report. Expose a count, size, access or time limit that cuts off the inspection. A visible prefix cannot settle a claim about the full delivery. The caller can ask for this assessment without importing, renaming or publishing anything.

## 2. Fourteen readings

**DR-03 · Report family.** The analyst can request each row independently. The code names the continuing report. The initial monetary reading uses rubles with the evidenced scale. A stock is a balance on a day. A flow covers a stated interval. A bank or region is the leading subject for this reading. Further dimensions and total rows depend on the actual table.

| Report code | Collection and amount | Subject | Kind |
| --- | --- | --- | --- |
| `frg.express.issuance` | Express loan issuance | Bank | Flow |
| `frg.express.issuance_cards` | Express card issuance amount | Bank | Flow |
| `frg.express.issuance_weekly` | Express weekly issuance | Bank | Flow |
| `frg.express.passives` | Express liabilities | Bank | Stock |
| `frg.express.portfolios` | Express loan portfolio | Bank | Stock |
| `frg.rbm.volumes_q` | Retail Banking Market issuance, Q | Bank | Flow |
| `frg.rbm.volumes_cards_q` | Retail Banking Market card issuance amount, Q | Bank | Flow |
| `frg.rbm.portfolios_q` | Retail Banking Market loan portfolio, Q | Bank | Stock |
| `frg.regional.issuance` | Regional loan issuance | Region | Flow |
| `frg.regional.issuance_cards` | Regional card issuance amount | Region | Flow |
| `frg.regional.issuance_mortgage` | Regional mortgage issuance | Region | Flow |
| `frg.regional.portfolios` | Regional loan portfolio | Region | Stock |
| `frg.regional.portfolios_mortgage` | Regional mortgage portfolio | Region | Stock |
| `frg.special.mortgage_refinancing` | Special mortgage refinancing | Bank | Flow |

**DR-04 · Distinct roles.** A broad label such as loans can retrieve several candidates. Keep the specific series, bank or territory, product, coverage and measure behind each suggestion under [FS-03](../04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md). Cards counted in pieces, card limits and card issuance amounts require different definitions. A correctly identified report with a count alone cannot satisfy the money request. Another measure supported by an explicit reading must retain its own identity.

## 3. Issue labels

**DR-05 · Native issue.** For a dated candidate require one unambiguous valid issue day. For weekly Express require the year, month and supplier's week number from one through six. Do not rank week four of April above week one of May on the number alone. A label such as May week three supplies neither the exact days of the flow nor evidence that all weeks together cover the calendar month. Q identifies a report convention. Determine the [actual period under FA-02 and FA-03](../01-Statistical-objects/18-Retail-banking-amounts-and-comparisons.md) from the contents.

**DR-06 · Name evidence.** Support the supplier's family wording and a standardized name combining issue and unambiguous family designation. Show what matched after permitted spelling, separator and case changes. Preserve the observed name. Recognize XLSX, XLSM, XLS and XLSB candidates separately from evidence of actual format and supported reading. Use 1 April 2026 inclusive as the start of this regional naming convention. An earlier name stays visible as outside that convention. A March observation in a supported May report can still qualify.

A title containing both “Retail Banking Market volumes” and “portfolios” with Q2 admits competing interpretations. A preference for the first phrase cannot resolve the economic role. A spelling match, a priority rule and a quarter marker can all agree while the content belongs to a different series.

## 4. Evidence for a given entrance

**DR-07 · Attribution.** An identified delivery requires defensible agreement of supplier, family, issue, material and applicable entrance. A caller with independent evidence can submit an exact original with a nonstandard name for an expressly attributed reading. Identify that basis and the scope of any discrepancy. It does not repair a failed filename recognition claim. Unresolved conflicting evidence bars the disputed attribution. A retained or decoded input must still establish its connection to the stated material under [SQ-01 through SQ-03](04-Qualifying-a-source-table.md).

**DR-08 · Limits of recognition.** Report separately the outcome for naming, byte availability, structural readability, [qualification of the workbook](25-Reading-a-delivered-workbook.md) and numerical coverage. An unsupported reading can leave an [authorized transfer](../05-Product-and-release-obligations/08-Report-archives-and-receipts.md) possible. A newly recognized name cannot displace an accepted result on its own. For a second version follow [competing report deliveries](../04-Data-identity-and-reuse/12-Competing-report-deliveries.md).
