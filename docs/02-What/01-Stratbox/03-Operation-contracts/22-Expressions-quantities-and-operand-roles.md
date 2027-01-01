# Expressions, quantities and operand roles

Subtracting a closing balance from new lending is possible in arithmetic. Both amounts may be expressed in millions. **The matching units do not establish that the difference measures repayments.** The analyst must be able to see which economic conditions each operation needs.

**Target definition YB-1.** Proposed bounded expressions in a [personal indicator](21-Defining-a-personal-indicator.md). These conditions apply both to a newly entered rule and to a retained rule evaluated on a different selection.

## Contents

1. Which expressions may I use?
2. What must match at each operation?
3. Which mistakes survive an arithmetic check?
4. What happens when a step fails?

## 1. Which expressions may I use?

**YB-01 · Vocabulary.** Support named eligible observations, approved calculation results, explicit finite decimal constants, parentheses, unary signs, addition, subtraction, multiplication and division. Make order of evaluation and each named intermediate result inspectable. Unsupported operations require an explicit alternative. Entering an expression grants no authority to run general code, fetch other inputs or write a file.

**YB-02 · Defined extent.** Resolve every referenced name to its intended meaning, version and selected position. Reject ambiguous, undefined or circular dependencies and identify the affected expression. State supported precision, depth, input and work limits before use. An iterated estimation rule with its own stopping conditions requires separate approval.

## 2. What must match at each operation?

**YB-03 · Dimensions.** Require compatible quantities and a common scale for addition and subtraction. Propagate units through multiplication and division and compare the result with the declared output. A ratio of like amounts is dimensionless. Converting 0.25 to 25% is a presentation choice. A quotient in currency per resident is a different quantity.

**YB-04 · Economic roles.** Check membership, dates, frequency, aggregation, sign, currency and [the approved relation](../04-Data-identity-and-reuse/21-Matching-observations-across-sources.md) as well as dimensions. A ratio of two balances does not necessarily give a share. A same-date comparison cannot silently borrow a January denominator. A repeated weight can be admissible for several separate comparisons while remaining inadmissible in a sum.

## 3. Which mistakes survive an arithmetic check?

**YB-05 · Roles before counts.** Require exactly the intended bindings, including any rule requiring distinct peers. In a gap between A and B, two A inputs with different values fail even if the request itself mistakenly repeats A. A count of two cannot establish a pair. When the rule intentionally uses one observation twice, preserve both roles and their dependence.

**YB-06 · Constants.** Preserve the author's decimal value and any measurement precision separately. For example, 100 times 0.123456789012345678901 is 12.3456789012345678901. Rounding the constant to 0.12345678901234568 changes the calculation. If the required precision is unavailable, state the limitation under [GE-01 through GE-04](../01-Statistical-objects/28-Precision-of-a-comparison.md).

## 4. What happens when a step fails?

**YB-07 · Outcomes.** Distinguish a known zero divisor, missing operand, withheld value, incompatible quantity, disputed assumption, numerical limit and interrupted evaluation. Attach the reason to the affected use. A calculated zero can be a valid answer. It cannot stand for a missing contribution. Preserve independently qualified results under [ZT-03 and ZT-04](20-Complete-and-partial-comparison-tables.md).

**YB-08 · Equivalence.** A proposed simplification must preserve meaning and applicability, including required evidence, rights and exceptions. For cumulative March and June, adding March back to the quarterly difference can recover June algebraically. Reading June alone cannot certify that March was checked. Multiplying a protected observation by zero does not create a right to inspect it. Keep a narrower direct calculation separately identifiable.
