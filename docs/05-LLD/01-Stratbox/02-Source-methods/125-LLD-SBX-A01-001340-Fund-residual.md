# LLD-SBX-A01-001340 · Fund residual, change and activity

**Subtracting two stocks at one date answers a different question from explaining a change.** This proposed [fund calculation](../../../02-What/01-Stratbox/01-Statistical-objects/15-Fund-residual-and-position-changes.md#1-subtract-two-positions) selects the [exact qualifying pair, adjacent positions or month activity](../../../03-How/01-Stratbox/04-Integration-and-calculation/24-Explaining-a-fund-position-change.md). All three decisions preserve the actual observation dates.

[Direct dependencies](126-Fund-residual-dependencies.md#lld-sbx-a01-001340) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m02) · [R03](#lld-sbx-a01-001340r03). Separates effective contributions from the boundary and unexplained differences.
- Contributes [ARC-SBX-A01-000080#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01) · [R01](#lld-sbx-a01-001340r01). Provides the eligible total and other assets at the same actual close.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001340r01). Establishes common valuation, perimeter, unit and date.

## Contents

1. Decide the ruble residual.
2. Compare consecutive closing stocks.
3. Reconcile activity on its own evidence.
4. Reassess a series after correction.

## 1. Subtract on a single date

### LLD-SBX-A01-001340#I01

**FIXED.** The fiscal calculation owner determines each selected expression and the limits of reliance. An amount equal to the result cannot supply its parents. No subtraction creates permission to infer a protected input or to issue a copy.

### LLD-SBX-A01-001340#R01

For each requested day identify one [qualified pair](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r04) from the same fund movement edition. Require the total T on line 2 and other permitted assets O on line 5 with the exact source positions, subject, perimeter, date, valuation, interpretation, billion RUB scale and authority. Require T ≥ O ≥ 0 on the reported amounts. A negative value or reversal is a conflict even within rounding uncertainty. A missing, disputed or withheld term prevents a qualified result. Do not cap, swap or substitute a fund document or account.

Compute T − O after exact decimal alignment. Apply the [individual error rule](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r02) to these two terms and add their absolute limits. Keep an untruncated envelope around the nominal result. If a necessary limit is unknown keep the bound unknown. Label the calculated stock as total less other permitted assets. Any use of a liquidity caption must identify this project calculation explicitly. It establishes no official liquidity figure, sale horizon, currency mix or assurance of availability.

## 2. Compare one reported position through time

### LLD-SBX-A01-001340#R02

Select the same [reported closing stock](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r01) in two consecutive reporting months. Include a currency account in its native currency or gold in tonnes. Exclude an opening, a movement, a percentage and the calculated residual. Require both releases, actual days, consistent closing convention, population, unit, scale, valuation, definition and revision basis. Check December to January by calendar adjacency without resetting the amount. An evidenced month end can change day number. Switching from an explicit first to month end requires its own supported correspondence.

Take later less earlier in the original unit with both dates, signs and the two-term precision rule of R01. Preserve a genuine zero or decline. A missing intermediate month defeats the one-month change. A longer interval needs its own request and endpoints.

## 3. Establish what explains the change

### LLD-SBX-A01-001340#R03

Check [the opening against the prior close](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r03) separately. For the month freeze the actual opening, closing, every effective movement and adjustment, unit, valuation, interval, observed sign and evidenced contribution direction. Resolve each term once. Use a negative reported contribution directly when it is signed as an outflow. Subtract a positive magnitude only where the definition requires it. Count the income included in receipts inside the parent once. Do not turn revaluation into cash, a budget credit into a second receipt or estimated income into an observed movement.

Form the explained close as opening plus the signed contributions. Keep observed close less explained close as a separate signed residual. Preserve every term and the reason for each exclusion. A missing adjustment leaves the full explanation open even at numerical agreement. Where a preceding close exists, its difference from the current opening belongs to the boundary check. A verified previous-to-current change equals opening less previous close, plus effective contributions, plus the unexplained residual. This identity locates a discrepancy without attributing its cause.

## 4. Revise only the supported uses

### LLD-SBX-A01-001340#R04

**BOUNDED_OPEN.** Ask for a dated result, a selected history or separate movement reconciliation. Generate the expected roles, adjacent pairs and controls before looking up values. Preserve absent, repeated, conflicting and restricted positions independently. Resolve competing evidence before calculation. A failed March pair defeats a complete quarter of residuals but can leave earlier dates and an unrelated gold change usable.

Bound the month set, role matches, decimal sizes, adjustment list and elapsed time. Stop an unsupported explanation without inventing a balancing term. Apply [joint disclosure and dependent-use review](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r04) to the balances, derived results and prior answers. On correction re-evaluate both adjacent uses, the relevant opening, activity, residual, overview and quotations. Keep the earlier pair. A returned calculation creates no replacement.

### LLD-SBX-A01-001340#V01

At 95 and 95, both rounded to tenths, the residual is zero with envelope [−0.1, +0.1]. Replacing 130 and 95 by 135 and 100 keeps 35 while changing the evidence. A move from 142.04 to 141.99 tonnes gives −0.05 tonnes.

### LLD-SBX-A01-001340#V02

Opening 100 and positive withdrawal magnitude four give 111 with either receipts 12 and revaluation +3 or receipts nine and revaluation +6. A closing 110 leaves −1 against either explanation. If the preceding close was 99, the change to 110 is +11, consisting of a boundary difference of +1, effective contributions of +11 and unexplained −1.
