# Controls in signed aggregates

A combined amount of 160 can survive a correction while its decomposition loses support. **A term with a net weight of zero can be essential evidence.** Its importance depends on the claim made about the result.

The examples use exact quantities at one date, on one population and in one unit. A stock and its overdue part provide a second test. An inequality true of every input can fail in a remainder even when it holds again at the combined total.

## Contents

1. Reconstruct the total and the partition it is meant to certify.
2. Locate a missing term or an entire missing group.
3. Derive a check on the complement of a subgroup.
4. Count how often the check adds information in a finite example.
5. Find the discrepancy hidden by a larger sum.

## 1. Two uses of 160

Let B be a stock with a named subcategory A. Let F, M and W be three other stocks, mutually disjoint and outside B. The four quantities B, F, M and W are measured independently of the calculation of the remainder. Take B = 100, F = 30, M = 10 and W = 20.

A reader asks for the combined stock. With the four measures and their membership established, B + F + M + W = 160. Another reader asks for the same total broken into A, F, M and a fourth group consisting of W plus the part of B outside A. The expression is

**A + F + M + (W + B − A).**

Cancelling A is valid for the value whenever A is defined. The proposed explanation still requires a subgroup, a compatible measurement of it and a valid complement. At A = 70 the remainder of B is 30. The fourth group has 50 and the four reported pieces are 70, 30, 10 and 50.

| Evidence for A | B − A | W + B − A | What follows for the proposed breakdown |
| --- | --- | --- | --- |
| 70 with established containment | 30 | 50 | The pieces add to 160 under the stated partition. |
| No observation | Unknown | Unknown | The separate four-stock calculation is available. The split lacks an input. |
| 101 | −1 | 19 | The proposed containment contradicts the values. A positive fourth group conceals the problem. |
| 70 for a different date | Undetermined here | Undetermined here | The comparison needs a valid bridge between dates. |

A zero coefficient in a simplified expression records numerical cancellation. It gives no authority to assign zero to the missing observation. Even an observed zero needs evidence of the correct scope. Equalities and bounds alone also cannot prove that the claimed subcategory is a subset. That premise requires a membership rule or direct evidence about the members.

## 2. A missing row and a missing group

Suppose an earlier edition for day D included A. A same-day correction **replaces the full table** and supplies the same four stocks without A. The earlier assessment remains reproducible on that earlier edition. Carrying 70 forward requires an additional rule. A list of changes with explicit inheritance of untouched terms would give a different answer. In either case the retained date alone cannot identify the rule.

Now ask for east and west separately. East has all five entries. West has four and lacks A. Iterating over encountered territories can detect the gap in west. Remove all entries for west. The same procedure now finds one complete group and no gaps. An independently established list of the requested territories still shows one missing group. A total over the encountered set can change population silently.

Check the membership of the required set before counting complete groups. For each required group distinguish an absent input from a supplied contradiction. A reader who needs only the independent sum has a smaller set of obligations than one who needs both the sum and every split. A disputed input can also cast doubt on an independently supplied stock if they share suspect evidence. The example holds those four observations fixed.

## 3. The missing inequality

Let b be the overdue part of B and a the overdue part of A. In addition to A lying inside B assume identical overdue definitions. The local bounds are

**0 ≤ A ≤ B, 0 ≤ b ≤ B and 0 ≤ a ≤ min(A, b).**

All four cells in the following table must be nonnegative for a joint allocation.

| Membership | Overdue | Current | Total |
| --- | --- | --- | --- |
| Inside A | a | A − a | A |
| In B outside A | b − a | B − A − b + a | B − A |
| Total | b | B − b | B |

The local bounds leave the lower right interior cell unchecked. Its condition is b − a ≤ B − A, or equivalently a ≥ A + b − B. With the local bounds this condition is sufficient for a numerical table because the displayed cells then provide one. It says nothing about whether those are the actual persons or balances.

For sums with nonnegative weights each overdue amount stays at most its stock after multiplication and addition. Subtracting the child reverses its inequality. The difference therefore needs its own check.

## 4. A finite count of failures

Take integer quantities with B from zero to n. For each B let A and b range independently from zero through B. Try every a from zero through the smaller of A and b. Count those satisfying the additional condition.

| n | Passing the complement | Failing it | All locally eligible |
| --- | --- | --- | --- |
| 1 | 5 | 1 | 6 |
| 2 | 15 | 5 | 20 |
| 3 | 35 | 15 | 50 |
| 4 | 70 | 35 | 105 |
| 5 | 126 | 70 | 196 |
| 10 | 1,001 | 715 | 1,716 |

For a second derivation put p = A − a, r = B − A and q = b − a. Choose nonnegative integers a, p and r with sum B at most n. The possible q run from zero to p + r. Of these r + 1 pass and p fail. Recover A as a + p and b as a + q, so every original case occurs exactly once.

Introduce a fourth quantity n − B. The four nonnegative parts sum to n. Placing three separators among n units gives T = (n + 3) choose 3 arrangements. By symmetry each of the four parts sums to nT/4 over the arrangements. Failures therefore total nT/4 and passes total nT/4 + T. For n = 4 this is 35 failures among 105 assignments. These are counts of possible tables under stated bounds. No frequency in observed portfolios follows.

## 5. Diluting the discrepancy

Set B = 10, A = 9, b = 8 and a = 0. Each local check passes. The remainder contains eight overdue units against a stock of one. Add a disjoint balance of ten entirely current units to the remainder. The combined group now has eight overdue against eleven. Its check passes while the original table still requires a current amount of −7.

This distinction also works in reverse. If a reader is entitled to use an independently observed combined group only, that observation need not identify the intermediate pieces. To defend a decomposition, expose the check at the level where the subtraction occurs.

## Related articles

- [Testing a calculation against its inputs](02-Testing-a-calculation-against-its-inputs.md) separates reproducibility from evidence for the inputs.
- [Completion of a request](../08-Goals-and-result-evidence/01-Completion-of-a-request.md) considers what remains due when some groups fail.
