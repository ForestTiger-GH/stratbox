# Ranking forecasters with missing cases

**Compare the identities of the cases before comparing mean losses.** Two analysts can each have three scores and share only two of them. A fair comparison on those two can reverse when one outcome is revised.

**Target Forecast procedure.** Produce an order on a declared population or show why an order cannot be supported. Use exact millions and mean absolute error in the example.

## Contents

1. Recover every opportunity to forecast.
2. Identify separate and common cases.
3. Recalculate after a correction.
4. Test pairwise wins against the full population.
5. Account for missing evidence and reopen the comparison.

## 1. Who was expected to submit?

**A1 · Start from the schedule.** For [KS-01](../../../02-What/02-Forecast/02-Facts-and-calculations/22-Rankings-and-missing-forecasts.md#1-which-cases-were-due) establish the cases independently of the files received. Record eligible authors and occurrences, selection cutoff, horizon, available information, target, [outcome rule](09-Resolving-and-scoring-a-forecast.md), loss, weights and tie policy. Comparing actual answers delivered can include different opportunities. A comparison of methods on common information requires equivalent opportunities. Preserve which exercise was requested.

Under [KS-02](../../../02-What/02-Forecast/02-Facts-and-calculations/22-Rankings-and-missing-forecasts.md#1-which-cases-were-due) give each author and case separate submission and outcome findings. A known abstention, missing submission evidence, late response, withdrawal, unmet condition and incompatible target require different remedies. A valid submission may still lack an outcome. Count an eligible zero. In the example a dash marks a missing member of that selection. Preserve its reason with the case.

## 2. Which losses belong together?

**A2 · Match on the full case.** For [KS-03](../../../02-What/02-Forecast/02-Facts-and-calculations/22-Rankings-and-missing-forecasts.md#2-what-changes-with-the-release) within a common horizon and selection rule take the following positions. Give each included case weight one.

| Case | Author | Peer | First outcome | Later outcome |
| --- | ---: | ---: | ---: | ---: |
| 1 | 150 | 158 | 160 | 130 |
| 2 | 162 | 164 | 160 | 160 |
| 3 | 200 | — | 100 | 100 |
| 4 | 155 | 155 | — | — |
| 5 | — | 100 | 110 | 110 |

Both authors submitted four positions. Case 4 supports a comparison of the two offers, with no error yet. Cases 1, 2 and 3 support the author's own loss. Cases 1, 2 and 5 support the peer's. Take cases 1 and 2 for the paired assessment.

## 3. Does the revised release change the verdict?

**A3 · Recalculate each numerator and denominator.** Under [KS-04](../../../02-What/02-Forecast/02-Facts-and-calculations/22-Rankings-and-missing-forecasts.md#2-what-changes-with-the-release) use the same cases across releases here.

| Sample | First mean | Later mean |
| --- | ---: | ---: |
| Author on shared cases | (10 + 2)/2 = 6 | (20 + 2)/2 = 11 |
| Peer on shared cases | (2 + 4)/2 = 3 | (28 + 4)/2 = 16 |
| Author on own cases | 112/3 | 122/3 |
| Peer on own cases | 16/3 | 14 |

On the pair the peer wins first and the author later. Separate means favor the peer both times. Attribute the paired reversal to the changed outcome on case 1. Keep the two separate samples for descriptive use.

## 4. Can several pairwise results produce one order?

**A4 · Inspect the intersection.** Under [KS-05](../../../02-What/02-Forecast/02-Facts-and-calculations/22-Rankings-and-missing-forecasts.md#3-can-pairwise-wins-give-an-overall-ranking) take another exercise with an actual of 100 in each case.

| Case | A | B | C |
| --- | ---: | ---: | ---: |
| Common | 102 | 102 | 102 |
| East | 100 | 101 | — |
| South | — | 100 | 101 |
| West | 101 | — | 100 |

A beats B on Common and East, B beats C on Common and South, and C beats A on Common and West. In each pair the winner has mean one and the other 1.5. Retain the three paired results with their populations.

For [KS-06](../../../02-What/02-Forecast/02-Facts-and-calculations/22-Rankings-and-missing-forecasts.md#3-can-pairwise-wins-give-an-overall-ranking) require a common population before claiming an order covering all three on identical cases. Only Common remains. All three tie at two. State that three of four scheduled cases have dropped out. An empty intersection would leave this comparison unavailable. Check whether exclusion removes an entire category essential to the intended use.

## 5. What can be said about all scheduled cases?

**A5 · Test the unknown terms.** For [KS-07](../../../02-What/02-Forecast/02-Facts-and-calculations/22-Rankings-and-missing-forecasts.md#4-what-can-the-reader-infer) on the first five cases the missing case 4 loss is common if the outcome and basis are common. It cancels in a difference of equally weighted sums. Suppose a separate service assessment charges p for the peer's absence on 3 and a for the author's on 5. The first summed difference, author less peer, is 96 + a − p. The later one is 80 + a − p. With p − a = 90 the service order reverses. Divide by five for the corresponding means. These are stipulated absence costs, never observed errors. Without an authorized charge or defensible restriction, withhold an unsupported full-schedule order.

Under [KS-08](../../../02-What/02-Forecast/02-Facts-and-calculations/22-Rankings-and-missing-forecasts.md#4-what-can-the-reader-infer) retain actual scored identities, weights, exclusions, evidence, benchmark, uncertainty and terms for ties. On recovery reconcile the schedule with outstanding submissions and the [release history](08-Reviewing-a-revised-outcome.md). Recompute affected intersections as well as losses. A late submission can enter a retrospective exercise. Keep the order [available at the next origin](14-Recovering-the-use-of-earlier-errors.md) separately.

**FIXED.** A paired ranking requires the same eligible cases. Equal counts cannot establish a match.

**BOUNDED_OPEN.** The analyst can report descriptive means, a matched comparison or a declared service loss. Show the difference in coverage and test whether the same order survives the chosen missing-case treatment.
