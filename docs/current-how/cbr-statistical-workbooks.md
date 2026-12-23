# Statistical workbook interpretation

A statistical series declares worksheet anchors, row and column meaning, period rules, metrics, units, scale and geographic perimeter. `command.workbook.decode` preserves physical evidence; domain `command.table.extract` and `command.table.interpret` apply the reviewed table rules. Recognition alone establishes no statistical meaning.

Source dates and periods are parsed independently of filenames and acquisition time. Wrong anchors, conflicting source claims, ambiguous worksheet selection and unsupported semantics fail explicitly. Zeros, blanks, withheld values and other publisher markers retain distinct statuses and literal evidence.

Validation checks actual observation coordinates. Alignment applies declared dictionaries and reference rules without erasing publisher coordinates. Change comparison preserves before/after source evidence and separates byte, physical-cell, semantic and lexical differences.

Portable dataset encoding records source uses, exact material identity and interpretation basis. Offline replay uses declared codecs and repeats semantic checks when entering a target. See [shared contracts](shared-semantic-contracts.md) and [standard routes](cbr-data-pipeline.md).

## Native records for rolling statistical publications

Use `stratbox.sdk.analytical.cbr_surveys` for the thirteen rolling workbooks below. The lending and funding workbooks have a [separate role catalogue](cbr-worksheet-records.md). The large OBS material remains outside both statistical catalogues.

| Series under `cbr.` | Selectable tables |
| --- | --- |
| `monetary_statistics.annex_survey_dc` | `annex`, `annex.sa` |
| `monetary_statistics.balance_odc` | `balances`, `loans`, `deposits.m2x`, `deposits.other` |
| `monetary_statistics.monetary_agg` | `aggregates`, `sectors`, `growth.mom`, `growth.yoy`, `growth.ytd` |
| `monetary_statistics.survey_cb`, `survey_dc_new`, `survey_odc` | Each has `positions`, `transactions`, `growth.mom`, `growth.yoy`, `growth.ytd` |
| `exchange_rates.exchange_rate` | `monthly`, `quarterly`, `shares` |
| `household_finance.households_bm` | `balances`, `balances.sa` |
| `household_finance.households_om` | `transactions`, `transactions.sa` |
| `external_debt.debt_cur-mat_new`, `debt_maturity`, `debt_new` | A separate `vintage.YYYY-YYYY` for each observed year range |
| `securities.debt_securities` | `nominal.quarterly`, `nominal.monthly`, `market.quarterly`, `market.monthly` |

```python
from pathlib import Path
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import cbr_surveys as surveys

series = "cbr.monetary_statistics.survey_cb"
roles = ("positions", "transactions")
data = Path("survey_cb.xlsx").read_bytes()
probe = surveys.inspect_workbook(series, data)
for tab in probe["sheets"]:
    print(tab["escaped"], tab["state"], tab["table"], tab["used_bounds"])

with DataSpace.open("statistics", mode="offline") as space:
    request = surveys.request(series, tables=roles, material=data, retain=("records",))
    with space.run(request) as run:
        if run.outcome != "succeeded":
            raise RuntimeError(run.coverage())
        positions = run.goal("positions").output("dataset")
        print(positions.edition, positions.coverage.pending_controls)

with DataSpace.open("statistics", mode="offline") as space:
    request = surveys.request(series, tables=("positions",), edition=positions.edition,
                              read_from=("records",))
    with space.run(request) as run:
        assert run.goal("positions").output("dataset") == positions
```

Omit `retain` for in-memory results or add `"originals"` to preserve the same source workbook. Each named goal accepts `periods` as exact dates of observation or inclusive interval ends. A selected period has a separate coverage identity. An original revision is addressed by its full SHA-256. A worksheet title and a coverage interval cannot establish when a revision appeared.

The probe inventories hidden and support tabs. The selective reader materializes unique visible roles only. It retains publication labels, hierarchy, date tokens, numeric evidence and number formats for percentages. An Excel fraction with a percentage format keeps the original value and exposes the display multiplier. Balances preserve publisher signs. A failed asset and liability comparison appears in pending controls. Exchange quotes require a known currency per unit, direction and a source basis for endpoint versus average. The external-debt maturity basis stays `source_only` unless wording resolves it. Use `surveys.reconcile(tables, choices=...)` for one debt series. Choices map `(exact_source_hierarchy, period)` to `(edition, table)`. A disagreement across overlapping rows requires an explicit choice. Every result includes the selected source, its row and all candidate source keys.

All thirteen profiles currently allow source use only. The `independent_cell_review` marker records outstanding publisher-file comparisons. Synthetic coverage exercises the finite role mapping and reversible transport. It grants no indicator aliases or cross-family comparability.

For independent verification, set `STRATBOX_CBR_SURVEY_CASES` to a local UTF-8 JSON array and run the [offline survey tests](../../tests/integration/standard_routes/test_cbr_survey_goals.py). Include all thirteen series. Each case specifies `series`, `reviewer`, relative `file`, `sha256`, ordered `inventory` triples of name, visibility and state, and `tables` keyed by concrete role. For every role supply the exact sheet `name`, observation `count` and independently checked `cells`. Each cell supplies `address`, ISO `period` or two ISO bounds, `unit`, decimal text `scale`, `status`, optional decimal text `value` and expected `dimensions`. Check first and last periods and at least one change of basis or section where present. The test compares combined and selected extraction and repeats the read after closing the store.
