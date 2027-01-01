# Current escrow history for housing project finance

**Check the issue, territory and measure together.** A June 2022 survey can satisfy the strict request with seven applicable measures on ten sheets. For one ordinary region only six of those measures require a number. Even a number on an extra sheet can fall outside the applicable definition.

This guide covers the managed `escrow_history` workbook in the Python SDK of Stratbox `26.1229.1437`, revision `8dd5bc5f`. It describes the local rules for `cbr.project_finance.escrow`. The household funding series `cbr.funding.escrow_accounts` has a different population. Examples use invented figures. The calendar describes how this version interprets an issue. It gives no publication deadline or assurance that the publisher supplied a file.

## Contents

1. Reopen the result and identify the workbook.
2. Check the requested dates and territories.
3. Find the measure and read its period.
4. Explain a blank or a missing number.
5. Check the evidence for a strict result.
6. Build a history from retained tables.
7. Follow a correction into other calculations.

## 1. Reopen the result and identify the workbook

Start with the exact data space, task name and managed run ID. A recent-results list can omit a partial or failed run. A file with the same name in the current folder can be a later edition.

Here `root` points to the existing space and `run_id` identifies the result to inspect. Use a session authorized to hold the local writer lease. Opening it can write local state even offline. To inspect an open space, use the body of the block with that session.

```python
from hashlib import sha256
from stratbox.sdk import DataSpace

with DataSpace.open(root, create=False, mode="offline") as space:
    result = space.open_result("escrow_history", run_id)
    receipt = result.manifest
    m = receipt.get("metrics", {})
    print(result.run_id, result.snapshot_id, receipt["outcome"])
    print(receipt.get("space_request"), receipt.get("reused_from"))
    print(m.get("requested_issues"), m.get("periods"), m.get("history_coverage"))
    for ref in result.product_refs:
        print(ref.member, ref.build, ref.sha256)
        if ref.member.lower().endswith(".xlsx"):
            data = space.read(ref)
            digest = sha256(data).hexdigest()
            print(len(data) == ref.size, digest == ref.sha256 == m.get("workbook_sha256"))
```

Reopening checks the recorded selection and its members. For the expected single XLSX require both checks to be true. Compare a received copy by computing the same digest on its original bytes before resaving it. If reopening fails, no matching product is present or a check fails, keep the run ID and the disputed copy. Resolve the discrepancy before relying on that file. A digest match establishes the copy. Read the rest of the receipt to establish what the copy covers.

A managed run may publish a confirmed workbook under a separate partial scope. Look at execution, coverage and product delivery individually. A failed request can still leave input evidence. For a failure check `failure`, `coverage.units_by_group` and `products` when present. Early failures can lack even the selection metrics. Missing evidence is a reason to stop the corresponding check.

### Which issue did the example reuse?

For the `export_escrow_history` example in Stratbox `26.1229.1437`, read `coverage_scope` before `goal_status`. Compare the 1–1,000 `requested_issues` to the request. With exact dates in bounds the example skips discovery when every date has a supplied entrance. Otherwise it checks the index. A window combines observed issues with retained or supplied dates inside the bounds. A date present only in retained input can therefore appear under `observed_index_window`.

For each date, check `source_files`. A supplied accepted dataset takes priority over an original stage, then a discovered asset. The accepted dataset must match the source and issue. A bad reference fails that date even when another entrance was supplied. Two discovered assets for one date require a choice before processing.

To interpret a partial result, check both controls. `continue_on_error` permits processing after specified issue failures. `allow_partial` permits the helper to proceed with a partial history. A caught failed issue with another successful date needs both permissions to reach rendering. Zero accepted issues always stops it. Check any supplied revision policy independently. Compare `failures`, `dataset_assessment` and the row periods in `dates`. A workbook reference can exist without a named delivery. Check `delivery_receipt` separately.

## 2. Check the requested dates and territories

Read the following fields in `m` from section 1.

| Field | Question |
| --- | --- |
| `coverage_scope`, `requested_issues` | Did the caller name the complete set of dates for this question? |
| `sources` | Which issues reached the calculation? For each, inspect `issue`, `entrance`, `accepted_use`, `sha256` and `findings`. |
| `periods` | Which survey dates became workbook columns? An unavailable issue can be missing here. |
| `regions_mode`, `geography_issue`, `regions` | Who supplied the row order and which exact labels were selected? |

Compare the dates with your intended list. The scope `explicit_requested_issues` checks that list alone. Both `observed_space_window` and `observed_index_window` leave the full publication set open. Even when all the columns you see are complete, another issue could be missing. Check discovery failures and ambiguous assets separately. Some publisher validation failures allow retained input with an outstanding check.

With `regions_mode="latest"`, the geographic basis is the **last requested** issue. Suppose you request 1 July and 1 August 2026 and only July is available. August still determines the geography. Without its rows there is no default workbook. To answer a narrower question, make a new explicit request. To keep both requested dates with a known set of names, choose `regions_mode="custom"` and pass the distinct labels as `custom_regions`. Take them from a verified `regions` sequence or the interpreted source rows. The reader normalizes whitespace, some dashes and the national total. Each label must occur somewhere in the accepted issues. A missing August still prevents a complete two-issue history.

## 3. Find the measure and read its period

The title is in A2. Row 4 has the survey dates, column A the territories and B5 the first data position. For releases, look for the note in A3 and the comments on the date cells. The table gives sheet positions starting at one. Use the exact field to find a measure in the receipt. Monetary figures here are in **millions of roubles**.

| Sheet | Field | Applicable survey dates, inclusive |
| ---: | --- | --- |
| 1 | `active_credit_contracts_count` | From 2020-11-01 |
| 2 | `active_credit_contracts_amount_mln_rub` | From 2020-11-01 |
| 3 | `debt_mln_rub` | From 2024-11-01 |
| 4 | `escrow_accounts_count` | All open accounts from 2020-12-01 through 2026-07-01 |
| 5 | `escrow_accounts_with_balance_count` | Accounts with a balance from 2026-02-01 |
| 6 | `escrow_balance_mln_rub` | From 2020-12-01 |
| 7 | `weighted_rate_federal_district_percent` | Districts and national total from 2023-02-01 |
| 8 | `average_rate_federal_district_percent` | Districts from 2020-04-01 through 2023-01-01 |
| 9 | `revealed_escrow_accounts_count` | Released accounts. Earlier cumulative series, monthly from 2026-08-01 |
| 10 | `revealed_escrow_amount_mln_rub` | Transferred funds. Earlier cumulative series, monthly from 2026-08-01 |

The ordinary survey date is the first of a month. Keep 2020-02-03 and 2020-03-02 as recorded. They supply no month-end stock. The earlier series retain separate `historical_` fields in the observations. For example, October 2020 can include accounts already closed. November distinguishes concluded and active contracts. An earlier balance can remain available in the evidence while sheet 6 has no eligible amount.

The two counts on sheets 4 and 5 coexist from February through July 2026. If July has 120 open and 90 funded accounts and August has 99 funded accounts, the comparable count rose by 9, or 10%. The change from 120 to 99 does not measure a decline in all open accounts.

### Which month do the releases cover?

Inspect `revealed_accounts_period_basis` in the relevant source entry for **each** release field. The reader distinguishes a current qualifier, including one in parentheses, from a notice announcing a future change.

- `cumulative_start_unspecified` gives an accumulated amount with no established start. The July 2026 column alone cannot supply June's flow.
- `preceding_calendar_month` on 2026-08-01 covers 1–31 July. The monthly wording must be present on that field. If only the count has it, a numeric transferred amount with the earlier basis gives `basis_conflict`. Do not divide that amount by the monthly count.

A numeric Excel rate stored as 0.04675 with a recognized percentage format becomes 4.675 percent. A plain 4.675 already in percent stays 4.675. Check the underlying value if a sheet displays fewer decimals.

## 4. Explain a blank or a missing number

Use `selected_coverage`. The following lookup assumes the receipt includes the requested issue. For a different question, replace the date and field.

```python
day = "2026-08-01"
field = "debt_mln_rub"
detail = m["selected_coverage"][day]
if field in detail["not_applicable"]:
    print("Outside the issue definition")
else:
    counts = detail["metrics"][field]
    print(counts["required"], counts["reported"], counts["missing"])
    print(counts["statuses"])
    print([x for x in detail["missing_examples"] if x["metric"] == field])
```

The example list stops at twelve for the **whole issue**. Use the counts even when the filtered list is empty. To find a particular cell, match source subject, reporting date, row kind, metric and basis. In a retained observation inspect `value_status`, `value`, `raw_token` and `evidence_ref`. The reference identifies the source bytes, table, row and column. The token describes a decoded cell. Recover the exact original for a dispute over formatting.

- **Required** equals the selected territory count less inapplicable rows and qualified withholding. **Missing** equals required less reported. A reported zero counts.
- A regional debt cell qualifies as `withheld` when the field exists, the cell is blank or marked withheld, and that row reports a whole active contract count from 0 to 9. An absent debt column, a dash, a missing count, a negative count or 9.5 cannot establish that exception. A blank at 10 remains a gap. District and national totals have no such exception.
- A missing row or field can give `absent`. A blank, a dash and an unreadable token have different evidence. An unresolved formula or an unparsed value can give a missing observation and a source finding. A displayed marker supplies no number. A release with an incompatible basis fails the period check even if a number is present.

For four selected regions suppose the first reports debt of zero, the next two have blank debt with 9 and 10 active contracts respectively, and the last has a dash with 3 contracts. There are four positions, one withheld, three required, one reported and **two missing**. Replacing the dash with an empty cell reduces required to two and missing to one. Removing the entire column instead leaves all four absent.

### Which observation explains this cell?

If this run selected the native table, the following lookup uses the version-specific Python row reader. Supply the exact `subject` from `m["regions"]`. Use the `day` and `field` above. A single missing or ambiguous source or file stops the lookup at the corresponding unpacking step.

```python
from stratbox.sdk.space.acquisition.records import read_records

with DataSpace.open(root, create=False, mode="offline") as space:
    saved = space.open_result("escrow_history", run_id)
    source_row, = (s for s in saved.manifest["metrics"]["sources"] if s["issue"] == day)
    table, = (r for r in saved.records_refs if r.metadata["issue"] == day
              and r.metadata["target"] == "cbr.project_finance.escrow")
    meta = table.metadata
    if (meta["schema"] != "source-observations.v1" or meta["writer"] != "observations.csv.2"
            or meta["source_sha256"] not in source_row["sha256"]):
        raise ValueError("Different survey input")
    for row in read_records(space, table):
        if (row["subject"] == subject and row["reporting_date"] == day
                and row["metric"] in {field, "active_credit_contracts_count"}):
            print(row["metric"], row["value_status"], row["value"], row["raw_token"],
                  row["evidence_ref"], row["period"], dict(row["dimensions"]))
```

Check the count on the same row of the same original. If the count is present and the debt observation is absent, a small count cannot supply the missing column. A repeated or conflicting coordinate needs investigation. If the workbook has no associated table, use its exact accepted evidence or original where available. Reading a newly selected table by date alone could silently change the edition.

### Why does the source report no missing measure?

A single value anywhere in the issue can keep a code out of that source's `indicators_not_observed`. The top-level `m["indicators_not_observed"]` checks for incomplete measures across the selected coordinates. One selected region can have a gap even if another region has a number on the same date.

In June 2022 the eligible sheets are 1, 2, 4, 6, 8, 9 and 10. For a district, an ordinary region and the national total together that is seven measures and **19** required numbers. Only the district needs sheet 8. For the region alone sheet 8 has zero required entries. Across issues, `applicable_indicators` contains a code if it has a positive requirement anywhere in the selection. Counting tabs or populated cells gives a different answer.

## 5. Check the evidence for a strict result

The receipt's `coverage.fulfillment` connects the calculation to the operation that assessed membership. Look for its three records. The population checks issues, the basis checks the geography issue and the measures check complete indicators. A custom list has no geography issue to prove. Its empty basis can be complete and lack a geography inventory link. Check the actual names separately.

```python
evidence = receipt["coverage"]["fulfillment"]
keys = ("run_id", "scope_id", "rule_id", "phase",
        "basis_identity", "expectation_identity")
records = evidence["records"]
roles = {"publications": "population", "geography": "basis",
         "workbook_indicators": "measures"}
if len(records) != 3 or {r["rule_id"] for r in records} != set(roles.values()):
    raise ValueError("Incomplete coverage evidence")
for row in records:
    print(row["rule_id"], row["status"])
for group, link in evidence["inventory_links"].items():
    matches = [r for r in records if tuple(r[k] for k in keys) == tuple(link)]
    if len(matches) != 1 or matches[0]["run_id"] != evidence["run_id"]:
        raise ValueError("Unresolved coverage link")
    if matches[0]["rule_id"] != roles[group]:
        raise ValueError("Unexpected coverage role")
    print(group, matches[0]["status"])
```

Use this check when fulfillment was recorded. Expect `population` for `publications`, `basis` for `geography` when requested and `measures` for `workbook_indicators`. Require a link for each of those groups present in `receipt["coverage"]["groups"]`. Compare the linked run to the coverage operation. The outer task has its own ID. The page's `complete` flag concerns the returned evidence page. Inspect each record's status.

A strict history requires all three statuses to be `complete`. Then check the selected rows, source assessments, `history_coverage`, `history_findings`, execution and confirmed file. The view rechecks the displayed values and the actual issue set. An additional unrecognized heading can leave a source partial despite all requested numbers being present. A strict workbook can also fail at the limit of **1,000,000 observations**. The limit counts accepted rows across issues before the territorial filter. Reducing the number of selected regions alone cannot resolve it. A smaller issue list changes the question.

## 6. Build a history from retained tables

Use this route only when a new managed run is intended. It requires compatible local records for the exact issues. The example uses the same plan for preview and execution. It can restore files, write execution evidence and publish an XLSX under `wiki`.

```python
from stratbox.sdk import DataSpace

with DataSpace.open(root, create=False, mode="offline") as space:
    plan = space.prepare(
        "escrow_history", issues=("2026-07-01", "2026-08-01"),
        records_only=True, allow_partial=False,
    )
    review = space.preflight(plan)
    print(review.summary())
    if review.gaps:
        for item in review.gaps:
            print(item.issue, item.action, item.reason)
    else:
        run = space.run(plan)
        print(run.run_id, run.outcome, run.snapshot_id)
        print(run.manifest.get("reused_from"), run.manifest.get("reuse"))
        print([ref.member for ref in run.product_refs])
```

Use the printed ID in section 1. Supply distinct ISO dates inside any specified bounds. Omitting `allow_partial` permits partial results. A clear preview can indicate an already published edition or suitable local inputs. It cannot certify the eventual cells. Repeat preparation after reopening the session.

### Which files can change?

| Intended result | Managed choice |
| --- | --- |
| One local survey original | Use `space.run("operation.series.acquire", target=source, issue=day)`. |
| Native survey table | Use `space.run("scenario.series.refresh", target=source, issue=day)`. With a suitable delivery, `retain_original=False` permits retaining the table without a new original. |
| History from fresh inputs | By default the managed history can retain originals, records and the final workbook. |
| Fewer new intermediate copies | On `escrow_history`, set `save_originals=False` or `save_records=False` independently. Both false can still produce a workbook. |
| Local records as the only source | `records_only=True` switches both saves off. A missing table cannot be filled by the original on this route. |

Here `source` is `"cbr.project_finance.escrow"` and `day` is the survey date. For a permitted manual delivery, `space.incoming(source)` gives the intake directory. Examples are `01102020.html` and `01062022.xlsx`. Use the intended source and date throughout. Intake and refresh are separate operations from inspecting an old result.

Inspect `original_refs`, `records_refs` and `product_refs` as selected members. They can include pre-existing files. A records reference has its own CSV digest. The `source_sha256` in its metadata identifies the original. Check that against the source entry's digest list. For a local records read the library also checks the dated interpretation, layout, dataset identity, lineage, issue dates and validation of the recovered rows.

### Did the calculation run again?

If `reused_from` names an earlier run and `reuse.computed` is zero, the new receipt can describe the same verified product and carry earlier metrics. Follow the earlier run before attributing work. Otherwise inspect each source's `entrance` and `reused`. A reused `managed_records` input can feed a newly prepared view. The rendering step can itself recover a retained workbook. Inspect `durable_reuse` when present. None of these observations alone establishes a fresh publication check.

## 7. Follow a correction into other calculations

Preserve the old run, snapshot, source digest and workbook before comparing a correction. Ordinary local selection considers delivery order. A repeated delivery can put earlier bytes back in force. The `revision_policy` choice cannot instruct the records reader to skip a damaged latest delivery. If the exact table is unavailable or incompatible, check for a restorable copy of that member. Otherwise obtain an authorized source and prepare a separate interpretation. Explain any changed dates or labels before treating it as comparable.

| Symptom | Check before using the replacement |
| --- | --- |
| Intake rejected | Compare the issue with the filename and dates before the header. Check for one matching table, the dated earlier layout or the later subject header and at least five recognized measures in the first 25 rows. Check row width and the district, region and total rows. |
| Numbers remain but strict use fails | Review unknown headings, duplicate measures, wrong percent units, dates and unreadable values. Isolation of some unrecognized regional layouts does not authorize conflicting dates, duplicate fields or units. |
| Regional workbook differs | The regional reader uses the preceding month end for eligible first-day observations, admits district rates only and requires explicit comparable monthly releases. The two Arkhangelsk perimeters can fill one planned slot, as can the two Tyumen perimeters. An ambiguous boundary can remain pending with its candidates and coordinate. |
| A regional snapshot refuses old records | A pinned incompatible interpretation fails. An unpinned selection can use a verified original of the same byte edition where available. Without eligible evidence the issue can remain missing. Preserve the pin for the original question. |

The separate `command.observations.align` works from native observations. From November 2020 it can bind sheet 1 to `cbr.project_finance.active_contracts` in individual contracts. From December 2020 sheet 6 can bind to `cbr.project_finance.escrow_balance` in billions of roubles. For example, 12,345.6 million becomes 12.3456 billion. The source fields remain available. A reported 12.25 in a count field can satisfy a numerical presence check and fail the whole-contract rule. Unresolved subject identities can remain local with partial alignment or cause a refusal when all mappings are required. Apply the conversion once to the eligible native input.

## Related reading

- [Check the caller and its managed parameters](../01-Discovery-and-preparation/02-Current-analytical-task-catalogue.md#3-check-what-survives-in-a-managed-plan).
- [Identify the work behind a reused workbook](../05-Execution-and-evidence/01-Current-work-accounting.md#6-which-run-produced-this-workbook).
- [Check the geographic reference and reporting rows](../02-Collection-and-decoding/02-Current-reference-readers.md#5-geography-and-reporting-rows).
- [Recover a file in a working profile](../07-Monitoring-and-recovery/04-Current-file-repair.md).
