# Unresolved amounts in a selection

**A file can contain exactly three unresolved amounts and a selected half of it can contain anywhere from zero to all three.** A correct count of exceptions can be enough to size a review while leaving its first row unidentified.

Consider a compact table that displays an empty cell both where a source gives no amount and where a printed amount could not be interpreted. Suppose the table permits both states and the review preserved their totals. We will bound the work still owed for a selection. The calculation does not estimate the missing amounts.

## Contents

1. Determine the population left after the retained examples.
2. Bound the number of unresolved readings in a selection.
3. Update the bounds after checking one position.
4. Find the evidence that can settle the selected rows.

## 1. What the examples leave open

Suppose the first twenty flagged rows have detailed explanations. Keep their contents and every other resolved cell fixed. After subtracting the explained cases from the totals, eight blank positions remain. Exactly three are unparsed amounts and five are known absences. Each of the eight can carry either state. There is no information identifying which three are unparsed.

The unit is a position, identified by issue, row and column. A flagged row can contain several positions. Subtracting twenty from a cell count merely because twenty example rows survive can give the wrong remaining population. Confirm that examples refer to this table, count their distinct explained positions and reconcile the status totals before subtracting.

An analyst selects positions 1 through 4. Unparsed positions 5, 6 and 7 leave the selection clear of recognition errors. Moving just the first of those to position 1 creates an unresolved reading in the selection. The blanks, the file totals and the retained examples stay identical.

## 2. Sharp bounds for any selection

For n remaining positions, k unresolved and m selected, let j count the unresolved positions in the selection. At most n − m can lie outside it. Thus the guaranteed minimum is the larger of zero and k − (n − m). The maximum is the smaller of k and m. These limits are attainable by filling the outside or the inside first. Each integer between them can be reached by exchanging positions across the boundary.

There are C(m,j) ways to place j inside and C(n − m,k − j) ways to place the rest outside. For the eight positions there are C(8,3) = 56 assignments.

| Unresolved in the four | Inside choices | Outside choices | Assignments |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 4 | 4 |
| 1 | 4 | 6 | 24 |
| 2 | 6 | 4 | 24 |
| 3 | 4 | 1 | 4 |

For a selection of six the lower bound rises to one because only two positions remain outside. For an empty selection both bounds are zero. Selecting all eight fixes j at three. The assignment counts give no frequencies for where a real recognition method fails. For instance, all failures might come from one column with a different font.

## 3. What one inspection buys

Read the original at position 1, which belongs to the selected four. Assume the inspection determines its previous state reliably. There are now seven unknown positions, three of them selected. Keep the **original** issue separate from the result of any later repair.

| Finding at position 1 | Remaining unresolved among seven | Possible original j | Assignments for j = 0, 1, 2, 3 |
| --- | ---: | --- | --- |
| Known absence | 3 | 0 through 3 | 4, 18, 12, 1 |
| Unparsed amount | 2 | 1 through 3 | 0, 6, 12, 3 |

In the second row, position 1 accounts for one. To obtain j = 2, choose one of the three other selected positions and one of the four outside, giving twelve assignments. The two rows sum column by column to the preceding table. Learning that the first position held an unparsed amount confirms a problem. Successfully recovering its value can still leave as many as two further readings unresolved in the selection.

A check outside the selection can also help. Finding all three unresolved positions there would clear the four selected cells of that particular problem without reading any of them. Conversely, proving that three outside positions are known absences forces at least two unparsed amounts into the selection.

## 4. When the rows are clear

To release a selection under a rule requiring no unresolved reading, establish an upper bound of zero after all corrections. A lower bound above zero proves that the rule fails. A range spanning zero and a positive value leaves the decision open. If a required row cannot be blank even for a known absence, this test alone is insufficient. Neither kind of blank is a reported zero.

A retained cell map can resolve the assignments directly. Known row restrictions, independent source coordinates or a further reading can narrow the feasible set. An extra page of examples wholly outside the eight positions may add nothing. Reopening the compact table can identify the row in that table without recovering the original cell or its cause.

When an amount is recovered, revisit dependent selections and totals with the new evidence. Keep the earlier qualification visible. A new complete sum cannot prove that the earlier reader had the missing value.

## Related reading

[Recovering counts from register totals](04-Recovering-counts-from-register-totals.md) asks when numerical values themselves are determined. [Transcription and numerical evidence](../07-Data-roles-and-transformations/06-Transcription-and-numerical-evidence.md) tests the coverage of a new source reading.
