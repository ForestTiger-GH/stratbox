# LLD-SBX-A01-001920 · Constant exchange rates and revaluation

**Revaluing both dates at the same rates requires the currency composition of each stock.** This proposed [constant-rate comparison](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#2-which-valuation-changed) follows [exposure and revaluation](../../../03-How/01-Stratbox/04-Integration-and-calculation/40-Reconciling-currency-and-balance-movements.md). It also distinguishes a fixed-rate change from the effects allocated on the reported basis.

[Direct dependencies](80-Exchange-allocation-dependencies.md#lld-sbx-a01-001920) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001920r03). Resolves the interaction and reconciles the complete valuation.
- Contributes [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R01](#lld-sbx-a01-001920r01). Establishes the meaning of bank exposure groups in a lending stock.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001920r01). Resolves the dated economic roster and compatible rates.

## Contents

1. Reconstruct the currency roster.
2. Hold valuation constant.
3. Reconcile both orders of substitution.
4. Identify missing exposure detail.

## 1. Recover the amounts

### LLD-SBX-A01-001920#I01

**FIXED.** The contribution evaluator carries native exposures through both dates. A choice of reporting currency is separate from the decision to hold each conversion rate fixed.

### LLD-SBX-A01-001920#R01

Freeze the opening and closing scope, unit, classification, underlying asset or liability roles, designated reference rates, information boundary and issue basis. Match the [original native holdings](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r01) by currency and economic role. Establish a complete nonoverlapping inventory on each date, including evidence for any structural zero. Keep unresolved membership separate. A [reported foreign group](../02-Source-methods/39-LLD-SBX-A01-000910-Currency-components.md#lld-sbx-a01-000910r01) including other assets or a single translated total is insufficient to identify its individual currency holdings.

For each currency i retain the native amounts x and y, earlier and later effective rates a and b in the reporting unit per native unit, and chosen constant rate c. Qualify each rate needed by a nonzero exposure or a separate control. Proved zero eliminates its monetary product only when the terms permit that omission. An unknown exposure cannot be treated as zero. Keep original reported amounts and computed translations separately.

## 2. Compare the same rates

### LLD-SBX-A01-001920#R02

Use the [normalized rates](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r02). For each currency compute cx and cy. Sum the qualified amounts separately and retain the common-basis movement as the sum of c(y − x). Require the same c for that currency on both dates. Different currencies can have different reference rates. If native amounts are unchanged this movement must be zero.

For current valuations compute ax and by on each side under the agreed convention. Retain the difference of the current-valued change and the common-basis change. For each currency it equals (b − c)y − (a − c)x. A reference other than the two original rates generally gives a different allocation from either endpoint order.

## 3. Assign the interaction once

### LLD-SBX-A01-001920#R03

For each currency set d = y − x and h = b − a. Apply a supported path.

| Order | Exposure effect | Rate effect | Separate interaction |
| --- | ---: | ---: | ---: |
| Exposure first | ad | yh | Included in rate |
| Rate first | bd | xh | Included in exposure |
| Initial bases | ad | xh | dh |

Each row sums to by − ax by expansion. Sum effects by role across currencies in one common unit. Check against the computed difference and separately resolve the [discrepancy to reported totals](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r03) at each date. Carry the change in discrepancy if it is required to bridge the reports. Changing the currency of presentation applies another transformation to the amounts. It alone cannot remove the revaluation.

### LLD-SBX-A01-001920#R04

**BOUNDED_OPEN.** Use a specified common vector, one admitted order or explicit interaction. A full allocation needs support for each substituted term at the intended rate, including a rate for a newly positive holding where that substitution requires one. Preserve any separately established endpoints if an alternative order fails. For uncertain composition require evidence of invariance over every applicable assignment or report supported bounds with their conditions.

Bound positions, joins, arithmetic and alternative exposures. Return actual and substituted readings, currency detail within rights, controls, unallocated differences, assignment and original precision. Keep incomplete coverage visible. Renew all affected effects after a change of currency composition, time, quote or classification.

## 4. Distinguish the accounts

### LLD-SBX-A01-001920#V01

For 10 and 12 native units at 5 and 6, the current-valued change is 72 − 50 = 22. Exposure first gives 10 and 12. Rate first gives 12 and 10 by the same factor names. Explicit interaction gives 10, 10 and 2. At common rate 4 the exposure change is 8 and the remaining difference is 14.

### LLD-SBX-A01-001920#V02

The same opening 50 and closing 72 can be wholly in the reporting currency. At the earlier rate vector that history gives +22. The foreign exposure example gives +10. A pair of translated totals cannot distinguish the two constant-rate changes.
