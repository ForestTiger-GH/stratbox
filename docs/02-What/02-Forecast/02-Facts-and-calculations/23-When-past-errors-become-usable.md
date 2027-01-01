# When past errors become usable

A release appears on Friday and the analyst obtains it on Sunday. The first checked table arrives on Tuesday. **The analyst might have used a direct reading on Monday. Tuesday's table cannot establish that it was available for Monday's decision.**

**Target definition TE-1.** Proposed eligibility of earlier forecast errors for choosing, fitting or evaluating a later method. The [information boundary](15-Information-at-the-forecast-origin.md) applies to the choice of method as well as the numbers it uses.

## Contents

1. What had become available?
2. Which error could affect a new forecast?
3. Can the final scores expose early use?
4. What changes after a correction?

## 1. What had become available?

**TE-01 · Evidence chain.** Identify the earlier prediction, outcome and its [eligible edition](18-Which-outcome-resolves-the-forecast.md), required interpretation, loss definition, time of availability and permissions for the particular use. Distinguish the first time calculation was possible from the first available checked result and evidence of actual use. A mapping first established on Tuesday can invalidate a claim about a Monday calculation using that mapping.

**TE-02 · Origin-specific selection.** At each decision time identify which earlier cases and revisions could be used, which were selected, exclusions and the applicable rule for delay or incomplete evidence. The target period having ended does not establish that its error was known. A final list of outcomes cannot establish what was available at every earlier origin.

## 2. Which error could affect a new forecast?

**TE-03 · Feedback.** Preserve the rule for using previous errors, the earliest eligible use, initial choice when no result is ready and any later replacement. Suppose A always predicts 100 and B always predicts 110. One is exact in each case. At origin t the latest eligible outcome is for t − 2. Choose the most recently known exact method, using A until evidence arrives.

**TE-04 · Distinguishing case.** Each letter below names one method. Each wrong choice costs ten. Compare the stated rule with a reconstruction that uses t − 1 before it is eligible.

| Exact methods | Eligible choices | Errors | Premature choices | Errors |
| --- | --- | ---: | --- | ---: |
| AABBAABB | AAAABBAA | 6 | AAABBAAB | 3 |
| ABABABAB | AAABABAB | 1 | AABABABA | 7 |
| AAAAAAAA | AAAAAAAA | 0 | AAAAAAAA | 0 |

For example, the eligible choices in the first two positions are always A. From position three, read the exact method two positions earlier. The premature rule starts using results at position two.

## 3. Can the final scores expose early use?

**TE-05 · Claim.** Identify eligibility independently of whether it improves, harms or leaves a score unchanged. In the first row the mean absolute errors are 7.5 and 3.75. In the second they are 1.25 and 8.75. The last row gives identical predictions. Neither accuracy nor identical decisions certify that the right evidence was used.

**TE-06 · Indirect influence.** Apply the time test to model selection, training, weights, validation, stopping decisions and corrections to past errors. A method can use timely operands after being chosen using an unavailable outcome. Where historical isolation cannot be established, distinguish retrospective exploration from performance attainable at the original times.

## 4. What changes after a correction?

**TE-07 · Revisions.** A new outcome can change a recorded assessment of an earlier forecast and enter a later decision if eligible then. It cannot retroactively enter an earlier information set. Preserve each earlier score as used, the corrected one and whether the rule uses first, fixed or updated outcomes.

**TE-08 · Reopening.** Identify affected selections, fitted results and claims of [comparative performance](22-Rankings-and-missing-forecasts.md). If a choice changes at one origin, establish the consequences for dependent later choices. A repeated final average can hide a changed path. State where missing selection history prevents reconstruction.
