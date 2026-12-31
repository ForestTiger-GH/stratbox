# Reconstruction from intersecting totals

The whole portfolio prints six. One region carries all six on the regional sheet. One industry carries all six on the industry sheet. **The amount for that industry in that region can still print five.** Even knowing the exact totals behind both sheets may leave the intersection unresolved.

The amounts below are hypothetical. They are nonnegative, in a common unit, and rounded independently to the nearest whole unit with ties upward. A printed six represents [5.5, 6.5). A printed zero represents [0, 0.5). An empty cell has no numerical meaning until its reporting convention is known.

## Contents

1. Recover every table compatible with two sets of exact totals.
2. Test the rule that carries the whole published number into one cell.
3. Identify the stronger evidence that really forces a value.
4. Check whether a smaller system preserves the conclusion.
5. Reproduce the comparison on a finite grid.

## 1. Joint bounds from the margins

Take one portfolio on one date under one measurement rule. Each exposure belongs to exactly one of two regions and one of two industries. The row totals, column totals and grand total are called the margins here. An exposure contributes to both a row and a column. Adding the two sets of margins counts it twice.

Let the first row total be a, the first column total b and the grand total n. Assume 0 ≤ a, b ≤ n. Set the unreported first cell to x. The margins now fix every other entry.

| Region | Industry 1 | Industry 2 | Total |
| --- | --- | --- | --- |
| First | x | a − x | a |
| Second | b − x | n − a − b + x | n − a |
| Total | b | n − b | n |

Nonnegativity gives **max(0, a + b − n) ≤ x ≤ min(a, b)**. These bounds are exact for this model. Substituting any x in the interval produces four nonnegative entries satisfying all margins. They need no independence assumption. Known exclusions, minimum lot sizes or a rule that an entire contract must remain in one cell can shrink the set. A table of divisible amounts and an assignment of named contracts can have different solutions.

If only printed margins are known, allow each hidden margin to vary inside its own interval. Use the same n for both partitions. For instance, each hidden first row and first column might be at least 5.5 while n is strictly below 6.5. Then x is strictly above 4.5. Putting the printed centers into the exact formula can manufacture certainty.

## 2. Two explanations of one publication

Suppose a = b = 5.6 and n = 5.9 exactly. Each residual margin is 0.3. The possible x run from 5.3 through 5.6.

| Allocation | First row | Second row | Printed first cell |
| --- | --- | --- | --- |
| A | 5.3, 0.3 | 0.3, 0 | 5 |
| B | 5.6, 0 | 0, 0.3 | 6 |
| C | 5.48, 0.12 | 0.12, 0.18 | 5 |

All three give the same grand total, the same exact margins and the same two pairs of printed margins (6, 0). A rule that carries the positive published total into the unique crossing of the two positive headings would choose six. This can be useful for constructing a consistent account at publication precision. It restricts x to [5.5, 5.6]. Verifying feasibility after the restriction finds B. To establish that the source forced the choice, look for a witness **before** the restriction with x below 5.5. Both A and C qualify.

The two sheets can describe the same exposures. Observing the pattern twice supplies two constraints on their distribution, without supplying two independent observations of the intersection. A later report computed after imposing six can repeat that premise. Its agreement would be expected even if A were the true distribution.

## 3. Sufficient evidence for a printed value

Three changes to the evidence have different consequences.

1. **Exact zeros.** In a different table, suppose both residual margins are exactly zero. Nonnegativity forces every cell outside the first intersection to be zero. Thus x = n. If n is known only to print six, x must print six but its exact amount can remain unknown. Signed adjustments defeat the argument because they can cancel.
2. **Nested populations.** Return to the original table. Suppose an independently recorded subset inside that exact intersection prints six for the same measure. Each contribution is nonnegative and enters the larger amount on the same basis. The subset gives x ≥ 5.5 and the row total gives x ≤ 5.6. For example, 5.52 in the subset and 0.02 in the remainder give x = 5.54 and leave a valid table. Even a weaker row bound x < 6.5 would suffice. With only x ≤ 6.5, an attainable 6.5 could print seven. A subset inferred by the very rule under challenge would make this argument conditional on that rule.
3. **A broader inequality.** A subset total of six across the country and a wider total of eight can coexist with first-region figures four and three if the two tables allocate regions differently. The other region then has two and five respectively. The national comparison supplies no proof of nesting at the regional cell. Establish the same classification, date, contribution and perimeter at the level used in the inequality.

A conflict can also occur exactly at a boundary. A part printing six must be at least 5.5. A whole printing five must be strictly below 5.5. With nonnegative other parts the model has no solution. Retaining a closed upper end would invent the witness 5.5. An empty set supports no reconstructed value.

## 4. What a smaller system proves

A calculation can save work by removing equations that involve distant groups. A proof transfers back if every full solution still has its target represented in the reduced system and at least one full solution exists. If all reduced solutions print six, every original solution does too. If the reduced system permits five as well, the omitted equations may exclude it.

For nonnegative x and y, the equations x + y = 1 and x = y give x = 0.5. Remove the second equation and x ranges from zero to one. Delete y from the **first expression** instead and the new equation forces x = 1. That last shortcut loses the actual solution. Moving an open upper limit inward has the same danger. Replacing x < 6.5 by x ≤ 6.499999 empties the entire admissible window [6.4999995, 6.5).

Even repeated tightening of local intervals can stop too early. Each of x + y = 1, y + z = 1 and x + z = 1 permits each individual variable to range over [0, 1] using the other variable's interval. Together they force 0.5 apiece. Adding x + y + z = 1 makes the full system impossible while the same separate interval checks still allow [0, 1]. A joint assignment, a proof of impossibility and a stopped computation answer different questions.

## 5. A finite check of the matching rule

Use integer ticks of one tenth. For each n from 0 to 64 and each a and b from 0 through n, count every integer x in the inclusive bounds of section 1. Convert ticks k to a printed number by taking the integer part of (k + 5) / 10. Group by the exact triple (n, a, b). There are 93,665 triples, the sum of (n + 1)². Their 814,385 tables can also be counted as four nonnegative tick counts and unused capacity summing to 64, giving 68 choose 4.

| Number of different first-cell prints | All triples | Triples matching the rule |
| --- | --- | --- |
| 1 | 36,850 | 900 |
| 2 | 41,660 | 180 |
| 3 | 13,660 | 0 |
| 4 | 1,495 | 0 |

For a match, require n, a and b to print the same positive p and both residual margins to print zero. To check the last column directly, write n = 10p − 5 + s for s from 0 to 9. Each residual i and j can range independently from 0 to min(4, s). This gives 1 + 4 + 9 + 16 + 6 × 25 = 180 triples for each of the six possible p.

The largest x, n − max(i, j), always prints p. The smallest, max(0, n − i − j), prints less exactly when i + j > s. For each fixed pair i, j from 0 to 4, precisely min(i, j) values of s meet that condition while allowing the pair. Summing those counts gives 4² + 3² + 2² + 1² = 30 per p. The shortfall below the lower edge is at most four ticks. The alternative print is p − 1.

The rule therefore admits a witness in all 1,080 matching triples and conceals ambiguity in 180 of them. These are counts of constructed cases. They give no estimate of the frequency of ambiguous cells in a real issue. Changing the grid, sign, rounding convention or evidence calls for a fresh comparison.

## Related articles

If a heading combines different activities across the two sheets, [recover the residual category](07-Recovering-a-residual-category.md) before treating the margins as comparable.

See [identification from rounded values](01-Identification-from-rounded-values.md) for a single quantity and [competing allocations](03-Optimal-values-and-competing-allocations.md) for a choice among feasible tables.
