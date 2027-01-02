# LLD-SBX-A01-001900 · Price interaction and proxy bounds

**A seven-point contribution to expenditure growth can coexist with volume growth of 6⅔%.** This proposed [allocation](../../../02-What/01-Stratbox/01-Statistical-objects/34-Price-and-volume-comparisons.md#3-what-can-be-attributed-to-each-factor) explains [interaction, aggregation and a proxy estimate](../../../03-How/01-Stratbox/04-Integration-and-calculation/39-Separating-price-and-volume.md). Interpret each number with its own price basis.

[Direct dependencies](76-Price-interaction-dependencies.md#lld-sbx-a01-001900) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R01](#lld-sbx-a01-001900r01). Allocates the price and volume interaction exactly once.
- Contributes [ARC-SBX-A01-000090#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m01) · [R02](#lld-sbx-a01-001900r02). Establishes the native index scope and comparison for an industrial input.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001900r03). Assesses the supported coverage and limitations of a proposed proxy.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001900r04). Traces the effect of a revised price definition or weight.

## Contents

1. Recover the interaction.
2. Check aggregation.
3. Bound a proxy estimate.
4. Reopen a revised index.

## 1. Reconcile growth and allocated effects

### LLD-SBX-A01-001900#I01

**FIXED.** The contribution evaluator distinguishes growth of each factor from contributions to nominal growth. Every authorized allocation must reproduce the same total at the stated precision before display.

### LLD-SBX-A01-001900#R01

For the supported [nominal, price and volume relatives](73-LLD-SBX-A01-001890-Price-basis.md#lld-sbx-a01-001890r04) V, P and Q require V = PQ under the declared construction. Define p = P − 1 and q = Q − 1 as fractions. Expanding the product gives V − 1 = p + q + pq. For an independent reported Q verify the identity or retain its discrepancy explicitly. A Q defined by V/P supplies no independent confirmation.

| Requested allocation | Price points | Volume points | Separate interaction points |
| --- | ---: | ---: | ---: |
| Initial bases | 100p | 100q | 100pq |
| Price first | 100p | 100Pq | Included in volume |
| Volume first | 100Qp | 100q | Included in price |

Check both substitutions for the intended interpretation. Keep factor growth at 100p and 100q percent in all three views. When both factors move in opposite directions the interaction is negative. Reconcile the signed values before rounding.

## 2. Establish aggregation grounds

### LLD-SBX-A01-001900#R02

Resolve the component coverage, valuation at common prices, applicable weights and definition of each link. For a common additive reference require complete disjoint compatible amounts, a qualified [aggregate construction](../02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r03) where applicable and a positive corresponding base. Only then derive [additive contribution points](69-LLD-SBX-A01-001870-Growth-contributions.md#lld-sbx-a01-001870r03). Check the [signed gap](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r03) against an independently supplied aggregate on that same basis.

A linked series can establish an overall relative without component levels additive at one reference. For example, a comparison with fixed base weights 9 and 1 applied to factors 1 and 2 gives 1.1. Swapping the weights gives 1.9 for the same factors. Without a supported weighting rule retain the individual movements and hold a proposed total.

## 3. Admit a conditional approximation

### LLD-SBX-A01-001900#R03

**BOUNDED_OPEN.** Where an estimate is requested, record why the proxy is economically related, which coverage, quality, timing, basket, valuation or weight differences remain, the approving basis, extent of allowed use and evidence for bounds. Carry the estimate label and assumptions into every dependent level, effect and quotation. A convenient series with no justified relationship cannot supply this role.

For a fixed nonnegative nominal relative V and an admitted positive price range [L,H], divide V by H for the lower volume relative and by L for the upper. This follows by multiplication by the positive denominators. For V positive keep the inclusion of the corresponding endpoints. V = 0 gives zero throughout a nonempty positive range. Convert the supported relatives to growth under the applicable conditions. With uncertain or linked inputs evaluate the joint feasible pairs. Reuse the same P in p, q and pq. Separate extreme contributions can require inconsistent prices.

## 4. Review the price history

### LLD-SBX-A01-001900#R04

Distinguish a documented common positive rescaling from changed terms. Multiplying both price readings by the same positive constant preserves their ratio. Changing the basket, base weights, linked construction, seasonal adjustment, valuation or applicable issue reopens the [affected calculations and explanations](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02). Retain the earlier evidence boundary. Bound admitted paths, assignments, arithmetic and revision traversal. Report interrupted or insufficient coverage with its remaining scope.

### LLD-SBX-A01-001900#V01

At V = 1.12 and P = 1.05, p = 1/20 and q = 1/15. Initial contributions are 5, 6⅔ and ⅓ points. Price first gives 5 and 7. Volume first gives 6⅔ for volume and 5⅓ for price. Each assignment recovers 12.

### LLD-SBX-A01-001900#V02

Holding 1.12 fixed with P from 1.04 through 1.06 gives growth from 300/53 to 100/13 percent. Rescaling 100 and 105 to 200 and 210 preserves the central ratio. Applying a different basket with a reading of 105 can still withdraw the authority for the original comparison.
