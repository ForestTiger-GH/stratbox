# Reading exactly the selected series

**Eight selected series can require four reads when grouped by measure, four when grouped by territory and only three when the two approaches are combined.** Those three reads can still require four pages. They can also leave fewer usable figures after a single dispute.

Suppose an analyst wants the March amount for each of several named lending series in one edition of Universe. A reader accepts a list of measures and a list of territories and returns every combination of the two. Which questions can the analyst ask without adding a series? The examples use invented data and a stated reading rule. Other readers can have different costs and restrictions.

## Contents

1. Decide what one mark selects.
2. Build groups that preserve exactly those marks.
3. Prove the minimum for eight series.
4. Compare limits on reads, pages and verification.
5. Find the answers that survive a dispute or interruption.

## 1. What does one mark select?

Start with household lending for the country and business lending for the north. Sending both measures and both territories together also asks for household lending for the north and business lending for the country. If the two additional combinations have no observations yet, the first answer can look perfect. When one becomes available, the same two lists can return an extra series.

The analyst could intend all four. That is a different instruction. For a fixed list, keep each measure with its territory. Two further distinctions matter.

- **Other terms of the series.** If the northern business figure exists in two currencies, the pair alone is insufficient. Fix the currency, population, classification, frequency, treatment of revisions and other relevant terms. A published total is a particular choice. Leaving the currency unspecified may admit several.
- **Evidence for a position.** Two originals can support one March figure. Two conflicting versions can compete for it. March can also be absent. Count the requested positions independently of the records that happen to arrive.

In what follows every marked cell means one specific series at the fixed date. All marked cells are eligible for the requested use. Assume that each group must be disjoint from the others and that the reader accepts every pair in the group. Treat a combination that is merely absent today as possible. An empty choice needs no read. On a reader where empty filters mean unrestricted access, sending two empty lists would ask the broadest question.

## 2. How can two lists keep the exact selection?

A group formed by independent lists occupies a rectangle. Its rows and columns need not be adjacent. Take any two cells in a group. Both opposite corners must also belong to the requested set. If either corner is unwanted, the two cells cannot share a group.

A simple construction works for any nonempty finite selection on these terms.

1. For each territory, write down the exact set of measures wanted there. Set aside territories with none.
2. Put territories with identical sets together. For each such group ask for its territories and just their common set of measures.
3. Restore the intended presentation order from the original selection.

Every returned pair was marked, since its measure belongs to the set for that territory. Every marked pair is covered because its territory occurs in a group. It occurs in only one because that territory has only one measure set. The same proof works with measures and territories exchanged.

This establishes membership. To establish a result, account for the period, status, value or reason, units, edition and supporting evidence of each position. The order in which the groups finish cannot settle the order in which the analyst wanted to read them.

## 3. Can both ways of grouping cost an extra read?

One analyst chooses from four measures A through D and four territories 1 through 4. A mark means requested. A dash means outside the question, even when a value exists.

| Measure | Territory 1 | Territory 2 | Territory 3 | Territory 4 |
| --- | --- | --- | --- | --- |
| A | — | Yes | — | Yes |
| B | Yes | Yes | Yes | — |
| C | — | Yes | Yes | — |
| D | Yes | — | — | — |

The four sets of territories are different. So are the four sets of measures. Either grouping in §2 therefore needs four reads. Here is another exact division.

| Read | Measures | Territories | Positions |
| --- | --- | --- | --- |
| First | A | 2 and 4 | A2, A4 |
| Second | B and C | 2 and 3 | B2, B3, C2, C3 |
| Third | B and D | 1 | B1, D1 |

B appears twice. Its two groups cover different territories. All eight marks occur once.

**Why two reads cannot suffice.** A4 can share only with cells in row A because no other measure is wanted in territory 4. D1 can share only with cells in column 1 because D is wanted nowhere else. Those two groups must be different and neither can cover C3. At least three are necessary.

**Why the middle group must contain four positions.** With only three reads, the first two constraints leave B2, B3, C2 and C3 for a single rectangle. That rectangle cannot extend to row A because A3 is unwanted, or to column 1 because C1 is unwanted. The two remaining reads must take A2 with A4 and B1 with D1. Apart from order this is the only three-read solution.

For another small table, pick one mark and try each rectangle containing it and only remaining marks. Remove the rectangle and repeat. Add one to the least count found for the remainder. The empty remainder costs zero. Every disjoint solution has exactly one rectangle containing the chosen mark, so this search misses no solution. Large tables can have many such choices. The direct construction in §2 can be sufficient when the reader only needs a feasible division.

## 4. Do three reads save work?

Suppose one requested position produces one returned row, including a reason when the amount is missing. Each read starts on a new page. Pages can contain at most three rows.

| Division | Rows in each read | Reads | Pages |
| --- | --- | ---: | ---: |
| By measure | 2, 3, 2, 1 | 4 | 4 |
| By territory | 2, 3, 2, 1 | 4 | 4 |
| Mixed | 2, 4, 2 | 3 | 4 |
| One reader accepting the exact list of eight pairs | 8 | 1 | 3 |

The last row assumes a different capability. A single rectangle covering every mark on the original reader would include all sixteen cells.

Now impose the limit of three rows on **the entire read**. The mixed division fails. The proof in §3 rules out every other three-read division. One read for each of the four measures gives a feasible answer, so four is the new minimum. If the limit applies instead to the total positions that may be read across the whole request, three cannot supply eight at all.

Return to the three-row page limit with no limit on the size of a read. Suppose establishing the edition costs 100 units and returning a row costs one. With verification once per read, the two four-read divisions each cost 408 and the mixed one costs 308. With verification once per page, all three cost 408. If a single valid verification can serve every page, all three cost 108. These are costs under three assumptions. To predict an actual saving, establish which checks recur, which evidence can be reused, how much underlying material must be examined and what happens on retry. Several contributions to one figure or an encoded size limit can change the page counts themselves.

## 5. What can still be answered?

Suppose the reader rejects a whole group on any conflict in it. Other groups can finish independently. All requested figures except B2 are supported.

- In the division by measure, rejecting B removes B1, B2 and B3 from the return. Five positions remain.
- In the mixed division, rejecting the middle rectangle leaves four. C2 and C3 were never disputed. The failed read kept them from the analyst.

After the mixed division, if fresh, narrower reads are permitted, the analyst can ask for C2 and C3 together and B3 separately. Count the additional work before doing so. Seven supported amounts and one explained dispute may satisfy a request for an account of all positions. They cannot supply eight numeric amounts. If all eight are required together, neither partial return suffices.

Move the sole dispute to A3, outside the question. Each exact division can now succeed. Reading the whole grid and discarding the extras afterwards can still fail before the first row is returned. It may also exceed the reader's authority. Where no permitted operation can isolate the selected members, a broader transfer to the client is no substitute.

Finally, interrupt the four-position read after three rows. Resume on its own selection and edition, and account for the fourth position. A later edition with the same three amounts can disagree on the last one. If the earlier reading cannot continue, identify its remaining gap. A fresh comparison has its own basis.

For a monthly growth question, the eight March positions can require February evidence as well. Identify those dependencies separately. The right to see March does not by itself settle access to February. A complete selection is only the first test of a complete answer.

## Related reading

- [Why a new source can change the result of two filters](../../04-Desktop/01-Analytical-interaction/05-Source-pairs-and-independent-filters.md)
- [How two readers can return the same total with different evidence](../05-Reproducibility-and-cost/05-Equivalent-answers-from-different-readers.md)
- [Which changes can be calculated across a table](06-One-figure-and-a-table-of-changes.md)
- [When a partial result settles the requested question](04-Partial-results-and-unresolved-members.md)
