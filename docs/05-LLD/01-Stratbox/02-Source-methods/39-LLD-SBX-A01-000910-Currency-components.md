# LLD-SBX-A01-000910 · Signed currency reconciliation

**A discrepancy of one million rubles can be material evidence even when no warning is due.** This proposed [currency check](../../../02-What/01-Stratbox/01-Statistical-objects/04-Overdue-shares-and-currency-checks.md#3-three-currency-amounts) compares [three published amounts](../../../03-How/01-Stratbox/04-Integration-and-calculation/13-Checking-overdue-shares-and-currency-components.md) and accounts for positions that could never be tested.

[Direct dependencies](40-Currency-components-dependencies.md#lld-sbx-a01-000910) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R03](#lld-sbx-a01-000910r03). Classifies the signed discrepancy separately from the publication warning.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000910r01). Identifies each actual issue and selection before comparing components.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-000910r02). Qualifies the three monetary amounts on one valuation basis.

## Contents

1. Decide where a triple is owed.
2. Compute the signed discrepancy.
3. Classify evidence and apply the threshold.
4. Reconcile coverage and revisions.

## 1. Establish the comparison population

### LLD-SBX-A01-000910#I01

**FIXED.** The banking interpreter owns this source check. Keep the published total, the ruble group and the publisher's foreign group. The result is a signed control finding. It cannot fill a missing source coordinate, exchange currencies, displace the reported total or decide an overdue pair.

### LLD-SBX-A01-000910#R01

Generate expected keys from the [selected publication](27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r01), actual period, defined territories, activity or hierarchy, population, measure and rights before reading available amounts. Apply the issue-specific [denomination definition](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r03). The foreign group in C07 and C08 includes precious metals. Require a monetary measure with all three roles. For a mixed table decide applicability by actual row. Exclude loan counts, weighted terms, rates and a [single ruble balance](29-LLD-SBX-A01-000860-Portfolios-and-funding.md#lld-sbx-a01-000860r03). Keep known inapplicability distinct from unresolved scope.

For each required position fix original occurrence, issue, edition, selection and every measurement coordinate except denomination. Resolve the three native positions independently. Require common valuation currency and comparable timing. Keep reported status, location, original precision and any competing assignments. A later replacement of just one selected part cannot silently inherit the other two readings.

## 2. Compare the three amounts

### LLD-SBX-A01-000910#R02

Denote total by T, ruble group by R and foreign group by F. Convert compatible scales exactly, using finite decimal coefficients at a common exponent. A missing, disputed or unsuitable term leaves the required comparison unevaluated. Record all applicable reasons including an entirely absent required triple. A complete qualified triple gives

**d = T − R − F.**

Positive d means the published total is larger. Retain the signed difference with the original terms and the unit used. Keep a familiar displayed value separate from the exact difference. More precise components do not give permission to restate T.

### LLD-SBX-A01-000910#R03

Classify before deciding any warning. For ruble amounts express the comparison in millions by exact scale conversion and preserve whether all three readings qualify on the whole-million basis.

| Test in order | Class |
| --- | --- |
| Missing qualified triple | Unevaluated |
| d = 0 | Exact agreement |
| Three whole-million ruble amounts and magnitude one million rubles | Whole-million difference |
| Any remaining evaluated case | Other nonzero difference |

For C07 and C08 on the million-ruble basis issue a warning exactly when the magnitude is **greater than one**. Preserve the sign in all evaluated cases. A fractional difference can exceed the threshold. Neither a whole-million comparison nor the threshold follows from rounding amounts to integers. Other series need their own warning rule. An unevaluated comparison has no numerical warning decision.

## 3. Reconcile the requested extent

### LLD-SBX-A01-000910#R04

**BOUNDED_OPEN.** Check the entire expected roster or a defined sample. Bind sampling scope before claiming coverage. Account for each selected position once. Count exclusions, applicability still open, required positions, evaluated positions, each class, warnings and where the warning test applies. Reconcile required = evaluated + unevaluated and evaluated = exact + whole-million + other. Show positions as well as counts within rights.

Bound the roster, inspected members, coefficient widths and retained diagnostics. For indexed positions allow three side records plus competing evidence per key. A stopped scan preserves the reason for every untested remainder within the established roster. An incomplete roster prevents a full-population claim. An equal residual across issues still requires [reassessment of changed operands](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) including dependent shares. Preserve each earlier selection. A subsequent correction or publication requires its own authority.

### LLD-SBX-A01-000910#V01

For C08 in millions, 100, 60 and 41 give −1 on a whole-million basis. 100.5, 60 and 39.5 give +1 in the other class. Neither triggers a warning. Replacing the last value of the second triple by 39.49 gives +1.01 and triggers one. Removing the ruble amount leaves this position unevaluated.

### LLD-SBX-A01-000910#V02

The revision from (100, 60, 41) to (100, 59, 42) preserves −1. With ruble arrears fixed at 3 the fraction changes from 3/60 to 3/59 if these are corresponding qualified debt balances. The currency control alone cannot establish that the debt pairing is legitimate. In a separate request with all three positions absent there can also be zero warnings.
