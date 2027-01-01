# Bank of Russia reporting forms and registered subjects

Bank 7 and banking group 7 are two different reporting subjects. A request for both can yield two values for the same date and indicator. A workbook bearing just the number 7 cannot settle whose balance the reader has.

**Target definition BF-1.** This proposed Stratbox reading covers eight reporting forms and separates a physical issue, a selected subject and an analytical use. It defines a bounded calendar for comparison. It makes no claim that the publisher supplied every expected file.

## Contents

1. Choose a publication and the financial question.
2. Determine which dates the request covers.
3. Identify the selected banks and groups.
4. Distinguish an empty selection from an unusable observation.

## 1. Publication and question

**BF-01 · Source offer.** The analyst can select one or several form codes and their reporting dates, inspect the available archive editions and request source observations. Preserve the full published designation when using the short three-digit code. A form found in a listing can have a usable [physical conversion](../04-Data-identity-and-reuse/07-DBF-evidence-and-transfer.md) without a supported financial interpretation. A source observation can have a narrower scope than a workbook.

**BF-02 · Native roles.** The following eight roles define the coverage of this reading. Identify the effective layout and the actual field used. Identifiers in the table are publisher field names. REGN identifies a bank. REGN_GKO identifies a consolidated banking group.

| Form | Subject and position | Amount and basis |
| --- | --- | --- |
| 101 | Bank, account plan chapter PLAN, account NUM_SC and side A_P | [Opening, closing and turnover channels](09-Account-chapters-and-reporting-windows.md) within disclosure limits |
| 102 | Bank, income statement CODE | Interval amount in SIM_ITOGO or an applicable SIM_ITOG or SIM_R variant |
| 123 | Bank, capital code C1 | Stock in C3 at the reporting date |
| 134 | Bank, published field C1 | Stock in C3 with explicit measurement basis |
| 135 | Bank, section 3 code C1_3 | Actual percentage C2_3 at the reporting date |
| 802 | Group, statement line STR | Consolidated balance VSEGO at the reporting date. Preserve any KORR_P, KORR_M and KORR_GR separately. |
| 803 | Group, section RAZDEL and row STR | KORR_P, KORR_M and VSEGO over a supplied interval with explicit measurement basis |
| 805 | Bank or group, normative code NAME_NORM or C1_3 | Actual percentage FAKT_ZN or C2_3 at the reporting date |

The modeled money basis for 101, 102, 123 and 802 is thousands of rubles. Preserve actual units and any limitations before applying a model. The six [workbook offers](../05-Product-and-release-obligations/01-Banking-form-workbooks.md) exclude 134 and 803. For those two forms only the [specific adjustment pairs under RI-05 through RI-07](../01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md) are defined here beyond source reading.

## 2. Calendar and reporting period

**BF-03 · Bounded expectations.** Distinguish an explicit issue list, a request over the supported calendar and an open search. In this reference calendar the first and last dates below are included. Monthly and quarterly entries use the first day of each month or calendar quarter respectively.

| Form | Reporting dates | Expected count in this span |
| --- | --- | ---: |
| 101, 123, 135 | Monthly from 1 January 2024 through 1 November 2026 | 35 each |
| 102 | Quarterly in 2024, then monthly from 1 January 2025 through 1 November 2026 | 27 |
| 802, 805 | Quarterly from 1 January 2024 through 1 October 2026 | 12 each |
| 134, 803 | No closed calendar in this definition | Open |

Calendar coverage extends through the day before 1 December 2026 for the monthly series and through 31 December 2026 for 802 and 805. Mark any uncovered part of a calendar request. Preserve a specified finite list as such. A schedule is independent of the actual delivery day, retrieval and [evidence of availability under OG-01 through OG-06](02-Publication-calendars-and-observation-gaps.md).

For 102 the standard income interval ends on the day before the first-day reporting date and begins on 1 January of the **end day's year**. This interpretation covers the four quarter starts of 2024 and all monthly starts of 2025 and 2026. A stated interval must match. Thus 1 January 2024 covers all of 2023. A supplied 1 December 2026 issue can support January through November without proving a complete December calendar search. Outside the defined scope require a separately qualified rule. Form 803 requires its own inclusive interval ending before the reporting date.

## 3. Banks and groups

**BF-04 · Selection.** Make the effective list, source of each choice and reporting scope visible before reliance. An analyst can name banks, groups and individual form selections. Any use of defaults requires the caller's acceptance of the effective selection. An explicit selection for a form replaces the general selection there. Reject unknown overrides and empty required selections. Keep the following choices distinct.

| Form | Eligible subjects |
| --- | --- |
| 101, 102, 123, 134, 135 | Banks |
| 802, 803 | Banking groups |
| 805 | Banks, groups or both explicitly selected together |

For a workbook request allowing defaults, an omitted applicable list uses the identified roster for that form. On 805, explicit banks alone select those banks, groups alone select those groups and both lists select groups followed by banks. With neither supplied use the identified group roster. A list for an ineligible subject type cannot change a different form's default. Disclose ignored general options. An explicit override with an ineligible subject is an error. A roster must identify its edition and actual entries. Its presence does not establish a complete national population.

**BF-05 · Identity and labels.** Use subject type and positive registration number together. For ordinary decimal registration digits, 007 and 7 are the same number. Preserve the original spelling. Reject repeated scoped keys. A bank and group with that number can both appear where supported. Require distinct, nonempty display labels within one form before issuing a labelled workbook. A label conflict requires disambiguation, never coalescing two subjects. Reordering or renaming the same registrations changes the presentation and leaves membership intact.

**BF-06 · Comparison over time.** Keep the reference edition, effective coverage and any evidence for continuing identity, renaming, reorganization or group membership. A bank's registration cannot by itself establish the bank's membership in a group. For a fixed-population change require the same supported subjects and comparable reporting perimeters at both observations. Expose entries, exits and unresolved correspondence. Separate totals on their original populations can remain available without that claim.

## 4. What is missing?

**BF-07 · Field evidence.** For a number identify the edition, actual member, physical position and field, form, subject, code and qualifications, time basis, unit, scale, raw status and value where disclosed. A register or participant list can supply context without becoming an amount. Conflicting alternatives need an applicable resolution. A candidate with the expected columns can still fail through the wrong member, date, encoding, number convention or perimeter. Preserve [source distinctions under SQ-03 through SQ-08](04-Qualifying-a-source-table.md) and [compact table context under CR-01 through CR-05](../04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md).

**BF-08 · Subject absence.** A verified issue containing other subjects can be processed and still have no observation for a selected registration. Retain the issue, revision, effective selection and evidence of that absence. Distinguish a missing subject, missing row for a present subject, zero, blank, withholding, unreadable value, failed issue and unattempted issue. A claim of absence requires coverage of the relevant population.

If the May revision drops bank 7, a valid earlier May figure remains attributable to its own revision. The current absence cannot be filled with that older number. A new selection of bank 8 may still succeed against the same revision. See [IS-06 through IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) for the rights to quote, reassess and replace.
