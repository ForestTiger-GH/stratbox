# Populations, weights and boundaries

Two groups report 1 case among 2 members and 9 cases among 98. **The mean group rate is about 29.59%. The rate among all members is 10%.** Both results are defensible under different questions. Neither establishes the rate for a territory whose relationship to those groups is unknown.

The examples use constructed populations. They show when a comparison, total or change can be recovered, and how to identify the missing evidence when it cannot.

## Contents

1. Choose the unit of analysis and derive its weights.
2. Check territorial membership, overlap and coverage before adding.
3. Reconcile renamed, divided and reclassified populations over time.
4. Distinguish changes in composition from changes within groups.
5. Match time intervals, index bases and the meaning of growth.

## 1. The population behind an average

Imagine first selecting a group with equal probability and then one member uniformly within that group. The chance of selecting a case is

```text
(1/2 + 9/98) / 2 = 29/98 ≈ 0.295918
```

Now select one member uniformly from the union. If every member belongs to exactly one of the groups and the case definitions agree, there are 10 distinct cases among 100 members. Weight each group rate by its share of members to recover the same answer.

```text
(2/100) × (1/2) + (98/100) × (9/98) = 10/100
```

The weight cancels the group denominator. If the first group instead has 50 cases among 100, both original group rates survive. The pooled rate becomes 59/198, about 29.80%. **Group rates alone cannot identify the pooled rate.** Similar reasoning applies to a density if the denominator is area and the areas form the intended partition. Weight by the relevant exposure, which need not be the number of people.

For a share, establish that every numerator member belongs to the denominator under the same measure and boundary. Two unrelated counts of 40 and 100 divide cleanly and give a plausible 40%. The result supplies no evidence of inclusion. An empty group has no defined case rate. A pooled rate may still exist when that group contributes exactly zero members and zero cases. An equal-group mean then needs an explicit rule for which groups count.

## 2. Territorial totals and overlapping rows

A parent territory reports 100 offices including a district with 30. Summing both rows gives 130 office appearances. The number of distinct offices within the parent remains 100. Subtracting 30 gives 70 outside the district only if membership, dates, status and counting conventions agree and the district is fully included.

| Test | Evidence needed | A case arithmetic alone cannot rule out |
| --- | --- | --- |
| Identity | Source namespace, level, dated definition and enclosing area | The same code denotes a district in one table and a local subdivision in another. |
| Disjointness | Proof that each counted unit contributes at most once to the proposed sum | The same office has both a location and a service area. |
| Exhaustion | An independent list or rule for all units in scope, including any unallocated remainder | A missing area happens to have the same count as a duplicated area. The total reconciles. |
| Additivity | One counting rule over a matching interval or instant | A customer transacts in two districts. Counts of distinct customers within each district overlap at the parent. |
| Precision | Exact amounts or an appropriate tolerance for the published quantities | Individually rounded components can disagree with a correctly rounded total. |

For a concrete false reconciliation, suppose the expected districts have 30, 30 and 40 offices. Copy the first district twice and omit the second. The three rows still sum to 100. A count of rows and a check against the published total both pass. Comparing the expected and observed district identities with multiplicity detects the error.

Quoting an independently published parent total is often possible with less work than reconstructing it. Rebuilding the total tests another proposition. If the two disagree, retain both bases while investigating omitted members, allocations, definitions and precision. A residual does not automatically belong to the one area whose row is missing.

## 3. Comparability across boundary changes

A label can change while membership stays fixed. A dated one-to-one rename with evidence of unchanged membership supports a continuous geographical comparison. A reused label after a transfer of territory can break that comparison. For an interval, check the entire period, including the treatment of changes within it.

Suppose area North had 100 at the old close. A district then moved out. North reports 95 at the next close. If the transferred district accounted for 20 at the old close on an additive basis, old North on the **new** perimeter had 80. The comparison on that perimeter is an increase of 15. The difference between the two successive published totals is a fall of 5. The latter includes the boundary change. Without the old contribution, knowledge that a transfer occurred gives no precise change on a fixed perimeter.

Three legitimate comparisons have different evidence costs.

| Basis | Quantity being compared | Limit |
| --- | --- | --- |
| As published | The totals for each period's own definition | Can include a break in coverage. |
| Stable common area | The intersection or an unchanged larger region at both dates | Changes the population of interest and may discard information. |
| Restated series | Both measurements on an explicit reference boundary | Requires components or a defensible allocation. An assumed split by population produces an estimate for a loan balance. |

A map between territories can resolve location while leaving changes in industry definitions, reporting entities, collection channels and accounting treatment untouched. A code split with unknown membership can support a comparison at the common parent even when neither child has a defensible history. A mapping that works for office counts need not allocate their balances.

## 4. Composition and the direction of change

The case rate rises by one percentage point in each of two districts. Can the combined rate fall?

| District | Earlier cases / members | Later cases / members | Change within district |
| --- | ---: | ---: | ---: |
| A | 45 / 50 | 91 / 100 | 90% to 91% |
| B | 5 / 50 | 99 / 900 | 10% to 11% |
| Union | 50 / 100 | 190 / 1,000 | 50% to 19% |

With the earlier weights, the later rates give 51%. Changing only the rates on that basis contributes one percentage point. Switching to the later weights then subtracts 32 points. The resulting drop of 31 points concerns the observed union. Both within-district increases are real under the stipulated data. The example uses equal changes, so either order assigns the same contributions. With unequal changes the order can matter because weights and rates change together.

A fixed-weight calculation asks what the later rates would imply at a specified mix. It cannot establish why people moved or what would have happened to their individual outcomes if they had stayed.

## 5. Time and the comparison base

A closing count of offices is a stock. Openings during the month are events. Twelve closing counts of the same single office add to twelve appearances, even if it opened only once years ago. A mean of sampled closes describes those sampled instants. A time-weighted mean over the whole year needs durations or justified assumptions about the intervening days.

For a common positive level and successive monthly relatives expressed on a base of 100, the intermediate levels cancel in multiplication. For 102, 99 and 103 the three-month change is

```text
1.02 × 0.99 × 1.03 − 1 = 0.040094 = 4.0094%
```

If all three refer to one fixed base, the change between the first and last indexed levels is instead 103/102 − 1. Three overlapping year-on-year indices provide neither that chain nor a quarter-on-quarter growth rate. A common index base also gives no presumption that component indices add. Check weights, rebasing, chain links, price basis, seasonal treatment and revision policy before comparing a published aggregate with a calculation.

A gap from January to March can support an endpoint change. Calling it one month's growth requires another premise. Calendar pairing also needs a rule when one year has a date the other lacks.

For ordinary relative change, divide the difference by the old value. From zero to 100 the difference exists and the ratio is undefined. From 100 to zero the relative change is −1, or −100%. From −100 to −50 the signed formula gives −50% while the level rises by 50. A move from −100 to 10 crosses zero. A signed ratio of −1.1 is arithmetically available, yet the usual interpretation of growth from a positive base fails. State the levels and absolute change whenever the meaning of relative growth is unsettled.

## Related articles

- [Observation identity and analytical use](../01-Economic-measurement/02-Observation-identity-and-use.md)
- [Quarterly flows from cumulative amounts](../01-Economic-measurement/01-Quarterly-flows-from-cumulative-amounts.md)
