# Errors that preserve register totals

A colleague checks a register of 150 businesses. Every field is filled and all four sums agree. One business has nevertheless been put in the wrong size class. **A reported subtotal is worth keeping when it can expose a mistake that the other evidence would miss.** Its value depends on how it was obtained and which changes the reader needs to detect.

Use one fictional register at a single date in a single territory. Every business has one legal form and one size. The classes in each classification are exhaustive and disjoint. Counts are exact integers. Later experiments change the numbers on the sheet while holding the intended definitions fixed.

## Contents

1. Trace four checks to the figures they actually use.
2. Move one business and locate the resulting discrepancy.
3. Compare a compact extract with a table carrying reported subtotals.
4. Allow the totals themselves to change.
5. Choose the evidence to send with a register.

## 1. Four checks from nine figures

The source gives six component counts, two form totals and a grand total. Read the nine entries as separate statements. Whether the publisher checked them independently is still open.

| Legal form | Micro | Small | Medium | Reported form total |
| --- | ---: | ---: | ---: | ---: |
| Company | 70 | 20 | 10 | 100 |
| Individual entrepreneur | 40 | 8 | 2 | 50 |

The reported grand total is 150. For each check subtract the sum of the parts from the stated total. Keep the sign of the discrepancy.

| Check | Calculation | With the company total changed to 101 alone |
| --- | --- | ---: |
| Companies | 100 − (70 + 20 + 10) | +1 |
| Entrepreneurs | 50 − (40 + 8 + 2) | 0 |
| Grand total against the two forms | 150 − (100 + 50) | −1 |
| Grand total against all six components | 150 − (70 + 20 + 10 + 40 + 8 + 2) | 0 |

Adding the first three discrepancies cancels both form totals. The sum is exactly the fourth discrepancy, even when some entries are wrong. The first three provide three distinct constraints. Only the first uses the company micro count, only the second uses the entrepreneur micro count, and the third is then needed to check the grand total.

**Availability changes the answer.** Remove both reported form totals from the extract. Only the last check remains possible on reported numbers. Calculate 100 and 50 from the six components and the other comparisons become automatic or repeat the last check. This smaller table cannot reveal whether the publisher actually said 100 or 101.

## 2. A move that leaves the figures balanced

Move one company from micro to small. The row now reads 69, 21 and 10. Every check still passes. If a separate count by size for the same population gives 110 micro, 28 small and 12 medium businesses, the new columns disagree with it. If the recipient merely sums the new cells, the result is 109, 29 and 12. That operation alone cannot detect the move.

Consider every way of decreasing one component by one and increasing a different component by one. Hold the original totals fixed. All six starting counts are positive, so there are six choices of origin and five destinations for each.

| Move | Directed possibilities | Fixed form totals detect it | Fixed size totals detect it |
| --- | ---: | --- | --- |
| Same form, different size | 12 | No | Yes |
| Different form, same size | 6 | Yes | No |
| Different form, different size | 12 | Yes | Yes |

For each origin there are two other sizes in the same form, its counterpart in the other form and two other sizes in the other form. The grand total alone detects none of these 30 moves.

A discrepancy seldom identifies the individual mistake. A decrease of one company and an increase of one entrepreneur with every size total unchanged leave three choices of size under the one-move assumption. Relax that assumption and even **both** sets of totals can agree. Move a micro company to small and a small entrepreneur to micro. The two rows become (69, 21, 10) and (41, 7, 2). The form totals, size totals and grand total all survive. Resolving this case takes different evidence, such as a trusted count for the disputed component or a review of the actual classifications.

## 3. What one extra subtotal buys

Allow each of the six components to decrease by one, stay fixed or increase by one. The total remains fixed at 150. How many arrangements could the reader fail to distinguish by the available sum checks? Count the unchanged table once. The figures themselves remain visible and can differ between arrangements.

For one form the three changes have 27 combinations. A net change of zero comes from three zeros or a permutation of −1, 0 and +1. A net change of one comes from placing a single +1 or placing one −1 beside two +1s. The rest follow by symmetry or direct counting.

| Net change in one form | −3 | −2 | −1 | 0 | +1 | +2 | +3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Combinations | 1 | 3 | 6 | 7 | 6 | 3 | 1 |

The other form must offset that change. Multiply the counts for opposite shifts and add. Of the 729 arrangements, **141** preserve the grand total, since 1 + 9 + 36 + 49 + 36 + 9 + 1 = 141.

Keep a trusted company total of 100 as well. Each form now needs zero net change. Just **49** arrangements survive, seven for each form. The extra subtotal excludes 92 possibilities. Under these assumptions a trusted entrepreneur total of 50 adds no further restriction on the six components. It still lets the reader check what the source stated for that form. A locally computed replacement loses that test.

## 4. When a total can also be wrong

Now let each of the nine figures change by at most one. A component triple can stay consistent with its own form total only when its sum changes by −1, 0 or +1. There are 6 + 7 + 6 = 19 such triples. Each fixes the required change in its form total.

There would be 19 × 19 pairs of triples if the grand total could move by two. Exclude both increases of one together and both decreases of one together. Each exclusion removes 6 × 6 pairs. The grand total is then determined. This leaves **289 of 19,683** possible changes to nine entries, including the original table. Exactly 288 altered tables pass all four checks.

These counts describe the tests' limits. They give no probabilities for actual errors. A zero component rules out a decrease. A rounded total may legitimately differ from the sum of rounded parts. A classification change can break the partition itself. If a publisher forms every total automatically from an incorrect classification, several tests can agree by construction.

## 5. What to keep with a compact table

A colleague comparing just one count may need a single column of figures. Someone repeating its company check needs all three company counts and the stated company total for the same edition. Someone checking both classifications needs the separate size evidence too.

Keep the visible `records` table centred on its intended question. A date, table name and fixed unit can apply to the entire file. A useful reported subtotal can belong in the table. An alternative for a narrow extract is to keep the exact supporting observations separately, bound to the same selection and issue. Check that the recipient can still identify and open them. Acquiring them again can select a later revision.

If the shared evidence contains just a successful check, the recipient may be able to cite that finding without being able to repeat it. A missing column, a withheld subtotal and a reported zero require separate treatment. Combining tables can reveal a protected value even when neither table displays it. The ability to calculate it supplies no permission to share it.

## Related reading

- [Recovering counts from register totals](04-Recovering-counts-from-register-totals.md) asks what a reader could infer from missing cells.
- [Controls in signed aggregates](../07-Data-roles-and-transformations/03-Controls-in-signed-aggregates.md) follows a cancelled term that still matters for a breakdown.
- [Compact records and table identity](../07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md) explains what can travel outside the rows.
