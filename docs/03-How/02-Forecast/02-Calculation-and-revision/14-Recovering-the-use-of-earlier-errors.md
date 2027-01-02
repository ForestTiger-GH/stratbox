# Recovering the use of earlier errors

**A past error becomes usable only when its required evidence is available to this decision.** A comparison reconstructed with tomorrow's outcome can look better, worse or exactly the same.

**Target Forecast procedure.** Use when earlier errors inform a selection, training exercise or review of a later forecast. Recover the decision at each origin before aggregating scores.

## Contents

1. Establish when each result became usable.
2. Reconstruct the selection at each origin.
3. Test an early response against a delayed one.
4. Inspect indirect use.
5. Reopen dependent choices.

## 1. Which event establishes eligibility?

**A1 · Work back from the decision.** For [TE-01](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#1-what-had-become-available) pair the earlier forecast actually in scope with its [eligible outcome](09-Resolving-and-scoring-a-forecast.md), interpretation, conversion, loss definition and permissions. Record when calculation became possible, when a checked result became available to the decision maker and what evidence establishes actual use.

Suppose the outcome is public Friday, acquired Sunday and checked Tuesday. A Monday decision requiring a checked result cannot use Tuesday's result. An authorized direct reading on Monday may qualify under a different rule if the mapping and other evidence already exist. A mapping first established Tuesday also prevents that particular Monday calculation.

## 2. What could the next editor choose?

**A2 · Rebuild each origin separately.** Under [TE-02](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#1-what-had-become-available) order the scheduled origins. At each one recover applicable delay, inclusion of the cutoff itself, eligible revisions, outstanding cases and the information actually selected. Keep the result of that decision before advancing. An earlier target date does not establish timely resolution.

Under [TE-03](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#2-which-error-could-affect-a-new-forecast) suppose A always predicts 100 and B always predicts 110. One prediction is exact each time. At position t the most recent eligible outcome is for t − 2. Choose the most recently known exact method. Until one is known choose A. If a necessary outcome is missing, apply the actual fallback rule. Leave a missing rule unresolved where it affects the choice.

## 3. Would using the previous period make a difference?

**A3 · Replay both histories.** For [TE-04](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#2-which-error-could-affect-a-new-forecast) use one letter per scheduled case. The eligible rule starts with AA and copies the first six letters of the exact sequence. The premature rule starts with A and copies the first seven. Compare each position to the exact letter and charge ten for every mismatch.

| Exact sequence | Eligible choices | Premature choices | Mean absolute losses, eligible and premature |
| --- | --- | --- | --- |
| AABBAABB | AAAABBAA | AAABBAAB | 7.5 and 3.75 |
| ABABABAB | AAABABAB | AABABABA | 1.25 and 8.75 |
| AAAAAAAA | AAAAAAAA | AAAAAAAA | 0 and 0 |

Under [TE-05](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#3-can-the-final-scores-expose-early-use) the first row gives six and three misses. The second gives one and seven. In the third, demanding the record of access at position two can reveal different methods of selection behind the same answer. Neither the sign of the improvement nor the final decision is an eligibility test.

## 4. What else can carry later knowledge?

**A4 · Check the way the rule was chosen.** Under [TE-06](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#3-can-the-final-scores-expose-early-use) apply the [origin check](05-Checking-a-forecast-input-at-origin.md) to training, mapping, weights, rules for adjusting the method, validation, stopping and any later reclassification of outcomes. Selecting the delay with the smallest loss after seeing all eight cases is an additional decision. Its performance on those cases cannot establish availability at the first origin.

If timing or independence cannot be established, retain a retrospective exploration within its authority and limit the historical claim. Reducing the number of input rows cannot remove information already embodied in the choice of method.

## 5. Where does a correction stop?

**A5 · Follow the uses.** For [TE-07](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#4-what-changes-after-a-correction) suppose the exact method for case 2 was A on the first eligible issue and changes to B before case 5, after the decision at case 4. Under the two-step rule case 4 still used A. At case 5 the newest eligible case is 3, so changing only case 2 need not change this next choice. A cumulative training rule can still depend on 2. Keep the first assessment, correction, time of availability and rule for selecting revisions.

For [TE-08](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#4-what-changes-after-a-correction) recover the last supported decision after interruption. Follow the actual dependencies through later choices, fitted parameters and [rankings](13-Ranking-forecasters-with-missing-cases.md). Recalculate affected uses with a separately identified information basis. Check beyond a matching final mean. If the selection record is lost, identify the first uncertain choice and preserve provably independent later results. No historical submission changes through this replay.

**FIXED.** Establish eligibility at each original decision including the choice of method.

**BOUNDED_OPEN.** The selector may use fixed outcomes or eligible revisions with declared initial and delay rules. Change the delay by one period and test histories where the resulting score improves, deteriorates and remains identical.
