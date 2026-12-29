# Forecast claims, information sets and revisions

An analyst raises a projected balance from 110 to 138. How much of the increase reflects a new view of growth? Under a simple growth rule, the answer can be **5 or 6**, depending on which starting balance the analyst uses for the comparison. The increase of 28 alone tells us neither the change in outlook nor its cause.

A forecast makes a claim about a quantity or event still unknown given particular information. To interpret a revision, recover the original claim, identify what changed and decide which assumptions can meaningfully be held fixed. The examples below use hypothetical balances in billions of the same currency.

## Contents

1. Identify the proposition behind a figure of 115.
2. Reconstruct the information available at the time.
3. Separate changes in the starting balance, growth and their interaction.
4. Judge a forecast against the right outcome and comparison set.
5. Distinguish forecast skill from the value of acting.

## 1. The proposition behind a number

Suppose an analyst writes on 15 January, “I expect the bank's corporate loan balance at 31 December to be 115.” This is a point forecast. To resolve it later, identify the bank or consolidated group, the loans included, accounting basis, currency, scale, closing date and which release of the actual balance will count. The **origin** is the time from which the analyst looks ahead. The **horizon** is the distance to the event being forecast. Even a December balance still unknown in January can be the subject of a prediction.

| Code | Another reading of 115 | What the statement supports |
| --- | --- | --- |
| P1 | “If rates stay high through June, the balance reaches 115.” | A conditional path. The calculation supplies no likelihood for the rate assumption. |
| P2 | “Under the severe funding shock, the balance falls to 115.” | A stress case chosen to expose a vulnerability. Absence of the shock leaves the conditional claim untested. |
| P3 | “Rolling forward the current schedule gives 115.” | A baseline projection under a convention. The author may expect the schedule to change. |
| P4 | “With a different credit limit the balance would have been 115.” | A counterfactual. The causal interpretation needs evidence that the comparison isolates the intervention. |
| P5 | “Reach 115 by December.” | A target. A plan could specify actions to pursue it. Neither gives the probability of success. |

These roles can coexist. An author may assign a probability to the condition in P1 and also make a prediction conditional on it. Dropping “if” in a chart or summary changes what the reader is entitled to infer. A manually chosen assumption is enough to explore a consequence. A claim that the assumption was an observed fact needs separate support.

## 2. Information available at the origin

An **information set** is the material admissible for a stated question at its cutoff. In the example below, an issuer publishes a 2025 closing balance of 100 on 8 January 2026. A local collection first receives it on 20 January. On 20 February the issuer corrects the balance to 120. Assume these are the only releases and the series definition is unchanged.

| Code | Question | Supported answer |
| --- | --- | --- |
| I1 | What was public by the end of 15 January? | 100. Both numbers concern the same December, but the correction appeared later. |
| I2 | What was in the local collection by that cutoff? | Neither release. The analyst might still have obtained 100 elsewhere. |
| I3 | What does the latest public release imply on 25 February at 10% growth? | 132. On the January public basis the same rule gives 110. |
| I4 | What did the analyst actually use? | The dates alone leave this open. The calculation and its inputs or contemporaneous records could settle it. |

Even a February correction **to the same 100** could be the wrong input for a January reconstruction. A saved report labelled January may contain a perfectly valid February selection. Compare the effective selection boundary with the claim. A day without a time can leave a noon cutoff unresolved. A local sequence number establishes order within its own history and needs a dated association to answer a calendar question. Claiming the latest eligible release also requires evidence that no omitted candidate would outrank it.

**Replay** asks what followed from the inputs actually used. **Historical reconstruction** asks what could have been computed with information available then. **Restatement** applies a later basis. If the original inputs are gone, an old report may establish the issued claim while leaving replay impossible.

For a fitted model, later knowledge can enter through training data, weights, classifications, transformations or documents retrieved during analysis. A person or an assistant can draw on later events even when the visible table is historical. Asking either to assume a past date cannot remove that knowledge. If these influences cannot be bounded, the exercise may still illuminate a scenario, with hindsight explicitly acknowledged.

## 3. Two changes and one interaction

Let the next balance be `base × (1 + growth)`. Suppose both growth assumptions are meaningful at both starting balances and the period, definition and rule stay fixed.

| Case | Base | Growth | Next balance | Change from A |
| --- | ---: | ---: | ---: | ---: |
| A · Original | 100 | 10% | 110 | 0 |
| B · New base only | 120 | 10% | 132 | +22 |
| C · New growth only | 100 | 15% | 115 | +5 |
| D · Both changes | 120 | 15% | 138 | +28 |

Through B, the starting balance adds 22 and growth adds 6. Through C, growth adds 5 and the starting balance adds 23. Both routes give 28. The extra 1 is the effect of applying the additional five percentage points to the extra 20 of starting balance.

The same term appears as `138 − 132 − 115 + 110 = 1`. Adding both effects at the old settings gives 27 and misses it. Adding both at the new settings gives 29 and counts it twice. Reporting **22 for the base, 5 for growth and 1 jointly** makes the comparison convention explicit. If growth depends on the starting balance, B or C may be infeasible. Then the arithmetic comparison may have no corresponding economic scenario. Neither route explains why the author changed the growth assumption.

Even “update the base” is ambiguous. With 105 fixed, replacing 100 by 102 lowers implied growth from 5% to about 2.94% because `105 / 102 − 1 ≈ 0.0294`. Fix growth at 5% instead and the new balance is 107.1.

**A corrected observation can play three roles.** Consider a separate forecast of a flow. Suppose comparable amounts accumulated since January are 100 through March and 260 through June. A correction of March from 100 to **105** changes the second quarter from `260 − 100 = 160` to `260 − 105 = 155`. This assumes both editions measure the same additive flow and the first quarter included in each June total agrees with its March comparator. If the population changed, a matching subtotal on the new basis may be needed before either difference can explain the change.

* If the quarter merely provides **context** beside a forecast of 115, the forecast can stand.
* If the quarter is an **input**, a projection at a fixed multiple of the quarter changes by −5 times that multiple. The old calculation remains an answer on the old basis.
* If the quarter is the **outcome** being predicted, the correction changes the assessment of the original forecast. Replacing the forecast as well would confound the effects.

## 4. Outcomes, uncertainty and skill

An **issued forecast** is the assertion released under the applicable authority. Preserve it together with its conditions and information set. A corrected issue is a successor. Evaluate the original against the declared outcome. For 115, signed error defined as forecast less actual is −1 against a first release of 116 and +1 against a revised 114. The absolute error is 1 in both cases. A change from bank to group reporting may instead leave the match unresolved. At an actual value of zero, an error divided by the actual is undefined.

Check where the outcome came from. A forecast copied into an observations table would score zero error against itself. Adding a scenario name distinguishes rows but still allows a query to select that copy as the outcome. A valid comparison needs independent outcome evidence and a matching target definition. The same applies to the starting point. If 100 is one feasible reconstruction of a rounded observation, applying a known growth rate gives a result conditional on that choice. Several forecasts sharing that input can also share its error.

Choose evidence appropriate to the assertion. A point calls for a stated loss on the matched value. A probability needs a defined event and a way to judge probability assignments across cases. For quantiles, intervals and distributions, the location of outcomes relative to the stated probabilities matters. A range of historical amounts consistent with rounding assigns no such probabilities. A path may be judged at an intermediate date, a ranking by ordering, a category by its definition and a time-to-event claim by whether and when the event occurred. A qualitative warning needs an observable condition before anyone can declare it fulfilled.

The probability of an event, confidence in the evidence and uncertainty about the model answer different questions. Missing inputs may justify a coarser range, several scenarios or withholding a prediction. To claim **skill**, compare against a benchmark on the same eligible origins, horizons, outcomes and scoring rule. If two absolute errors are 1 and 9, the mean is 5. Dropping the second institution when its reports disappear makes the visible mean 1 without improving either prediction. Account for missing outcomes, withdrawals and exclusions.

## 5. The value of acting

Two decision makers can accept the same forecast and reasonably act differently. One faces a high cost of falling short. The other pays heavily for unused capacity. A robust choice may cover several plausible paths at extra cost. Waiting may preserve an option or consume the remaining time to act. A favorable outcome on one occasion cannot establish the quality of the original choice.

To establish a decision, look for the authorized choice, its objectives, alternatives, constraints and information at that time. A recommendation can inform that choice. A commitment, its execution and its consequences each need further evidence. A warning can trigger reconsideration without changing a commitment. A strategy coordinates decisions over time, including how later information will affect them. A correct number alone leaves all those choices open.

## Related reading

[Compare the statements in two tables](../02-Table-interpretation/01-Comparison-of-forecast-tables.md) · [Identify the scope of a review decision](../03-Revision-and-agreement-semantics/01-Scope-of-a-review-decision.md)
