# LLD-SBX-A01-000020 · Loan disbursements from qualified months

**A quarter of gross loan disbursements requires three qualified months.** An annual result requires twelve. In the proposed LD-1 design a known zero satisfies one month. An absent amount, a negative implied flow or a broken classification link can each prevent a sum. The [measure](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#1-amount-and-calendar) and [monthly procedure](../../../03-How/01-Stratbox/04-Integration-and-calculation/12-Building-quarterly-and-annual-loan-disbursements.md) apply to an analysis in memory and to the same analysis requested through an application.

Consider four cumulative closes of 90, 102, 102 and 110 million. The period sum is 20. Remove the third reading and the two outer numbers still differ by 20. The evidence now establishes only the first monthly flow.

[Direct dependencies](02-Monthly-loan-disbursements-dependencies.md#lld-sbx-a01-000020) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R02](#lld-sbx-a01-000020r02). The credit interpreter chooses eligible monthly flows and decides the quarter or year with its actual coverage and bounds.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R04](#lld-sbx-a01-000020r04). Enforces correspondence of measurement basis where monthly operands require conversion or a change of scope.

## Contents

1. Establish the month roster and select the evidence.
2. Decide each contribution before forming a total.
3. Calculate the reporting bound by observation identity.
4. Return the result and challenge a correction.

## 1. Establish the roster

### LLD-SBX-A01-000020#I01

**FIXED for LD-1.** The banking statistics interpreter owns one verdict per expected month and the complete period decision. The caller supplies the authorized evidence selection, measurement currency, denomination, population, territory, activity, loan class, definition, exclusions, accounting and rights treatment. Require an additive nonnegative gross flow on that exact perimeter. A debt balance, a net movement, an annual headline and a [selected cumulative quarter](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) each have a different evidentiary burden. None can stand in for the month roster.

### LLD-SBX-A01-000020#R01

For a calendar year create ordered keys (year, 1) through (year, 12). For quarter q in 1 through 4 take months 3q − 2 through 3q inclusive. Use full Gregorian months at the [actual coverage dates](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#1-amount-and-calendar). In a year divisible by four include 29 February except for centuries not divisible by 400. Reject a moving three-month interval for this request.

Select each occurrence by issuer, table role, scoped observation identity, issue and revision. Preserve its evidence, actual coverage, comparison label and proven availability at the requested cutoff. When the request fixes an information date, exclude later releases and hold unresolved availability. An issue dated 1 January 2025 can supply December 2024 under C08. It cannot support an information set closed on 31 December 2024 if first released in January. C07 on 1 January describes a stock. It cannot become the December flow by shifting the label.

Before reading amounts, require permission for the operation and returned detail. For each status that disallows a number, test only whether a payload was supplied. Reject a contradictory payload without inspecting or echoing it. Compare effective population, classifications and units at each interval. Require complete authorized correspondence for a changed perimeter. Preserve any known conflict affecting multiple months. A reorganization with unknown overlap keeps the common sum unproved.

## 2. Establish monthly amounts

### LLD-SBX-A01-000020#R02

**BOUNDED_OPEN method.** The analyst fixes reported-only or allows adjacent differences and identifies the actual chosen evidence for each month. Require a single justified choice under the [monthly selection](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#2-monthly-evidence). An unresolved tie remains a gap. Preserve each material conflicting alternative. A failed alternative disqualifies an otherwise sound chosen amount only if its grounds also defeat that amount. No automatic fallback onto a calculated value.

| Choice | Required test | Signed terms in the base unit |
| --- | --- | --- |
| Direct | One report of the whole month on the accepted basis | +1 for the monthly occurrence |
| Calculated January | Permitted derivation, verified January reset to zero, cumulative coverage through 31 January | +1 for January close |
| Calculated later month | Permitted derivation, cumulative from the same confirmed January reset through each of two successive full month ends. Establish the same earlier subtotal in the later close before rounding, including any restatement | +1 for this close and −1 for the preceding close |

A [calculated month](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#2-monthly-evidence) is a decision about that specific interval. Require nonnegative gross inputs and result. The prior December is never a January operand. Record actual selected terms and support before moving on. If an occurrence key repeats with incompatible period, quantity, evidence, amount or precision, mark a conflict. A single physical observation used by two differences keeps one key across uses.

### LLD-SBX-A01-000020#R03

For each expected month preserve every applicable obstacle, in the order contradiction, inapplicable scope, unsupported representation, unreadable evidence, withheld, unavailable, unproved prerequisite. Within a class order by the affected month and role, opening before closing. A declared zero on valid evidence passes. A negative implied amount is a contradiction even if the outer difference is positive. Only form a difference after proving that both operands can be used together. Do not infer a hidden operand from an independent aggregate.

If any month fails, return a [period gap](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#3-completeness-and-precision). Identify permitted month and reason codes with the missing remedy, such as a prior close, a documented choice or a classification bridge. Keep amounts, partial totals and supplied references out of this diagnostic. Separate permitted monthly questions can still be answered after checking combined disclosure, including previously visible totals. Withhold an unsafe response or one whose release terms cannot be established. A stand-alone report about a longer period cannot repair the roster.

## 3. Preserve exact precision

### LLD-SBX-A01-000020#R04

Use the [measurement currency](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#3-completeness-and-precision) throughout. A finite reported decimal has up to 36 integral and 12 fractional digits after removing insignificant leading integral and trailing fractional zeros. For coefficient c with f fractional digits and reporting multiplier m from 1, 1000, 1000000, 1000000000, use the integer c × m × 10^(12 − f) in trillionths. Sum eligible differences or direct amounts at this scale. Each native magnitude after conversion is below 10^45 base units. Twelve nonnegative monthly amounts therefore sum to less than 12 × 10^57 counts. Do not round an intermediate or exchange currencies.

A known positive nearest step is an exact quantity in the reporting unit. Require an integral quotient of reported amount by step. A nonpositive step or a failed grid contradicts the supplied observation. Keep exact rational steps as numerator and positive denominator, reduced by their greatest common divisor. A finite decimal step converts using its coefficient and the corresponding power of ten. A representation that cannot establish an exact grid supplies no known-step proof. Do not impose the power-of-ten restriction of QI-1 here. For an exact observation assign width zero, for nearest assign half the step times m in base units, for unknown preserve unknown.

### LLD-SBX-A01-000020#R05

For each source observation i accumulate the integer coefficient kᵢ across **qualified** months. Remove zero coefficients only from the uncertainty sum. Retain all original monthly dependencies. For each surviving term with known half-width bᵢ add |kᵢ| × bᵢ to B. One surviving unknown makes the bound unknown. Otherwise return the exact nominal sum T and the [inclusive bounds](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#3-completeness-and-precision) T − B and T + B. Use exact rational arithmetic through the bounds. Rounding for a separate display carries its own unit, step and rule. Do not narrow the exact answer.

A shared inner close has contributions +1 and −1. Its rounding discrepancy is the same error with opposite signs. Equal values on different observations have no such guarantee. Summing monthly half-widths alone would miss this distinction. Combining outer closes before validating the inner ones would admit missing or negative months.

## 4. Return and reopen

### LLD-SBX-A01-000020#R06

Return the LD-1 identity, period, basis, chosen methods, monthly results, occurrences, controls, exact calculation, qualification and limits as one immutable answer to the authorized caller. Recheck the release scope before disclosure. No calculation here designates a new published figure. An interrupted attempt produces no partial success. Retain prior answers with their actual selection where permitted. Apply the [revision rule](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#4-a-changed-month) by visiting every month referencing the changed key before evaluating the new total, then recheck its consumers even for zero net change.

After selection at most 24 signed terms remain. An ordered comparison of each against earlier keys takes at most 276 pair comparisons. Rational reductions terminate by decreasing nonnegative remainders. Intermediate width depends on the supplied steps. Bound each reduced denominator by the product of those entering the partial sum, including factors of two. Allow for widths of numerators, coefficients and additions. Reject a request beyond an admitted resource envelope before exposing a partial result. A larger evidence pool needs its own eligibility and selection bound. Reopen this design for a different calendar, cross-currency sum or correlated errors beyond exact reuse.

### LLD-SBX-A01-000020#V01

For September to December closes in millions use 90, 102, 102, 110. Expect October 12, November 0, December 8, total 20. Remove November and expect gaps for November and December. Replace October by 103 instead and expect a November contradiction. Replace October by 101 on the confirmed restated basis and expect 11, 1, 8 with the same sum and two changed months. Under reported-only, none of these differences satisfies the request.

### LLD-SBX-A01-000020#V02

With nearest-million steps on all four closes and both inner identities reused, the bound is [19, 21] million. Substitute a distinct qualifying observation of 102 for just the opening of November. Two additional unit coefficients survive and the interval becomes [18, 22]. With unknown precision on that new opening the interval disappears. Unknown precision confined to a genuinely cancelled inner observation leaves [19, 21]. Three separately reported months at the same precision give [18.5, 21.5]. An independently permitted quarter calculated on outer closes cannot distinguish these rosters.
