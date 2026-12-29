# Escrow accounts and project finance

The Bank of Russia [survey index](https://www.cbr.ru/statistics/bank_sector/equity_const_financing/)
links to HTML surveys and XLSX workbooks. Use the same target for both.

```python
from stratbox.sdk import DataSpace

source = "cbr.project_finance.escrow"
with DataSpace.open(root, mode="offline") as space:
    # Place 01102020.html and 01062022.xlsx in space.incoming(source).
    issue = space.run("scenario.series.refresh", target=source, issue="2020-10-01")
    history = space.run(
        "escrow_history",
        issues=("2020-10-01", "2022-06-01"),
        regions_mode="custom",
        custom_regions=("Итого по РФ",),
        allow_partial=False,
    )
    coverage = history.manifest["metrics"]["selected_coverage"]
```

Manual deliveries can use a publisher date such as `01062022.xlsx` or
`01102020.html`. The current index, retained originals and an explicit
list of requested issues establish different kinds of coverage. A local
window describes the available files. To check a known set exactly,
pass `issues`. A refused index request remains visible even when retained
originals supply a partial history.

## Retain only the requested stages

The survey target is `cbr.project_finance.escrow`. It covers a separate
population from household escrow in the funding workbooks. Use
`operation.series.acquire` for one managed original. Use
`scenario.series.refresh` for the native survey records. The history
task publishes a ten-sheet XLSX under `wiki`. Its independent switches
control new managed copies of inputs and tables.

| Managed request | Inputs and outputs |
| --- | --- |
| `space.run("operation.series.acquire", target=source, issue=day)` | Store or reopen one HTML or XLSX original |
| `space.run("scenario.series.refresh", target=source, issue=day)` | Interpret the requested issue and retain native records |
| `space.run("scenario.series.refresh", target=source, issue=day, retain_original=False)` | Store the survey records directly without a new original or a workbook |
| `space.run("escrow_history", issues=(day,))` | On fresh input retain originals, records and the Wiki workbook |
| `save_originals=False` | Use a buffered download or checked incoming delivery and retain the records |
| `save_records=False` | Keep the original and render from accepted in-memory rows |
| Both save switches false | Render the workbook without publishing new originals or records |
| `records_only=True` | Use eligible local records exclusively, with no intake, publisher check, original read or table rewrite |

An existing input selected for a run can appear in its receipt even if
the run writes no new version. Durable execution evidence and the final
workbook remain available independently of intermediate publication.

```python
day = "2022-07-01"
with DataSpace.open(root) as space:
    first = space.run(
        "escrow_history", issues=(day,), save_originals=False,
        save_records=True, allow_partial=False,
    )
    table, = first.records_refs

with DataSpace.open(root, mode="offline") as space:
    check = space.preflight("escrow_history", issues=(day,), records_only=True)
    if not check.gaps:
        local = space.run(
            "escrow_history", issues=(day,), records_only=True,
            regions_mode="custom", custom_regions=("Итого по РФ",),
            allow_partial=False,
        )
        workbook, = local.product_refs
```

The records reader checks the selected delivery, CSV digest, dataset
identity, dated method, edition layout, source hash and observation dates.
The same validation command qualifies the restored rows before coverage
and rendering. In records-only mode a missing or incompatible release
leaves a gap. A damaged latest edition cannot authorize a silent switch
to an older one. A local range remains an observed window. Specify exact
dates when complete membership is required.

## Publication calendar

The dates below are **publication keys**. Regional closing dates are one
day earlier. The two surveys dated 3 February and 2 March 2020 keep
their actual dates in history and supply no month-end observations.

| Measure | First applicable issue | Last applicable issue |
| --- | --- | --- |
| Simple district rate | 2020-04-01 | 2023-01-01 |
| Active contracts and their amount | 2020-11-01 | Ongoing |
| All open accounts | 2020-12-01 | 2026-07-01 |
| Escrow balance | 2020-12-01 | Ongoing |
| Weighted rate | 2023-02-01 | Ongoing |
| Debt | 2024-11-01 | Ongoing |
| Accounts with a balance | 2026-02-01 | Ongoing |
| Monthly released accounts and transferred amount | 2026-08-01 | Ongoing |

The [October 2020 survey](https://www.cbr.ru/analytics/finansirovanie-dolevogo-stroitelstva/2020-10-01/)
includes earlier contracts and accounts already closed. Its observations
use separate `historical_*` identifiers. The November survey distinguishes
concluded and active contracts. From December 2020 both the count of open
accounts and their balance follow the later definition. The source rows
and headings remain available in the dated evidence.

The [February through July 2026 transition](https://www.cbr.ru/Collection/Collection/File/62109/01062026.xlsx)
includes two distinct account counts. A note announcing an upcoming change
does not identify a monthly column. The
[August publication](https://www.cbr.ru/Collection/Collection/File/62373/01082026.xlsx)
reports funded accounts and labels the July flows explicitly. Parentheses
around a monthly or funded-account qualifier preserve its meaning.
Earlier cumulative releases have an unspecified starting date. The source
workbook keeps them on the two release sheets with a note on the reporting
date. The regional workbook accepts only explicit calendar-month flows
inside the applicable period. A conflicting basis leaves a gap.

An Excel percentage format scales the stored proportion exactly once.
A rate already expressed in percentage points retains its value. Regional
rates cover district rows. The source workbook also retains the national
weighted rate. A blank regional debt cell with a reported non-negative integer
active contract count below ten is classified as withheld. A missing
debt column, missing count or fractional count leaves a gap.

## Common statistical definitions

`command.observations.align` on this source applies two dated bindings
after interpretation. The native fields and their original quantities
remain available. The Wiki history uses the published units.

| Native field | Eligible concept | Common quantity |
| --- | --- | --- |
| `active_credit_contracts_count` | `cbr.project_finance.active_contracts` from November 2020 | Individual contracts |
| `escrow_balance_mln_rub` | `cbr.project_finance.escrow_balance` from December 2020 | RUB billion |

The October 2020 total of 730,492.3 million RUB includes amounts already
transferred. It retains a historical identifier. The December observation
of 1,019,371.5 million RUB yields exactly 1,019.3715 billion RUB. Subtracting
the two reports would mix populations. Repeating the conversion on an
already integrated dataset is rejected. Unmapped territories retain their
source identity and a partial alignment assessment.

## Coverage and diagnostics

The ten worksheets remain stable across dates. Each date has its own set
of applicable measures. `regions_mode="latest"` uses the latest **requested**
publication as the geographic basis. If it is unavailable, supply a
verified custom selection or a different explicit issue list.

The generic `command.coverage.observe` uses three independent fulfillment
roles. The survey declares `population` for publications, `basis` for the
geographic issue and `measures` for workbook indicators. Follow
`coverage.fulfillment.inventory_links` to connect a group to its exact
accepted result. A failed discovery leaves observation open.

The manifest separates the requested issues, the source-level findings
and `selected_coverage`. The latter reports required, reported and missing
counts by issue and measure, with status counts and example coordinates.
Absent rows, blanks, dashes, withheld values and numbers are distinct.
Under `allow_partial=False`, a gap on any applicable selected coordinate
blocks the workbook. A number in another territory or publication cannot
satisfy that obligation.

The regional panel counts the two possible Arkhangelsk perimeters once
and does the same for Tyumen. An ambiguous label leaves the value pending
with its source coordinate and candidate territories. See the
[regional coverage rules](regional-mart.md#historical-releases-and-rejected-inputs).

Both readers check source dates, header identity and row width. Regional
ingestion isolates an unrecognized layout when partial delivery is
permitted. Conflicting dates, units and duplicate indicators block the
disputed result. Unknown headings and unreadable values retain diagnostic
evidence. The source token and cell address support a review.

Regional reuse of `source-observations.v1` requires the matching original
digest, layout and interpretation fingerprint. The fingerprint includes
the economic definitions and applicability calendar. If an older record
lacks that evidence, an unpinned run reads the exact original again. When
the original is unavailable the issue remains missing. A pin to incompatible
observations fails explicitly. Keep the old snapshot and run without that
pin to interpret the original under current rules.

The executable declarations live in
`src/stratbox/domains/russia/cbr/series/project_finance/escrow.py`,
`src/stratbox/domains/russia/cbr/common/escrow_indicators.py` and
`src/stratbox/sdk/analytical/history/escrow_records.py`. The route checks
are in `tests/integration/space/test_escrow_retention.py` and
`tests/integration/space/test_escrow_coordinates.py`.
