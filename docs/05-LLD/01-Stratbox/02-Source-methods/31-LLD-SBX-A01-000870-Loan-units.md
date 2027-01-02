# LLD-SBX-A01-000870 · Loan units and rate exposures

**Three loans can correspond to two borrowers and a different number of contracts.** This proposed [lending measure decision](../../../02-What/01-Stratbox/01-Statistical-objects/63-Lending-amounts-counts-and-rates.md#1-what-is-counted) qualifies [what each reading counts](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/07-Identifying-the-lending-measure.md), its eligible population and the weights for a requested rate or term.

[Direct dependencies](32-Loan-units-dependencies.md#lld-sbx-a01-000870) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R01](#lld-sbx-a01-000870r01). Determines loan event, population and exposure meaning.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R04](#lld-sbx-a01-000870r04). Verifies the common valuation and exposure for the selected rate.

## Contents

1. Bind event, unit and time.
2. Establish inclusion before subtraction.
3. Match location, currency and valuation.
4. Calculate on the chosen exposure.

## 1. Identify the quantity

### LLD-SBX-A01-000870#I01

**FIXED.** The banking interpreter returns an explicit operation, population, unit, native observation time, period convention, rights, denomination, valuation, evidence cutoff and admissible uses. An unspecified lending rate can have several qualified candidates. Present the surviving choices under their own labels and preserve the unresolved question.

### LLD-SBX-A01-000870#R01

Resolve [the applicable source field](27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r02). Distinguish money advanced, loans made, distinct borrowers, contracts, advances under existing contracts, outstanding principal, arrears and holdings including acquired claims. Record how a further draw affects loan and contract identity. Require a point for a stock and both endpoints with inclusion and reset for a flow. Preserve native status, issue and precision. A missing observation cannot be counted as zero.

For a reconstruction establish the complete event roster. Sum exact agreed amounts of eligible advances once per economic occurrence. Count distinct loans, contracts or borrowers by the applicable identity over the **entire** requested interval. A required distinct total needs identity evidence or another supported union count. Two months with one borrower each allow one or two distinct people. A separately printed total has its own support. For an additive disbursement request return the actual monthly or cumulative support to the [monthly selection decision](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r02).

## 2. Compare the population

### LLD-SBX-A01-000870#R02

Bind the source population, applicable enterprise status, effective date, coverage and exclusions. A combined corporate observation includes legal entities and individual entrepreneurs. Require narrower evidence for legal entities alone. Match each member of a requested subset to exactly one relevant parent position. Establish complete inclusion, consistent valuation and timing. For a common nonnegative additive quantity require 0 ≤ subset ≤ parent and subtract only on that verified basis. The numerical bound alone cannot prove containment.

If 80 million for small and medium enterprises includes 15 for entrepreneurs within that group, the remainder is 65 million. Adding produces 95 with duplication. The remainder excludes legal entities outside the parent population. Preserve exact roles, unrounded amounts and any precision limits on the subtraction.

### LLD-SBX-A01-000870#R03

For each operand resolve the [territorial role](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) independently. Residence in A, registration in B and booking at a branch in C can coexist. Require applicable evidence for the requested allocation, including any treatment of qualifying branches. Preserve the publisher's location separately.

Bind denomination, contractual instrument, valuation currency, valuation convention and date, exchange basis, display scale and observed resolution. For a known monetary coefficient and multiplier convert once to the target common unit. Require an explicit compatible exchange basis for currency conversion and retain its precision. Two billion rubles equals 2,000 million rubles in that valuation. Both can include foreign-denominated contracts. A ruble-only request needs the actual eligible subgroup.

## 3. Choose and test the weights

### LLD-SBX-A01-000870#R04

**BOUNDED_OPEN.** Use an eligible direct publication or reconstruct under a declared rule. Distinguish new lending, closing balances, exposure over time, quoted offers and a separate policy measure. A requested rate for one cannot be taken from another by default. Bind each rate's time convention and percent unit or each term's common duration unit. Require the exact weight for this measure, including elapsed exposure and day convention if applicable.

For a complete disjoint population with finite nonnegative weights w and compatible readings x, accumulate W = Σw and S = Σ(wx) as exact scaled integers or rational numbers. Require W positive. A zero-weight term contributes nothing only on evidence of the zero and no further control obligation. Missing positive-weight readings or unknown weights block reconstruction. Return S/W in the original measure unit. Preserve reported input resolution. For exact weights use the same normalized nonnegative weights on known lower and upper input limits. Uncertain weights require their own joint assessment before claiming bounds. Round once at an explicitly selected display precision. Preserve any direct reading separately.

Bound distinct identities, term count, conversion work, exact arithmetic size and inspected evidence. A sorted scan of n identities takes O(n log(n + 1)) comparisons and one visit per ordered term after matching. A partial scan leaves the requested denominator open. Keep a permitted, separately scoped subtotal distinguishable.

### LLD-SBX-A01-000870#V01

Advances of 4 and 6 million to one person and 10 to another total 20. With three distinct loans, the mean per loan is 20/3 million and per borrower 10 million. Add a draw of two under an existing contract. The amount becomes 22 without increasing the number of people or contracts. Revisit the loan count under the source rule.

### LLD-SBX-A01-000870#V02

Ninety million at 8 percent and ten new at 14 percent, with comparable annual terms and no repayments, yield 8.6 percent on closing principal and 14 percent on new business. For equal amounts at 4 and 8 percent over twelve and 36 months, equal principal weights give 6 percent. Principal times term gives (4 × 12 + 8 × 36)/48 = 7 percent. A missing term can block the second weighting without invalidating the first.
