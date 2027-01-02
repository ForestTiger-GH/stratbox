# Reconciling currency and balance movements

**Subtracting revaluation from a balance change can leave many possible amounts of new lending.** Use the actual exposure, rate and transaction evidence for the claim being made.

**Target Stratbox procedure.** For translating currency amounts, comparing stocks on one valuation basis and testing an explanation of the movement.

## Contents

1. Read the quotation and effective time.
2. Hold valuation constant or allocate its effect.
3. Reconcile the balance change.
4. Identify what the residual can establish.

## 1. Which operation does the quotation require?

**A1 · Under [YK-01](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#1-what-exchange-rate-belongs-to-this-amount) identify the original amount, currencies, quoted quantity, direction, effective time, rate authority and revision.** Require an admissible positive rate. At 250 reporting units per 100 foreign units multiply 80 foreign units by 250/100 to obtain 200 reporting units. At the inverse quotation divide by 100/250 to recover the same 200.

Under [YK-02](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#1-what-exchange-rate-belongs-to-this-amount) choose the rate relevant to the position. For a closing stock check the closing basis. For transactions obtain the amounts and rates at their effective times or use a specified averaging convention. Monthly turnover and the final rate alone leave transaction-time valuation open. Label any justified approximation, missing components and [remaining difference](../08-Recipient-verification/15-Reconciling-a-total-with-reported-components.md).

## 2. What changes on a fixed basis?

**A2 · For [YK-03](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#2-which-valuation-changed) recover each currency exposure at both dates.** Apply one stated common rate per currency to both exposures and retain the reported readings separately. If only a combined amount survives, identify the unavailable detail. Merely changing the reporting currency leaves exposure to rate movements.

For [YK-04](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#2-which-valuation-changed) use quantities 10 and 12 and rates 5 and 6 per unit. The reported endpoints are 50 and 72. At rate 5 the quantity change contributes 10. Changing the rate at quantity 12 adds 12. Change the rate first and revaluation contributes 10 followed by quantity of 12. Alternatively give both initial-basis effects of 10 and the interaction of 2. Include that term once and identify the [order](42-Attributing-a-change-between-issues.md).

## 3. What accounts for a balance rising from 100 to 112 million?

**A3 · Under [YK-05](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#3-what-happened-to-the-loan-balance) check common opening and closing scope.** Establish signed advances, repayments, write-offs, exchange effects, transfers, other valuation and volume changes. In this example only the first four can be nonzero. Add advances and revaluation and subtract repayments and write-offs.

| Advances | Repayments | Write-offs | Revaluation | Increase |
| ---: | ---: | ---: | ---: | ---: |
| 7 | 0 | 0 | 5 | 12 |
| 14 | 7 | 0 | 5 | 12 |
| 97 | 90 | 0 | 5 | 12 |
| 20 | 10 | 3 | 5 | 12 |

For [YK-06](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#3-what-happened-to-the-loan-balance) first hold write-offs at zero. For any nonnegative repayment t, advances 7 + t fit the same change. The identity gives no finite upper limit. If revaluation is only bounded from 3 to 7, the remainder ranges from 5 to 9.

## 4. Which claim can be published?

**A4 · For [YK-07](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#4-which-conclusions-are-supportable) obtain [qualified issuance](12-Building-quarterly-and-annual-loan-disbursements.md) or equivalent authorised evidence for actual gross lending.** A positive remainder admits offsetting gross movements. Independently established revaluation of five contradicts attributing the full twelve to exchange rates.

Under [YK-08](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#4-which-conclusions-are-supportable) keep the old basis, residual uncertainty and distinction between reconciliation, estimate and behavioural explanation. [Review quotations](../07-Monitoring-and-recovery/18-Reopening-a-comparison-and-its-conclusions.md) after changes to currency composition, rates, timing, classification, write-off treatment or supporting evidence.

**FIXED.** The amount and valuation basis travel together. Account for all signed effects before naming the remainder.

**BOUNDED_OPEN.** Use transaction, close or approved average rates for the corresponding question. Vary gross flows at unchanged closes.
