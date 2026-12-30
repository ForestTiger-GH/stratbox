# Common movements and selected correlations

**Two series can have a correlation above 0.98 and zero correlation after removing two known common movements.** Even a perfect match can be surprisingly easy to find when many candidates compete. These are separate problems. The first can arise with a pair chosen in advance. The second can arise in a collection with no common trend at all.

We will use two constructed examples. The first keeps the pair fixed and changes what is measured. The second keeps the measurement fixed and changes how the pair is chosen. Neither provides a probability for a real economic relationship.

## Contents

1. Decide why the second series is relevant.
2. Recover the contribution of a shared trend and a seasonal pattern.
3. Count perfect matches when three peers compete.
4. Calculate the cost of choosing the winner again.
5. Check what would have been known before the target arrived.

## 1. Why place these series together?

A channel accounts for part of a lender's advances. Outstanding claims and new advances enter the same balance reconciliation. Two lenders serve different populations under comparable contracts. All three are useful reasons to look at another series. They do different work.

- **Component.** If the total consists of A and B, the covariance of A with the total is the variance of A plus its covariance with B. Even when the last term is zero, a varying A contributes directly to the association. For comparison with the rest, first establish a complete, non-overlapping partition.
- **Counterpart.** A balance can be linked to advances through repayments and other movements. A weak correlation need not undermine that accounting relation.
- **Peer.** Matching definitions and known differences in populations can justify a comparison before any coefficient exists. A shared denominator, common inputs or an identical series in another unit can make two apparent peers mechanically related.

Record the direction and period of applicability of a definition. A change of perimeter can break it partway through a history. A common release is useful for navigation. A saved favourite tells us what a reader once chose. Neither fact measures co-movement.

## 2. A strong association with known common movements

Here are eight quarters of two invented positive series. The amounts use one fixed unit. Time t rises by two per quarter. The quarter effect s repeats every four quarters. The final two columns give the distinct movements u and v used to construct the amounts.

| Quarter | A | B | t | s | u | v |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 85 | 85 | −7 | 1 | 1 | 1 |
| 2 | 83 | 79 | −5 | −1 | 1 | −1 |
| 3 | 85 | 89 | −3 | −1 | −1 | 1 |
| 4 | 99 | 99 | −1 | 1 | −1 | −1 |
| 5 | 105 | 105 | 1 | 1 | −1 | −1 |
| 6 | 103 | 107 | 3 | −1 | −1 | 1 |
| 7 | 113 | 109 | 5 | −1 | 1 | −1 |
| 8 | 127 | 127 | 7 | 1 | 1 | 1 |

The common path is `100 + 3t + 4s`. Add 2u for A and 2v for B. All four input columns sum to zero. Multiply any two distinct input columns row by row and add. Each of the six sums is zero. The sums of squares are 168 for t and 8 each for s, u and v.

Pearson correlation divides the sum of paired deviations' products by the geometric mean of the two sums of squared deviations. Here the two sums of squares are equal at each step. The trend contributes 9 × 168 = 1,512 to each and to their common product sum. The season contributes 16 × 8 = 128. Each distinct movement contributes 4 × 8 = 32 to its own series and zero to the common product.

| What is compared | Product sum | Squared deviations in each | Correlation |
| --- | ---: | ---: | ---: |
| Levels | 1,640 | 1,672 | 0.981 |
| After removing 3t | 128 | 160 | 0.800 |
| After removing 4s | 1,512 | 1,544 | 0.979 |
| After removing both | 0 | 32 | 0 |

All four results are correct. To describe total co-movement the common trend may be part of the phenomenon of interest. To ask whether the two remaining movements vary together, it is a competing explanation. Zero here concerns a linear association on eight observations. It proves neither independence nor absence of a nonlinear or delayed relation.

The controls are known by construction. In observed data the choice and fit of a trend or seasonal model add uncertainty. A fit made on all eight quarters uses later information even if the resulting chart is cropped to quarter four. Differences, changes in logarithms for positive levels, rank correlation and changes over a year each ask a further question. Comparing the largest coefficient after trying them all also changes the search.

## 3. One target and three competing peers

Fix the signs of six successive changes in a target, with three rises and three falls. Represent rises by +1 and falls by −1. Give each of three labelled candidates an independent, uniformly chosen sequence with exactly three rises. Duplicates are allowed in this experiment. There are 20 ways to choose the three positions for the rises.

The mean sign is zero and each sum of squares is six. With k common rises, there are also k common falls. Correlation is `(4k − 6) / 6`. The counts for k = 0, 1, 2, 3 are 1, 9, 9 and 1. Only the exact target and its opposite have absolute correlation one.

A single candidate succeeds in 2 of 20 cases. Search all three and the chance of at least one perfect match is 1 − (18/20)³ = 27.1%. The complete count follows by choosing the matching positions among the three candidates, then assigning one of two perfect sequences or one of eighteen other sequences to each.

| Number of perfect candidates | Panels out of 8,000 |
| ---: | ---: |
| 0 | 5,832 |
| 1 | 1,944 |
| 2 | 216 |
| 3 | 8 |

A scan can return a perfect coefficient in 2,168 panels. A display showing one pair alone hides how many opportunities were available. In a real search first determine which series are eligible for the reader, eliminate equivalent representations and mark shared inputs. Reconsider even an unchanged pair's rank if the permitted set changes. A hidden series can affect a visible rank if exclusions occur too late.

## 4. A later check or another selection?

Use a fresh block of six changes with its own fixed balanced target. Draw the three candidate patterns independently again. Success now means a perfect coefficient **with the same sign** for the same candidate. A previously matching candidate has only one successful later sequence among twenty.

**Fix the winner.** At the end of the first block, take the first perfect candidate in a stated order. Return no match if none qualifies. Each of the 2,168 successful first panels has 1 × 20 × 20 acceptable later panels. Of the 8,000² possible panel pairs, 867,200 pass, or 1.355%.

**Choose again.** Now allow any first-block winner to survive. On a first panel with m perfect candidates there are `8,000 − 19^m × 20^(3 − m)` satisfactory later panels. Every one of those m would have to miss its single favourable pattern to leave no survivor.

| Earlier winners | Earlier panels | Later panels with at least one survivor | Successful pairs |
| ---: | ---: | ---: | ---: |
| 1 | 1,944 | 400 | 777,600 |
| 2 | 216 | 780 | 168,480 |
| 3 | 8 | 1,141 | 9,128 |

The second rule passes 955,208 pairs. The extra 88,008 occur when the fixed winner would have failed. A claim about the best survivor is possible under that rule. Confirming a specific choice made earlier is a different claim. If a later period helps rank survivors, reserve another untouched period for a prospective check.

Uniform balanced sequences and independent blocks make these counts exact. Persistent series, overlapping growth windows, common shocks and missing observations change the calculation. An uncertainty interval for one specified pair is a different object from a reference distribution for the largest statistic in a search. A credible test of that search repeats the transformations, lags, exclusions and ranking under a justified model of no relevant relation. Shuffling individual months can break serial dependence. Resampling pairs together can preserve the relation being tested. Without a defensible comparison, report the observed association with its scope.

## 5. Earlier in economic time

Define a lag of one as pairing January for X with February for Y. Suppose February's Y appeared on 5 March and January's X on 20 March. On 5 March the one-month lead in period labels supplies no usable predictor for a decision made before Y appeared.

Check the paired dates, gaps, publication delays, access, revisions, fitting history and actual information cutoff. Repeating one quarter's value in three monthly positions invents observations. Overlapping annual changes share much of their source history. Check whether a single unusual episode, a different admissible seasonal treatment or the latest regime changes the sign.

To claim predictive improvement, specify the target, horizon, allowable information, baseline forecast and loss before examining later outcomes. At each decision date fit only with then-eligible evidence. Separate the assessment periods as needed for publication delays, dependent observations and overlapping horizons. Retain the comparison even if the answer is no improvement. Better performance on that test still leaves causal explanation open.

## Related reading

- [Selecting an economic series](../01-Economic-measurement/04-Selecting-an-economic-series.md)
- [Seasonal adjustment and endpoint revisions](01-Seasonal-adjustment-and-endpoint-revisions.md)
- [Availability of past forecast errors](../../02-Forecast/01-Assumptions-and-information-sets/04-Availability-of-past-forecast-errors.md)
