# Compact records and table identity

**Keep each distinction where a reader can still apply it.** A date, a table name and a unit that govern an entire file can be stated once. A currency that varies between amounts has to remain associated with each amount. A source location needed for an audit can stay outside the statistical rows. These choices can change when a reader takes an extract.

Consider the **records** stage, where an analyst can already read structured observations and still has work to do before combining them. The examples below test how much information can move out of the rows while the table remains easy to recognise, use and check. They describe the evidence needed for those uses. The filenames illustrate one family and a possible convention for another.

## Contents

1. Choose between two tables bearing the same date.
2. Place the information that identifies a number.
3. Reconstruct a source position after removing a column.
4. Decide how much harmonisation a table can carry.
5. Check what survives a copy, a correction or a change of purpose.

## 1. Two tables bearing the same date

An archive of Bank of Russia office counts keeps two related series in the same year directory. On 1 December 2026 both names occur.

| File | What one detail row describes | Meaning of the date |
| --- | --- | --- |
| `2026-12-01_OFFICES.csv` | One credit institution in a region | Day of an automated capture at UTC+03. Earlier contributions to this series can instead carry a supplied historical label. |
| `2026-12-01_OFFICES-REG.csv` | A published territorial aggregate, without the bank breakdown | Official monthly reference date, the first of the month. |

The full designation selects the series. A search for the day or for the word `OFFICES` finds both. The shared directory lets a reader discover the pair in one visit. A new directory per table adds little here. Separate access rules or very large independently used partitions could justify a different division.

The daily collection can contain gaps and repeated content. Keeping three dated occurrences of identical records can answer the question “Was this observed on three days?” if the captures are established. Keeping only one copy of the bytes can also work if the three occurrences remain identifiable. An old date label alone cannot establish the exact time of collection. A capture at 01:00 on 1 December at UTC+03 falls on 30 November at 22:00 UTC. Neither calendar label supplies an official reporting instant.

Imagine that two banks have four and six sites in the region on the collection day. The monthly table gives ten. One site could have closed and another opened between the reference instant and collection. The monthly definition could also include a category outside the bank breakdown. The equality 4 + 6 = 10 establishes neither common membership nor identical coverage. The monthly table can contain national and nested territorial figures as well. Adding every line may count the same sites twice. The pair belongs together for discovery. A comparison requires its own evidence.

## 2. Where a qualification belongs

Suppose an entire table gives closing balances in thousands of RUB for one day. The following invented file, `2026-12-31_BALANCES_RUB_thousands.csv`, uses the date as the reference day. Its table definition specifies that branch identifiers are text and each row refers to one branch.

```csv
branch,area,balance
0007,North,100
0008,North,120
0011,South,80
```

With a unique table definition and a checked association between name and body, the first row gives 100,000 RUB. The name describes every amount. Within the table, North occurs twice because it describes two different branches. Suppressing the second occurrence would require a reliable grouping convention. Keeping the area visible supports filtering and sorting. A job number, a processing timestamp or a sentence about the import would provide no extra information about these balances.

Ask two questions about a field. Could it vary in an admissible table? Would a change affect the reader's answer? Try removing it and constructing two legitimate readings of what remains.

| Scope of the distinction | Economical representation | A change that defeats it |
| --- | --- | --- |
| One whole issue | A readable table designation, date, stable scale or currency in the name, with the applicable definition | The name changes, or two corrections have the same name. |
| One measure | A heading such as “balance in thousands of RUB” beside “offices in units” | A transfer keeps the digits and discards the headings. |
| A row or group | The branch, a varying currency or a meaningful territory in the visible data | A sort separates a row from an implicit group label. |
| An exceptional cell | A distinct value state or a qualification tied to that cell | An empty field now stands for both an unavailable and an unparsed amount. |
| Evidence for a challenge | A separately recoverable link to an issue, field and source location | A new ordering is used with the old positional link. |

Append an identically shaped file in thousands of USD. The original filenames may both survive in a list. Without the membership of each block, a row `0007,North,100` now has two readings. Retain the block boundaries and their meanings, use separate qualified columns where appropriate, or carry the currency with the rows in the combined extract. A recipient who receives a single row needs the applicable context too. Recovering a currency does not supply an exchange rate or a valuation date.

A long exchange table with repeated qualifiers makes arbitrary rows easy to detach. A bare matrix is cheap to read in a fixed application with a reliable dictionary. A compact, named table avoids repeating fixed text while preserving recognisable columns. In a file of 10,000 rows, adding `2026-12-01,OFFICES,` to every row would add 19 ASCII bytes per row, or 190,000 bytes before compression and header changes. A short dictionary code can reduce the cost but introduces a dependency on the correct dictionary. Splitting a file for every combination of attributes also has a cost in discovery, opening and reassembly.

## 3. Recovering a source position

Suppose four observations appear in source order. The first is on source row 3 and the last on row 9. Two of the five intervening positions belong to the remaining observations. With no further evidence there are 5 × 4 / 2 = 10 possible pairs. The second observation could occupy row 4, 5, 6 or 7. A row count, endpoints and an unchanged total cannot locate it.

Here is one possible correspondence. The first column numbers the observations for this explanation.

| Observation | Area | Count | Actual source row |
| ---: | --- | ---: | ---: |
| 1 | East | 4 | 3 |
| 2 | West | 6 | 4 |
| 3 | North | 6 | 7 |
| 4 | South | 2 | 9 |

The useful table can contain just area and count. For a source dispute, remember the first position and the places where counting by one stops working. The three pairs are (1, 3), (3, 7) and (4, 9). Starting at observation 1 gives row 3, advancing one gives row 4, and the next two pairs give 7 and 9. This sparse description works best when there are long uninterrupted runs. With a jump on every row it can cost more than a simple list.

Exchange West and North. Both counts are six. Every count stays in the same place, the total remains 18 and both endpoints still match. The old description now sends a dispute about North to row 4. Correct identification needs the original order or a verified correspondence from the new order to the old one. If a business key repeats, the relation may also have to distinguish its occurrences. To identify a cell, include the field and the right source issue.

An evidence link can be separate from the table without requiring a second file beside every table. The choice depends on what must travel together. If only that link is lost, an independently identified total may remain usable. A claim about the original cell no longer follows. Even perfect recovery of a printed number cannot recover a formula discarded before extraction.

## 4. How far to harmonise at formation

Parsing establishes what the source contains. Harmonisation establishes how a value can be interpreted under a common definition. Early work is useful when its basis is available, the result stays recognisable and the transformation simplifies ordinary reading or processing. Three tests help locate the boundary.

1. **Can the change be justified now?** Decoding a quoted comma is part of reading the file. Giving an unambiguous date a common spelling can preserve its role. Turning a capture day into a reporting day needs additional evidence. Taking `0007` as a number can destroy an identifier.
2. **Can a reader still identify the source table and the exceptions?** An exact conversion from 100 thousand to 100,000 units can retain the original scale and precision in the table definition. It adds no measurement precision. A missing category, a blank, a dash and an explicit zero can have different meanings. Keeping the literal distinction makes it possible to revisit the rule. Removing a footnote marker can erase a restriction even when the heading is familiar.
3. **Which later questions become harder?** Suppose two categories X and Y have counts 3 and 2. Replacing them by 5 leaves six possible ordered pairs of nonnegative integers. A reader can no longer establish that X was 3. Preserve the split if it matters. An official change of category names may require definitions for each effective period before any combined history can be justified.

Leaving every avoidable variation untouched makes each reader repeat the same work. Forcing all observations into one shape early can propagate a false equivalence. A table can retain its useful original structure while resolving the distinctions already supported. Later uses then complete the harmonisation they require.

A direct **records to wiki** report can show the published X count of 3 with its scope, even when a long comparison is unresolved. A comparison in the same book needs its own mapping before it can be shown as comparable. **Universe** admits fully harmonised facts for its defined scope. Distinct categories may enter under distinct, fully specified meanings. Unresolved membership cannot enter as a qualified total. The integrated edition also needs coverage and conflict checks. An earlier conversion can be reused while its evidence, purpose and definitions still hold.

## 5. What survives a change of purpose?

Move the balances file to another directory with its full name. If the definition and issue remain identifiable, a reader can still interpret the amounts. Rename it to indicate USD and the rows stay identical. When the original issue description and the new label disagree, settle the conflict before using the currency. A check of the body alone will miss the change.

Replace an issue under the same name. A quotation can still refer to the earlier issue if the earlier content and its selection survive. A fresh comparison needs the applicable revision. Even an unchanged figure of 6 can switch from a directly reported quarter to a closing observation. The explanation of the selected method can be kept once and applied to the relevant places. The association has to survive if the reader will need to establish which method supplied the figure.

### A missing note on one period

Suppose a compact table keeps a November column headed `2026-11`. The original heading carried two references. One marked November preliminary. The other explained a change in the treatment of an item. A copy with just the month and figures can preserve every decimal amount. It cannot tell the reader which of the two qualifications applied.

Now change the original heading to remove the first reference only. The compact copy can remain identical. The new heading alone still supplies no positive declaration of final status. Even retaining both symbols would be insufficient if their explanation changed elsewhere on the sheet. Two different tables can use the same symbol for different purposes.

For a review, recover the original issue, the affected column, the actual note and any exception to its scope. A statement applying to the whole column can travel once with that association. A reader taking a single cell needs the applicable qualification too. A note explaining how the analyst calculated growth cannot supply an issuer's missing statement. When the evidence is lost, a permitted reading of the recorded amount may survive while finality or comparability remains unresolved.

Finally, send only a total to a reader allowed to see the total. The recipient may be able to quote it without permission to see the underlying rows. Neither the name nor the fact that a file arrived confers that permission. The smallest useful table depends on the question the recipient is entitled to answer.

## Related reading

- [Evidence for using a table in another calculation](01-Evidence-for-another-calculation.md)
- [Statistical routes and admission](05-Statistical-routes-and-admission.md)
- [Checking a heading and its qualifications](06-Transcription-and-numerical-evidence.md)
- [Equivalent answers from different readers](../05-Reproducibility-and-cost/05-Equivalent-answers-from-different-readers.md)
