# Checking a personal expression

**Check what each input represents before evaluating the arithmetic.** Subtracting a closing balance from new lending can produce a number in millions without establishing any amount of repayments.

**Target Stratbox procedure.** For the author or reviewer evaluating a [personal indicator](../01-Discovery-and-preparation/30-Defining-a-personal-indicator.md) on an original or changed selection.

## Contents

1. Establish the expression and limits.
2. Match roles and propagate units.
3. Evaluate the original terms.
4. Distinguish failures and test equivalence.

## 1. What may the expression do?

**A1 · Under [YB-01](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#1-which-expressions-may-i-use) read named eligible observations, approved results, explicit finite decimal constants, parentheses, unary signs and the four ordinary arithmetic operations.** Make the grouping and evaluation order explicit, including each named intermediate. For an unsupported operation require a separate alternative. Treat expression entry as arithmetic only. It authorises no general execution, acquisition or file write.

For [YB-02](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#1-which-expressions-may-i-use) establish precision, depth, input and [work limits](../05-Execution-and-evidence/17-Bounding-work-and-measuring-resource-use.md) before evaluation. Resolve every name to a meaning, revision and selected position. Trace references from each requested output. A return to a name still being resolved identifies a cycle. Distinguish that from a completed term used again. Identify the affected expression on any ambiguous, undefined or circular reference. An iterative estimate needs its own approved stopping rule.

## 2. Do the intended roles match?

**A2 · Apply [YB-05](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#3-which-mistakes-survive-an-arithmetic-check) to the definition before counting rows.** Require two distinct peers where stipulated, even if the submitted selection itself asks for two copies of A and supplies two different A amounts. For an intentional reuse, such as October in both [adjacent increments](31-Comparing-months-from-cumulative-closes.md), preserve both uses of the same observation and their dependence.

At each step check [YB-04](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#2-what-must-match-at-each-operation) against the [approved relation](../03-Interpretation-and-alignment/04-Matching-statistical-operands.md). Verify membership, dates, frequency, aggregation, sign and currency. A same-date denominator cannot be replaced by a January benchmark. Reusing the same weight for separate comparisons may be appropriate while counting it twice in a sum is invalid. A ratio of balances needs containment evidence before calling it a share.

## 3. Which result unit follows?

**A3 · Under [YB-03](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#2-what-must-match-at-each-operation) establish compatible quantities and one scale before addition or subtraction.** Propagate the units of products and quotients to the declared output. Dividing like amounts gives a dimensionless ratio. Presenting 0.25 as 25% changes its scale. Currency divided by residents remains currency per resident.

For [YB-06](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#3-which-mistakes-survive-an-arithmetic-check) preserve the entered decimal and any measurement precision separately. Multiply 0.123456789012345678901 by 100 to get 12.3456789012345678901. Shortening the constant to 0.12345678901234568 before multiplication gives 12.345678901234568. Preserve the [required precision](../08-Recipient-verification/13-Verifying-precision-and-rounding.md) or report the unsupported decision.

## 4. Does a shorter expression prove the same thing?

**A4 · For [YB-07](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#4-what-happens-when-a-step-fails) locate zero divisor, missing operand, withheld value, incompatible quantity, disputed assumption, numerical limit or interruption at the affected use.** A known zero answer is admissible on its own evidence. Preserve [independently qualified results](../08-Recipient-verification/14-Accounting-for-a-comparison-table.md) and identify uncompleted work.

Apply [YB-08](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#4-what-happens-when-a-step-fails) before cancelling a term. The expression (June − March) + March can equal June exactly. Reading June alone cannot prove the required March check. Multiplying a protected observation by zero grants no access. Require the same meaning, evidence, applicability, permissions and exceptions. Otherwise identify the narrower calculation separately.

**FIXED.** Preserve economic roles, original constants and the checks on every required use.

**BOUNDED_OPEN.** Permit equivalent evaluation only where each obligation survives. Compare a deliberate repeated term with an accidental duplicate peer.
