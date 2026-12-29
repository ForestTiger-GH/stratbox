# Recovering counts from register totals

A register shows totals by legal form and by business size. The publisher leaves a field empty. **Three questions call for different tests.** Can the visible counts coexist? If so, is the missing count forced? If it is forced, may it be supplied to another reader?

The calculations below concern exact nonnegative integers. Each business occurs once, belongs to one of two legal forms and one of three sizes, and appears in both classifications on the same date and perimeter. Suppressed entries have no additional numerical constraints in this model. Rounding, structural exclusions and changing boundaries require another calculation.

## Contents

1. Check an incomplete sum for contradictions.
2. Count the possible tables before seeing any detail.
3. Identify which patterns of visible cells determine the whole table.
4. Calculate how actual zeros change the answer.
5. Separate a permissible subtotal from an inference about protected data.

## 1. Contradictions without a complete sum

Five component cells each report one business. The sixth is unknown. A comparison that requires all six terms cannot run. Nevertheless the total must be at least five. A published four is inconsistent with this model. A published 999 leaves a possible sixth count of 994 if there are no other constraints. That deduction supplies no independent check on the total.

If all six cells report one, the same 999 is impossible. A check comparing the two form subtotals to the total can also detect the error. When both subtotals were just calculated from those six entries, the second comparison still depends on the same six observations. An error in the original classification can survive both comparisons.

## 2. Information supplied by the totals

Use the following complete table to explore what an observer could infer after some cells are hidden. Keep the indicated totals visible in each experiment. The row and column totals are called margins.

| Legal form | Smallest | Middle | Largest | All sizes |
| --- | ---: | ---: | ---: | ---: |
| First | 1 | 1 | 1 | 3 |
| Second | 1 | 1 | 1 | 3 |
| Both | 2 | 2 | 2 | 6 |

With **only the grand total**, place six indistinguishable units in six labelled cells. A row of six units and five separators represents an allocation, with adjacent separators allowing zeros. Choosing the five separator positions among eleven gives 462 tables.

With **the two row sums**, split three units among three cells independently in each row. Each row has ten allocations, giving 100 tables. With **both sets of margins**, each first-row cell is at most two and the first row sums to three. It is either three ones or a permutation of zero, one and two. The second row is then fixed by subtraction. Seven tables remain.

A single upper bound can now defeat an otherwise valid completion. For example, putting three in the smallest size of the first row fits the row sum but exceeds the size total of two.

## 3. Identification from visible detail

There are 64 choices of which of six cells to reveal, including showing none and showing all. Call each choice a visibility pattern. A pattern identifies the table when every allocation matching the available totals and the visible entries has the same six counts.

| Totals always available | Tables before detail | Identifying patterns for six ones | Ambiguous patterns |
| --- | ---: | ---: | ---: |
| Grand total | 462 | 7 | 57 |
| Two form totals | 100 | 16 | 48 |
| Form and size totals | 7 | 54 | 10 |

With just the grand total, hiding k cells leaves k units to allocate. The result is unique for no hidden cell or one hidden cell. With row totals, each row can have at most one hidden cell for uniqueness. There are four such choices per row, hence sixteen together.

With both margins, a column with a visible cell has its other cell determined. If only one fully hidden column remains, the row sums settle it. Two fully hidden columns allow a change. Subtract one at opposite corners of the hidden rectangle and add one at the other corners. Both margins survive. For instance the hidden pairs (1,1) and (1,1) can become (0,2) and (2,0).

Exactly two fully hidden columns give three choices of pair and three ways to leave some detail visible in the remaining column. Hiding all six cells adds one. These ten patterns leave more than one table. They need not leave every hidden count ambiguous. A hidden partner of a visible cell can be recovered while the other two columns admit a change.

## 4. Why actual zeros matter

Start again with a total of six and drop the assumption that every entry is one. If the entire count lies in one legal form, the other row is all zeros. The three size totals determine the occupied row. No individual entry needs to be visible.

More generally, under both margins a pair of columns permits a change exactly when two opposite corners have positive counts and both columns are fully hidden. Sufficiency follows from the one-unit exchange. For necessity compare two distinct completions. A decrease in the first row needs an increase in that row in a different column. Column balance then requires a decrease in the second row in that other column. Both decreases require positive starting values and all four affected cells must be hidden.

Let p count pairs with such a positive diagonal in the original table. If p is zero all 64 patterns identify the table. Otherwise there are 3p + 1 ambiguous patterns. Each eligible pair contributes three with exactly that pair fully hidden. The all-hidden case counts once. The result is sensitive to the support of the counts, even at fixed total.

| Eligible pairs | Identifying patterns | Tables out of 462 |
| ---: | ---: | ---: |
| 0 | 64 | 71 |
| 1 | 60 | 180 |
| 2 | 57 | 120 |
| 3 | 54 | 91 |

To reproduce the last column, generate the 462 allocations by the five separators. For each, examine the three pairs of columns. Count a pair once if the top of either column and the bottom of the other are both positive. Group the tables by this count. As a separate check, no eligible pair means all positive cells share a row or a column. There are 28 allocations in each possible single row and seven in each single column. Subtract the six single-cell tables counted twice. That gives 56 + 21 − 6 = 71.

The counts describe possible disclosures under exact assumptions. They give no estimate of their prevalence. If the observer knows additional information, the number of feasible completions can fall further.

## 5. Authority over a missing field

Consider a different register with rows (1,0,1) and (1,1,1). Its grand total is five. Compare three editions under a rule that allows deriving the two legal-form subtotals only when the layout omits both columns, all three original counts of the relevant form are reported and the applicable controls permit the calculation.

| Source evidence | First form subtotal under this rule |
| --- | --- |
| Neither subtotal column exists in the qualifying layout | Calculated two, with the three reported operands |
| The column exists and the field is empty | Missing, even though subtraction can yield two |
| The column has a withholding mark | Withheld, including after a projection drops the mark from view |

A separate rule may allow size subtotals from two reported operands. The middle size gives 0 + 1 = 1. Replace that reported zero by a blank and the direct calculation loses its premise. None of these permissions covers inventing a missing grand total or summing across territories.

Before circulating a reduced table, consider the margins, related releases and other details the recipient already has permission to see. Withholding one cell while disclosing everything needed to recover it can defeat the purpose of withholding. A mathematical proof of uniqueness does not change the source status or confer permission to disclose.
