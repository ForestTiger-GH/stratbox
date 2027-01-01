# Which sheet did the Excel example read?

**Both example readers interpret `--sheet 01` as index 1, the second sheet.** If the first sheet is named `01`, both readers can agree on the wrong table. Check the actual tab, the stored values and the complete area you intend to use before comparing outputs.

This guide covers the four local dataframe examples in the Stratbox `26.1229.1437` source edition and the library's spreadsheet dispatcher. It describes technical file access. A publisher issue, an accepted dataset and a delivered product each need separate evidence.

## Contents

1. Select the intended tab.
2. Check what the reader actually loaded.
3. Identify the writer and file format.
4. Recover after a write with no reliable reply.

## 1. Select the intended tab

Both `ioapi_read_excel_example.py` and `pandas_read_excel_example.py` first try to convert the argument to an integer. A conversion failure leaves the string as a name. The default `0` means the first sheet. Quoting the text `01` in the shell still passes the same characters to this conversion.

Suppose the tabs in order are `01` and `Rates`. They have the same columns and six data rows. The first five amounts are identical. The sixth amount is 19 on the first tab and 91 on the second. Both examples can show the same dimensions and preview while missing the only difference.

For an authorized local workbook, confirm its version, tab names and order separately. To request a numeric name literally, pass a string directly to the reader. Here `path` is an existing local workbook and the selected sheet contains an `Amount` column. This example reads data without saving it.

```python
from pathlib import Path
from stratbox.core.formats.spreadsheets import dispatch
from stratbox.core.storage.filestore import LocalFileStore

source = Path(path).resolve(strict=True)
store = LocalFileStore(str(source.parent))
frame = dispatch.read_df(source.name, store=store, sheet_name="01")
if len(frame) != 6 or "Amount" not in frame.columns:
    raise ValueError("Check the selected table")
last_amount = frame["Amount"].iloc[5]
```

With a single header row, no skipped rows and the stated values, expect 19. Passing the integer `1` instead selects `Rates`. These are positions in the loaded table. A header or blank row can change their correspondence to worksheet coordinates. Compare the business keys and full requested area as well.

## 2. Check what the reader actually loaded

The direct pandas example sends its path and selector to `pandas.read_excel`. The library example resolves the local path, uses its parent as the file store and sends the leaf name to `dispatch.read_df`. Both examples print dimensions and at most five initial rows, omitting the dataframe index.

The dispatcher reads a bounded body, profiles its actual contents and checks the cost of loading it. The packed file ceiling is 128 MiB. A smaller available budget, archive structure or materialization limit can stop a smaller file. The example sets no expected format. A matching suffix cannot establish that the workbook content is acceptable.

The profile selects the decoder. Check the available dataframe and format dependencies, including the legacy or binary reader when needed. The dispatcher refuses caller overrides of `engine`, `engine_kwargs` and `storage_options`. With the openpyxl decoder it requests read-only, data-only loading without retaining external links. A returned formula result can be a previously stored value. A blank can reflect an absent stored result. Neither establishes that the formula was recalculated for this issue. Obtain separate formula and calculation evidence if the decision depends on it.

## 3. Identify the writer and file format

The two writing examples create a new table with columns A and B. The three pairs are 1 and one, 2 and two, 3 and three. Both omit the index. The direct pandas example delegates to `DataFrame.to_excel`. The library example uses `dispatch.write_df` and routes by suffix.

| Requested suffix | Dispatcher route in this edition |
| --- | --- |
| `.xlsx` | Creates a workbook with default sheet `data`, applies the writer's style and width choices and serializes with literal text handling. |
| `.xlsm` | Calls the same XLSX writer. The example supplies no prior macro project to preserve. |
| `.xls` | Requires the optional legacy writer and a compatible dataframe backend. A recognized suffix can still lead to a writer error. |
| `.xlsb` | Writing is explicitly unimplemented. Reading a binary workbook cannot establish write support. |
| Other or absent | Falls back to the XLSX writer. The requested name can mislead a later reader. |

To verify the sample table, compare both header cells and all six data cells in order. Even that check on the active tab leaves other sheets, formulas, styles, macros and the identity of an earlier destination open. These examples create a table from values. Keep the original workbook separate.

## 4. Recover after a write with no reliable reply

The library example can replace an ordinary local destination. The local store stages bytes and can commit the replacement before the independent byte check finishes. A failed reply can therefore coexist with the new file. The example's printed dimensions come from its input dataframe.

Preserve the current destination and any prior version before considering another write. Compare the actual format, sheet, rows and expected byte identity where available. If only the intended cells are known, report that comparison and leave exact byte identity open. No result here demonstrates a registered delivery or identifies the writer of identical bytes.

If you have a content reference, [check the retained stage](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#what-survives-a-local-source-example). For a [named delivery](../06-Edition-and-delivery/02-Current-product-delivery.md#1-what-was-recorded), recover the original record before considering a repeat.
