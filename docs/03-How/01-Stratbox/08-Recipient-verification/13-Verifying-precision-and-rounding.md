# Verifying precision and rounding

**One extra count can change the last displayed digit.** A reviewer needs the original numbers and the stage at which rounding occurred to tell a changed observation from a changed preview.

**Target Stratbox procedure.** For an analyst reproducing a numerical decision or checking a table against a single calculation.

## Contents

1. Recover the arithmetic obligation.
2. Check a threshold and a display separately.
3. Determine what the source can support.
4. Repeat the check in a larger request.

## 1. Which digits belong to the calculation?

**A1 · Under [GE-01](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#1-what-is-the-numerical-promise) recover the original evidence, reported decimals, exact counts, unit multipliers, source precision and statuses.** Check finite values, valid units and the method's range. Preserve carries and significant places beyond input width. For the [selected quarter](../04-Integration-and-calculation/02-Selected-quarter-calculation.md) apply its own input limits and exact scale conversion.

For [GE-02](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#1-what-is-the-numerical-promise) repeat conversion, addition, subtraction and multiplication exactly on supported exact inputs. For division preserve the fraction or equivalent operands and order. For a [non-rational rate](../04-Integration-and-calculation/33-Calculating-annual-equivalents-and-compound-rates.md) retain the defining expression and evidence for each decision. Identify insufficient precision separately from missing evidence of an observation or an undefined operation.

## 2. How is the last digit chosen?

**A2 · For [GE-03](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#2-how-is-a-display-decision-made) compute in the requested output unit.** For standard growth, point changes and spreads use the requested nonnegative decimal places, two by default. Multiply the absolute exact result by the corresponding power of ten. Take the integer part and compare the remainder to half a unit. Increment above half, or at equality when the integer is odd. Restore scale and sign. Preserve the direction of a nonzero movement printed as zero. Keep the separate [six-place fiscal ratio](../04-Integration-and-calculation/23-Calculating-budget-increments-and-ratios.md) and [book or publisher conventions](../06-Edition-and-delivery/21-Presenting-economic-workbooks.md).

For [GE-04](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#2-how-is-a-display-decision-made) check an analytical threshold before rounding. Check a rule about printed digits against the actual display. Start at 10,000,000.

| End | Exact growth | Greater than 1.005% | Standard preview |
| ---: | ---: | --- | ---: |
| 10,100,499 | 1.00499% | No | 1.00% |
| 10,100,500 | 1.005% | No | 1.00% |
| 10,100,501 | 1.00501% | Yes | 1.01% |

Rounding the last ratio to 1.01005 first produces a false tie at 1.005%. An error bound small on the scale of the level can still cross the decision boundary.

## 3. Does precision describe the evidence?

**A3 · For [GE-05](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#3-do-the-data-support-the-conclusion) separate arithmetic on printed inputs from claims about what was measured.** Recover reporting steps, rounding rules, feasible intervals and dependence between repeated values. If unknown, say so. If the same unknown amount appears twice in a subtraction, vary it jointly. Independent variation could invent both signs for an exact cancellation.

Under [GE-06](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#3-do-the-data-support-the-conclusion) test all admissible values or establish a sufficient enclosure. For a strict threshold above 5, the interval (5, 6] suffices while [5, 6] permits equality. Check actual tie rules for display. A loose bound crossing a threshold calls for refinement or an unresolved decision. To assert two attainable outcomes supply two feasible cases. Treat a possible zero denominator separately. Label any conditional answer with its assumptions.

## 4. Can another reader reproduce the result?

**A4 · Test [GE-07](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#4-what-changes-in-a-larger-request) by adding an unrelated long decimal, regrouping the same positions and changing the reader's numerical settings.** Require the same promised decisions. If a declared shared limit now prevents a decision, expose its reach. A difference confined to unused intermediate digits supplies no evidence of an economic correction.

For [GE-08](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#4-what-changes-in-a-larger-request) reproduce method, order, original operands, scales, conversions, precision or bounds, output unit, rounding stage and uncertainty. Compare exact answer, evidence, display and [editorial judgement](../06-Edition-and-delivery/07-Quoting-a-comparison-from-a-release.md) separately. The first two trial rows print alike despite a changed observation.

**FIXED.** Qualify each numerical claim at the precision it requires and round the final preview once.

**BOUNDED_OPEN.** Use exact calculation or justified bounds where the decision permits them. Check adjacent counts on either side of a tie.
