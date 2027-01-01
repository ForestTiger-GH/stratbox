# Current forecast editor in Strategy Box Windows

**The grid shows the loaded draft. The revision selector chooses a saved copy for export.** Changing that selector leaves the draft on screen. An earlier revision and a more recent draft can both be available in the same window.

This guide covers Windows `0.2.1` at `152986be` with its specified Stratbox `26.1221.2053` at `e16defe2`. It describes the local editor and expected exports. The control names below are English translations of the Russian interface. If you have only an exported workbook, start with section 5.

## Contents

1. Confirm which document is open.
2. Keep the intended period and scenario selected.
3. Check what an edit or paste would change.
4. Choose the draft or a stored revision.
5. Find the amount and check the whole workbook.

## 1. Which document is open?

Open the user menu from the avatar on the top bar and choose **Forecasts**. If the command is disabled, check that the application has an available workspace and a workspace root. The local forecast store is `.stratbox/forecasting.sqlite3` inside that workspace.

Enter the document ID and use **Open** or press Enter. Check the returned title, draft number and a known amount. **After an opening error the previous forecast can still be active.** If you opened A and then typed an unknown B, the field can say B while the table and export choices still belong to A. Stop before editing or saving. Open the intended ID successfully in the correct workspace. Two documents can have the same title.

To follow the example, consider a lending forecast created with **New lending forecast** and first year 2027. The editor supplies three years, a base scenario and an alternative scenario. Start with only these annual balances in RUB. There are no earlier facts or notes in the example.

| Scenario | Indicator | 2027 | 2028 | 2029 |
| --- | --- | ---: | ---: | ---: |
| Base | Corporate lending | 100 | 110 | 121 |
| Base | Retail lending | 50 | 55 | 60.5 |
| Alternative | Corporate lending | 100 | 120 | 144 |
| Alternative | Retail lending | 50 | 60 | 72 |

Assume the author sealed this version. We will call it R. The only later edit changes the base corporate balance for 2028 from 110 to 115.

## 2. Which period is under the cursor?

Before changing the layout, read the indicator, scenario and period together. Check them again afterward. The window tries to put the cursor back at the same row and column if both still fit. That position can belong to a different period.

| Periods shown | Columns | Second column | Annual 2028 |
| --- | ---: | --- | ---: |
| Years | 3 | 2028 | 2nd |
| Years and quarters | 15 | 2027-Q1 | 6th |
| Years, quarters and months | 51 | 2027-Q1 | 18th |

Count from the first period column. In the expanded window the year comes first, then its first quarter, then January if months are shown. On the corporate balance row, entering 115 at the old second position after expansion can create a **Q1 2027** amount while the annual 2028 balance stays 110. Select the column headed `2028` again. On a narrower grid the old position might be outside the table altogether.

A scenario change can leave both the indicator and the heading unchanged. Check the scenario box above the table, especially when both paths begin at 100. Only the corporate balance in this preset has quarterly and monthly detail. The other rows can show blank positions in the expanded layout.

## 3. What would the edit change?

**Read the displayed amount and the entry separately.** The grid displays the effective value. The editor for a cell uses the entered value, which can be blank. For example, an annual entry of 100 and a fourth-quarter close of 105 can coexist. If the calculated value controls the annual result, the grid can show 105 while editing reveals 100. The tooltip identifies the origin. Calculated and historical values use italics.

A blank direct edit of an editable cell removes its manual entry. A calculated value can remain. **Clear** sends the selected coordinates for removal of their entries. **Undo edit** applies an inverse change against the displayed draft version. A version conflict calls for reopening the right document and inspecting the saved values before repeating anything.

| Operation | How the destination is chosen | Check before accepting |
| --- | --- | --- |
| Paste | Starts at the current cell and follows the displayed periods and indicator order | Check the first and last headings, especially after expanding periods. |
| Paste by headings | Matches indicator IDs or unique titles and parses the supplied period headings | A valid monthly corporate amount can be targeted while only annual columns are visible. Expand the grid to inspect the result. |
| Either paste | Uses the active scenario and number convention | A blank is skipped. Zero is an entry. With the decimal-point convention, `7.5%` means `0.075` in a dimensionless growth row. |

Check the loaded document and scenario **before** opening the preview. The paste uses the loaded document ID for both preview and application. A different ID typed into the Open field does not redirect that paste. The change lines identify the indicator, period and before and after amounts. They omit the scenario ID. Check the change count, skipped count and findings. An applicable preview with a change permits application even when the resulting calculation still has errors that prevent sealing. Cancel to leave the proposal unapplied. If a warning appears after you apply, check the saved draft before retrying. Saving the change and reloading the calculation are separate steps.

**Check the actual clipboard fields.** With two period headings, a row containing one value and no second field leaves the second position untouched without counting a skip. A trailing tab supplies an explicit blank and adds a skip. A second trailing tab adds a third field and the row exceeds its bounds. An unchanged entry can also count as a skip. A matched count alone cannot show where the values landed. At the two number settings, `1,234` can mean 1.234 or 1234. Check the proposed amount itself.

**Check the last change before using Undo edit again.** Suppose a first edit set the 2028 corporate balance to 110 at draft 1 and a second set it to 115 at draft 2. Undo against 2 can give you 110 at draft 3. Undo against 3 can bring back 115 at draft 4. Each reversal is itself a new change. The button makes no undo request at draft 0. If another writer has changed the draft, reopen and inspect it before deciding what to restore.

For a cell with a calculation rule, the **Reference value** action offers comparison, the manual entry or the calculated result. Inspect which one should control the calculation before resolving a difference. The warning pane omits informational findings. A disabled **Seal revision** button can reflect a blocking finding in another scenario.

The **Note** dialog starts from the loaded draft. Cancel leaves it untouched. On acceptance only rows with nonblank text are returned. Emptying a row can remove a paragraph. Deleting it and adding the same words as a new paragraph can give it a different identity.

For the related direct Python calls in Stratbox `26.1229.1437`, see [clipboard and draft edits](../../02-Forecast/01-Import-and-comparison/01-Current-clipboard-and-draft-edits.md). The panel described here uses the earlier version named above.

For two differences on a single balance, check the rule IDs in the [workbook or Python evaluation](../../02-Forecast/02-Calculation-and-revision/02-Current-forecast-rule-checks.md#1-which-checks-belong-to-this-amount). A calculation choice can leave a separate closing check unresolved.

## 4. Which version will the button use?

Return to the annual example. After the change to 115, base corporate growth for 2028 is 15%. For 2029 it becomes `121 / 115 − 1`, about 5.22%. The last balance remains 121. The growth rows use ratios, so the first rate appears as 0.15 or its decimal-comma equivalent.

| Control | What it uses |
| --- | --- |
| Seal revision | The loaded draft ID and version. A successful seal refreshes the list and selects the returned revision. Identical restored content can return an earlier saved counter. |
| Export revision | The full ID behind the selected entry. The label shows a stored draft number and only the last eight characters of the ID. With no selected revision the command can return without a save dialog. |
| Export draft | The loaded document and its displayed draft counter. A later saved change by another writer can cause a version conflict. |

If R is still selected, **Export revision** can give you 110 while the grid and **Export draft** give 115. Changing the grid to the alternative scenario leaves that choice of R alone. The export can include both scenarios.

### A newer revision is missing

Suppose a second authorized writer to the same local store saved the change and sealed a new revision T after you opened the document. Before reopening, your draft export can fail on the old counter. Opening the same ID again can refresh the grid to 115 while the list still contains R and lacks T. The window rebuilds that list on the first successful load, a change of document or a successful seal.

Finish or cancel any pending edit. Open a fresh Forecasts window and load the document again. Choose the intended revision explicitly. If the other writer only saved the draft, a new revision may never have been made. Using **Seal revision** just to refresh a list can create an unwanted revision.

## 5. What did the workbook contain?

**Choose a different unused filename for each copy you want to compare.** Both Windows export buttons request replacement and subsequent verification. They supply no expected version of an existing destination. The direct Python interface has a different default. If you cancel the file dialog, the editor makes no export call. A name without a suffix gains `.xlsx`.

Start on `Basis`. Read B2 for `sealed` or `draft`, B3 for the document ID, B5 for the draft number in the exported document and B6 for the full revision ID on a sealed copy. A matching title or short selector suffix alone is insufficient.

On `Forecast`, locate the scenario, indicator and unit in the first three columns. **The period order differs from the expanded window.** For periods starting together the workbook places a month before a quarter and a quarter before a year. In this example D, E and F carry `2027-01`, `2027-Q1` and `2027`. With 17 periods per year, the annual columns are F, W and AN. Follow the actual headings if the document has other periods.

| Cell in this example | What to look for | R | Updated draft or T |
| --- | --- | ---: | ---: |
| W2 | Base corporate balance for 2028 | 110.00 | 115.00 |
| W3 | Base corporate growth for 2028 | 0.10 | 0.15 |
| AN2 | Base corporate balance for 2029 | 121.00 | 121.00 |
| AN3 | Base corporate growth for 2029 | 0.10 | 0.05 |

The 0.05 is the rounded ratio. Recover the exact comparison from 121 and 115. With this preset each export includes both scenarios, four indicators per scenario and the detailed periods even from a years-only view. Look through `Calculation trace`, `Basis`, `Checks` and `Note` before sharing.

### Why are there checks when the panel was clear?

There are 12 entered balances and eight calculated growth rates. For each scenario the twelve quarterly closings lack their final months, three annual closing comparisons lack their fourth quarters and the two first-year growth calculations lack a prior balance. That gives **34 informational findings** across the two scenarios. The panel omits them. The workbook includes them. All required annual balances can still be present.

The window does not present the returned storage receipt. After a warning or interruption check the actual destination and edition before another save. If the original effect cannot be established, leave it unresolved. The presence of a file alone cannot prove which attempt created it or who received it.
