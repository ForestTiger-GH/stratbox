# LLD-SBX-A01-002030 · Roles, dimensions and exceptional values

**Matching units cannot establish that two quantities belong in the same economic calculation.** This proposed [operand decision](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#2-what-must-match-at-each-operation) checks [role identity, admissible relationships and dimensions](../../../03-How/01-Stratbox/04-Integration-and-calculation/43-Checking-a-personal-expression.md) before a personal expression can return a number.

[Direct dependencies](34-Expression-roles-dependencies.md#lld-sbx-a01-002030) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000120#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m01) · [R03](#lld-sbx-a01-002030r03). Resolves economic kinds, dimensions, multipliers and required output.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002030r01). Checks submitted positions against the actual expected identities.
- Contributes [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R02](#lld-sbx-a01-002030r02). Determines applicable share, exposure and balance relationships.

## Contents

1. Match the intended uses.
2. Check the economic relation.
3. Derive and verify units.
4. Preserve distinct exceptions.

## 1. Bind roles before counting rows

### LLD-SBX-A01-002030#I01

**FIXED.** The indicator owner requires both an authorized relationship and a dimensionally sound calculation at each position. The original definition determines the expected roles. A mistaken request repeating a role cannot become its own acceptance criterion.

### LLD-SBX-A01-002030#R01

For each [resolved use](31-LLD-SBX-A01-002020-Reference-order.md#lld-sbx-a01-002020r03) obtain the intended role, allowed cardinality, population, actual member, period, issue, assignment restrictions, quantity and sign. Derive the expected set from the definition and accepted variable choices independently of supplied rows. Match each occurrence in both directions. Reject a duplicate assignment to an exclusive role, missing required use, prohibited extra or ambiguity. Compare a distinctness constraint on actual economic identities after any authorized correspondence.

For intended reuse retain one relation per use and a common identity for genuinely shared evidence. October can serve as the end of one interval and the earlier subtotal of another. A reference weight can serve two separate comparisons. Counting the same exposure twice in one denominator needs explicit grounds. Two copies of the same peer cannot satisfy a distinct pair.

## 2. Establish meaning at every step

### LLD-SBX-A01-002030#R02

Check the permitted operator and operand relation, common classification, valuation, activity, territory, frequency, time support, revision, aggregation, sign, currency and controls at each named calculation and intermediate. For the standard quarter apply its own coverage and inclusion rule. For a [share](../03-Period-and-unit-rules/53-LLD-SBX-A01-001790-Part-and-whole.md#lld-sbx-a01-001790r01) require containment and the eligible whole. For a per-resident expression check the [dated reference relationship](../03-Period-and-unit-rules/55-LLD-SBX-A01-001800-Per-unit-change.md#lld-sbx-a01-001800r01). A different date or price basis requires its own approved operation before use.

A difference of advances and a closing balance can be dimensionally valid while failing a claim about repayments. Require the [complete balance bridge](../03-Period-and-unit-rules/81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r02) for that interpretation. If the definition cannot establish the relationship, return that limitation even when arithmetic on the supplied values is possible.

## 3. Propagate dimensions and scale

### LLD-SBX-A01-002030#R03

For each leaf retain the quantity kind, unit, exact scale to the declared comparison basis and a finite vector of integer exponents of the named base units. Keep currency identities distinct. Constants are dimensionless unless their explicit role includes a supported unit. Unary signs preserve units and must respect the result domain. For addition and subtraction require compatible economic roles and dimensions, convert once to the common scale and retain the defined result kind. A difference of comparable rates in percent is measured in points.

For multiplication add corresponding exponents and multiply scales. For division subtract exponents and divide the scales. Remove zero exponents. Check the declared economic result even when every exponent cancels. Multiplying a ratio by 100 for display as percent is a single scale change. An authored multiplication already returning a number in percent must carry that convention to the display. Compare final kind, dimensions, multiplier, domain and declared units before release.

### LLD-SBX-A01-002030#R04

**BOUNDED_OPEN.** Use compatible exact conversions or a separately qualified transformation. Preserve the affected role, narrowest established reason and independent results under their own eligibility. Withheld material stays outside inspection. Missing, disputed, incompatible, invalid domain, zero divisor, exceeded precision and interrupted work each retain a distinct disposition. An authorized known zero is a value.

Bound mappings, correspondence checks, unit-vector entries, exponent size and conversion digits. An unresolved comparison on one required use prevents the affected output. A successful role check supplies no execution right.

## 4. Challenge the dimensions

### LLD-SBX-A01-002030#V01

One million in the same currency less 900 thousand yields 100 thousand. One million in another currency requires an authorized valuation. One million divided by two million residents gives 0.5 currency units per resident. It cannot be returned as 50% of residents.

### LLD-SBX-A01-002030#V02

The quotient of two compatible balance amounts of 30 and 120 is 0.25. Existence of that ratio cannot establish a portfolio share without inclusion. A verified part can be displayed as 25%. A second percentage conversion would give a false 2,500%.
