# LLD-SBX-A01-002180 · Scale, continuity and persistence of a shock

**A jump at the last observation can be a new reporting boundary or a change in activity.** This proposed [scale and break decision](../../../02-What/01-Stratbox/01-Statistical-objects/41-Scale-breaks-and-exceptional-events.md#1-which-variation-should-be-stable) addresses [what the observations can distinguish](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/27-Handling-breaks-and-exceptional-events.md) before a statistical intervention is selected.

[Direct dependencies](106-Seasonal-break-dependencies.md#lld-sbx-a01-002180) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R03](#lld-sbx-a01-002180r03). Establishes distinguishable event profiles and the alternatives that remain open.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-002180r02). Resolves measurement continuity across the affected economic boundary.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-002180r04). Traces the interpretation of changed behavior through dependent readings.

## Contents

1. Check the transformation domain.
2. Establish economic continuity.
3. Distinguish event persistence.
4. Retain the admissible alternatives.

## 1. Select the comparison scale

### LLD-SBX-A01-002180#I01

**FIXED.** The seasonal analysis owner must establish a comparable history and an admissible scale independently of the sign or smoothness of the resulting movement. Each retained alternative has its own estimation and interpretation terms.

### LLD-SBX-A01-002180#R01

Resolve the actual levels, original zero and negative states, economic unit, measurement basis, preadjustment terms and stages, uncertainty and applicable control findings. Compare the size and stability of absolute and relative variation across supported level ranges. With a fixed addition of 10 the corresponding percentages at levels 100 and 200 are 10 and 5. A fixed multiplier of 1.1 at those levels gives absolute additions of 10 and 20. Require evidence where the alternatives imply different predictions.

For logarithms require strict positivity of every value to which the transformation applies, including any preceding corrections and required imputed or auxiliary values. A positive printed amount alone cannot justify an unconditional positivity claim on an interval including zero. For division require the specified nonzero or positive factor. Retain original zeros and signed amounts when a candidate fails. An independently qualified additive profile may still apply. Adding a constant changes relative variation and creates a different transformation requiring justification, an inverse rule and eligible scope.

## 2. Establish measurement continuity

### LLD-SBX-A01-002180#R02

At every suspected break compare territory, economic coverage, valuation, classifications, source selection, collection, frequency and treatment on the two sides. Locate the effective date independently of when it was announced. Inspect the [dated correspondence](../02-Source-methods/03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r04) for actual boundary changes. Require a supported overlap, restatement or authorized bridge for exactly the periods, quantities and uses in question. Record what the bridge preserves and what it cannot recover.

When comparability fails keep the histories distinct and mark the separating boundary. A numerical shift or a good fit cannot create the missing earlier population. If an aggregate has an evidenced bridge but a component lacks one, qualify each separately. A usable break decision supplies the boundary for a new span assessment. It confers no approval of the remaining fit.

## 3. Establish rival explanations

### LLD-SBX-A01-002180#R03

For comparable activity and a possible start t define the candidate effect at integer distance k periods after t, with zero before the event. For a point event assign amplitude u only at k = 0. For a permanent shift retain u at every k ≥ 0. For a specified temporary event use u times d raised to k with 0 < d < 1 and a stated unit of decay. A changed seasonal pattern requires its own repeating support and definition. Apply these descriptions on the chosen estimation scale.

At the final point the first three columns can be identical. Their separate persistence cannot be inferred there from the amplitude alone. Establish the next observation or independent event evidence that could distinguish them. Consider no exceptional effect where credible. Keep genuine measurement changes distinct from statistical interventions.

### LLD-SBX-A01-002180#R04

**BOUNDED_OPEN.** Retain one justified transformation and treatment or an explicit set of still viable alternatives. For a new observation compare predictions on the same measurement and information convention. Reassess the consequences for history, endpoint movements and historical quotations. Bound alternatives, event span, exact arithmetic or numerical tolerances and support review. An incomplete investigation cannot establish persistence.

## 4. Distinguish rival continuations

### LLD-SBX-A01-002180#V01

At a stable baseline of 100 the final reading 130 permits a point addition of 30, a permanent addition of 30 and temporary decay by one half. With the same future baseline their next predictions are 100, 130 and 115. A new measured perimeter prevents using any of those predictions as a same-scope check without a bridge.

### LLD-SBX-A01-002180#V02

The levels 0, 10 and 20 fail strict positivity. Shifting by ten gives positive levels 10, 20 and 30 but changes growth from 10 to 20 from 100% to 50%. The shifted result cannot be reported as original growth.
