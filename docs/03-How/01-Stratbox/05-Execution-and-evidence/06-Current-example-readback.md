# What did the local example reopen?

**Identify the object read by the final cell.** A second calculation from retained records can succeed after a different copy of the ZIP has been delivered. A workbook check can also succeed while the underlying edition is explicitly partial.

This current guide follows the five data examples in `examples/notebooks/checks` at `9340d34e`, Stratbox `26.1229.1437`, with the original cells in order and assertions enabled. The figures below come from synthetic inputs. For setup or the start notebook, [identify the source and run directory](05-Current-local-notebook-checks.md#2-locate-the-code-and-the-data).

## Contents

1. Distinguish a population stock from a saved average.
2. Reopen calculated budget flows.
3. Check lending records in a second space.
4. Compare a register date with the panel date.
5. Check the three regional workbooks at receipt.

## 1. Population

In `01_Population`, the demo reads one bulletin. It checks 87 rows in each table and the fields `region`, `total`, `urban` and `rural`. The first stock is 501 at 1 January 2024. The first annual mean is 500 for 2023. Some regional perimeters overlap. Adding all rows would count some people more than once.

With `SAVE_MEAN = False` both tables can still be displayed. Only the stock is retained for export. The final request reads records, compares the stock and checks 87 urban observations dated 1 January. It checks for no admitted fetch or extraction. This gives no evidence that the mean was reopened. Check the second member separately if you need it.

The hosted archive choice requires the expected size and digest of the specified bulletin. A failed check stops that route. A local file chosen by the user needs its own edition evidence. The demo supplies synthetic counts.

## 2. Federal budget

In `02_Minfin`, keep the publication date separate from the months. The demo labels the issue 9 October 2026 and measures January and February 2011. For a local file supply its actual `ISSUE`.

| Cumulative figure | January | February | February alone |
| --- | ---: | ---: | ---: |
| Income | 100 | 210 | 110 |
| Spending | 90 | 195 | 105 |
| Balance | 10 | 15 | 5 |

Check that 110 less 105 agrees with 15 less 10. Identify the series before comparing numbers. The final cell reopens the calculated records by the saved reference and compares the ordered values. An exchange of labels between two equal values could escape that comparison alone.

`SAVE_MATRIX` controls retention of the reported matrix. `SAVE_ORIGINAL` controls the source. The export takes retained records and adds an overview from memory under `wiki/budget-overview.csv`. This entry can exist without a managed publication of the overview. Keeping the original at the source adds no original to that ZIP. Preserve the full local data directory for managed replay.

## 3. Corporate lending

In `03_CBR_Lending`, check the escaped sheet names. The demo contains an unusual space, a hidden sheet and a note. Look for debt and overdue amounts in rubles from the same edition. The example expects two record references and one admitted extraction.

The fourth section writes the ZIP from `package`. The fifth imports **the bytes in that variable** into `second-space`. Changing or losing the disk file after the first step need not affect the import. Check the file actually received. The five members of the two-table export are two CSV files, their two matching descriptor files and `manifest.json`. Check the expected names, order and contents against the sender's selection. The reader also has a path for input without a manifest, so import success alone cannot establish receipt of this exact export.

The import validates the package before retaining groups one at a time. A bad second descriptor can stop it before the first retention. A later storage failure can leave the first group in place. A failure while checking the result of a write can even leave that write effective. Inspect both retained groups before repeating the import. A repeat in the same folder is no longer a comparison with an empty space.

For the demo, 125.05 divided by 1,250.5 is 10%. The row with two zeros has an unavailable share. The aligned view expresses 1,250.5 million as 1.2505 billion and maps the 1 July 2026 heading to the 30 June close. Keep the original heading with the interpretation.

## 4. Legal entities and small businesses

In `04_FNS`, a boundary on 1 December 2026 selects the small-business observation on 10 November 2026. Preserve both the observed issue and the additional aligned date. A boundary on 1 January uses the preceding December. File mode requires both the register JSON and the legal-entity ZIP.

The example requests legal and micro-enterprise columns, a register, a panel and a package. Check each outcome. The panel permits incomplete coverage. The offline return compares panel bytes rebuilt from records. The exported ZIP selects the register group and the panel. Inspect both at the destination. For a saved application result see [the register panel and file offers](../06-Edition-and-delivery/03-Current-register-panel-and-file-offers.md).

## 5. Regional books

In `05_Regional_Mart`, the demo supplies one legal-entity row and expects a **partial** result. It checks three workbook members and counts their sheets. Each count includes one contents sheet.

| Profile allowed here | Sheets per book | Sheets across three books |
| --- | ---: | ---: |
| `ru-core` | 81 | 243 |
| `ru-core-escrow` | 91 | 273 |

The [full regional profile](../06-Edition-and-delivery/04-Current-regional-period-books.md#1-choose-the-calculation) also has 273 **measure** sheets across the set. Its total including navigation is 276. This local example accepts only the two profiles in the table.

The final cell opens the saved run by ID and compares workbook names and digests with those recorded earlier. It adds `coverage.json` to the earlier in-memory workbook collection and writes that collection to the ZIP. A change to a workbook in memory could leave the saved run unchanged.

For a received copy, check the following before relying on it.

1. Match the run, profile, outcome and missing inputs to the original evidence. Check the expected three workbook names and the coverage file. Reject unexplained extra or repeated members.
2. Compare the digest of each actual workbook under its own name with the original run evidence. An internally readable ZIP can contain different bytes. If you have only the enclosed list, limit the claim to agreement within that copy.
3. Check the needed cells, units, dates and qualifications in the matching book. Preserve any gaps when quoting it. For an interrupted exchange, [recover the original run](../06-Edition-and-delivery/04-Current-regional-period-books.md#6-recover-after-a-lost-reply) before requesting a new calculation.
