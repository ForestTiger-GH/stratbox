# LLD-SBX-A01-001910 · Currency quotations and valuation time

**A rate for one hundred currency units needs its quoted quantity as well as its direction.** This proposed [translation rule](../../../02-What/01-Stratbox/01-Statistical-objects/35-Currency-translation-and-balance-movements.md#1-what-exchange-rate-belongs-to-this-amount) resolves [the quotation, valuation event and permitted average](../../../03-How/01-Stratbox/04-Integration-and-calculation/40-Reconciling-currency-and-balance-movements.md) while retaining the original amount.

[Direct dependencies](78-Currency-quotation-dependencies.md#lld-sbx-a01-001910) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R02](#lld-sbx-a01-001910r02). Determines the conversion direction, rate and units for the amount.
- Contributes [ARC-SBX-A01-000060#M05](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m05) · [R01](#lld-sbx-a01-001910r01). Resolves the supported native market quotation with its actual unit and convention.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001910r01). Checks correspondence of amount, currency, rate and timing.

## Contents

1. Bind amount and quotation.
2. Normalize direction and quantity.
3. Match the effective time.
4. Calculate and retain evidence.

## 1. Identify both sides

### LLD-SBX-A01-001910#I01

**FIXED.** The contribution evaluator carries one explicit conversion from the amount currency to the named reporting currency at a specified valuation event. Denomination, reporting unit and the currency of an existing carrying value are separate roles.

### LLD-SBX-A01-001910#R01

Freeze the measured position, native amount and multiplier, source and destination currencies F and R, stock or flow, actual timing, chosen authority, quotation side, valuation policy, applicable revision, information cutoff and reporting precision. Require authority for the proposed use. Distinguish an original holding in F from a reported R value of foreign-denominated business. The latter already has an applied valuation.

Obtain the original quote with both currency names, amounts, effective interval, status and publication evidence. For an applicable [published monetary quote](../02-Source-methods/33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r04) retain its source-specific convention. Preserve competing observations pending the authorized selection. A quote known only after the information cutoff cannot serve an earlier as-known valuation. Same currency at the same scale uses factor one without inferring any foreign exposure.

## 2. Establish the conversion factor

### LLD-SBX-A01-001910#R02

Normalize the monetary amounts of the quotation to individual currency units. Require both strictly positive. For a R per b F use k = a/b in R per one F. For c F per d R use k = d/c. Only invert the same authorized economic quotation. A published opposite side with a different spread or effective time requires a fresh selection. Keep the native quantity and direction even when the normalized factors coincide.

Expand a signed amount x in F to native units by its stated multiplier. Form kx exactly in R, then divide by the requested positive reporting multiplier. Preserve the sign. A missing, zero, negative, disputed or dimensionally incompatible required quote prevents that translation. Multiplying zero by a guessed factor cannot prove an approved valuation.

## 3. Apply the right time

### LLD-SBX-A01-001910#R03

For a stock identify its actual close, clock and permitted effective rule. Resolve the specific applicable interval and any authorized non-trading-day convention. An equality at a change boundary follows the declared inclusion rule. A gap requires an evidenced carry rule with its limit. A tie between competing terms needs an authorized resolution.

For actual transaction-time valuation require each signed transaction, compatible value time and its own eligible rate. Sum the exact translated amounts after checking complete coverage and any prescribed rounding per transaction. For a period convention bind the actual series, calendar and weights. Apply the [qualified weighted mean](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) only for that stated convention. A calendar average multiplied by net flows answers a different question from the sum at transaction rates.

### LLD-SBX-A01-001910#R04

**BOUNDED_OPEN.** Use a qualified close, actual transaction times or an expressly defined average. An estimate must keep its justification, assumption, limits and remaining discrepancy. Return native inputs, quote roles, chosen events, evidence, exact products, units, rounding stages and any missing term. Compare a separately reported result on its own valuation basis. With uncertain rates preserve the joint exposure and rate constraints.

Bound rate search, time matches, position counts and digits. When both event and rate intervals are ordered, sweep effective changes once while retaining each applicable overlap. An unfinished valuation cannot qualify a complete turnover. A changed valuation time, authority or quote revision requires a new comparison on the affected roles.

## 4. Check equal and different valuations

### LLD-SBX-A01-001910#V01

At 250 R per 100 F, 80 F gives 200 R. The equivalent 100 F per 250 R gives the same amount by division by 100/250. Treating the first quote as the rate per unit would give 20,000 R.

### LLD-SBX-A01-001910#V02

Two receipts of 10 F at rates 2 and 4 yield 60 R. One receipt of 20 F at the close gives 80 R. Both histories have turnover 20 F and final rate 4. A receipt of 10 F at 2 followed by payment of 10 F at 4 gives zero net F and −20 R. No finite single rate applied to that net F reproduces this value.
