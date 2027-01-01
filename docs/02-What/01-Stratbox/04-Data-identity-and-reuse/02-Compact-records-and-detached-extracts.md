# Compact records and detached extracts

A statistical table should tell its reader what each value means without repeating the history of the import in every row. The same row can need more context when copied into another notebook. Stratbox must make that change of scope visible before the recipient relies on it.

**Target definition CR-1.** Compact useful tables, joint discovery of related tables and early harmonisation where practicable are required for Stratbox records. The following proposed conditions cover reading, checking, joining and extracting them. The examples describe target behavior without prescribing a universal filename.

## Contents

1. Distinguish two tables carrying one date.
2. Recover the meaning of an observation.
3. Put qualifications at their smallest useful scope.
4. Judge how much harmonisation a table supports.
5. Check a detached copy after filtering or sorting.

## 1. Two tables, one family

**CR-01 · Recognizable table.** A user must be able to find related tables together and distinguish their publisher, collection, designation, frequency, date convention, population, dimensions and level of detail. Identify the selected occurrence separately from the table definition. Avoid directory divisions that merely force the reader to rediscover related material. Where scale or access requires separation, preserve the permitted family lookup.

For Bank of Russia office counts a search by date can find both of these.

| Designation | Unit of observation | What the date tells the reader |
| --- | --- | --- |
| `OFFICES` | Institution within a territory in the daily series | Capture day for an observed collection. Identify supplied historical labels wherever the capture time is unproved. |
| `OFFICES-REG` | Published territory figure without the bank breakdown | Official monthly reference day. |

In an invented region two institutions show four and six sites. The monthly total is ten. A site may have opened as another closed, or the populations may differ. The reader can inspect both figures. A request for an official monthly figure requires that series. A request for a common population across dates also requires comparable membership. A territory and its enclosing aggregate cannot both count as disjoint parts.

## 2. What one observation says

**CR-02 · Identifiable assertion.** For a selected cell an authorized analyst can recover its source occurrence and coordinate, measure and definition, entity or population, territory, dimensions, actual period or instant, quantity kind, value state, unit, currency where applicable, scale and precision. Preserve any relevant sign convention, footnote, perimeter and dated rule. Make a missing qualification explicit. Distinguish a reported figure from a derived amount, an estimate and an author's forecast even when all four agree.

One native coordinate can be repeated or disputed. Keep meaningful multiplicity and the basis for resolving it. Two identical observations can represent two submissions of one assertion. Adding them requires evidence of disjoint contributions. Changing a displayed title cannot change the confirmed identity.

**CR-03 · Value state.** An observed zero is a value. A blank can mean no report, deliberate suppression, an inapplicable field or an unresolved reading. Keep the source distinction when known and record uncertainty when it is unknown. A missing expected row is another condition. Where a cell or its existence is protected, restrict any combination of results, gaps and diagnostics that would disclose it to an unauthorized reader. An unsupported conversion must leave the supported source reading intact within its access terms.

For a reported balance of `0` rounded to the nearest million the nominal amount is zero. Its precision still matters. For an unreadable balance the amount is unresolved. A formula, its cached display and its recomputed result may disagree. Identify which one supplied the assertion before using it.

## 3. Where the context belongs

**CR-04 · Economical representation.** Keep useful statistical content in the table. Leave run identifiers, import timings and administrative rows outside it. State stable qualifications once where a reader can reliably apply them. A checked filename may carry a unique table designation, date, unit or currency. Distinct columns may have their own units. A value that can vary within the table needs an unambiguous association with each affected row, group or cell. Repetition is justified when it preserves meaning through ordinary use.

Suppose a file named `2026-12-31_Balances_RUB_thousands.csv` is confirmed to contain closing balances at that date. Its definition identifies branches by text.

| Branch | Area | Balance |
| --- | --- | ---: |
| 0007 | North | 100 |
| 0008 | North | 120 |
| 0011 | South | 80 |

Branch 0007 has 100,000 RUB. The area appears twice because two rows need it. Preserve the leading zeros. A file with the same headings can use USD. When the two are combined the reader must still know which amounts have which currency. Sorting across both files can destroy the last usable block boundary. A list of the two filenames alone cannot repair it.

## 4. How far to harmonise

**CR-05 · Early harmonisation.** At records formation apply those supported transformations that are useful, justified by available evidence and consistent with a recognizable source table. Preserve native dates, units and value states or an exact way to recover them. Identify which properties have been established, for which use, and what remains open. A familiar column name cannot settle a new classification. A changed mapping requires reconsidering every affected qualification.

**CR-06 · Fitness for the next use.** A direct report may use a qualified subset with its own coverage and warnings. Resolve all distinctions needed by that report, including any required controls outside the visible subset. An unresolved territory can prevent a regional comparison while leaving a permitted quotation of the native entry possible. [Admission to an integrated edition under UE-01 through UE-03](03-Harmonised-Universe-editions.md) requires complete harmonisation of every admitted contribution. Neither route confers eligibility on the other.

A table with 438 million and another with 0.438 billion may agree after scaling. If one counts subsidiaries and the other excludes them, preserve both definitions. A demand for one comparable series remains unsettled until the populations are reconciled.

## 5. What follows the extract

**CR-07 · Detached meaning.** For a supported export, the recipient must be able to recover the selected scope, applicable context and parent relationship for the advertised use. Identify omissions, filtering, changed ordering and the rules that still apply. A sample containing only RUB does not prove that the original family has a fixed currency. If a necessary binding would be lost or cannot be disclosed, restrict the offered use or refuse it. A renamed file with no surviving unit cannot establish the amount.

**CR-08 · Evidence after rearrangement.** If the request includes verification against the source, preserve a checkable correspondence to the actual observations, relevant notes and applicable decisions. It can be held separately from the table. After a sort, associate each row with its own source evidence. If that can no longer be done, identify the lost verification capability. An unchanged sum cannot recover it.

A source has East 4 on line 3, West 6 on line 4 and North 6 on line 7. An alphabetical export places North second. A retained list of line numbers in the old order would send the reader to West, where even the number matches. A valid numerical summary may survive that mistake. A verified source quotation for North cannot. The [Windows evidence view under DW-06](../../04-Desktop/01-Local-and-connected-workspaces/01-Windows-work-and-client-exit.md#4-what-the-display-establishes) and a [short view under MR-03](../../05-Mobile/01-Remote-capabilities/01-Remote-inspection-and-decision-limits.md#2-a-short-view) must respect the same limit.
