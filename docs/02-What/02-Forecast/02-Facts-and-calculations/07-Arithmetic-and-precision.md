# Arithmetic and precision

Three monthly flows of 438 million total 1.314 billion. **A table rounded to whole billions can show three zeros and a quarterly subtotal of one.** An analyst needs the original amounts and the stage at which rounding applied before calling the table inconsistent.

**Target definition AP-1.** Proposed numerical fidelity for a forecast calculation. Distinguish exact values in the stated input units, values determined by an arithmetic convention and their displayed forms.

## Contents

1. What precision is promised?
2. Which order affects the answer?
3. Where does rounding apply?
4. Which result can another analyst reproduce?

## 1. What precision is promised?

**AP-01 · Input precision.** Preserve the available source precision, declared resolution, scale and interpretation of each [number](../01-Documents-and-scenarios/08-Numbers-units-and-missing-entries.md). An author entering 1.20 may intend a reporting resolution different from that of 1.2. The extra digit by itself cannot establish measurement accuracy. Preserve stated uncertainty separately from computational error.

**AP-02 · Numerical terms.** Identify the supported range, significant digits or decimal places, scale conversions, arithmetic convention, handling of ties, each material intermediate rounding and final presentation. Distinguish exact decimal sums, exact ratios such as 1/21, approximations and a stated bound on error. Report an unsupported range, undefined operation or unmet accuracy requirement as such.

## 2. Which order affects the answer?

**AP-03 · Evaluation order.** A repeatable finite calculation requires the order and grouping wherever they can affect the result. Proving calendar coverage alone cannot establish that order. A result claimed to be independent of order needs evidence for the admitted inputs and operations, or a method whose required accuracy is preserved across the permitted alternatives.

**AP-04 · Lost unit.** Let H be 10,000,000,000,000,000. For three monthly signed flows H, 1 and −H the exact result is one. Add from zero at 16 significant decimal digits, rounding after each addition to nearest with ties to even and enough exponent range.

| First two terms in either order | Subtotal | Final amount |
| --- | ---: | ---: |
| H and 1 | H | 0 |
| −H and 1 | −9,999,999,999,999,999 | 1 |
| H and −H | 0 | 1 |

Two of the six orders lose the unit. At 17 digits all six retain it for these inputs. Repeating the same order faithfully can reproduce an inexact result.

## 3. Where does rounding apply?

**AP-05 · Conversion.** Preserve whether rounding occurs before or after scaling, conversion, summation or division. In the opening example, adding the rounded components gives zero. Rounding the exact sum gives one. If the terms require the published total to equal the displayed parts, identify any allocation of the difference and retain the independent underlying values.

**AP-06 · Comparison.** Declare the values actually compared and whether the comparison uses exact inputs, effective calculations or rounded figures. Converting millions to billions also converts an absolute allowance in millions. A dimensionless relative allowance stays unchanged under that common scaling. A display match alone cannot pass a [check](08-Discrepancies-and-required-checks.md) on unrounded figures.

## 4. Which result can another analyst reproduce?

**AP-07 · Reproduction.** A permitted reader can recover the calculation basis, operands, units, ordering, precision, intermediate results needed to explain a discrepancy and the delivered amount. State the level of agreement sought. Same printed number, same exact sum and same finite calculation are different claims. An independent sum using sufficiently fine integer units can challenge a rounded sum when the range and inputs allow it.

**AP-08 · Changed arithmetic.** Identify the result of altered precision, order, handling of ties or input representation as a calculation on changed terms. Determine which displayed figures, checks, downstream selections or approved statements might depend on that change. A larger final display cannot restore discarded fractions.
