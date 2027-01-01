# Overdue shares and currency checks

A portfolio of 1,250.5 million rubles with 25.01 million overdue has an overdue share of 0.02, or 2%. That ratio says nothing about whether the currency components agree with the reported total. The two checks require different evidence.

**Target definition OC-1.** These proposed Stratbox calculations apply to the [lending and funding roles under LF-01 through LF-09](../02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md). The caller can ask for either calculation on eligible inputs or both. Preserve distinct statuses, evidence and consequences even when both use the same reported amount.

## Contents

1. Establish which outstanding amount includes the overdue part.
2. Interpret the share, including zero and rounding.
3. Reconcile three reported currency amounts.
4. Understand discrepancies and corrections.

## 1. Portfolio and overdue part

**OC-01 · Numerator and denominator.** Use the overdue component as numerator and outstanding debt already including it as denominator. The numerator excludes the performing balances of borrowers who also have arrears. Adding the overdue amount to the outstanding amount counts it twice. The named share covers each denomination of a D6 or MR12 debt pair. Neither an inclusive portfolio with acquired claims nor a district total is a substitute for that pair.

**OC-02 · Matching evidence.** Require the same publication, occurrence, revision, selection, measure basis, actual date, population, territory or hierarchy, activity, valuation, rights treatment, denomination, unit and compatible scale. Match positions by meaning even if a sheet was reordered. Require a unique principal for each position. The analyst may request just the share. The returned evidence must still identify the checked principal and overdue amount with their sources and qualifications.

A missing or ambiguous control leaves the pair unqualified. A missing row and a present row with an unreported amount have different remedies. A restricted principal cannot be released indirectly through a combination of the numerator and ratio. Apply [source control and coverage under SQ-04 through SQ-08](../02-Publisher-coverage/04-Qualifying-a-source-table.md) before relying on any result.

## 2. Numerical share

**OC-03 · Outcomes.** For a structurally matched pair distinguish missing, withheld or otherwise unusable evidence before dividing. Preserve each supported reason. For two reported amounts in a common unit use the following cases in order.

| Overdue and outstanding amounts | Result |
| --- | --- |
| Either negative, or overdue greater than outstanding | Disputed. This includes 1 over 0. |
| Both zero | Unavailable because the denominator is zero. |
| Outstanding positive and overdue in range | The ratio of overdue to outstanding. This includes 0 over 5 giving zero and 5 over 5 giving one. |

A zero portfolio is a real reported amount. Its missing ratio does not imply a missing stock. A dispute blocks the share and calls for review of any other use that relies on the same premise. Retain independent observations within their supported scope.

**OC-04 · Precision.** Use exact finite decimal operands on their reported basis. Give the fraction rounded to 18 decimal places to nearest, ties to even. Retain both exact operands and their reporting precision. For a percentage presentation multiply the exact fraction by 100 and round once at the stated display precision, nearest with ties to even. Do not convert an already rounded fraction into the basis for another rounding.

For 1 over 6 the 18-place fraction is 0.166666666666666667. A two-place percentage is 16.67%. The number of digits does not establish accuracy of the underlying debt observations. A calculated zero after rounding must remain distinguishable from a reported zero numerator.

## 3. Three currency amounts

**OC-05 · Applicability.** For a monetary measure with a three-way split, compare the published total, the ruble component and the source's foreign component. Preserve the latter's actual membership. The C07 and C08 group includes precious metals. Require the same occurrence, edition, selected coverage and measurement coordinates except for denomination. All three amounts must use the same valuation currency and compatible scale. Convert scale exactly. A loan count, weighted rate or single ruble balance does not offer this comparison. No currency conversion or inferred third component is part of it.

**OC-06 · Signed result.** For each required eligible position calculate the exact reported total less the ruble amount less the foreign amount. A positive residual means the reported total is larger. Keep the three original observations, their locations and availability. Keep the total even when the components appear more precise. An authorized reader must be able to identify the expected coordinates independently of observed rows. Distinguish an inapplicable triple from one that is required and entirely absent. A missing or unsuitable operand leaves a required comparison unevaluated with the reason visible.

## 4. Threshold and evidence

**OC-07 · Classification.** Account separately for exact agreement, a difference of one million rubles in magnitude on three whole-million amounts, any other nonzero difference and an unevaluated comparison. The one-million class applies only to amounts expressed on the whole-million ruble basis. For C07 and C08 in millions of rubles, flag a warning exactly when the absolute residual exceeds one million rubles. Report the sign even when there is no warning. This rule sets no threshold for other series.

| Total | Rubles | Foreign group | Residual in millions of rubles | C08 warning |
| ---: | ---: | ---: | --- | --- |
| 100 | 60 | 40 | 0, exact | No |
| 100 | 60 | 41 | −1, whole-million case | No |
| 100.5 | 60 | 39.5 | +1, other | No |
| 100 | 60 | 42 | −2, other | Yes |
| 100 | Missing | 42 | Unevaluated | No numerical test |

**OC-08 · What the check proves.** Report the requested population, exclusions, number checked, outcome counts, affected positions and warning count. Identify any evidence sample as such. Zero warnings can mean perfect agreement, untested positions, no applicable triples or differences within the threshold. Neither a warning nor a perfect balance decides whether the source perimeter is correct.

A revision from 100, 60, 41 to 100, 59, 42 leaves the residual at −1. The affected components and any dependent shares require reassessment under [IS-07](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). A change in one component never authorizes filling the other from an older edition, rewriting the published total or releasing a corrected product. Preserve [separate outcomes and custody under AR-04 through AR-07](../03-Operation-contracts/01-Analytical-requests-and-result-scope.md).
