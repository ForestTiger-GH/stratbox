# Bank of Russia industry records, calculation and Wiki publication

**Scope** — monthly corporate lending by territory and published activity, C07 and C08. This guide describes the implemented Python interfaces and controls for the reviewed layouts. The examples require the indicated files or retained groups in the host's data space. The fixtures cover specific layouts. They provide no assurance for an unknown publisher edition.

A native sheet, a calculated APK record and a formatted workbook occupy three distinct roles. A host may retain calculated records without archiving the workbook or the published columns. The publication-style XLSX requires those matching published columns.

**Contents**

1. Identify the source issue and sheet roles.
2. Select the calculation and release checks.
3. Build or retain records in a named request.
4. Reopen records and publish the two Wiki formats.
5. Check limits, evidence and failure behavior.

## 1. Identify the issue and observation period

| Code | Source target | Native sheet roles | Reference time |
| --- | --- | --- | --- |
| C07 | `cbr.corporate_lending.debt_0105a` | `debt.rub`, `debt.source_fx`, `debt.total`, `overdue.rub`, `overdue.source_fx`, `overdue.total` | Stock on the first day of the issue month |
| C08 | `cbr.corporate_lending.issuance_0104a` | `issued.rub`, `issued.source_fx`, `issued.total` | Whole previous calendar month, inclusive of its last day |

Both source populations cover legal entities and individual entrepreneurs in the published corporate perimeter. Amounts are in millions of rubles. The FX scope includes foreign currency and precious metals. The published total is independently observed.

For an issue dated `2024-03-01`, the C07 stock is dated March 1 and the C08 flow runs from February 1 through February 29. A regional mart can assign its own closing-month display label. Records keep the original period.

The interpreter reads the heading in A1, checks the date or month in A2 against the publication name and maps each reviewed header to its sector. Renaming or reordering tabs does not change a role. Evidence retains the raw tab and physical coordinates. The reviewed layout contains 26 published sectors and 96 territorial rows, including aggregates and overlapping territories. Summing all territorial rows would double-count activity.

## 2. Formula inputs and release checks

| Code | Published activity |
| --- | --- |
| A | `agriculture_hunting_services` |
| B | `agriculture_hunting_forestry` |
| F | `manufacturing_food_beverages_tobacco` |
| M | `manufacturing_machinery_agriculture_forestry` |
| W | `manufacturing_wood_products` |

**LPK** is W + B − A. **APK** is A + F + M + LPK, which simplifies to F + M + W + B. For A = 70, B = 100, F = 30, M = 10 and W = 20, LPK is 50 and APK is 160. Both are analytical groupings calculated by Stratbox. The publisher supplies the constituent sectors.

The targets `cbr.corporate_lending.debt_apk` and `cbr.corporate_lending.issuance_apk` bind `command.calculate.formula` and `operation.calculate.formula`. With a single native sheet, select `member="apk"` or `member="lpk"`. Given the verified native debt table `sheet` and the session `box`, run the calculation as follows.

```python
with box.invoke(
    "operation.calculate.formula",
    target="cbr.corporate_lending.debt_apk",
    inputs={"dataset": sheet},
    parameters={"member": "apk", "use": "regional"},
) as run:
    apk = run.require().output("dataset")
```

The regional use requires A as a zero-weight control for APK. When A is absent, that point has no regional APK value. When A exceeds B, the implied forestry remainder is negative and the result is disputed. Explicit `use="arithmetic"` allows four-input APK with a limited-use finding. Such a value cannot enter the regional mart or either standard Wiki format. LPK always needs its three signed inputs.

For selective interpretation, pass `fields_for("apk", use="arithmetic")` as the `fields` parameter to `operation.series.extract_workbook`. Import `fields_for` from `stratbox.sdk.analytical.history.industry_records`. A joint `fields_for("apk", "lpk")` request materializes the union once. Publication controls still examine the whole reviewed matrix.

The calculation preserves each territory, period, currency and reported perimeter separately. Values use decimal arithmetic. C07 overdue operands and their resulting aggregate are checked against the matching principal. A missing ruble amount does not remove a valid total in the same issue. Missing or disputed values cannot supply numerical zero. On complete currency triples the source check computes published total minus rubles minus FX. Nonzero differences retain their sign and source references. An absolute gap above one million rubles produces a warning. A warning preserves the published total.

## 3. Request calculated records independently

Select the source target and output role. The role resolves the registered formula. This example requires a previously retained C08 source workbook for July 1, 2026.

```python
from stratbox.sdk import DataSpace, Goal, Request

series = "cbr.corporate_lending.issuance_0104a"
issue = "2026-07-01"
request = Request(
    tuple(
        Goal("apk-" + scope, target=series, issue=issue, result="records",
             table="apk.issued." + scope, retain=("records",))
        for scope in ("rub", "source_fx", "total")
    ),
    read_from=("originals",),
    network="offline",
)
with DataSpace.open("statistics", network="offline") as space:
    with space.run(request) as run:
        if run.outcome != "succeeded":
            raise RuntimeError(run.coverage())
        rubles = run.goal("apk-rub").output("dataset")
```

Set `read_from=("records",)` to use retained calculated groups or matching native operands. Pin `edition` to the intended publisher SHA-256 when multiple releases share a date. Set `read_from=("external",)` and permit the corresponding network policy on the host and request for a live acquisition. Add native goals such as `table="issued.total"` if consumers also need published sectors. Remove `retain=("records",)` for a transient result. A host that needs originals can explicitly request their retention.

## 4. Publish one history or one issue

The records-only entry reads a set of confirmed sheets and renders from typed values. It can use independently retained APK records with no network or source workbook.

```python
from stratbox.sdk.analytical.history.industry_records import (
    open_tables, publish_history, publish_issue, render_history, render_issue,
)

with DataSpace.open("statistics", network="offline") as space:
    calculated = open_tables(space, series, issue)
    history_ref = publish_history(space, calculated, include_metadata=True)
```

For multiple dates concatenate the tuples from separate `open_tables` calls for the same family. Each issue needs its full set of currency and measure sheets. If competing editions exist, pass `edition=...` or a pinned `snapshot_id`. The history rejects mixed editions within one issue. The display geography defaults to strict consistency and also supports `geography_policy="latest"` or `"as_of"` with `geography_date`.

The publication-style product additionally requires the full native matrix. The following example assumes those native records have also been retained.

```python
with DataSpace.open("statistics", network="offline") as space:
    published = open_tables(space, series, issue, member=None)
    calculated = open_tables(space, series, issue, member="apk")
    industry_ref = publish_history(space, published, member="total")
    report_ref = publish_issue(space, published, calculated)
```

To add LPK, concatenate `calculated` with `open_tables(space, series, issue, member="lpk")`. When a derived table is absent, the helper may calculate it in memory from the corresponding retained parent. It never writes records automatically. For a transient XLSX, use `render_history(tables, **options)` or `render_issue(published, calculated)` to obtain bytes.

| Code | Product | Input and shape | Wiki placement |
| --- | --- | --- | --- |
| H | `cbr.industries.workbook` | One sector or calculated member across dates, six debt or three issuance sheets | `wiki/industry-apk/` |
| I | `cbr.industries.issue_workbook` | One issue, all published columns and visually separate APK, optionally LPK | `wiki/industry-issue/` |

The issue renderer owns its layout. It labels the calculation, displays the source period and units, and checks the written cells, captions, group boundaries and values by reopening the workbook. The report uses three displayed decimal places in millions of rubles. When Excel serialization would change the underlying numeric value, the checked renderer refuses the output. Exact records remain available. Neither Wiki format creates a publisher receipt.

## 5. Evidence and operational limits

The `cbr.sheet.native` and `cbr.industry.derived` profiles use reversible CSV groups. The descriptor, typed rows and evidence travel together. The calculation records the issue, source edition, parent identities, scope, controls, formula and operands. Changing a coefficient, term, coordinate, edition or result invalidates the signed-arithmetic replay against the retained evidence. Offline replay can check internal consistency without reopening XLSX bytes. Establishing publisher authenticity still requires a trusted admission and receipt.

The existing `industry_apk` analytical task projects the same calculations into its accepted history flow. Use `open_tables` and the direct publishing functions for a restart where only typed records were retained. Legacy observation CSV can serve the regional comparison path under its existing checks. It carries insufficient evidence to certify a new independent calculated table.

The implementation owners are the CBR industry interpreters, `calculations/industry/records.py`, `methods/records/industry.py`, `methods/views/industry_records.py`, `methods/rendering/industry_records.py` and `sdk/analytical/history/industry_records.py`. The fixture checks are in `tests/unit/macrobanks/test_industry_derived_records.py` and `tests/integration/standard_routes/test_industry_records_wiki.py`.
