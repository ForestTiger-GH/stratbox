# Components and currency conversion

A forecast lists 80 million in local currency and 2 million in foreign currency. The exchange rate is 20 local units per foreign unit. **A combined balance of 120 million is justified only if the two parts belong together and the foreign amount still requires conversion.**

**Target definition CC-1.** Proposed reconciliation of additive forecast components, including quantities expressed in different currencies. Cross-row addition asks about a population. [TC-05 through TC-07](03-Closes-flows-and-period-coverage.md) ask about intervals.

## Contents

1. Which parts make up the whole?
2. Which exchange rate applies?
3. How does conversion affect the answer?
4. What can be reconciled?

## 1. Which parts make up the whole?

**CC-01 · Partition.** Identify the intended total, components, coverage, sign of each contribution, applicable eliminations, common population, measurement basis, scenario and time. Require disjoint exhaustive parts for a simple sum. A combined line and one of its own children cannot both be independent positive contributions. Preserve the difference between gross, net and consolidated amounts.

**CC-02 · Missing part.** Distinguish a known subtotal, complete total, separately entered forecast of the whole and implied remainder. A total of 120 and one part of 80 imply 40 for the other only under an exact two-part identity with compatible figures. Identify the implied result as derived. A discrepancy or unauthorized disclosure cannot be cured by assigning it to the last row.

## 2. Which exchange rate applies?

**CC-03 · Quote.** Establish the source and target currencies, base quantity of the quote, direction, effective date or interval, scenario, rate kind and whether the rate is an assumption or a selected observation. A quote of 2000 local units per 100 foreign units equals 20 per one. An inverse quote of 0.05 foreign units per local unit requires division of the foreign amount by 0.05.

**CC-04 · Already converted.** Distinguish denomination from reporting currency. An amount of 40 million already stated in local currency can describe the foreign portfolio. Multiplying it by 20 again would give 800 instead of 40. Identify where conversion has already taken place and on which terms. A label naming the portfolio cannot establish the unit of its reported amount.

## 3. How does conversion affect the answer?

**CC-05 · Timing.** Use compatible dates for a closing valuation. A period flow can require rates at the dates of the transactions. One million converted at 10 and three million at 20 give 70 million local. Applying the unweighted mean rate of 15 to the combined four gives 60. A rate of 17.5 reproduces 70 because the flow amounts supply the weights. State the convention and any approximation.

**CC-06 · Change.** Distinguish a change in foreign quantity from a change of valuation. At two million foreign, a move from 20 to 25 adds ten million local. If the quantity also rises to three, the combined change is 75 − 40 = 35. Quantity first attributes 20 to quantity and 15 to the rate. Rate first attributes 10 to the rate and 25 to quantity. State the sequence or separate the joint term of five. Neither ordering identifies a cause.

## 4. What can be reconciled?

**CC-07 · Joint check.** Compare an independently supplied total with components only after population, currency, time and [precision](07-Arithmetic-and-precision.md) are established. Identify the expected and actual inputs, any authorized adjustments, the result, the difference and unresolved terms. A match can hide offsetting wrong units. An unavailable rate leaves a dependent total open without invalidating the separate foreign entry.

**CC-08 · Revision.** A new rate, reclassification or change of basis can alter a total with unchanged source amounts. Identify which statements concern fixed exchange rates and which use each period's rates. Keep the prior calculation, new result, changed explanation and [editorial choice](09-Manual-adjustments-and-recalculation.md) separate. If the inputs are alternative contributions, resolve the [team rule](10-Assembling-a-team-position.md) before treating them as parts.
