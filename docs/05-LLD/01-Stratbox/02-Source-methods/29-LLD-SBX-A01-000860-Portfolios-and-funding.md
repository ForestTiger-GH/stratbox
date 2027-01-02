# LLD-SBX-A01-000860 · Mortgage portfolios and client funds

**Subtracting two household portfolios can isolate a residual without identifying the published escrow series.** This proposed [household and funding interpretation](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#3-household-and-mortgage-measures) qualifies the [selected table](../../../03-How/01-Stratbox/02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md) at the level of rights, accounts, periods and individual fields.

[Direct dependencies](30-Portfolios-and-funding-dependencies.md#lld-sbx-a01-000860) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R02](#lld-sbx-a01-000860r02). Identifies household portfolio, mixed measures and client account scope.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R04](#lld-sbx-a01-000860r04). Checks the common account basis and independent escrow correspondence.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R03](#lld-sbx-a01-000860r03). Establishes the eligible balance date and source release.

## Contents

1. Establish mortgage coverage and transfers.
2. Resolve a mixed row.
3. Identify the funds held.
4. Test escrow subtraction and later reuse.

## 1. Identify the portfolio

### LLD-SBX-A01-000860#I01

**FIXED.** The banking interpreter returns the native population, unit, period, denomination, valuation, observed amount or status and permitted use. Preserve inclusive amounts, individual components and calculated comparisons as distinct positions. A matching name or amount cannot establish identical rights.

### LLD-SBX-A01-000860#R01

Resolve a [dated publication role](27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r01) under the [actual field evidence](27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r02). For H01 and H02 require regional household debt and issuance respectively. A mortgage-like locator cannot narrow H01. For H03 and H04 identify the mortgage portfolio, overdue debt, acquired claims and the reported inclusive balance. H05 and H06 report amounts issued, H07 and H08 counts, H09 and H10 mixed mortgage positions. In each pair from H03 onward the first covers all mortgages and the second the shared construction agreement population. H11 covers individual housing construction. Never infer disjointness between construction categories from these labels.

Before testing an inclusive debt balance identify the holder, debtor residence, attribution of territory, class of right, effective transfer, treatment of sold and acquired claims, valuation date and comparable amount basis. Require each included right exactly once with the relevant coverage on both sides. Compute ordinary plus acquired only where ordinary excludes those acquired rights and the union exhausts the promised population. Keep any difference to the reported inclusive balance. If a necessary transfer term is unknown, withhold the reconstruction. A separately qualified reported amount can survive.

## 2. Interpret the measurement

### LLD-SBX-A01-000860#R02

In each mixed table identify the row's actual subject, parent, interval or stock day, quantity, unit, scale, precision, status and applicable notes. Separate amount issued, loan count, principal, arrears, weighted rate and weighted term. A number of loans by denomination stays a count. Express term in the declared time unit. For a rate distinguish the stored coefficient, percent formatting and literal unit. A stored 0.04 with supported percent formatting and a literal 4 in percent units both mean 4 percent. An unexplained symbol leaves the multiplier open.

Require the [actual exposure rule](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r04) independently for term and rate. Preserve each native statistic if the denominator needed for reconstruction is missing. A loss of the parent heading can affect the entire mixed block.

## 3. Establish account coverage

### LLD-SBX-A01-000860#R03

For each [funding publication](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#4-funding) bind eligible edition, native stock date, instrument, holder and residency, geographic role including place of attraction, certificate, subordination, escrow, valuation and denomination terms where applicable. A missing material exclusion leaves the requested narrower population unproved.

| Code | Specific test |
| --- | --- |
| F01 | Nonbank client funds with applicable subordinated exclusions |
| F02 | Organization accounts under the stated account basis |
| F03 | Corporate deposits excluding individual entrepreneurs, including only eligible certificates |
| F04 | Individual entrepreneurs' accounts and deposits |
| F05, F06 | Household funds respectively including and excluding escrow |
| F07 | Household real estate settlement escrow, ruble balance only |
| F08 | Actual ancestry of each client component and applicable escrow treatment |
| F09 | Budget level, parent, scope of accounts at credit institutions, date and monetary unit |

Do not total these publications as a partition. For F08 and F09 check each parent against only its established disjoint children in the specific issue. Preserve unresolved components and their effect on the requested use.

### LLD-SBX-A01-000860#R04

Apply the F06 comparison from **1 July 2019 inclusive** on native stock dates. Keep earlier observations as native evidence. Before subtracting F06 from F05 match holder set, valuation, observation date, account perimeter except the escrow distinction, territorial assignment, denomination and revision basis. Require established inclusion. Convert to one exact unit, retain reporting precision and flag an impossible negative residual on a nonnegative basis.

**BOUNDED_OPEN.** Return a qualified difference or a separately requested comparison with F07. Require independent correspondence of the residual's rights, settlement scope and ruble denomination to F07. F07 supplies no three-way currency check. Keep the housing project finance survey separate. For a new issue or changed interpretation [review the affected uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) with their earlier inputs intact.

Bound examined components and supporting references. With indexed membership mark each contribution once and visit each supported inclusion. On a cycle, unresolved overlap or insufficient inspection hold the affected comparison. A displayed match cannot cure missing coverage.

### LLD-SBX-A01-000860#V01

A portfolio of 90 million already includes acquired claims of 15 million. Adding them again gives 105. If 90 instead covers only retained original rights and the complete disjoint acquired portion is 15, the same addition can be justified. Keep the reported inclusive position independently in both cases.

### LLD-SBX-A01-000860#V02

F05 is 120 million and F06 is 100 on a common eligible date. A residual of 20 can include 16 in qualifying real estate settlement and four elsewhere. Even if F07 also reports 20 on another basis, the equality does not prove equivalence. Move both dates to 30 June 2019. The defined F06 comparison no longer applies.
