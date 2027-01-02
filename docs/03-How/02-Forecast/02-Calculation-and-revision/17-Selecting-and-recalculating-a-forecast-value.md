# Selecting and recalculating a forecast value

**Two candidates can both say 110 and react differently to a correction.** Identify the one that governs this use before following its formula or changing any input.

**Target Forecast procedure.** Recover the author's effective amount, reproduce a calculation when the required inputs are available and isolate the results that cannot be established. Work from supplied or directly entered figures without requiring a statistical connection.

## Contents

1. Establish the purpose and the alternatives.
2. Test the choice with a corrected base.
3. Recover the formula and bind the actual operands.
4. Resolve dependencies and failures.
5. Compare the output with the retained result.
6. Reopen the decision after a change.

## 1. Which value does the reader need?

**A1 · Identify each candidate.** For [FE-01](../../../02-What/02-Forecast/02-Facts-and-calculations/01-Which-number-governs.md#1-what-did-the-author-supply) separate the submitted entry, imported expression and saved value, calculation on confirmed inputs, control calculation, alternative, manual adjustment and effective forecast. Keep their status and evidence. Under [FE-02](../../../02-What/02-Forecast/02-Facts-and-calculations/01-Which-number-governs.md#1-what-did-the-author-supply) name the responsible participant, contribution, revision, scenario, measure, period, unit, conditions and use. A reader can quote the submitted figure while the amount for onward calculation remains undecided.

For [FM-01](../../../02-What/02-Forecast/02-Facts-and-calculations/02-Formulas-and-their-inputs.md#1-which-rule-was-supplied) record the rule's owner, definition, revision, scope, result kind, input roles and conditions. A local rule can stop at one document. Specify whether the expression supplies the value or checks a separately supplied position.

## 2. Which quantity governs?

**A2 · Change one premise in a preview.** Under [FE-03](../../../02-What/02-Forecast/02-Facts-and-calculations/01-Which-number-governs.md#2-which-relationship-is-intended) start from an opening balance of 100 million, an entered closing level of 110 and entered growth of 10%. They agree. Their numerical agreement establishes no direction of calculation. For [FE-04](../../../02-What/02-Forecast/02-Facts-and-calculations/01-Which-number-governs.md#2-which-relationship-is-intended) correct the opening balance to 105 with no other change.

| Author's decision | Effective level | Growth | Consequence |
| --- | ---: | ---: | --- |
| Keep two independent assertions | 110 | 10% | Retain both and show the failed identity |
| Derive the rate from the level | 110 | 5/105 as a fraction, about 4.76% | Rate changes |
| Derive the level from growth | 115.5 | 10% | Level changes |
| Use the level with an independent check | 110 | 10% tested | Entered less calculated is −5.5 |

Under [FE-05](../../../02-What/02-Forecast/02-Facts-and-calculations/01-Which-number-governs.md#3-what-can-another-calculation-use) record the actual governing choice, authority, reason, alternatives and unresolved findings for each purpose. Permit a named comparison of two candidates. Hold a dependent forecast needing one choice if neither has been selected.

## 3. What does the expression actually read?

**A3 · Resolve each input occurrence.** Under [FM-02](../../../02-What/02-Forecast/02-Facts-and-calculations/02-Formulas-and-their-inputs.md#1-which-rule-was-supplied) preserve source expression where available, location, interpretation, cached result, reported failure and evidence of the original computation. A missing expression can limit use to quotation. Do not execute attached instructions or trigger outside actions merely because a workbook arrived.

For [FM-03](../../../02-What/02-Forecast/02-Facts-and-calculations/02-Formulas-and-their-inputs.md#2-which-inputs-does-it-use) bind each required occurrence to its actual entry, contribution and revision, scenario, period, quantity, unit, selected candidate and role. Identify constants, user choices, inherited assumptions, historical values and other results. In a rule that uses the same base twice, changing only one occurrence to a new revision changes the calculation. Keep both appearances.

For [FM-04](../../../02-What/02-Forecast/02-Facts-and-calculations/02-Formulas-and-their-inputs.md#2-which-inputs-does-it-use) after a layout change suppose D6 holds Alternative and Base has moved to D7. Both show 110. Test a separate example with D7 at 111 and D6 at 110. A rule for twice Base must now return 222. A reference still giving 220 requires investigation. Confirm the [economic match](../01-Import-and-comparison/07-Following-a-position-through-table-changes.md) before reusing a reference.

## 4. Which results are blocked?

**A4 · Work from the chosen results back to their inputs.** Under [FM-05](../../../02-What/02-Forecast/02-Facts-and-calculations/02-Formulas-and-their-inputs.md#3-where-can-calculation-stop) identify applicable branches. Evaluate the condition first. Distinguish an unknown condition from a known negative one. Resolve only the inputs required under that decision, including independent checks. Mark any out-of-scope period, incompatible unit, missing input, denied access, unsupported operation, unavailable external dependency, arithmetic error or open choice at the affected use.

Under [FM-06](../../../02-What/02-Forecast/02-Facts-and-calculations/02-Formulas-and-their-inputs.md#3-where-can-calculation-stop) when following an unresolved dependency, retain the active path. A return to a position on that path establishes a cycle. Inspect the remaining required relations to find every mutually dependent member. If A needs B and B needs A, both are circular. C equal to twice A is blocked downstream. Independent D can proceed. A saved answer cannot seed this cycle. A simultaneous model would need its own solution rule and validity conditions.

For [FE-06](../../../02-What/02-Forecast/02-Facts-and-calculations/01-Which-number-governs.md#3-what-can-another-calculation-use) a missing required operand leaves the governing calculation unavailable. An unused entry cannot take its place silently. When the entry governs and only a check requires the missing input, retain the entry under its terms and [identify the blocked check](19-Resolving-discrepancies-and-missing-checks.md).

## 5. What can be reproduced?

**A5 · Calculate from available prerequisites.** Under [FM-07](../../../02-What/02-Forecast/02-Facts-and-calculations/02-Formulas-and-their-inputs.md#4-what-can-the-reader-reproduce) start with qualified independent inputs. Resolve a result when every required predecessor has a supported value. Use the specified [arithmetic and order](18-Reproducing-the-arithmetic-of-a-forecast.md), context and actual occurrence of changing references. Record who computed it, what was used, which branch was taken, result and qualifications. Compare against the remembered value even if only one governs.

For [FM-08](../../../02-What/02-Forecast/02-Facts-and-calculations/02-Formulas-and-their-inputs.md#4-what-can-the-reader-reproduce) distinguish reading a permitted retained output, recalculating from available operands and obtaining those operands independently. Recheck access separately. If interrupted, retain completed results only with their exact input and rule basis. Rebuild any unresolved links before continuing. Missing material can limit recomputation without erasing a quotation.

## 6. Does the earlier issue change?

**A6 · Reassess dependent uses.** Under [FE-07](../../../02-What/02-Forecast/02-Facts-and-calculations/01-Which-number-governs.md#4-what-if-the-choice-changes) compare the selection rule, effective result, inputs, checks, [adjustments](20-Carrying-or-withdrawing-an-adjustment.md) and explanations separately. Switching between two equal 110 candidates changes the response to the next base correction.

For [FE-08](../../../02-What/02-Forecast/02-Facts-and-calculations/01-Which-number-governs.md#4-what-if-the-choice-changes) at a later opening of 120, fixed growth gives 132. A fixed 110 implies about −8.33%. Identify each as a [new exercise](07-Restating-a-forecast-on-a-revised-basis.md). Keep the original issue with its 110 and actual supporting basis. Adoption requires a separate authorial decision.

**FIXED.** The governing choice precedes downstream use. A missing calculation or circular reference cannot select a convenient substitute.

**BOUNDED_OPEN.** The author may govern by a level, a rate or independent assertions with agreed checks. Change one operand, then remove it, and verify both result and check status.
