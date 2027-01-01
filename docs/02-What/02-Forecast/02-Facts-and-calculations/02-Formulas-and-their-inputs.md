# Formulas and their inputs

A formula still points to D6. The intended balance moved to D7. D6 now holds the alternative scenario. **A successful calculation can give the wrong forecast even when both cells happen to display 110.**

**Target definition FM-1.** Proposed explanation of a formula or local calculation used under [FE-01 through FE-06](01-Which-number-governs.md). An operand is a particular input in a defined role, such as the base of a growth calculation.

## Contents

1. Which rule was supplied?
2. Which inputs does it use?
3. Where can calculation stop?
4. What can the reader reproduce?

## 1. Which rule was supplied?

**FM-01 · Meaning.** Identify the definition, scope, revision, owner, purpose, input roles, result kind and conditions of each calculation used. A rule may apply only within a single forecast. A check on an entered value and a rule supplying the value can use the same expression while having different consequences.

**FM-02 · Source formula.** Preserve the available source expression, location, interpretation, saved result, reported error and evidence of the last calculation separately. A value saved alongside a formula can support a qualified quotation. A fresh calculation requires sufficient expression support, input evidence and authority. If the expression is unavailable, state that limit.

## 2. Which inputs does it use?

**FM-03 · Binding.** Identify the exact economic [entry](../01-Documents-and-scenarios/07-Identifying-a-table-entry.md), contribution, revision, scenario, period, quantity, unit and selected candidate for each operand. Establish the role of constants, inherited premises, user choices, historical values and other calculated results. Repeated occurrences of the same input can matter. Substituting a later revision in one occurrence changes the rule's application.

**FM-04 · Movement.** After a change of layout, verify the intended economic correspondence as well as the literal reference. If D6 and D7 carry equal amounts, change just one amount in the comparison. A calculation intended to follow Base must respond to the Base input even if it moved. Where the relation is uncertain, expose the ambiguity before numerical reuse.

## 3. Where can calculation stop?

**FM-05 · Conditions.** Distinguish an ineligible period, incompatible unit, missing input, denied access, unsupported operation, external dependency, arithmetic failure and unresolved choice. A conditional rule must identify the branch taken and its required evidence. An unknown condition cannot stand in for the negative branch. Preserve independent usable entries and visible limits of the affected part.

**FM-06 · Circular dependence.** If A requires B and B requires A, neither supplies a starting value for the other. If C merely doubles A, C is blocked downstream. A separate D can remain usable. Identify the circular group and the affected dependants. A simultaneous equation model would need its own declared solution rule and validity conditions. An old saved result cannot quietly resolve the circle.

## 4. What can the reader reproduce?

**FM-07 · Recalculation.** Identify who calculated what, on which inputs and definitions, with which [arithmetic](07-Arithmetic-and-precision.md), external context where needed and result. For a changing reference, identify the occurrence actually used. Expose a disagreement between a remembered output and a controlled calculation even if one of them governs.

**FM-08 · Transfer.** An authorized recipient can distinguish reading the result, checking the calculation from retained inputs and independently obtaining those inputs again. Missing rights or material can restrict the last two without erasing the first. Receiving a workbook offers no automatic authority to trigger outside actions under [FW-08](../01-Documents-and-scenarios/06-Receiving-a-workbook-or-range.md).
