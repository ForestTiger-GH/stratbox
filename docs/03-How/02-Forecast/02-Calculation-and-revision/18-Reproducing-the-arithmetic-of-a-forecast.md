# Reproducing the arithmetic of a forecast

**Three monthly amounts can each display zero while the correctly rounded quarter displays one.** Recover the scale, calculation order and rounding stage before deciding whether the figures agree.

**Target Forecast procedure.** Identify the arithmetic used for an effective amount, an alternative or a control. Establish exactly which result another analyst can reproduce.

## Contents

1. Recover the numerical terms.
2. Test the order of addition.
3. Identify the rounding stage.
4. Translate a comparison into the same unit.
5. Establish the level of agreement.

## 1. What precision is available?

**A1 · Separate representation from accuracy.** Under [AP-01](../../../02-What/02-Forecast/02-Facts-and-calculations/07-Arithmetic-and-precision.md#1-what-precision-is-promised) retain the [input as supplied](../01-Import-and-comparison/03-Recognising-submitted-positions.md), interpreted quantity, unit, scale, stated resolution, precision and uncertainty. A displayed 1.20 may carry a reporting convention distinct from 1.2. The extra digit alone cannot establish measurement accuracy.

For [AP-02](../../../02-What/02-Forecast/02-Facts-and-calculations/07-Arithmetic-and-precision.md#1-what-precision-is-promised) fix range, significant digits or decimal places, scale conversions, treatment of ties, each material rounding and presentation. Distinguish exact decimals, exact ratios such as 1/21 and approximations with an error bound. For 1/21, reporting 0.0476 as a fraction loses 1/52500. Check that against the requested accuracy. Stop an unsupported operation, division by zero or intermediate overflow at the affected result.

## 2. Can a reproducible sum be wrong by one?

**A2 · Preserve the grouping.** Under [AP-03](../../../02-What/02-Forecast/02-Facts-and-calculations/07-Arithmetic-and-precision.md#2-which-order-affects-the-answer) identify the evaluation order independently of calendar coverage. A monthly table in calendar order can be reduced in another order. Require proof over the admitted inputs and operations before promising order independence.

For [AP-04](../../../02-What/02-Forecast/02-Facts-and-calculations/07-Arithmetic-and-precision.md#2-which-order-affects-the-answer) take exact signed flows H, 1 and −H in the same unit with H equal to 10,000,000,000,000,000. Sum from zero at 16 significant decimal digits, rounding after every addition to nearest with ties to even. Assume sufficient exponent range.

| First two terms in either order | Stored subtotal | After adding the remaining term |
| --- | ---: | ---: |
| H and 1 | H | 0 |
| −H and 1 | −9,999,999,999,999,999 | 1 |
| H and −H | 0 | 1 |

Immediately above H adjacent representable values are ten apart. Immediately below H they are one apart. Two orders lose the unit, four retain it. Seventeen significant digits preserve all these particular sums. Record an exactly repeated zero as a reproduction of that finite calculation and a disagreement with the exact sum.

## 3. Do displayed parts have to add up?

**A3 · Reconstruct conversion and rounding.** Under [AP-05](../../../02-What/02-Forecast/02-Facts-and-calculations/07-Arithmetic-and-precision.md#3-where-does-rounding-apply) convert three exact monthly flows of 438 million into billions. Each is 0.438 and prints as zero to the nearest whole billion. The exact quarterly total is 1.314 and prints as one. If the agreed product requires additive printed parts, identify an authorized allocation of the display difference. Preserve the independent amounts. If no allocation is agreed, expose the discrepancy before claiming that particular presentation is ready.

## 4. Which discrepancy is being tested?

**A4 · Convert the rule as well as the numbers.** Under [AP-06](../../../02-What/02-Forecast/02-Facts-and-calculations/07-Arithmetic-and-precision.md#3-where-does-rounding-apply) name the exact inputs, finite results or displayed amounts being compared. A gap of 0.5 million becomes 0.0005 billion. A limit of 0.1 million becomes 0.0001 billion. A relative factor of 4% remains 4% on the common scale. Keeping an absolute limit of 0.1 after changing the unit would widen it a thousandfold. Apply the [stated rule](19-Resolving-discrepancies-and-missing-checks.md) before presenting the rounded verdict.

## 5. What can another analyst verify?

**A5 · Repeat at the claimed level.** For [AP-07](../../../02-What/02-Forecast/02-Facts-and-calculations/07-Arithmetic-and-precision.md#4-which-result-can-another-analyst-reproduce) recover the ordered operands, units, range, arithmetic, named intermediate results, exact representation where required and delivered amount. Compare the printed result, the finite calculation and the exact sum separately. If all inputs are integer multiples of an agreed unit and the range suffices, an independent integer sum can test the result. A saved subtotal without order or precision evidence may support a quotation alone.

Under [AP-08](../../../02-What/02-Forecast/02-Facts-and-calculations/07-Arithmetic-and-precision.md#4-which-result-can-another-analyst-reproduce) after a change of precision, tie handling, representation or grouping, preserve the original exercise. Repeat affected branches, [selected calculations](17-Selecting-and-recalculating-a-forecast-value.md), checks and statements on the new terms. A wider display cannot restore discarded fractions. If earlier stages are gone, report the first missing evidence and the remaining uncertainties.

**FIXED.** The declared numerical terms apply at every material stage. An exact tie or a finite subtotal must be interpreted on that basis.

**BOUNDED_OPEN.** The calculation owner may specify exact units or a bounded finite convention meeting the required accuracy. Compare different orders and a deliberately early rounding before accepting a reproduction claim.
