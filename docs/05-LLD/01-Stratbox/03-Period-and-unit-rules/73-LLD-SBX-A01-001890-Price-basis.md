# LLD-SBX-A01-001890 · Nominal values at reference prices

**Expenditure growth and a price index identify a volume change only when the two measures cover the same activity.** This proposed [price-basis decision](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#1-which-price-basis-applies) qualifies [deflation and relative movement](../../../03-How/01-Stratbox/04-Integration-and-calculation/39-Separating-price-and-volume.md). It distinguishes a locally computed estimate from a producer's own volume series.

[Direct dependencies](74-Price-basis-dependencies.md#lld-sbx-a01-001890) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001890r03). Computes the supported quantity at the stated reference prices.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001890r01). Checks the economic and time correspondence between expenditure and price.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001890r02). Identifies the applicable index and the actual reference for calculating each factor.

## Contents

1. Match the baskets and periods.
2. Recover the price factors.
3. Calculate the constant-price readings.
4. Check the implied movement.

## 1. Identify the quantity

### LLD-SBX-A01-001890#I01

**FIXED.** The contribution evaluator qualifies the value and price roles jointly. An observation in money at reference prices carries the reference period, price definition and original nominal measure. Interpretation as a physical number of units needs its own unit identity.

### LLD-SBX-A01-001890#R01

For each request freeze the nominal quantity, goods or activity, territory, reporting currency, measured interval, source issue, revision, information date, treatment of taxes, quality adjustment, weights, seasonal basis and quantity concept. Identify the intended reference prices and whether the question concerns comparison of two periods or levels valued at a fixed base. Resolve the matching [economic positions](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) before choosing readings.

Check the price measure's basket, transactions, aggregation and time coverage against the actual nominal amounts. A closing quotation can value that close while missing every earlier sale. Require a demonstrated price relationship for the flows in question. A broad index for a different basket needs the [separate proxy decision](75-LLD-SBX-A01-001900-Price-interaction.md#lld-sbx-a01-001900r03). Preserve the producer's direct volume measure, if any, with its own basis and controls even if local deflation fails.

## 2. Identify the denominator

### LLD-SBX-A01-001890#R02

Retain the native index reference and comparator. If the supported index measures the current price level against the chosen reference with equality at 100, take its exact value divided by 100. If comparable readings I and R express price levels relative to a single common base and R is the chosen reference reading, use I/R. Require a supported positive factor. An index of growth against the previous year in two adjacent months does not supply two price levels on one fixed base.

A series of successive relatives needs each [qualified link](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r04) in the intended order. A direct price relative between two periods may support the relative calculation below even where absolute factors to a third reference remain unknown. Keep missing, zero, negative and incompatible price inputs distinct. A zero nominal amount cannot repair a missing price factor.

## 3. Calculate a level at common prices

### LLD-SBX-A01-001890#R03

For each eligible nominal amount N and corresponding price factor F, form Q = N/F using exact rational units. Preserve both operands, comparison basis, evidence and precision. Require the fixed-base interpretation before returning a fixed-price amount. A single observed market quote is insufficient for a composite valuation without the approved construction. Independently qualify reported and reconstructed aggregate controls. Do not populate missing native observations from Q.

## 4. Compare periods

### LLD-SBX-A01-001890#R04

**BOUNDED_OPEN.** Where ordinary growth applies take positive earlier nominal amount A and nonnegative later amount B, V = B/A, and compatible positive price relative P. Return volume relative V/P, nominal growth 100(V − 1), price growth 100(P − 1) and volume growth 100(V/P − 1), all growth in percent. With both fixed-base factors F0 and F1 require P = F1/F0 on the same definition. Then (B/F1)/(A/F0) equals V/P. Preserve an apparent discrepancy between separate constructions for review.

Check underlying precision and admissibility before interpreting a rounded comparison. Bound basket matching, links, rational size and supporting controls. If interrupted retain only separately supported levels. Reopen on a changed basket, coverage, treatment or release.

### LLD-SBX-A01-001890#V01

Nominal amounts 100 and 112 with corresponding price readings 100 and 105 on the earlier base yield later value 320/3 at earlier prices. The volume relative is 16/15. Nominal growth of 12% and price growth of 5% give volume growth of 6⅔%.

### LLD-SBX-A01-001890#V02

Suppose the first and last transaction prices were 4 and 8. Eight units sold entirely at the start cost 32, while eight sold at the end cost 64. Both histories have the same close. Conversely expenditure of 64 at either time permits 16 or 8 units. The close cannot determine which history produced that expenditure.
