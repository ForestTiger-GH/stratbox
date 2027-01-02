# Selecting reporting forms, banks and groups

**Identify both the reporting subject and the question about time.** Bank 7 and group 7 can each supply a different answer on the same form date. A date valid for interpreting an issue can fall outside the reference search calendar.

**Target Stratbox procedure.** For Bank of Russia form selection and source readings. Use the calendar below as a bounded comparison. Determine actual publication and usability independently.

## Contents

1. Choose a form and financial role.
2. Establish the dates and income interval.
3. Review the effective subjects.
4. Match the field to the subject.
5. Explain an empty result.

## 1. Which form and which field?

**A1 · Define the order.** Under [BF-01](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#1-publication-and-question) retain the full published designation with each short form code. Select the dates, inspect available archive editions and identify whether [conversion](../02-Collection-and-decoding/10-Converting-and-reopening-DBF-issues.md), source reading, calculation or a workbook is required. Each needs its own evidence.

Under [BF-02](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#1-publication-and-question) check the applicable layout. Use REGN for a bank and REGN_GKO for a group.

| Form | Position | Required evidence |
| --- | --- | --- |
| 101 | Bank, PLAN, NUM_SC, A_P | [Opening, turnover or closing channel](../03-Interpretation-and-alignment/08-Reading-account-windows-on-form-101.md) |
| 102 | Bank, CODE | Interval total SIM_ITOGO or supported SIM_ITOG or SIM_R variant |
| 123 | Bank, C1 capital code | C3 stock |
| 134 | Bank, C1 field | C3 stock with explicit basis |
| 135 | Bank, section 3 C1_3 | Actual percentage C2_3 |
| 802 | Group, STR | VSEGO stock, keeping KORR_P, KORR_M and KORR_GR separate where available |
| 803 | Group, RAZDEL and STR | KORR_P, KORR_M and VSEGO for a supported interval and basis |
| 805 | Bank or group, NAME_NORM or C1_3 | Actual percentage FAKT_ZN or C2_3 |

Check thousands of rubles for the modeled monetary readings on 101, 102, 123 and 802. Keep the actual source unit. For 134 and 803 only the specified [adjustments](../04-Integration-and-calculation/16-Reading-direct-indicators-and-signed-adjustments.md) extend the source reading here. The other six forms have [workbook procedures](../06-Edition-and-delivery/12-Producing-and-checking-a-bank-form-workbook.md).

## 2. Which dates are due?

**A2 · Build expectations independently.** For [BF-03](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#2-calendar-and-reporting-period) distinguish a supplied list, a bounded calendar request and an open search. For the calendar take first days, including both ends in the table.

| Form | Reference starts | Count per form |
| --- | --- | --- |
| 101, 123, 135 | Monthly, January 2024 through November 2026 | 35 |
| 102 | Quarter starts in 2024 then monthly, January 2025 through November 2026 | 27 |
| 802, 805 | Quarter starts, January 2024 through October 2026 | 12 |
| 134, 803 | No closed calendar here | Open |

Coverage through 30 November 2026 for the monthly series and 31 December 2026 for the quarterly series does not guarantee delivery. Mark uncovered portions and check [actual availability](15-Selecting-an-issue-at-a-cutoff.md) separately.

For 102 take the day before the reporting date as the end. Use 1 January of the **end day's year** as the start. Require any supplied interval to match. This reading applies to the four quarter starts of 2024 and the monthly starts of 2025 and 2026. A report on 1 January 2024 covers 2023. A supplied 1 December 2026 report can cover January through November without extending the reference calendar. A 1 February 2024 report needs another qualified rule. For 803 require an explicit ordered inclusive interval ending before the reporting date.

## 3. Whose observations are due?

**A3 · Display the effective roster before relying on it.** For [BF-04](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#3-banks-and-groups) identify the source of each choice and require acceptance of defaults. Use banks for 101, 102, 123, 134 and 135. Use groups for 802 and 803. On 805 select explicit banks alone, groups alone or both in group-then-bank order. With neither supplied use the identified group roster if defaults are allowed. For other workbook defaults use the applicable roster. Record its edition and actual entries. Disclose ignored general options of an inapplicable type.

An explicit per-form selection replaces the general selection there. Reject unknown overrides, ineligible subjects in an override and empty required selections. For [BF-05](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#3-banks-and-groups) compare positive registration numbers within subject type. Preserve the observed spelling. Bank 007 repeats bank 7. Group 7 is distinct. Require unique nonempty labels within a labelled book and resolve collisions without merging subjects.

Under [BF-06](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#3-banks-and-groups) check dated continuity, reorganizations, entries, exits and group membership independently. A current registration or roster cannot establish prior membership or a national census. Where a fixed group cannot be reconstructed, limit comparison to the independently qualified original populations.

## 4. What makes a field usable?

**A4 · Follow the actual position.** For [BF-07](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#4-what-is-missing) bind the selected revision, physical member, position, field, form, subject, code, qualification, date or interval, unit, scale, raw status and permitted value. Check encoding, number convention and perimeter. Resolve competing aliases before selecting a candidate. A participant register can identify the subject without supplying the amount.

## 5. Why is the result empty?

**A5 · Account for the absence.** For [BF-08](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#4-what-is-missing) establish coverage of the relevant population before concluding a subject is absent. Distinguish a missing subject, missing row for a present subject, zero, blank, withholding, unreadable value, failed issue and unattempted issue. If a valid May replacement drops bank 7 and retains bank 8, preserve the absence for the effective selection. Keep the earlier May observation on its own revision. A separate selection of bank 8 may still succeed.

**FIXED.** Selection uses form, subject type, registration and actual measurement basis. The calendar defines expectations only in its stated span.

**BOUNDED_OPEN.** Use explicit lists, an accepted roster or bounded discovery. Test two sevens, changed defaults and an interval outside calendar coverage.
