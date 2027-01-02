# LLD-SBX-A01-002720 · Which predictive gain can be claimed

**The leading procedure can differ at one month and one year.** This proposed [gain assessment](../../../02-What/01-Stratbox/01-Statistical-objects/50-Predictive-value-against-a-baseline.md#4-how-strong-is-the-conclusion) determines [which predictive improvement](../../../03-How/01-Stratbox/04-Integration-and-calculation/50-Comparing-predictions-with-a-feasible-baseline.md) a reader may attribute to a procedure.

[Direct dependencies](78-Predictive-gain-dependencies.md#lld-sbx-a01-002720) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m03) · [R03](#lld-sbx-a01-002720r03). Determines which predictive statement follows from the assessed gains.
- Contributes [ARC-SBX-A01-000150#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m02) · [R02](#lld-sbx-a01-002720r02). Supplies eligible losses and horizon-specific projection evidence.
- Contributes [ARC-SBX-A01-000140#M06](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m06) · [R03](#lld-sbx-a01-002720r03). Assesses the applicability of the uncertainty statement to the actual question.
- Contributes [ARC-SBX-A01-000300#M02](../../../04-Architecture/02-Forecast/04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000300m02) · [R03](#lld-sbx-a01-002720r03). Establishes the revised assessment against a preserved Forecast result.
- Contributes [ARC-SBX-A01-000330#M03](../../../04-Architecture/02-Forecast/04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000330m03) · [R03](#lld-sbx-a01-002720r03). Recovers the applicable standing of an issued projection.

## Contents

1. Identify the objective.
2. Compare horizons and exceptions.
3. Bound the conclusion and any revision.
4. Change one difficult date.

## 1. Identify the objective

### LLD-SBX-A01-002720#I01

**FIXED.** The comparison owner decides the supported gain under the stated loss, coverage and information rules. The owner of a submitted forecast preserves its issue and decision history. Evaluation of a corrected outcome cannot modify what was submitted.

### LLD-SBX-A01-002720#R01

Take the [rival definitions](71-LLD-SBX-A01-002690-Feasible-rival.md#lld-sbx-a01-002690r03), common decision losses, complete service account and planned material improvement δ in the loss unit. Define the scope of the comparison before evaluating signs. In this lower-loss profile gain is mean baseline loss less mean rival loss. For a requirement to improve strictly and achieve at least a nonnegative δ require both gain above zero and gain at least δ.

Separate exact equality, a positive gain below the criterion, a material improvement, a deterioration and unresolved comparisons. Preserve the observed magnitude and direction where supported. A positive point estimate does not automatically establish reliable future improvement.

## 2. Compare horizons and exceptions

### LLD-SBX-A01-002720#R02

For each horizon return its due and eligible origins, information sets, coverage, paired losses and uncertainty. Compare decisions within horizon. Combining horizons requires the specified joint objective, comparable units, explicit weights and policy for missing cells. If one procedure wins at one horizon and loses at another, retain the reversal even with an authorized summary.

For a sensitivity exercise with c common equally weighted decisions and sum S of loss differences, the mean excluding i is (S − dᵢ)/(c − 1) for c greater than one. This describes fixed predictions and a change to the evaluation roster only. Replaying a learning rule without that observation can change later decisions and requires a distinct historical sequence.

## 3. Bound the conclusion and any revision

### LLD-SBX-A01-002720#R03

Resolve overlap of target periods, shared outcomes and training histories. Record selection from earlier strategies, use of these losses in tuning and effects of exceptional dates or regimes. Require an admissible uncertainty assessment for the actual loss sequence and claim before any broader statement. An interval for a fixed coefficient cannot stand for this comparison. With inadequate evidence report the observed comparison on its stated dates only.

Recover the actual target edition, forecast standing if applicable and every affected origin on a revision. Retain the former score and calculate a separately identified renewed result under the applicable rule. A prior issued forecast, a conditional numerical exercise and a fit on training observations remain distinct. A predictive gain alone cannot establish cause.

### LLD-SBX-A01-002720#R04

**BOUNDED_OPEN.** The analyst may request separate horizon summaries, a qualified common objective or both. Bound contrasts, deletions, sensitivity runs and dependent choices. Preserve any interrupted or unexamined portion. Reassess selection validity on retuning. Reopen the conclusion when eligibility, information, loss, coverage, deadline or prior exposure changes.

## 4. Change one difficult date

### LLD-SBX-A01-002720#V01

At one horizon let paired gains be 1, 3 and −6. On the first two decisions the gain is two. On all three it is −2/3. At another horizon let all three gains be one. Reporting only the latter conceals a reversal. Equal weight across the two horizon means gives 1/6 under that explicit objective.

### LLD-SBX-A01-002720#V02

A reviewed prediction is 150 and its rival 140. With outcome 160 their absolute losses are 10 and 20. With a corrected outcome 130 they are 20 and 10. The preferred prediction changes under the new basis. Neither frozen value changes.
