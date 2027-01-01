# Which dates do the four industry workbooks cover?

**Match the original files by issue day. Then check the economic period on each sheet.** A pair dated 1 January 2026 gives balances on that date and new lending during December 2025. The same issue day can never turn that monthly flow into a January balance.

This guide covers `export_industry_histories` in the source example `examples/tasks/industry.py` at `9340d34e`, Stratbox `26.1229.1437`. It describes the requests the example makes. Keep the four returned histories with the workbooks. A recipient who has only the displayed cells will need more evidence to check a regional breakdown.

## Contents

1. Identify the selection and prepare the originals.
2. Check regional names, dates and gaps.
3. Distinguish the published total from APK.
4. Recover after a partial delivery.
5. Read a timing report within its scope.

## 1. Which selection are you using?

The [trial notebook](../05-Execution-and-evidence/04-Current-notebook-steps.md#1-check-the-final-selection-and-environment-in-cells-1-and-2) can request 1 January 2026 for debt and 1 August 2026 for issuance. The analytical task accepts separate family selections. Those two files alone supply no shared day for this example. Check the actual request before looking for a missing workbook.

For the four-book example use a compatible [source copy](../01-Discovery-and-preparation/05-Current-library-copy.md) containing the example and an open `StrategyBox` session. Prepare the following inputs.

1. Choose the required issue days independently of successful reads. Supply `expected_issues` as a nonempty increasing sequence of distinct dates such as `2026-01-01` and `2026-02-01`. Use the first day of each month. The helper checks ISO spelling and order up front. Later stages also check the source date and period.
2. Supply one `IndustryIssue` for each pair of family and day. Give it the family, ISO day, original `Material` and explicit source filename. For January use `01_05_A_Debt_corp_20260101.xlsx` for `debt` and `01_04_A_New_loans_corp_20260101.xlsx` for `issuance`. For February change both dates to `20260201`. Preserve the original names and bytes. A renamed file can disagree with the period inside it.
3. Set `revision_policy` to a `RevisionPolicy` with the same `expected_issues`. With its ordinary defaults, equal duplicates in history may coalesce and conflicts are rejected. At input even two identical files for the same family and day fail the inventory check. To compare two source editions, preserve separate inventories and run each against its own selections.
4. Choose the geography rule in §2. Pass the session and the supplied issues to the helper with those settings. Omit `destination` for returned products alone. For named copies, review the eight write requests in §4 first.

A missing, extra or duplicate pair or a mismatch with the policy stops the helper before its first library call. A wrong source identifier on an individual material or an unexpected issue returned from a refresh can surface much later. Compare the returned `originals` by family, issue, identity and filename with the independent inventory.

## 2. Why did a region move or a cell disappear?

Read the dates in row 3. Look for day, month and year on debt sheets and month and year on issuance sheets. Two chosen days years apart still give two observations. The span in a subtitle cannot establish that the intervening months were requested.

| Geography setting | Which description appears beside the values? |
| --- | --- |
| `strict` by default | The region's label, kind, parent and position must agree across the dates where it appears. Even a change of position alone can stop the view. |
| `latest` | Each region uses its own last observed description in the selection. |
| `as_of` | Supply `geography_date`. Each region uses its last description on or before that date. A region with no eligible description blocks the view. |

Two descriptions of the same region on one day conflict under every setting. Suppose a name changes in June. A May geography cutoff can show the older name next to a June amount. The cutoff controls the description. To establish what was known in May, check the history selection and the dates when revisions became available separately.

Compare the subjects and dates in each history with the expected roster. A region absent from one sheet throughout can have no row there. At a particular date a missing row and an empty value can both produce a blank. Check the value status and source evidence before computing a change. The normal four books omit a geography history sheet. The amount display uses whole millions of rubles. Values of 10.1 and 10.2 can look the same. Use the underlying observations for arithmetic.

## 3. Which total is this?

For every original the example takes `total` from the publication and selects `apk` after calculation. Each book covers one of those metrics. Within each book the total currency sheet covers all denominations for that metric. **The total currency sheet in an APK book is still an APK amount.** Check three scopes in each book, rubles, foreign currency with precious metals, and all denominations. Debt has outstanding and overdue sheets for each scope. Issuance has one sheet per scope.

For a matching region, issue, measure and scope, add food including beverages and tobacco, agricultural and forestry machinery, wood products and the broad agriculture, hunting and forestry category. Its agriculture and hunting subgroup with related services is already inside the broad amount. The regional calculation needs this subgroup as evidence even though adding it again would double count it. Preserve both the source and calculation references. A missing subgroup can leave an arithmetic sum but defeat the breakdown.

Before relying on an overdue split, **subtract the subgroup on both sheets**. In millions, let the broad balance be 10 with 8 overdue, and the subgroup 9 with zero overdue. Both individual comparisons pass. The remainder has 1 outstanding and 8 overdue. Adding 10 of entirely current wood gives 11 and 8 for the combined forestry grouping and hides the discrepancy. The individual and combined checks alone cannot rule this out. Withhold the split on those reported amounts and inspect the source cells, units, edition and rounding. The [regional acceptance conditions](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#3-a-check-inside-a-difference) explain the intended test. A rendered workbook gives no assurance that this extra check passed.

## 4. Which copies may exist after a failure?

With a destination, each book first goes to `retained` below it. A separate `create_only` request then places the named copy at the destination. The example works in this order.

| Order | Name | Sheets |
| --- | --- | ---: |
| 1 | `TOTAL_debt.xlsx` | 6 |
| 2 | `APK_debt.xlsx` | 6 |
| 3 | `TOTAL_issuance.xlsx` | 3 |
| 4 | `APK_issuance.xlsx` | 3 |

The helper returns the collection after the last book. An error on the first issuance original can follow both debt deliveries. A conflict with different bytes at the third name can leave its retained product alongside two earlier copies. An exception gives no assurance that all earlier writes were undone.

Preserve the original request. For each name check its retained reference, the destination in the same storage scope, the actual bytes and any available receipt. Matching existing bytes can satisfy `create_only` without creating a new file. Different bytes block that copy. Leave them intact and resolve which edition is wanted before choosing a fresh destination. If a reply was lost, [check the outcome](../06-Edition-and-delivery/02-Current-product-delivery.md#5-what-can-i-do-after-losing-the-reply) for each affected file. These four requests have separate outcomes. Count the collection as received only after checking all four copies against the intended products.

## 5. How long did it take?

An `industries-benchmark.json` report measures the refresh of local originals. It takes the first matching paths in sorted order up to the optional limit **per family**. For January, April, May debt and February, April, May issuance, a limit of two selects only April in common. Compare the listed names, digests and dataset identities with the intended inputs. Confirm the report belongs to this attempt. A later failure before the final write can leave an old report in place.

The clock starts after each file has been read and its issue parsed. It includes material construction and the refresh call. Row counting, recording the digest, closing the result and writing the report fall outside it. Each family has a summed time and a median per file. Neither reveals the slowest file. Calculation, history, rendering and delivery require separate evidence before quoting a time for the four books.
