# Bounds on membership and change

**Two counts can determine a range of possible shares even when they leave the actual share unknown.** If 14 of 20 units belong to A and nine to B, at least three must belong to both. All nine in B could belong to A. The share of A among B can therefore be as low as one third or as high as one.

The calculation depends on a common population and on what the question counts. The same arithmetic applied to two dates describes differences between snapshots. A count of events during the period takes more evidence.

## Contents

1. Decide whether division gives a share.
2. Derive and attain every possible intersection.
3. Check how definitions, dates and geography change the answer.
4. Distinguish a change in levels from entries and exits.
5. Limit the claim to the evidence available for use.

## 1. The numerator that belongs in a share

Suppose a reader asks, “Of the units in B, what fraction also have property A?” Count the distinct members of B once each. The numerator counts the members meeting **both** conditions. Write a and b for the two published counts and k for the intersection. The requested fraction is k / b when b is positive.

| Evidence | Permitted arithmetic | Limit |
| --- | --- | --- |
| A is known to lie inside B | k = a, so the share is a / b | Inclusion must apply to the observed populations at the relevant time |
| B lies inside A | k = b, so the share is one | a / b can exceed one |
| A and B are disjoint | k = 0 | This requires a definition or evidence of exclusion |
| Only a and b are known | a / b compares group sizes | Even a smaller than b leaves inclusion open |
| B is empty | k = 0 | The fraction is undefined, including when a is zero |

For example, assume 243 legal entities in proceedings are counted within 22,134 legal entities that have not ceased activity. Under that exact definition, on one date and territory, the share is 243 / 22,134 or about 1.098%. Adding the two counts would double count the 243. Those that have ceased through liquidation answer a different question. A reported total of liquidations with no specified accumulation interval cannot establish how many occurred this month.

Now replace the denominator with 13,169 registered corporate microenterprises. Even on the same day the definition of proceedings need not imply either size or registration in that category. To use all 243 in the numerator requires an additional relation.

## 2. Sharp bounds and witnesses

Assume one population of N distinct units, exact unweighted counts, no duplicate members within a group and 0 ≤ a, b ≤ N. Joint membership partitions the population.

| Membership | Count | Condition for a nonnegative count |
| --- | --- | --- |
| Both | k | k ≥ 0 |
| A only | a − k | k ≤ a |
| B only | b − k | k ≤ b |
| Neither | N − a − b + k | k ≥ a + b − N |

Hence **max(0, a + b − N) ≤ k ≤ min(a, b)**. These bounds are sharp. For any integer in the interval, place k of the a members of A inside B. The remaining b − k fit among the N − a outside A. All four cells are nonnegative integers and add to N. This construction establishes every value, including the endpoints. It never needs the identities of actual members.

For the initial example, put all six outside A in B and choose three of A. This gives k = 3. Put none of the six in B and choose nine of A to attain k = 9. Each move of one position in B from outside A to inside increases k by one. For a fixed A, the number of possible B sets with each k is the number of ways to choose k from fourteen times the number of ways to choose 9 − k from six.

| Overlap k | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Possible B sets | 364 | 6,006 | 30,030 | 60,060 | 51,480 | 18,018 | 2,002 |

The total is 167,960, the number of ways to choose nine of twenty. The larger number of arrangements for six supplies no evidence that assignments are equally likely. A rule for membership could force the least frequent case.

**A check on uniqueness.** If both sizes lie strictly between zero and N, then both zero and a + b − N are strictly smaller than the smaller size. The interval contains at least two integers. If either size equals zero or N, only one k is possible. This covers the empty universe too.

A small exhaustive check follows directly. For N from zero to eight, assign one of the four membership states to each labeled member. There are 1 + 4 + … + 4⁸ = 87,381 assignments and 1² + 2² + … + 9² = 285 different triples of N, a and b. For positive N, the perimeter of the square of possible sizes contributes 4N triples with a unique intersection. Including the empty population gives 1 + 4 × 36 = 145. For each k, multiply the number of ways to select A by the two choices for B just derived. This counts all assignments with those margins exactly once. A unique intersection can still have an empty denominator.

## 3. Comparability before calculation

Even granting one common population of 22,134 for the 243 and 13,169 in §1, their sum of 13,412 fits without overlap. Putting all 243 in the larger group also works. There are 244 possible values of k. The share among the 13,169 could range from zero to about 1.845%. The direct ratio of the two published counts gives the upper limit.

Now date the proceedings count 1 December and the register 10 November. A common November heading gives no simultaneous observation. One could ask about proceedings in December **among those registered on the earlier day**. This changes the estimand. It requires persistent identities and a population covering both days. A December count of 22,134 alone cannot bound the earlier population from above. If the population size is unknown, the unconditional lower bound on the intersection from the two counts alone is zero.

**Changing a dimension.** Suppose another 40,739 microenterprises are individual entrepreneurs and the two legal categories form a disjoint partition of the registered microenterprises. Across both categories there are 53,908 microenterprises. If all corporate sizes together give 14,930, that count overlaps the 53,908 by the corporate microenterprises. Under these premises their union has 53,908 + 14,930 − 13,169 = 55,669 members. If a separate total for the whole register is 55,964, the difference of 295 is outside that union only if these are all counts of distinct units in that same register at the same time. Its size alone cannot name the remaining categories.

**Changing territory.** Imagine matching 10,641 source rows to a second table by area code. Of these, 119 have no match, 29 have two matches and 10,493 have one. Keeping only matched pairs produces 10,493 + 58 = 10,551 rows. The net loss of 90 understates the exclusions and conceals the duplicated rows. A single match can also cover a different area. Summing matched rows estimates a share for the entire territory only with a defensible account of coverage, overlaps and the two populations. Within a verified common subset one can ask a narrower question.

When the population truly breaks into disjoint regions, apply the bounds separately and add the lower limits and the upper limits. These totals are attainable if the regional assignments can vary independently. For example, split twenty units into two tens with A counts 10 and 4 and B counts 8 and 1. The first overlap is eight and the second zero or one. The combined interval narrows from 3–9 to 8–9. A shared restriction across the regions could narrow it further. Overlapping regions invalidate this addition.

## 4. Stocks, net changes and events

Reinterpret A as membership at the first date and B as membership of the same class at the second. Assume stable identities, unchanged classification and the same twenty units in scope. Fourteen were members at the start and nine at the end. Net change is 9 − 14 = −5. The intersection counts members present at both endpoints, including anyone who left and came back.

| Intersection | Present only at the end | Present only at the start | Net change |
| --- | --- | --- | --- |
| 3 | 6 | 11 | −5 |
| 6 | 3 | 8 | −5 |
| 9 | 0 | 5 | −5 |

The first two differences are 9 − k and 14 − k. Their ranges are linked. The extreme pair of six arrivals and only five departures cannot explain a fall of five. Here “arrivals” and “departures” describe changes of membership visible at the endpoints.

At k = 9, six units are absent at both dates. Suppose five initial members leave and no other changes occur. Now allow one of the six absent units to enter once and leave before the second snapshot. Exactly the same two lists arise from zero entries and five exits or from one entry and six exits. Even a ban on repeated entry permits both histories. To interpret the endpoint differences as counts of transitions, evidence that each unit changes membership at most once in the interval would suffice, as would a complete record of the events under the relevant definitions.

Moving a status into the definition of membership can raise a count without a single new proceeding. Moving the same definition to a new column can leave the count fully comparable. A fall in an unrevised cumulative count of nonnegative events would contradict a fixed starting point and unchanged scope taken together. A reset, correction or change in coverage can each explain it. Neither the size of the drop nor a simultaneous layout change identifies its cause.

## 5. Scope of the conclusion

Use exact counts and the appropriate set relation for a point share. With two margins and a common universe, give the sharp range and the assumptions that make it attainable. With incomplete geography or incompatible definitions, restate the narrower comparison that survives. A missing field differs from an observed zero. Weighted totals, rounded counts and undisclosed cells need their own model before applying an integer argument.

A mathematically unique deduction can still reveal information the recipient may not use. These constructions compare hypothetical populations. They give no authorization to link protected members, reconstruct a withheld fact or publish a narrow interval. Exposure can change when someone adds a second table. Revisit the permitted audience as well as the arithmetic.

## Related reading

[Compare populations and territorial weights](01-Populations-weights-and-boundaries.md) · [Recover native dates](../02-Publication-and-vintage-evidence/02-Calendar-placement-and-native-dates.md) · [Consider what separate views disclose](../../05-Mobile/02-Constrained-participation/03-Disclosure-across-separate-views.md) · [Compare growth when two definitions overlap](07-Account-counts-across-a-definition-change.md)
