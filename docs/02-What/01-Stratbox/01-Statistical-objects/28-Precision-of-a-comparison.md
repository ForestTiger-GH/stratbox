# Precision of a comparison

An exact count rises from 10,000,000 to 10,100,501. **Growth is 1.00501%, which gives 1.01% at two decimal places.** Rounding the ratio to five places first gives 1.01005. That produces 1.005% and then 1.00% with ties to even.

**Target definition GE-1.** Proposed numerical assurance for standard comparisons. Distinguish the calculation on stated inputs, the precision of the observations, the attainable precision of an estimated result and the presentation required by the reader.

## Contents

1. What is the numerical promise?
2. How is a display decision made?
3. Do the data support the conclusion?
4. What changes in a larger request?

## 1. What is the numerical promise?

**GE-01 · Reported inputs.** Preserve reported decimal amounts, exact counts, unit multipliers, source precision, statuses and the original evidence needed for quotation. Require finite values and valid units within each method's declared range. A bound on input width cannot justify discarding a carry or a significant place of a supported result. Keep [QI-04](01-Quarterly-increment.md) for its named scope.

**GE-02 · Arithmetic.** Preserve the result of exact scale conversion, addition, subtraction and multiplication on supported exact inputs. For a rational result retain the exact fraction or equivalent recoverable operands and order of calculation. For a non-rational result keep the defining expression and evidence sufficient for each claimed decision. Expose a failed precision requirement separately from a missing observation or undefined operation.

## 2. How is a display decision made?

**GE-03 · Ordinary preview.** For standard growth, point changes and spreads give the requested nonnegative decimal places in the stated output unit, two by default. Round once to nearest, with the even final digit winning an exact tie. Retain the direction of a nonzero result displayed as zero. Keep the separately specified [fiscal ratio preview](14-Budget-increments-changes-and-ratios.md) and [publisher or book conventions](../05-Product-and-release-obligations/12-Reading-an-economic-workbook.md).

**GE-04 · Thresholds.** Evaluate analytical thresholds and ordering on the supported result before presentation rounding. A rule about the printed number instead requires the actual display convention. In the opening case the exact rate is strictly greater than 1.005%. At 10,100,500 the rate is exactly 1.005%, which rounds to 1.00%. Neither a rounded comparison nor a small generic error bound suffices at the boundary.

## 3. Do the data support the conclusion?

**GE-05 · Source precision.** State whether amounts are treated as exact for the requested purpose or as rounded observations of other quantities. Preserve known reporting steps and rules, feasible intervals and dependence between repeated inputs. Where uncertainty is unknown, identify it. More calculation digits cannot restore an unreported numerator or establish a change in the underlying amount.

**GE-06 · Decision bounds.** Support a direction, rank, threshold or printed digit only if every admissible value in scope supports it, or label the answer as conditional. Observe open endpoints and exact ties. A conservative enclosure entirely inside one decision region can suffice. Crossing a boundary with a loose enclosure leaves the decision unproved. It does not establish that both outcomes are attainable. A possible zero denominator needs separate treatment.

## 4. What changes in a larger request?

**GE-07 · Independence.** Preserve the promised numerical decisions when an unrelated number with many digits enters a table, a reader changes numeric settings, or the same positions are regrouped. State any actual limits or shared failure under [the request terms](../03-Operation-contracts/19-Required-history-and-shared-checks.md). A difference in surplus intermediate digits alone cannot justify reporting an economic correction.

**GE-08 · Reproduction.** Allow a reviewer to establish the method, order, original operands, scales, conversions, calculation precision or bounds, output unit, rounding stage and any unresolved uncertainty. Distinguish an exact change, a change in available evidence, a display change and a [new editorial judgement](../05-Product-and-release-obligations/17-From-a-release-to-a-quoted-comparison.md). A test that compares only formatted strings cannot settle all four.
