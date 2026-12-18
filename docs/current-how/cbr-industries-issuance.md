# Corporate loan issuance and reference periods

The continuing series `cbr.corporate_lending.issuance_0104a` interprets published `01_04_A_New_loans_corp_YYYYMMDD.xlsx` workbooks as loan flows. The release `20260801` represents issuance during July 2026. Release date and reference interval remain separate; the canonical observation period and rendered month use the actual issuance interval.

Physical workbook decoding precedes source-specific worksheet and geometry validation. The reviewed layout checks 26 published industries and 96 geographic rows. Three currency scopes represent rubles, foreign currency/precious metals and the published total. Issuance contains `new_loans`, with no invented overdue measure. All numerical source cells participate in validation, including when a caller later selects a subset.

Published totals remain source values. APK and LPK are explicit formulas using the five required published components for the same region, period, currency, units and perimeter. A missing or incompatible operand blocks calculation. Source values remain available independently of the derived metrics.

Independently rounded currency-component differences above one million RUB generate warnings without altering source values. Negative observations are scientific errors; blanks remain missing. Geographic labels preserve source perimeter and reviewed aliases.

## Date selection in the managed history

Pass `issues={"issuance": ("2026-06-01",)}` with `series=("issuance",)` for
one release. A missing family entry or an empty tuple enables discovery within
the date window. Only selected family names are admissible. A misspelling,
duplicate date or out-of-window request stops preparation before listing or
admission, even when another family has a valid selection.

In `metrics.series`, `explicit_issues` preserves the supplied dates and
`requested_issues` records the resulting obligations. `selected_issues` lists
unambiguous source candidates and `accepted_issues` lists validated inputs.
A workbook's `products[code].included_issues` can be narrower when a required
operand or metric is missing. Release dates in this inventory remain separate
from the observation months printed in the book.

Invoke `scenario.series.refresh` with the series target for source interpretation, then an explicit calculation target for APK or a product target for presentation. Use [the supplied source CLI](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/examples/source_route.py) and [CBR routes](cbr-data-pipeline.md). Publication requests select actual discovered assets; URLs are not guessed from presumed release dates.
