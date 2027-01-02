# LLD-SBX-A01-001380 · KEP2 sections, calendars and repeated years

**One following day can label three separate intervals.** This proposed [KEP2 selection](../../../02-What/01-Stratbox/02-Publisher-coverage/20-Short-term-economic-indicators.md#1-the-national-offer) establishes the [actual section, measurement calendar and source row](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/17-Reading-KEP2-indicators.md) for each requested national series before reading its values.

[Direct dependencies](134-KEP2-calendar-dependencies.md#lld-sbx-a01-001380) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m01) · [R04](#lld-sbx-a01-001380r04). Establishes one whole-row decision for repeated years within a supported run.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001380r01). Supplies the eligible KEP2 occurrence.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R03](#lld-sbx-a01-001380r03). Establishes the measured period and following-day association.

## Contents

1. Establish the eligible series.
2. Resolve a topic and comparison.
3. Recover the actual calendar.
4. Choose the row for a repeated year.

## 1. Establish the intended measure

### LLD-SBX-A01-001380#I01

**FIXED.** The economic indicator interpreter owns the actual reading. A selected publication can contain many historical years. A dated observation cannot select a publication version and a shared topic cannot settle a measure.

### LLD-SBX-A01-001380#R01

Resolve a [qualified KEP2 occurrence](131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r02) and native workbook. For each of the ten level topics in the [topic dictionary](../../../02-What/01-Stratbox/02-Publisher-coverage/20-Short-term-economic-indicators.md#1-the-national-offer) create distinct roles for level, percentage index against the corresponding period a year earlier and percentage index against the immediately preceding like period. For agricultural production across all farm categories create only the corresponding-period comparison. This yields ten levels and 21 indices. Reject an inferred agricultural level or previous-period series. Preserve a new heading for possible review.

For investment and construction distinguish monetary activity from its volume index. Retain the actual construction price basis. For freight require commercial and noncommercial transport work in tonne-kilometres. For retail distinguish total, food including beverages and tobacco, and nonfood. Keep catering, wholesale and paid services as three other topics, preserving the operational stage of the services estimate. Require nominal accrued monthly wage per employee for wages. Payroll and real-wage change cannot answer it. A ratio of current-price amounts does not by itself establish volume growth.

## 2. Establish the exact section

### LLD-SBX-A01-001380#R02

Check one unambiguous contents listing. Read the worksheet and topic pairs in A/B and E/F separately. Resolve each named sheet and complete section by title, economic meaning and compatible unit. A parent can locate a child for inspection. Keep the actual wording, notes and positions. Permit only meaning-preserving variants of spelling, spacing or numbering. A qualification per resident changes the object. For wages prefer a unique supported nominal section over a generic locator. Retain competing eligible readings and hold the affected selection.

Within the section identify each requested comparison heading and its price terms. Establish its data extent up to the next recognized measure or topic boundary. Never extend across a new activity. A missing heading leaves its measure unavailable. A duplicate qualifying comparison can leave the whole division of that topic uncertain. Withhold affected measures until the boundaries are proved.

## 3. Establish the calendar independently

### LLD-SBX-A01-001380#R03

Check the two heading lines, optionally preceded by one completely empty line. Require A for row context and each remaining column in order. Verify actual printed months and quarter identifiers. A populated shift, missing identifier, unexplained column or altered grouping requires a new interpretation. Use the supported row year Y.

| Column | Inclusive measured period |
| --- | --- |
| B | Calendar year Y |
| C through F | Individual quarter q in order, first of month 3q − 2 through last of month 3q |
| G through R | Calendar months 1 through 12 respectively |

Retain frequency, original calendar words, both endpoints and the following calendar day as separate fields. Derive the previous like interval by moving one whole frequency unit backward. For a year-on-year role take the corresponding calendar interval in Y − 1. Determine month ends in that actual year. Preserve both roles on coincident annual bases. An unavailable display date cannot change the measured interval.

## 4. Resolve repeated years

### LLD-SBX-A01-001380#R04

**BOUNDED_OPEN.** Use the last source row for a year within one established continuous run or require uniqueness. First confirm one measure and supported year context for each continuation. Preserve every candidate in physical order. A new title or interrupted run requires fresh attribution. Under last-row selection replace the entire earlier year row, including empty and marked positions. Never merge its last nonempty cells. Under refusal keep all repeated rows unselected. No rule here ranks separate releases.

Bind the pending year, section and chosen policy through the end of the run. A stop before the last candidate is settled leaves the choice open. Bound inspected sheets, row count, candidates, calendar readings and time. A shared calendar defect reopens all dependent measures. A local missing comparison can leave another section independently usable.

### LLD-SBX-A01-001380#V01

For 2024 columns B, F and R can all display 1 January 2025. The three starts are 1 January, 1 October and 1 December 2024. The Q1 prior quarter is October through December 2023. No one of the three following-day labels can choose a frequency.

### LLD-SBX-A01-001380#V02

The earlier row gives March 12 and April 14. The last row gives 13 and a blank. The selected pair is 13 and a blank. A role lost to an intervening title cannot be resolved by this row policy. With refusal on repetition neither row wins.
