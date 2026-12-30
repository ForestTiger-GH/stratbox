# Monthly growth from three cumulative totals

**A correction to October alone can turn a calculated 5% fall in monthly spending into a rise, even if the November total stays fixed.** October closes one month and supplies the opening boundary for the next. The correction enters both sides of the comparison.

Consider one invented expenditure series in millions of a single currency. Each release gives cumulative spending since 1 January. Assume exact figures, unchanged coverage and full calendar months. We will vary which of the three figures could be corrected. The resulting bounds describe those assumptions.

## Contents

1. Distinguish the published total, the monthly amount and two growth rates.
2. Locate the observation that changes both months.
3. Find the possible directions of change under bounded revisions.
4. Test the assumption about how the revisions are related.
5. Check calendar resets, missing history and the status of the figures.

## 1. Three totals and two growth rates

| Through | Cumulative expenditure | Expenditure in the month alone |
| --- | ---: | ---: |
| 30 September | 100 | Requires August as well |
| 31 October | 140 | 40 |
| 30 November | 178 | 38 |

Through November the issuer reports 178. The increase in the cumulative total since October is 38, or about **27.14%** of 140. That percentage compares eleven months of spending with ten. The monthly amounts are 140 − 100 = 40 and 178 − 140 = 38. Comparing November with October gives **−5%**, or an index of 95 on a base of 100.

All three cumulative readings can carry monthly publication dates. The observation ending on 30 November covers January through November. Searching for an interval contained entirely in November would exclude it. Searching for an interval overlapping November could find it, alongside other possible intervals. Neither operation turns it into November spending.

## 2. A correction at the shared boundary

Write the three cumulative readings as a, b and c. For monthly growth require a positive previous amount b − a and, for this example, a nonnegative current amount c − b. Then

$$
g = 100\left(\frac{c-b}{b-a}-1\right)
  = 100\frac{a+c-2b}{b-a}.
$$

The sign follows from the numerator. The size of the percentage also depends on the denominator.

| Change to the original readings | October | November | Monthly growth |
| --- | ---: | ---: | ---: |
| None | 40 | 38 | −5.00% |
| Raise September alone to 101 | 39 | 38 | −2.56% |
| Raise October alone to 141 | 41 | 37 | −9.76% |
| Lower October alone to 139 | 39 | 39 | 0.00% |
| Lower October alone to 138 | 38 | 40 | +5.26% |
| Add one to all three readings | 40 | 38 | −5.00% |

For fixed a and c the turning point is their midpoint, here 139. Transferring two million of expenditure from October to November reduces b by two, keeps c fixed and raises the difference between monthly amounts by four. A correction to September alone can instead change the growth rate while leaving even the **monthly** November amount fixed.

These examples assume that each revised triple is coherent. If an issue corrects only the middle cell and leaves the basis of the other cells uncertain, subtraction still gives a number. The claim that it measures a calendar month needs evidence that the revised boundaries apply together.

## 3. Bounds on the direction

Now allow a correction of −1, 0 or +1 million to each original total. All combinations are allowed. The earlier correction to 138 lies outside this exercise. Can monthly growth still be positive?

The smallest possible November amount is 177 − 141 = 36. The largest possible October amount is 141 − 99 = 42. The same triple attains both. Conversely 179 − 139 = 40 and 139 − 101 = 38 are the largest current and smallest previous amounts, attained together. Since the denominator is positive, the sharp growth bounds are **−100/7% to +100/19%**, approximately −14.29% to +5.26%.

The sign test also counts the possibilities. The outer sum a + c can equal 276, 277, 278, 279 or 280. The numbers of ways to obtain those sums are 1, 2, 3, 2 and 1. Compare each sum to twice the middle reading.

| October cumulative reading b | Twice b | Fall | Unchanged | Rise |
| ---: | ---: | ---: | ---: | ---: |
| 139 | 278 | 3 | 3 | 3 |
| 140 | 280 | 8 | 1 | 0 |
| 141 | 282 | 9 | 0 | 0 |
| **All triples** | | **20** | **4** | **3** |

For instance, 101, 139, 179 gives a rise. The 27 possibilities have no assigned probabilities. Further evidence that October is at least 140 rules out every rise in this model. Establishing 141 settles a fall even with both outer readings unresolved.

## 4. A common revision

Suppose the issuer finds one omitted January expense and carries it forward unchanged into every cumulative total. Adding the same correction to a, b and c cancels in both differences. If the common adjustment is restricted to the same three options as before, only three triples remain and all give −5%. The uncertain level through November and the certain change between monthly amounts can coexist.

The individual ranges of a, b and c are identical under these two models. The evidence that decides between them concerns **which revisions can occur together**. An independent correction to October breaks the common adjustment assumption. Conversely, counting all 27 triples would overstate uncertainty if the only permitted change applied equally to every total.

## 5. Calendar and evidence checks

- **Reset.** A January cumulative figure supplies January alone if the year starts there. Growth against December needs the December flow from its own year. Subtracting December's annual total from January crosses the reset. For February growth the January figure can serve directly as the previous month.
- **Missing history.** Three consecutive readings within a year can suffice for the arithmetic. A procedure that also checks continuity from January can require every earlier month. Only October and November here give November's amount, leaving its growth unresolved. Replacing missing October by September changes the duration.
- **Value state.** With positive October expenditure, a confirmed zero for November gives −100%. A missing November observation cannot supply that result. A zero October amount makes ordinary percentage growth undefined. For a signed balance, report the signed movement or define the interpretation of a relative change separately.
- **Publication.** A new statement about the provisional status of September can affect a comparison even when all three numbers survive. Keep the issue, actual intervals, applicable qualifications and rule with the reasoning. A historical quotation can remain accurate while the latest comparison needs review.

## Related reading

- [Verify a quarter across a revision](01-Quarterly-flows-from-cumulative-amounts.md)
- [Check the same line in a larger request](../08-Goals-and-result-evidence/06-One-figure-and-a-table-of-changes.md)
- [Recover the scope of a compact table](../07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md)
