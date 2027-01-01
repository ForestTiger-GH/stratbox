# Source pairs and independent filters

An analyst chooses format X from publisher P and format Y from publisher Q. The preview lists exactly the two intended sources. **Separate lists of publishers and formats still leave room for P–Y and Q–X.** A new source at either intersection can change the next selection while both original entries remain intact.

The examples compare ways to interpret a desktop preview. They count possible selections under stated catalogue rules. Whether the analyst wanted every combination and which sources may supply a particular calculation are separate questions.

## Contents

1. Follow two sources through a refresh and distinguish three intentions.
2. Find the pairs added by separate filters and the limits of counting sources.
3. Check how explicit choices can hide a difference or invalidate an order.
4. Reconstruct the distribution of extra matches on a complete grid.
5. Identify what the earlier review settled.

## 1. Three readings of the same two entries

Suppose the catalogue contains just A at P–X and B at Q–Y. A and B identify continuing sources. Each pair gives the publisher and the only format that source offers. First add C at P–Y. Later add D, a second source at P–X. Keep all earlier entries unchanged. The table shows membership before any exceptions or limits.

| Selection | First preview | After adding C | After also adding D |
| --- | --- | --- | --- |
| The two named sources A and B | A, B | A, B | A, B |
| Every source offering P–X or Q–Y | A, B | A, B | A, B, D |
| Publisher P or Q, and format X or Y | A, B | A, B, C | A, B, C, D |

Both of the last two instructions ask for a fresh selection. The second keeps the association between each publisher and its format. The third accepts either value within each field and requires both fields to match. C passes because its publisher passes the first test and its format passes the second. D separates a request for pairs from a fixed list of identities.

For an analyst comparing both formats wherever either publisher offers them, including C is exactly right. For an analyst studying only the two specified combinations, accepting C changes the population. Even a complete first preview in the correct order cannot distinguish those intentions.

## 2. Conditions for preserving the pairs

Let R be the set of requested pairs. Collect the publishers appearing in R into a set U and the formats into a set V. These are the two **projections** of R. Independent filters accept the Cartesian product U × V, the rectangle formed by crossing every selected row with every selected column.

Every requested pair survives. The extra pairs are precisely the cells of the rectangle outside R. Two different tests of equality follow.

| Scope of the comparison | Condition for equal pair matches |
| --- | --- |
| One catalogue | No available pair lies in the rectangle outside R. |
| Every catalogue in which any cell can occur | R fills the rectangle. Any missing cell could otherwise become the next match. |

If a binding restriction makes certain combinations impossible, only possible cells matter. An empty cell in one preview provides no such restriction. Even the opposite pairing P–Y and Q–X gives the same two lists of field values as P–X and Q–Y. The lists alone cannot recover the association.

For *k* distinct requested pairs using *a* publishers and *b* formats, the rectangle has a × b cells. It adds **a × b − k** possible pairs. With one distinct source per occupied cell and one cell per source, the extra source count can rise from zero to that bound as the catalogue fills. In the opening example the bound is 2 × 2 − 2 = 2. C occupies one of those two cells.

Two changes break the conversion from cells to sources.

- If any number of sources can share P–Y, that one extra pair can add arbitrarily many identities. There is no finite bound on the number of extra sources from the pair counts alone in this case.
- If a source from P offers both X and Y, one matching format suffices under an overlap test. The pair rule already selects the source through X. Matching P–Y as well adds no identity. Conversely, a source from P offering only Z can add Y to its description and newly pass the independent filters without any growth in catalogue size.

Selecting a source that offers X does not establish that a particular issue exists in X or that anyone chose X for retrieval.

## 3. Inclusions, exclusions and order

Return to the catalogue with A, B and C, before D arrives. Add E at P–Z. Consider a selection rule that validates every named identity against the catalogue, takes the field matches together with explicit inclusions, then removes exclusions. A requested order names the first members. Each must survive. Surviving inclusions follow in their stated order, skipping repeats, then the remaining identifiers in alphabetical order.

| Change to the independent filters | Result | Reason |
| --- | --- | --- |
| Put B first | B, A, C | Order leaves C in the selection. |
| Put B first and include E | B, E, A, C | The explicit inclusion bypasses the format test. |
| Put B first, include E and exclude E | B, A, C | Exclusion wins even over explicit inclusion. |
| Exclude C | A, B | The list now agrees with the pair rule. |
| Exclude C and put C first | Invalid order | C is known but no longer selected. |

Excluding an unknown identity fails the initial check even if the analyst expects it to match nothing. A valid filter with no matches and an explicitly empty list of identities can both yield an empty preview. Only the filter picks up a new match on refresh.

The exclusion of C hides the difference for one catalogue. A second source at P–Y still passes. In the other direction, explicitly including C under the pair rule can reproduce the broader result A, B, C as a set. Seeing C in the result therefore leaves its reason for inclusion open.

Now impose a limit of two selected sources after exclusions. The independent filters alone give a refusal for A, B, C. Taking the first two would silently turn that refusal into an apparently correct preview. Excluding C brings the selection within the limit. The limit on the answer gives no bound on how many descriptions were inspected to find it.

## 4. Extra matches in a three-by-three catalogue

Give each of three publishers exactly one distinct source in each of three formats. Each source occupies only its own cell. Omit explicit exceptions and allow all nine sources. Each cell can be requested or left out, giving 2⁹ − 1 = 511 nonempty selections. For each selection count the occupied rows and columns, multiply those counts and subtract the number of requested cells.

| Extra sources | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Selections | 49 | 81 | 126 | 114 | 90 | 45 | 6 |

**Exact selections.** Any nonempty group of rows and any nonempty group of columns define one filled rectangle. Its projections recover the two groups uniquely. There are seven choices for each, giving 49 exact selections.

**Largest expansion.** Covering *a* rows and *b* columns takes at least max(a, b) cells. With only two rows each occupied column can add at most one cell, giving at most three additions. The same holds for two columns. One row or column always gives an exact selection. Using all rows and columns with just three entries gives 9 − 3 = 6 extra sources. Each row then uses a different column. There are three choices for the first row, two for the second and one for the third, giving six permutations.

**A check inside the distribution.** Four additions require five cells using all three rows and columns. Of the 126 ways to choose five cells from nine, six choices of an unused row or column each leave six ways to choose five cells. Two unused lines leave at most four cells, so these exclusions never overlap. The result is 126 − 6 × 6 = 90.

The same calculation extends to every column of the table by inclusion and exclusion. Choose *a* rows and *b* columns from the three of each. Inside that rectangle count selections of *k* cells that use every chosen row and column. Write C(n, r) for the number of ways to choose r of n, with zero ways when r exceeds n. For i from zero through a and j from zero through b, sum the terms

`(−1)^(i+j) × C(a,i) × C(b,j) × C((a−i)(b−j),k)`.

Each term sets aside i rows and j columns before choosing the cells. For a selection missing any line, the terms with and without that unused line cancel in pairs. A selection meeting every line counts once. Multiply the sum by C(3, a) × C(3, b) for the original group choices. For each a and b from one through three and k from the larger of a and b through a × b, add the result to the column for a × b − k.

On a complete two-by-two grid the same count gives nine exact selections, four adding one and two adding two. On a four-by-four grid, 15 × 15 = 225 of 65,535 nonempty selections are exact. The 24 permutations add twelve sources each. These counts describe the possible requests under the grid assumptions. They give no estimate of how often analysts make any particular request.

## 5. Evidence for the next refresh

For a past selection, the ordered identities in a complete preview establish which sources it displayed. The catalogue descriptions in force then, the expression and the exceptions explain why those identities appeared. A change to an unrelated description can change the catalogue used for the comparison while leaving every selected member in place. Conversely, adding C and excluding B can leave the count at two while replacing half the original selection. Neither change alters the earlier list.

For a fresh request, ask whether C at P–Y and D at P–X would each be welcome. If only D belongs, the two lists of field values have lost a material part of the instruction. If both belong, a fixed list would miss legitimate additions. If the review covered only A and B, neither a successful match nor spare capacity under a limit extends that permission to C or D.

## Related reading

- [Divide a fixed list into exact groups and check the cost of each reading](../../01-Stratbox/08-Goals-and-result-evidence/07-Reading-exactly-the-selected-series.md)
