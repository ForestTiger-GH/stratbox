# LLD-SBX-A01-002040 · Evaluation and equivalent expressions

**A shorter formula must preserve the checks the reader was promised.** This proposed [evaluation decision](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#3-which-mistakes-survive-an-arithmetic-check) carries [decimal constants, input states and failures](../../../03-How/01-Stratbox/04-Integration-and-calculation/43-Checking-a-personal-expression.md) through a bounded expression and tests a proposed alternative against the original.

[Direct dependencies](36-Expression-evaluation-dependencies.md#lld-sbx-a01-002040) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000120#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m01) · [R04](#lld-sbx-a01-002040r04). Checks the full evidence and exception obligations of a proposed alternative.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R01](#lld-sbx-a01-002040r01). Supplies the eligible numerical outcome of an approved comparison.
- Contributes [ARC-SBX-A01-000170#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m01) · [R02](#lld-sbx-a01-002040r02). Accounts for each supervised step and the actual available work.
- Contributes [ARC-SBX-A01-000010#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m03) · [R03](#lld-sbx-a01-002040r03). Returns a qualified outcome to the intended invocation.

## Contents

1. Decide what can be evaluated.
2. Carry exact quantities.
3. Return a specific outcome.
4. Assess a shorter expression.

## 1. Prepare the calculation

### LLD-SBX-A01-002040#I01

**FIXED.** The indicator owner decides numerical results within the selected expression. Only complete qualified terms can supply numbers. An execution supervisor remains responsible for resource admission and a receiving authority for disclosure.

### LLD-SBX-A01-002040#R01

Freeze the reviewed bindings, grouping, ordered outputs, [effective limits](29-LLD-SBX-A01-002010-Expression-form.md#lld-sbx-a01-002010r03) and original decimal spellings. Recheck authority before use. For each requested output require a valid structure, the [resolved finite dependencies](31-LLD-SBX-A01-002020-Reference-order.md#lld-sbx-a01-002020r02) and the [actual role checks](33-LLD-SBX-A01-002030-Expression-roles.md#lld-sbx-a01-002030r01). Treat a named operation as a complete separately qualified result. Its refusal cannot enter arithmetic. Establish the economic and dimensional checks at each applicable step.

For an admissible tree visit terms in left-to-right dependency order with children before parent. Check each reused occurrence even when the value is shared. Track pending and settled terms within this calculation. Permit reuse only on identical terms and with a separate record of each role. Evaluate independently requested siblings under their own resource and evidence conditions.

## 2. Carry exact values

### LLD-SBX-A01-002040#R02

Represent a finite decimal as its signed integer coefficient over ten raised to its original fractional digit count. Keep the entered text, exact value and measurement precision separately. Arithmetic constants are exact unless a named measurement supplies different terms. Use [exact signed fractions](../03-Period-and-unit-rules/21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02) after the required conversions. Apply unary signs and the declared grouping. For division test the actual qualified divisor for zero before forming the result. A zero numerator leaves this requirement intact.

Keep intermediate rounding only when required by the approved step. A shorter preview cannot become the next operand. For a conclusion about measured quantities preserve the [joint uncertainty](../03-Period-and-unit-rules/23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) of repeated uses. A nonzero printed divisor that could actually be zero limits the underlying conclusion. Bound intermediate coefficients, denominators, comparisons and actual work before consuming them. A resource limit yields an explicit unresolved decision.

## 3. Preserve failure and success

### LLD-SBX-A01-002040#R03

For each root return its revision, ordered binding, result type, exact qualified value or affected use and reason, input states, checks, work completed, limits and remaining scope. Apply the current disclosure restriction before exposing any location or reason. At each gate keep independently known failures. If one primary reason is needed, use preparation and access first, then structure, references, roles, input eligibility and arithmetic in that order. Within a gate use the original root and occurrence traversal order. A called method retains its own priority. An unvisited position has no invented failure.

A known zero is a value. Withheld, missing, contested, incompatible, invalid divisor, exhausted and interrupted are separate outcomes. No partial parent expression is a completed number. Hand off completed results only within the [actual invocation terms](05-LLD-SBX-A01-000140-Analytical-invocation.md#lld-sbx-a01-000140r03). A direct interrupted call cannot be treated as a durable record. A managed retry must recover the admitted scope and evidence before resuming.

### LLD-SBX-A01-002040#R04

**BOUNDED_OPEN.** Use the original expression or an established equivalent. Compare domains, eligible inputs, original roles, precision stages, output and all checks, permissions, exceptions, support, effects and work limits. Show an equivalent outcome on every admissible case, including refusal and interruption guarantees. Reusing an exact intermediate can reduce arithmetic but cannot remove a required physical check. If equivalence is open retain the original or offer a separately named question.

## 4. Distinguish the decisions

### LLD-SBX-A01-002040#V01

Multiplying 0.123456789012345678901 by 100 gives 12.3456789012345678901. Shortening the input to 0.12345678901234568 gives 12.345678901234568. At a threshold strictly above 12.34567890123456795 the first fails and the second passes. A small input change can reverse a decision.

### LLD-SBX-A01-002040#V02

The expression `(June - March) + March` can equal June exactly. A missing March still prevents the required quarter check. A direct June quotation can survive on its own evidence. The expressions `0 * hidden` and `x / x` cannot bypass access to the first operand or the zero check on the second expression.
