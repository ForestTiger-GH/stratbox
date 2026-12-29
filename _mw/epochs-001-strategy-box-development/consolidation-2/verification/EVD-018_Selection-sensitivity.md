# Sensitivity of an apparently balanced selection

Work 10, supplementary challenge to SYN-065 §2 and EVD-017 §§2–3 at `7768b333763b8472ac4dc2296e15b53b4757907a`. The two cases both preserve the appearance of a successful selection. One keeps the displayed result in balance. The other keeps exactly the current list of sources. How large is the difference a fresh comparison could reveal? Use the same evidence boundary. These are formal bounds on invented cases. No sample frequencies, empirical uncertainty, performance or new product decisions follow.

## 1. Forecast exposure to a change in the figures

Each part can range independently from 30 through 90 for each of the three authors. Keep every author total equal to the sum of that author's parts. Keep the three contributor sets fixed. Let t, x and y denote the normalized author weights for totals and for the two parts, respectively. All weights are nonnegative. Subtract the two part averages from the average total. Each first amount enters with coefficient t minus x for that author, each second amount with coefficient t minus y.

The coefficients of each part sum to zero. A common shift of all its amounts therefore has no effect. Set each amount with a positive coefficient to 90 and each with a negative coefficient to 30. This attains the largest possible gap. Interchanging the endpoints gives its negative. For one part the bound is 60 times the sum of the positive coefficients. That sum is one minus the sum of the lesser weight for each author across the total and the part. For two equal-weight panels of sizes a and b with c common authors this reduces to 1 − c / max(a, b). Add the two contributions when the amounts can vary independently.

For the balanced observation with A for the first part, B and C for the second and B for the total, the gap is 0 at the given figures. The exposures are 60 and 30. At the upper extreme set B to (90, 90), A's first part to 30 and C's second part to 30. The means now give 180 − 30 − 60 = 90 with all three submissions still in balance. A fixed permissible total on each submission, a common movement constraint or linked parts could rule out this witness. The bound would then need a feasibility check.

I formed each nonempty subset by combinations, calculated three means directly on all 64 endpoint arrays, then compared both extrema with the coefficient bound. Six times each mean is integral. Across all 343 triples and 21,952 arrays counted with their selections the extrema matched throughout. The final row conditions on equality for the original figures of EVD-017.

| Maximum absolute gap | 0 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 | 120 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All triples | 7 | 12 | 36 | 24 | 24 | 102 | 12 | 18 | 60 | 18 | 30 |
| Balanced on the initial table | 7 | 2 | 0 | 2 | 0 | 8 | 2 | 0 | 2 | 0 | 2 |

Thus even the largest possible exposure occurs among the balanced cases. A witness takes **B's two parts and C's total**. Both totals are 120. Setting B's two parts to 30 and C's two parts to 90 attains the gap of 120. Excluding either author changes the reader's question.

## 2. Exposure to catalogue growth

A reader supplies k distinct pairs covering exactly a publishers and b formats. In a complete matrix with one source per pair, independent filters admit a × b − k additional pairs. If the present catalogue contains just the requested pairs, the discrepancy in source count can be zero today and reach that maximum after the other combinations arrive. There is no finite source-count bound from the pair count alone when a pair can have arbitrarily many sources. A change in the descriptor of an existing source can also create a match without increasing catalogue size.

As a second count of the EVD-017 example, choose the a rows and b columns first. For fixed chosen groups count k-entry selections meeting every chosen row and column. Start with all choices of k and remove cases with at least one unused row or column by inclusion and exclusion. For i excluded rows and j excluded columns the signed term is

`(−1)^(i+j) × C(a,i) × C(b,j) × C((a−i)(b−j),k)`,

where C counts subsets and is zero for a request exceeding the available size. A selection with at least one unused line cancels by pairing terms with and without that line. Multiply the sum by the counts of choices of the original groups and accumulate by a × b − k.

The three-by-three calculation yields 49, 81, 126, 114, 90, 45 and 6 for zero through six additions. A two-by-two matrix has nine exact selections, four adding one and two adding two. A four-by-four matrix has 225 exact among 65,535 and 24 adding twelve. These results also check the square of the number of nonempty subsets for the exact cases and the permutation count for the largest expansion. Neither the bound nor the counts tell a reader whether a broader query was authorized.
