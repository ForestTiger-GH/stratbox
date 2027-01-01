# Which industrial index did I receive?

**Read the comparison heading before using the percentage.** A February index of 102 against last February and an index of 100.1 against January describe different changes. Neither gives the January–February comparison.

This guide covers a Rosstat regional industrial table, its interpreted rows and their use in a regional period book in Stratbox `26.1229.1437` at `9340d34e`. It applies to the reviewed June and August 2026 layouts. It does not establish that a particular archive is authentic or complete.

## Contents

1. Recover the issue and the selected sheet.
2. Match the numerator and comparison interval.
3. Check how many readings are present.
4. Trace a value into the regional book.
5. Recover from an unsupported or incomplete selection.

## 1. Which issue supplied the table?

Locate `rosstat.socioeconomic_regions.industrial_production` in the [source catalogue](../01-Discovery-and-preparation/08-Current-source-identifiers.md#5-rosstat-publications-and-statistical-series). Keep the issue, actual workbook and, when applicable, the archive and member together. A reference to the original and the identity of a retained excerpt describe different bytes.

Start from the selected sheet and coordinate. In the reviewed layout identify the title or continuation on row 1, the comparison on row 2, the year blocks on row 3 and the period labels on row 4. Rows 5 through 100 include aggregates. Recover the full label and its sheet notes before matching territories. A visible trailing note can disappear from the shorter subject label.

The interpreter checks three sheets in order. Even a narrow year selection can fail on a different header because the column checks run before filtering. The reader should also check for repeated or skipped year blocks across the requested history. A recognized heading alone cannot establish continuity.

## 2. Which comparison is this?

For a supplied dataset read `metric` and `frequency` from the row and `comparison_basis` from its `dimensions`. Check all three before comparing the period. The last column below gives the regional metric suffix.

| Sheet | Metric after `industrial_production.` | Frequency | Comparison basis | Suffix |
| --- | --- | --- | --- | --- |
| First | `year_on_year_index` | `monthly` | `same_month_previous_year` | `yoy` |
| Second | `year_on_year_index` | `ytd` | `same_year_to_date_previous_year` | `ytd` |
| Third | `previous_period_index` | `monthly` | `previous_month` | `mom` |

For example, take three illustrative percentages ending on 29 February 2016. The first, 102, describes February relative to February 2015. The second, 100.5, starts on 1 January 2016 and compares the first two months with the first two months of 2015. The third, 100.1, compares February with January 2016. The monthly intervals both start on 1 February. All three are indexes on a base of 100. A reading of 100.5 gives growth of 0.5 percent on its stated basis.

In January, even equal first and second readings need their original comparison keys. A monthly reading and a cumulative reading can later diverge. Retain the issue and territorial perimeter across revisions.

## 3. Why are there more positions than numbers?

For each required combination of row, comparison and interval match the actual coordinate, source status and value. Inspect `source_kind` where available, including `absent`, and the evidence locator. Use the original token and number format to distinguish an Excel percentage fraction from an index already expressed in percentage points. Neither a dash nor an uncached formula supplies zero.

Consider an excerpt with four rows, years 2016 and 2026, twelve headings in both years and a June 2026 cutoff. Assume it supplies all requested numbers through June and no later cells.

| Check | Calculation | Result |
| --- | --- | ---: |
| Positions for both selected years | 4 × 3 × 24 | 288 |
| Readings through the June issue | 4 × 3 × 18 | 216 |
| Positions beyond the issue | 4 × 3 × 6 | 72 |
| Keys left if the comparison is dropped from the 216 readings and only row and end are kept | 4 × 18 | 72 |

The last two counts happen to agree. The former counts positions beyond the issue. The latter loses 144 valid distinctions inside the issue. Check key sets in both directions. An extra July position cannot replace a missing February reading.

An absent selected cell can produce a row with `value_status` equal to `blank` and no value. With explicit rows and years and no parsing diagnostics the interpreted selection can still be marked complete. A formula without a cached value can give `unparsed` and trigger a diagnostic. Check the per-row evidence even when the assessment or its qualifications look favorable.

## 4. Where did the reading go?

Use the [regional observation evidence](../06-Edition-and-delivery/04-Current-regional-period-books.md#5-trace-a-value-or-a-gap). Check the publication month, row, interval, frequency, method and evidence together. The input check requires percent, scale one, a recognized status and a source reference. The interval ends on the last day of the month. It starts on day one of that month for a monthly comparison or on 1 January for a cumulative one.

An invalid interval can fail before the issue limit is applied. The regional reader skips ends later than the issue and months outside its requested axis. A valid position still needs a matching territorial row. At this step a blank maps to unavailable, a dash to suppressed and an unparsed token to a parse error. An earlier validation failure can prevent the row from reaching this step at all.

## 5. What can I still use?

Keep the original issue with every retained result. For a changed sheet order, unknown comparison, unsupported issue or lost year, recover the matching material and check the exact layout before reinterpreting it. A nearby reviewed issue cannot establish the missing one. For a valid excerpt report which combinations it answers and identify the remaining gaps.

Do not infer a quarter's index from its last month or from the cumulative reading alone. A later archive can revise earlier comparisons. Keep a separate reading for the new issue if the earlier decision must remain reproducible.
