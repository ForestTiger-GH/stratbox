# Current Frank RG regional observations

**A complete result can contain two regions and two dates without a single region that has amounts on both dates.** Check the individual observations before reporting a change. The same issue can contain more than one product or more than one interval ending on the same day.

This guide covers a named `records` goal in the Python SDK of Stratbox `26.1229.1437`, revision `e082529b`. It follows a local Frank RG workbook with explicit headings or the corresponding managed records. It assumes an available library, permission to read the material and an existing data space. The labels and figures are illustrative. The examples inspect a result or describe a request without submitting it.

## Contents

1. Locate a regional result while it is open.
2. Check the names and dates in the request.
3. Find out which comparisons the rows support.
4. Read a value in the correct units and period.
5. Diagnose a rejected input or selection.
6. Reopen a receipt and check for retained rows.

## 1. Locate the result

Start with the exact run ID, data space and goal key. In an open result from `space.run` on a named request, use the key passed to `Goal`. Here it was `"balances"`. For a result that has already closed, go to section 6.

```python
key = "balances"
item = run.goal(key)
detail, = run.coverage(key)
print(run.run_id, run.outcome, item.outcome, item.diagnostics)
print(detail["target"], detail["issue"], detail["output"])
print(detail.get("table"), detail.get("edition"))
print(detail["regions"], detail.get("periods"), detail["select"])
if item.accepted("dataset"):
    dataset = item.output("dataset")
    print(dataset.source_id, dataset.issue_id, len(dataset.rows))
    print(dataset.assessment.status, dataset.assessment.qualifications)
print(item.accepted("group"))
```

`run.coverage(key)` returns a tuple of goal descriptions. The exact key should give one. Check the target, issue, output and requested selection against the question you need to answer. For the successful records projection, `edition` identifies the source material by its digest. Two corrections can have the same issue date.

Inspect these results separately.

| Evidence | What it establishes |
| --- | --- |
| `run.outcome` | Execution across the request. A sibling can fail while this goal succeeds. |
| `item.outcome` and `item.diagnostics` | Outcome for this goal, including its requested writes. |
| `item.accepted("dataset")` | The result can currently supply the value, subject to its identity check. A failed write can leave this true. Withdrawal can also remove the value. |
| `item.accepted("group")` | The goal has a completed group of file references. Check the roles, since a group may contain originals. |
| `detail["assessment_status"]` | The assessment associated with this result. A status of `complete` can survive filtering. |

If available, record the run ID, goal key, original space ID, selection, issue, source edition and referenced member keys for a later inquiry. A current filename alone can lead to a replacement.

## 2. Three names and two kinds of date

Use the **target** to select the series, the **table** to specify its role and the **metric** to select rows.

| Question | Target | Table | Metric in the row and in `select` |
| --- | --- | --- | --- |
| Regional loan portfolio | `frg.regional.portfolios` | `regional_loan_book` | `frg.regional_loan_book` |
| Regional issuance | `frg.regional.issuance` | `regional_issuance` | `frg.regional_issuance` |

For example, the following request describes two closing balances per region. It looks only for existing managed records. The delivery is dated June 1. The analyst wants observations dated April 30 and May 31.

```python
from stratbox.sdk import Goal, Request

balances = Goal(
    "balances", target="frg.regional.portfolios", result="records",
    issue="2026-06-01", table="regional_loan_book",
    select=("frg.regional_loan_book",),
    periods=("2026-04-30", "2026-05-31"),
    regions=("North Coast", "South Coast"),
    read_from=("records",),
)
request = Request((balances,))
```

Supply the exact issue. An aligned date cannot determine this delivery. To identify a particular correction for a new request, use the intended source digest as `edition` or a verified records reference from the same space in `inputs={"reference": ref}`. An issue alone can leave a revision conflict. The source digest and the digest of the records CSV describe different objects.

**Include the table name when region labels have spaces or non-ASCII characters.** Without it, the goal constructor applies the identifier rules before it can default the table. With it, distinct worksheet labels can include spaces. The automatic reader normalizes Unicode and collapses whitespace in worksheet labels. Use the resulting `subject` exactly, including case. The filter does not apply the same normalization to a misspelled request.

A request retaining `records` for this goal cannot also specify regions, periods or metrics in `select`. Check the retention inherited from `Request` too. This restriction applies even if the selection would keep every row. If a whole table was retained separately, identify its own run and goal. The filtered goal can have no saved files of its own even when its input was a saved table.

## 3. Which comparisons have two amounts?

The selection looks for a nonempty result and checks that every requested metric, region and period end occurs somewhere among the selected rows. It does not require the full set of combinations. Consider one delivery containing two recognized sheets. Each has one closing date, one region and one number. The entries below are in millions of rubles.

| Region | April 30 | May 31 | May change |
| --- | ---: | ---: | --- |
| North Coast | 100 | No row | Unknown |
| South Coast | No row | 130 | Unknown |

All requested names and dates occur. The apparent increase of 30 compares different regions. Neither regional change can be calculated.

Now put both regions on one sheet with both dates. Every one of their four amount cells contains a dash. A third region on the sheet supplies a number. The automatic interpretation finds a reported value in the workbook. The selection can then remove the only number. All four requested positions remain, each marked `dash`. The filtered dataset can still have a complete assessment, and an otherwise successful single-goal run can report complete coverage.

A strict subset sets `dataset.semantics["filtered"]` to true, clears `validation_certificates` and `history_membership`, and carries the assessment forward. A filter keeping every row can return the original object. Use the goal description to establish which filters were requested.

### Check the four positions

For this example the product is A and there are no other dimensions beyond the region and product. The function below groups rows for that exact question. Use the actual dimensions of your table. Check the source issue and edition before passing the rows. A result without a product column would require a different dimension check.

```python
def stock_grid(rows):
    dates = ("2026-04-30", "2026-05-31")
    grid = {(area, day): [] for area in ("North Coast", "South Coast")
            for day in dates}
    for r in rows:
        key = (r["subject"], r["period_end"])
        if (key in grid and r["subject_namespace"] == "region"
                and r["source_id"] == r["perimeter"] == "frg.regional.portfolios"
                and r["issue_id"] == "2026-06-01"
                and r["metric"] == "frg.regional_loan_book"
                and r["measure_kind"] == "stock" and r["unit"] == "RUB"
                and r["frequency"] == r["period_kind"] == "as_of"
                and r["period_start"] == r["period_end"]
                and dict(r["dimensions"]) == {"product": "A"}):
            grid[key].append(r)
    return grid
```

For each list in `stock_grid(dataset.rows)`, zero matches mean **no row for these terms**. Several matches require an explanation before choosing one. For a single match check its status, value, scale and source as in section 4. If one region has two comparable amounts and the other lacks one, only the first regional change is supported. A change across products or reporting populations needs a separate basis.

## 4. Value, scale and interval

Read `value_status` together with `value`. For an automatically recognized matrix, inspect `self_describing_matrix` in the assessment qualifications. A reviewed layout or exact caller rules have their own scope and missing-value terms.

| Observation | Interpretation for the comparison |
| --- | --- |
| `reported` with decimal zero | A numerical zero, usable if the other terms agree. |
| `reported` with `value` of 25.125 and `scale` of 1,000,000 | The amount is 25,125,000 RUB when the unit is RUB. The token can be the text `25,125` with a decimal comma. |
| `dash` with `None` | A dash was supplied. The row does not establish a numeric amount. |
| `blank` with `None` | An interpreted position has no amount. For instance the other date on that row can be populated. |

Multiply each reported value by its own scale, using adequate decimal precision, before subtracting. With April at 25.125 million RUB and May at 25,250 thousand RUB, the same portfolio rose by 125,000 RUB. A blank April cell would leave the change open. Inspect `source_sheet`, `source_row`, `source_column`, `raw_token` and `evidence_ref` against the cited workbook when available. They can identify what to inspect even when the file itself is missing.

For regional issuance, read **both** `period_start` and `period_end`. The selection uses the end. A May 1–31 flow and a January 1–May 31 flow can both match May 31. They can coexist as distinct intervals. Adding them would count May twice if the year-to-date amount already includes May on the same basis. Check the measure, population, unit, dimensions and interpretation before comparing or combining periods. The domain's native alignment can preserve these rows without establishing equivalence to another publisher.

### What does a successful cell example establish?

The separate source example `frg_portable_route.py` supplies an exact rule for cell B2 of an invented portfolio workbook. Its issue is 1 May 2026. Its monthly stock is dated 30 April. A text amount passes through physical workbook and dataset encoding and decoding. With assertions enabled the example checks the first restored row's `raw_token`. It reports the size of the rendered JSON without reading the amount back from that product.

For an actual comparison check the exact workbook identity, rule, coordinates, period, amount, unit and scale. Do not reuse the rule for an unreviewed delivery just because its filename matches. If the amount belongs to a competing revision, [check which files the directory review covers](../02-Collection-and-decoding/03-Current-Frank-RG-archives.md#can-a-different-revision-of-the-same-issue-be-removed).

## 5. Why did the selection fail?

Locate the stage first. For an existing request inspect `item.diagnostics` and, when present, `run.manifest["step_failures"]`. A failure propagated to another goal can point back to the original producer. If the failure arose before a run, start from the rejected arguments or review.

- **Goal construction or preparation.** Check table, labels, duplicate dates, the exact issue and inherited retention. A wrong table can give `goals.invalid_compact_selection`. A table name used as a metric can pass this step and match nothing later.
- **Preflight.** For a new review on an already open writer, `space.preflight(request)` returns a review. Inspect `closed` and each entry in `items`, especially `goal_id`, `variant`, `action` and `reason`. A closed review can leave material validation pending. The member count here can be one table for many observations. A missing route can hide a rejected local revision or an unavailable entrance. Execution checks the binding again.
- **Supplied workbook.** For this entrance use matching material and a recognized filename. Check the actual format, series and issue together. Regional filename recognition starts with issues dated April 1, 2026. This is a rule about the filename. The economic dates come from the headers.
- **Automatic interpretation.** Check each populated sheet for one matching caption, one recognized unit above the header and the Region axis. The caption must also precede the header. Check the first 24 rows and 12 columns for these anchors. An unrelated populated sheet beside a valid one, repeated labels for the same dimensions, repeated periods on a sheet or a formula in an amount cell can prevent interpretation. A stock requires one date per value column. A flow requires an explicit interval. At least one value position per body row must be populated and the whole automatic interpretation needs at least one reported number.
- **Projection.** Compare exact labels, metric and end dates with the full table if it is available. The selector raises `frg.selection_outside_delivery` on an empty result or missing requested member. In the named execution path this ordinary exception can appear as just `ValueError`. That label by itself cannot identify the cause.

## 6. Reopen a receipt and check for retained rows

Use the original data space, run ID and goal key. Close the writer cleanly first. The reader needs an idle, consistent catalog. Stop on a recovery request, wrong space or inconsistent receipt. Choose an authorized recovery procedure separately.

```python
from stratbox.sdk import DataSpace

with DataSpace.read_only(root) as reader:
    if reader.space_id != expected_space_id:
        raise ValueError("Different data space")
    with reader.open_result("statistical.goals", run_id) as saved:
        goal = saved.goal(key)
        detail, = saved.coverage(key)
        print(detail, goal.uses("dataset"))
        print(saved.members(position="records", goal=key))
```

Supply `root`, `expected_space_id`, `run_id` and `key` from the original work. The read-only opening checks the run and its recorded output relationships. It does not read every member body. A logical value use has a digest and no member key. Closing the original result ends live access through that result. A new context around the receipt cannot revive it. The recorded port can give `goals.expired_lease` on `output("dataset")` even though the receipt opens.

### A whole table was retained

Use the run and key of the **unfiltered records goal**. The following narrower check expects one retained observation file for the portfolio example and a trusted source digest from the original inquiry. The row reader is an implementation-level Python import for this version.

```python
from stratbox.sdk import DataSpace
from stratbox.sdk.space.acquisition.records import read_records

def retained_rows(root, space_id, run_id, key, source_digest):
    with DataSpace.read_only(root) as reader:
        if reader.space_id != space_id:
            raise ValueError("Different data space")
        with reader.open_result("statistical.goals", run_id) as saved:
            goal = saved.goal(key)
            d, = saved.coverage(key)
            if (goal.outcome != "succeeded" or not goal.accepted("group")
                    or d["output"] != "records" or d["target"] != "frg.regional.portfolios"
                    or d["issue"] != "2026-06-01" or d["table"] != "regional_loan_book"
                    or d["edition"] != source_digest or d["regions"] or d["periods"]
                    or d["select"]):
                raise ValueError("Expected the whole portfolio table")
            ref, = saved.members(position="records", goal=key)
            meta = ref.metadata
            if (ref.member != "observations/part-0001.csv"
                    or meta["schema"] != "source-observations.v1"
                    or meta["writer"] != "observations.csv.2"
                    or meta["target"] != d["target"] or meta["issue"] != d["issue"]
                    or meta["source_sha256"] != source_digest
                    or meta["dataset_identity"] != d["ports"]["dataset"]
                    or not reader.store.check_members((ref,))):
                raise ValueError("Different or incomplete records edition")
            return read_records(reader, ref)
```

Use the returned rows with the same question as in section 3. This source read checks the bytes and decodes the typed CSV. A limited page would still require checking the whole table. A flow interval or dimensions can be returned as a list. A separate managed reuse also checks eligibility, including the method and material needed to reconstruct the dataset. Reading the rows alone cannot guarantee that reuse will succeed.

If only the filtered goal survived, look for a separately retained original or complete table tied to that edition. Verify the interpretation, issue and original scope before attributing a comparison to the earlier run. Without the matching evidence, leave the historical claim open. A new offline run can write a new receipt even with no requested retention.

## Related reading

- [Current Frank RG directory archives](../02-Collection-and-decoding/03-Current-Frank-RG-archives.md) covers selecting the original workbook and verifying a local ZIP before interpreting figures.
- [Current banking form results](01-Current-banking-form-results.md) covers a different task and its requested subjects.
- [Current SORS records](02-Current-SORS-records.md) explains how to check a derived regional balance.
- [Current work counts](../05-Execution-and-evidence/01-Current-work-accounting.md) distinguishes accepted work from the calls and outputs behind it.
