# Explaining a change in panel results

**A published forecast of 120 can survive a change of participants, a revision of ten and a later editorial reduction.** Reconstruct each contributor's position before explaining why the published amount stayed fixed.

**Target Forecast procedure.** Compare panels of competing forecasters across rounds for the same target. Keep their contributions separate from a [combined editorial position](25-Assembling-a-team-forecast.md).

## Contents

1. Reconstruct the panel on each date.
2. Separate entry, departure and revision.
3. Check the effect of weights.
4. Determine whether the common group is usable.
5. Report the scope of the comparison.

## 1. Who was represented?

**A1 · Establish both rosters.** Under [CP-01](../../../02-What/02-Forecast/02-Facts-and-calculations/11-Comparing-panels-of-contributors.md#1-who-contributed) recover expected participants, eligible members, selected contribution and version for each, selection time, target, horizon, relevant information, weights and exclusions. Resolve duplicated files, replacements and missing responses. A second alternative from one contributor adds no independent member. Fix the correspondence across rounds before calculating changes.

Under [CP-02](../../../02-What/02-Forecast/02-Facts-and-calculations/11-Comparing-panels-of-contributors.md#1-who-contributed) suppose the target period and quantity are identical and all figures are exact millions. Give each selected contributor equal weight within a round. Keep their own assumptions, the mechanical mean and the editorial adjustment.

| Round | Selected positions | Mean | Adjustment | Issued |
| --- | --- | ---: | ---: | ---: |
| 1 | A 100, B 140 | 120 | 0 | 120 |
| 2 | B 150, C 90 | 120 | 0 | 120 |
| 3 | B 152, C 94 | 123 | −3 | 120 |

## 2. Did the same people change their views?

**A2 · Reconcile the movement.** For [CP-03](../../../02-What/02-Forecast/02-Facts-and-calculations/11-Comparing-panels-of-contributors.md#2-which-changes-offset-one-another) choose an explicit order. Remove departures from the earlier calculation, compare the continuing group at both dates, add entrants on the later terms, then include the change of editorial adjustment. Normalize the applicable weights within each group.

For [CP-04](../../../02-What/02-Forecast/02-Facts-and-calculations/11-Comparing-panels-of-contributors.md#2-which-changes-offset-one-another) moving from 1 to 2 removes A, raising 120 to 140. B moves to 150. Adding C brings the mean to 120. The contributions +20, +10 and −30 sum to zero. From 2 to 3 the same members raise the mean by three and the editor lowers the result by three. Reconcile any [rounding residual](18-Reproducing-the-arithmetic-of-a-forecast.md) separately. No claim about the reasons for the changes follows from the arithmetic.

## 3. How much came from different weights?

**A3 · Change one input group at a time.** Under [CP-05](../../../02-What/02-Forecast/02-Facts-and-calculations/11-Comparing-panels-of-contributors.md#3-what-if-the-weights-change) reweight the second panel to three quarters B and one quarter C. The weighted mean rises from 120 to 135 with both opinions fixed. Retain the actual [value and weight pairs](23-Combining-rates-shares-and-averages.md).

For [CP-06](../../../02-What/02-Forecast/02-Facts-and-calculations/11-Comparing-panels-of-contributors.md#3-what-if-the-weights-change) now compare the earlier equal-weight mean with the new weighted mean of 137.5 on B 152 and C 94. Leave editorial adjustments out of this separate exercise.

| Order | Opinion effect | Weight effect | Movement |
| --- | ---: | ---: | ---: |
| Opinions first | 123 − 120 = 3 | 137.5 − 123 = 14.5 | 17.5 |
| Weights first | 137.5 − 135 = 2.5 | 135 − 120 = 15 | 17.5 |

Alternatively report three for changed opinions, fifteen for changed weights on the old amounts and −0.5 for their interaction. Confirm that each crossed combination is meaningful before attributing the change.

## 4. Can the common group disappear?

**A4 · Test the denominator.** Under [CP-07](../../../02-What/02-Forecast/02-Facts-and-calculations/11-Comparing-panels-of-contributors.md#4-which-interpretation-survives) if the rosters are disjoint, identities are uncertain or common members have zero usable weight in either round, withhold an unsupported within-member comparison. Preserve eligible separate means and the change in composition. An empty eligible set gives no ordinary mean. A new editor occupying the same role may continue the office's contribution while ending a personal comparison.

## 5. What can another reader establish?

**A5 · Recover and limit the explanation.** Under [CP-08](../../../02-What/02-Forecast/02-Facts-and-calculations/11-Comparing-panels-of-contributors.md#4-which-interpretation-survives) retain both populations, actual choices, contributions, [adjustments](20-Carrying-or-withdrawing-an-adjustment.md) and the reconciliation. If a submission arrives late or a weight is corrected, distinguish a new retrospective exercise from the result available at the earlier selection. Establish the latest supported comparison after a lost response. Identify changes in horizon, common inputs, missing explanations and known limits of independence.

A stable publication cannot establish consensus or predictive performance. For a table of several means, [test the relationships across its rows](27-Testing-a-table-of-component-means.md) before treating those means as a complete additive forecast.

**FIXED.** A movement on the common group requires identifiable contributors with usable weights on both dates.

**BOUNDED_OPEN.** The analyst can report a declared order of changes or a separate interaction term. Reconcile to the actual issued movement and examine a case with no overlap.
