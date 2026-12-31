# Decimal precision at the bound call

Work 06. Resolve the specific discrepancy in VRF-086 for the analyst comparing the two quarterly calculations at S. Compare the earlier record in synthesis/EVD-001 §4 and coverage/SRC-005 line 67 at 4cf14513 with the registered call and a separate numerical control. Include every step that changes the arithmetic at the subtraction. Exclude installed builds, provider behaviour, dispatcher settings beyond the call, floating-point inputs and qualifications outside the example. No product, notebook, test or research code ran.

## Follow the exported name

The earlier interpretation stopped at the body of the function. At S, relative to src/stratbox, actions/operations/calculations/flow.py 9–24 binds actions/commands/calculate/flow.py 8–17. The handler at core/commands/calculations.py 2–3, 17–18 looks up the current module attribute. In shared/data/datasets/calculations.py blob 388e8d26a8a8ce0d5267586850f08c613a63448e the original definition at 258–317 uses decimal values from 153–160. The exported name at 489 is the result of _exact_calculation. The same calculation blob is present at 7e78fa34, S and 4cf14513. The evidence gap was present across the comparison.

For the supplied SourceDataset, lines 460–472 inspect non-null values across the input before grouping. For finite integer and Decimal amounts define d as the length of the decimal coefficient and e as the signed decimal exponent in Decimal(value).as_tuple(). Take the maximum of 80 and all values of 3(d + |e|) + 40. A result above 100,000 raises calculation.precision_limit at that step. This ceiling applies to the selected precision. Lines 475–484 copy the current context and replace its precision for the call. A larger caller precision can therefore also be reduced. Other controls such as exponent limits and traps remain material.

The other route at shared/time/aggregation.py blob 3a986ecb0b688bc5ff4c4483d3935bcab143a302, lines 67–77 and 91–106 takes only the required numbers for the endpoint. With multiple terms let s be the largest adjusted exponent minus the smallest exponent. Reject s greater than 100,000, otherwise use the larger of 28 and s + 4. A single term bypasses the combiner. A rejected span can appear as timeseries.invalid_periods at shared/data/period_conversion.py 95–100. The two ceilings do not constrain the same quantity.

## Distinguishing checks

Own arithmetic on invented values, with exponent limits large enough and ordinary rounding to nearest, ties to even. These are isolated rules, without a claim that the full input would pass every other stage.

| Supplied closes | Row rule | Multiple-term calendar rule |
| --- | --- | --- |
| 100 and 267 | 80, result 167 | Span 2, precision 28, result 167 |
| 1E33319 and 2E33319 | 100,000, admitted at this guard | Span 0, precision 28 |
| 1E33320 and 2E33320 | 100,003, rejected | Span 0, precision 28 |
| 1E-33319 and 2E-33319 | 100,000 | Span 0, precision 28 |
| 1.0E-33319 and 2.0E-33319 | 100,006, rejected | Span 1, precision 28 |

The last two pairs are numerically equal. In the final pair the coefficient has two digits and the exponent is −33,320. A normalizer that drops the trailing zero upstream changes this comparison. One such amount in a different group can also change the dataset-wide guard. Record the representation at the actual entry. Never change reported precision to bypass a limit.

## What changes elsewhere?

This study supersedes only the ambient precision premise of coverage/SRC-005 line 67 at 5214312e680b31a337dea2e6db2ff712c3968c0c. It completes the arithmetic observation in synthesis/EVD-001 §4 at 9c2a855b1513b53ec8eb4738baa8c9ecfbd562ab. That section correctly distinguishes the calendar guard but omits the row wrapper. Retain the prior lineage, operand order, date and qualification checks. Use this evidence when reading coverage/EVD-001 row §2.1. Findings in VRF-003 and VRF-018 about deferral, dates and receipt do not establish precision.

Checked the explicit arithmetic terms in the publication and the program and followed the alternative mechanism in coverage/ENDO-001 QI-04 and 06, coverage/ENDO-002, VRF-004, 005 and 042. Exact arithmetic on scaled reported operands, uncertainty about the reporting step, counterexamples for a changed arithmetic environment and the integer representation in H3 have their own grounds. Neither choice requires the row method to use ambient precision. The motivation for testing inherited context survives because setting precision does not replace all its controls. SYN-056 §3 concerns the other combiner. The separate forecast comparison under SYN-051 uses its own paths. No change in these conclusions. Return §2.1 alone to the guide. Reopen for a new binding, normalization, numeric type, context rule, precision ceiling or caller claim.
