# LLD-SBX-A01-002010 · A finite arithmetic expression

**An arithmetic expression names existing inputs and operations under a finite contract.** This proposed [entry profile](../../../02-What/01-Stratbox/03-Operation-contracts/22-Expressions-quantities-and-operand-roles.md#1-which-expressions-may-i-use) makes [grouping, order and limits](../../../03-How/01-Stratbox/04-Integration-and-calculation/43-Checking-a-personal-expression.md) reproducible across callers. Selecting or acquiring a new source is a separate action.

[Direct dependencies](30-Expression-form-dependencies.md#lld-sbx-a01-002010) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000120#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m01) · [R02](#lld-sbx-a01-002010r02). Resolves tokens, grouping and original order under the finite arithmetic profile.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R01](#lld-sbx-a01-002010r01). Establishes each referenced standard comparison contract.
- Contributes [ARC-SBX-A01-000010#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m02) · [R03](#lld-sbx-a01-002010r03). Carries the effective resource terms into the prepared request.

## Contents

1. Bind the input form.
2. Recover the exact expression.
3. Establish finite limits.
4. Return a reviewable calculation.

## 1. Identify names and inputs

### LLD-SBX-A01-002010#I01

**FIXED.** The indicator owner accepts values, names and arithmetic structure. An entered expression can use only the declared bindings. It grants no right to execute general instructions, acquire other material, publish a result or write a file.

### LLD-SBX-A01-002010#R01

Freeze a finite ordered table of named inputs, intermediate expressions and requested outputs. A name resolves in one declared scope. Give each a stable local identifier, human label, expected economic type and versioned role. Bind eligible observations and approved calculation results as input roles, with their separate [operation and output contracts](13-LLD-SBX-A01-000220-Action-and-port-resolution.md#lld-sbx-a01-000220r02). Keep submitted expression text and its revision. References to later definitions in the same frozen table are allowed subject to the [dependency decision](31-LLD-SBX-A01-002020-Reference-order.md#lld-sbx-a01-002020r02).

For the portable text form use exact case-sensitive names starting with an ASCII letter followed by ASCII letters, digits or underscore. Labels can carry the reader's own language. A decimal literal has one or more ASCII digits and optionally a point followed by one or more digits. Preserve every digit, including trailing zeros. Treat a sign as an operator. Whitespace between tokens can be a space, tab, carriage return or line feed. Scan longest names and decimals without joining tokens across spaces. Keep original character positions.

## 2. Establish grouping and order

### LLD-SBX-A01-002010#R02

Accept a name, decimal or parenthesized expression as a primary. Prefix plus and minus bind to the following signed primary, applying the rightmost sign first. A product combines signed primaries using multiplication `*` or division `/`, grouping from the left. A sum combines products with addition `+` or subtraction `-`, grouping from the left. Require one complete sum and end of input. Parentheses override normal grouping. Evaluate the left occurrence before the right for the reference traversal.

Reject a missing term, unmatched delimiter, adjacent primaries, implicit product, unknown token or operation outside the contract at its first offending position. Identify an expected but absent closing delimiter at the end of the entry. No call syntax, implicit lookup, percent operator or automatic unit conversion belongs to this grammar. An authorized client may render a different notation only after a lossless, inspectable translation to the same entered structure.

## 3. Bound the calculation

### LLD-SBX-A01-002010#R03

Before reading the body require an explicit finite profile covering input characters, named definitions, positions, tokens, syntax nodes, maximum depth, reference uses, literal digits, rational intermediate size, operations, external prepared inputs, evidence, output, memory and elapsed work. Record the effective intersection with the [accepted order](17-LLD-SBX-A01-000240-Request-review.md#lld-sbx-a01-000240r01). An unavailable required limit prevents evaluation under this profile. A smaller available allowance must be visible to the caller.

Count each character once including spacing, each decimal and name once per token, each sign or operator and each delimiter once. Each literal, name use and operator contributes one syntax node. Parentheses add grouping depth. Bound primary nesting, pending signs and constructed expression height independently against the declared depth, counting a leaf as height one. Enforce each limit inclusively before the next addition. Bound the original expression even if a shorter equivalent is possible.

### LLD-SBX-A01-002010#R04

**BOUNDED_OPEN.** Use this text form or an equivalent structured entry giving the same ordered operators, original decimal spellings, roles, positions and limits. Return the fully grouped form, named intermediates, source spans, units to be checked, expected evidence and unsupported alternatives. Limit validation and display separately. A stopped parse returns no executable selection. A correction starts from its own immutable revision.

## 4. Distinguish similar inputs

### LLD-SBX-A01-002010#V01

`8 / 4 / 2` gives the structure `(8 / 4) / 2` and value 1. `8 / (4 / 2)` gives 4. `2 - -3 * 4` gives 14. Reject `2(3 + 4)` at the opening parenthesis after 2.

### LLD-SBX-A01-002010#V02

The expression `a + a` has two name occurrences, one operation and three nodes even when both refer to one observation. A three-node allowance admits this shape and a two-node allowance rejects it before any numerical shortcut. A decimal written as `1.00` has three digits and one literal token.
