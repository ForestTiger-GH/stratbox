# Defining a personal indicator

A colleague asks whether region A had more lending activity than region B in the second quarter. Subtracting the June cumulative amounts gives a lead of 20 million. **The difference in second-quarter activity is only 10 million.** Naming the intended comparison is part of defining the indicator.

**Target definition YA-1.** Proposed authoring of an analyst's own indicator in Stratbox. The analyst can compose a calculation from approved measurements, state assumptions and inspect what was measured before asking someone else to rely on it.

## Contents

1. What can I define?
2. Which choices can I change?
3. What should the example show?
4. What may a colleague do with it?

## 1. What can I define?

**YA-01 · Intention.** Allow an analyst to name a question, define the output quantity and its unit, identify distinct input roles, permitted populations, calendar, revision basis, precision, assumptions and conditions of use. Keep the definition independent of one particular pair of regions and dates when those are intended to vary. Identify the responsible author and revision.

**YA-02 · Composition.** Support fixed choices within a [standard calculation](17-Choosing-a-standard-calculation.md) and a bounded combination of named steps and [arithmetic expressions](22-Expressions-quantities-and-operand-roles.md). Let the author inspect the calculation in readable terms, including intermediate amounts, operand order and exceptional cases. A local notebook can explore a different method under [HO-01 through HO-06](15-Notebook-work-and-handover.md). Its output requires separate evidence before use as a shared rule.

## 2. Which choices can I change?

**YA-03 · Parameters.** Identify permitted changes of member, interval, unit, source and issue. Distinguish a changed binding from a changed rule. A different quarter requires different boundary observations. A move from an absolute gap to a premium relative to B changes the denominator, output unit and treatment of zero. It needs a separately identified definition.

**YA-04 · Preview.** Before adopting a result let the author inspect the actual series, selected editions, [relations between inputs](../04-Data-identity-and-reuse/21-Matching-observations-across-sources.md), periods, exclusions, evidence requirements and residual restrictions. A same-named series in a different classification requires another assessment. A unit conversion can preserve the question where a new currency valuation would change it.

## 3. What should the example show?

**YA-05 · Worked case.** Permit a test with an expected value and a contrasting case that should fail. With eligible cumulative amounts in millions on 31 March and 30 June, apply [the quarter rule](../01-Statistical-objects/01-Quarterly-increment.md) to each region before subtracting.

| Region | March | June | Second quarter |
| --- | ---: | ---: | ---: |
| A | 100 | 260 | 160 |
| B | 90 | 240 | 150 |

The ordered gap A less B is +10. Reversing the peers gives −10. A report covering only through 29 June cannot establish the complete quarter.

**YA-06 · Limits.** Explain any rejection at the responsible step. A missing comparator can leave a supported single quarter intact. Using A for both distinct roles cannot establish a gap of zero. A missing third region can bar a claim about all regions while still allowing this pair if the checks are independent.

## 4. What may a colleague do with it?

**YA-07 · Reuse.** Let an authorised reader [reopen the selected calculation](../04-Data-identity-and-reuse/22-Reusing-a-defined-indicator.md), inspect its assumptions and try a separate variant without changing the saved result. Show the difference in inputs, method, eligibility, evidence and conclusion. A change to a report threshold alone can require another sentence without another calculation.

**YA-08 · Standing.** Keep personal exploration, a candidate for [shared use](../05-Product-and-release-obligations/18-Reviewing-a-shared-method.md), an accepted domain method and an [issued statement](../05-Product-and-release-obligations/19-Quoting-and-correcting-an-explanation.md) separately attributable. The right to adapt a definition does not grant access to the original observations, permission to endorse the rule or authority to update an earlier forecast.
