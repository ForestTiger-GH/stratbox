# Where do methods, estimates and executions separate?

**Keep an accepted statement, the calculation that used it and evidence of the work actually performed independently identifiable. Changing one can require review of the others.**

Proposed physical architecture, edition 1. Apply the [composition rules](01-Repository-composition.md). Unless stated otherwise, module paths below start at `stratbox/src/stratbox/`. A physical assignment identifies who realizes an operation. The linked port and its bindings govern use.

## Contents

1. Package boundary and material.
2. Modules and decision rights.
3. Isolation, recovery and change.

## 1. Package boundary and material

**FIXED.** The authoritative text collection stays at `methodology/` under the package root. The [authoring contract](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/15-Authoring-a-methodology-statement.md) and [identity rules](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/16-Statement-identity-and-revision.md) define the expansion. Under the applicable subject and topic use one `YYYY-MM-NNNNNN-Subject.txt` per accepted statement. Preserve `01-Core/01-Periods/2026-12-000002-Quarterly-and-annual-loan-disbursements.txt` and `03-Domains/01-Offices/2026-12-000001-Sberbank-share-of-mobile-offices.txt` relative to the collection. `methodology.ids` there is a derived completeness check. Preserve one accepted text per identity, edition and applicable scope. Record decisions and supersession in the separate authorized history. Rebuild the list only after testing duplicates and omissions against that history.

The current source inclusion rules for text and explicit package-data declarations alone cannot establish that an independent reader gets the complete collection and identifier list. Declare both as required for methods that use them. Compare released and effective membership. Do not write amendments into an installed library. A new accepted collection originates at the authoritative source and receives a new material designation.

`contracts/method.json` defines the qualified link to the applied statement. `contracts/plan.json` defines intended roles, permissible changes, costs and observable effects. `contracts/evaluation.json` distinguishes selected sample, independent challenge, returned diagnostics and permitted use. `resources/operations.json` holds the declarative catalogue consumed by discovery. Each admitted entry names the contract, inputs, outputs, required material and action owner. An absent optional solver limits its own offer. No plugin scan runs on a closed calculation.

`methods/` consumes typed positions and the selected history interface. `analysis/` consumes fixed positions and method evidence. `models/` asks for a scoped numerical result and independently checks meaning. `planning/` can inspect descriptions and costs without executing a domain. `execution/` consumes a sealed plan with injected operations, clock, capacity and effect points. `assessment/` reads retained histories and can commission a separate evaluation through a supplied interface. Neither evaluation can grant itself independent evidence.

## 2. Modules and decision rights

### Methodology register

[Logical element ARC-SBX-A01-000100](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100)

#### ARC-SBX-A01-000100#M01

**Propose and decide.** `methods/admission.py` and `methods/collection.py`

Decide identity, conflicts and applicability against the prior edition. Assemble admitted texts and the derived list as one checked selection before use.

[Contract ARC-SBX-A01-000100#P01](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000370#I01](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/17-LLD-SBX-A01-000370-Methodology-meaning.md#lld-sbx-a01-000370i01) · [LLD-SBX-A01-000380#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/19-LLD-SBX-A01-000380-Methodology-edition.md#lld-sbx-a01-000380r04) · [LLD-SBX-A01-000390#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/01-LLD-SBX-A01-000390-Treatment-evidence.md#lld-sbx-a01-000390r01) · [LLD-SBX-A01-002070#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/41-LLD-SBX-A01-002070-Candidate-method.md#lld-sbx-a01-002070r04) · [LLD-SBX-A01-002080#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/43-LLD-SBX-A01-002080-Method-decision.md#lld-sbx-a01-002080r02)

#### ARC-SBX-A01-000100#M02

**Explain a position.** `methods/explanation.py`

Bind the exact statement, basis and exceptions to the calculated or displayed position. Qualify or withhold the explanation in the reader's context.

[Contract ARC-SBX-A01-000100#P02](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000390#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/01-LLD-SBX-A01-000390-Treatment-evidence.md#lld-sbx-a01-000390r03) · [LLD-SBX-A01-000400#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/03-LLD-SBX-A01-000400-Explanation-bindings.md#lld-sbx-a01-000400r02) · [LLD-SBX-A01-000410#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/05-LLD-SBX-A01-000410-Explanation-replies.md#lld-sbx-a01-000410r02) · [LLD-SBX-A01-000420#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/07-LLD-SBX-A01-000420-Workbook-methodology.md#lld-sbx-a01-000420r02) · [LLD-SBX-A01-001500#R01](../../../05-LLD/01-Stratbox/02-Source-methods/157-LLD-SBX-A01-001500-Monthly-population.md#lld-sbx-a01-001500r01) · [LLD-SBX-A01-002050#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/37-LLD-SBX-A01-002050-Indicator-transfer.md#lld-sbx-a01-002050r01) · [LLD-SBX-A01-002060#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/39-LLD-SBX-A01-002060-Indicator-renewal.md#lld-sbx-a01-002060r01)

#### ARC-SBX-A01-000100#M03

**Correct a method note.** `methods/correction.py`

Find issued claims using a superseded qualification. Preserve their original wording and request the scoped correction from the release owner.

[Contract ARC-SBX-A01-000100#P03](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000430#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/09-LLD-SBX-A01-000430-Delivered-explanation-corrections.md#lld-sbx-a01-000430r03) · [LLD-SBX-A01-002110#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/49-LLD-SBX-A01-002110-Interpretation-repair.md#lld-sbx-a01-002110r01)

### Comparison evaluator

[Logical element ARC-SBX-A01-000110](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110)

#### ARC-SBX-A01-000110#M01

**Choose a comparison.** `analysis/comparisons.py`

Choose an interval, growth, rolling, rate or index operation under explicit operand and missing-value terms. Retain the original basis until display.

[Contract ARC-SBX-A01-000110#P01](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000470#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/11-LLD-SBX-A01-000470-Quoting-a-release.md#lld-sbx-a01-000470r02) · [LLD-SBX-A01-000560#R02](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r02) · [LLD-SBX-A01-000660#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/49-LLD-SBX-A01-000660-Base-comparison.md#lld-sbx-a01-000660r03) · [LLD-SBX-A01-000790#R03](../../../05-LLD/01-Stratbox/02-Source-methods/15-LLD-SBX-A01-000790-Retail-comparison.md#lld-sbx-a01-000790r03) · [LLD-SBX-A01-001490#R02](../../../05-LLD/01-Stratbox/02-Source-methods/155-LLD-SBX-A01-001490-Resident-ratios.md#lld-sbx-a01-001490r02) · [LLD-SBX-A01-001500#R03](../../../05-LLD/01-Stratbox/02-Source-methods/157-LLD-SBX-A01-001500-Monthly-population.md#lld-sbx-a01-001500r03) · [LLD-SBX-A01-001540#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02) · [LLD-SBX-A01-001550#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r02) · [LLD-SBX-A01-001560#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) · [LLD-SBX-A01-001570#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r03) · [LLD-SBX-A01-001580#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r03) · [LLD-SBX-A01-001590#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r03) · [LLD-SBX-A01-001600#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/15-LLD-SBX-A01-001600-Monthly-growth-revisions.md#lld-sbx-a01-001600r02) · [LLD-SBX-A01-001610#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r03) · [LLD-SBX-A01-001620#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/19-LLD-SBX-A01-001620-Window-differences.md#lld-sbx-a01-001620r03) · [LLD-SBX-A01-001630#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02) · [LLD-SBX-A01-001640#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) · [LLD-SBX-A01-001650#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r04) · [LLD-SBX-A01-001660#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/27-LLD-SBX-A01-001660-Compound-precision.md#lld-sbx-a01-001660r03) · [LLD-SBX-A01-001670#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r04) · [LLD-SBX-A01-001680#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r04) · [LLD-SBX-A01-001690#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/33-LLD-SBX-A01-001690-Method-choice.md#lld-sbx-a01-001690r02) · [LLD-SBX-A01-001700#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/35-LLD-SBX-A01-001700-Named-composition.md#lld-sbx-a01-001700r02) · [LLD-SBX-A01-001720#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/39-LLD-SBX-A01-001720-Panel-anchors.md#lld-sbx-a01-001720r03) · [LLD-SBX-A01-001730#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/41-LLD-SBX-A01-001730-Panel-support.md#lld-sbx-a01-001730r02) · [LLD-SBX-A01-001760#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/47-LLD-SBX-A01-001760-Panel-example.md#lld-sbx-a01-001760r02) · [LLD-SBX-A01-001870#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/69-LLD-SBX-A01-001870-Growth-contributions.md#lld-sbx-a01-001870r02) · [LLD-SBX-A01-001890#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/73-LLD-SBX-A01-001890-Price-basis.md#lld-sbx-a01-001890r02) · [LLD-SBX-A01-001950#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/85-LLD-SBX-A01-001950-Peer-reference.md#lld-sbx-a01-001950r04) · [LLD-SBX-A01-001960#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/87-LLD-SBX-A01-001960-Historical-run.md#lld-sbx-a01-001960r01) · [LLD-SBX-A01-001990#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/25-LLD-SBX-A01-001990-Indicator-definition.md#lld-sbx-a01-001990r01) · [LLD-SBX-A01-002000#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/27-LLD-SBX-A01-002000-Regional-lead.md#lld-sbx-a01-002000r03) · [LLD-SBX-A01-002010#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/29-LLD-SBX-A01-002010-Expression-form.md#lld-sbx-a01-002010r01) · [LLD-SBX-A01-002040#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/35-LLD-SBX-A01-002040-Expression-evaluation.md#lld-sbx-a01-002040r01) · [LLD-SBX-A01-002130#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/95-LLD-SBX-A01-002130-Seasonal-transition.md#lld-sbx-a01-002130r02) · [LLD-SBX-A01-002140#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/97-LLD-SBX-A01-002140-Seasonal-roster.md#lld-sbx-a01-002140r02) · [LLD-SBX-A01-002310#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/29-LLD-SBX-A01-002310-Revision-clocks.md#lld-sbx-a01-002310r03) · [LLD-SBX-A01-002340#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/35-LLD-SBX-A01-002340-Refit-policy.md#lld-sbx-a01-002340r03) · [LLD-SBX-A01-002440#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/129-LLD-SBX-A01-002440-Paired-closes.md#lld-sbx-a01-002440r03) · [LLD-SBX-A01-002450#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r02)

#### ARC-SBX-A01-000110#M02

**Build a panel.** `analysis/panels.py`

Freeze required membership, exposures and history before selecting rows. Preserve excluded positions and unfilled contributions.

[Contract ARC-SBX-A01-000110#P02](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p02)

**Detailed decisions (derived).** [LLD-SBX-A01-001700#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/35-LLD-SBX-A01-001700-Named-composition.md#lld-sbx-a01-001700r04) · [LLD-SBX-A01-001710#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/37-LLD-SBX-A01-001710-Panel-roster.md#lld-sbx-a01-001710r03) · [LLD-SBX-A01-001720#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/39-LLD-SBX-A01-001720-Panel-anchors.md#lld-sbx-a01-001720r02) · [LLD-SBX-A01-001730#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/41-LLD-SBX-A01-001730-Panel-support.md#lld-sbx-a01-001730r03) · [LLD-SBX-A01-001740#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/43-LLD-SBX-A01-001740-Panel-controls.md#lld-sbx-a01-001740r03) · [LLD-SBX-A01-001750#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/45-LLD-SBX-A01-001750-Panel-outcomes.md#lld-sbx-a01-001750r02) · [LLD-SBX-A01-001760#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/47-LLD-SBX-A01-001760-Panel-example.md#lld-sbx-a01-001760r03) · [LLD-SBX-A01-001770#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/49-LLD-SBX-A01-001770-Panel-traversal.md#lld-sbx-a01-001770r02) · [LLD-SBX-A01-001780#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/51-LLD-SBX-A01-001780-Panel-reassessment.md#lld-sbx-a01-001780r02)

#### ARC-SBX-A01-000110#M03

**Explain contributions.** `analysis/contributions.py`

Reconcile levels, weights, shares and the chosen decomposition. Return the unexplained residual independently of rounding.

[Contract ARC-SBX-A01-000110#P03](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000790#R04](../../../05-LLD/01-Stratbox/02-Source-methods/15-LLD-SBX-A01-000790-Retail-comparison.md#lld-sbx-a01-000790r04) · [LLD-SBX-A01-001490#R02](../../../05-LLD/01-Stratbox/02-Source-methods/155-LLD-SBX-A01-001490-Resident-ratios.md#lld-sbx-a01-001490r02) · [LLD-SBX-A01-001700#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/35-LLD-SBX-A01-001700-Named-composition.md#lld-sbx-a01-001700r02) · [LLD-SBX-A01-001790#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/53-LLD-SBX-A01-001790-Part-and-whole.md#lld-sbx-a01-001790r03) · [LLD-SBX-A01-001800#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/55-LLD-SBX-A01-001800-Per-unit-change.md#lld-sbx-a01-001800r03) · [LLD-SBX-A01-001810#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) · [LLD-SBX-A01-001820#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r02) · [LLD-SBX-A01-001830#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r03) · [LLD-SBX-A01-001840#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r03) · [LLD-SBX-A01-001850#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r03) · [LLD-SBX-A01-001860#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/67-LLD-SBX-A01-001860-Residual-feasibility.md#lld-sbx-a01-001860r03) · [LLD-SBX-A01-001870#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/69-LLD-SBX-A01-001870-Growth-contributions.md#lld-sbx-a01-001870r03) · [LLD-SBX-A01-001880#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/71-LLD-SBX-A01-001880-Contribution-selection.md#lld-sbx-a01-001880r03) · [LLD-SBX-A01-001890#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/73-LLD-SBX-A01-001890-Price-basis.md#lld-sbx-a01-001890r03) · [LLD-SBX-A01-001900#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/75-LLD-SBX-A01-001900-Price-interaction.md#lld-sbx-a01-001900r01) · [LLD-SBX-A01-001910#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r02) · [LLD-SBX-A01-001920#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r03) · [LLD-SBX-A01-001930#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r03) · [LLD-SBX-A01-001970#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/89-LLD-SBX-A01-001970-Issue-substitutions.md#lld-sbx-a01-001970r02) · [LLD-SBX-A01-002030#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/33-LLD-SBX-A01-002030-Expression-roles.md#lld-sbx-a01-002030r02) · [LLD-SBX-A01-002090#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/45-LLD-SBX-A01-002090-Statement-support.md#lld-sbx-a01-002090r03) · [LLD-SBX-A01-002100#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/47-LLD-SBX-A01-002100-Correction-disclosure.md#lld-sbx-a01-002100r02) · [LLD-SBX-A01-002220#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/113-LLD-SBX-A01-002220-Adjusted-aggregate.md#lld-sbx-a01-002220r03) · [LLD-SBX-A01-002400#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/121-LLD-SBX-A01-002400-Counterpart-roles.md#lld-sbx-a01-002400r02) · [LLD-SBX-A01-002420#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/125-LLD-SBX-A01-002420-Shared-inputs.md#lld-sbx-a01-002420r02) · [LLD-SBX-A01-002430#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/127-LLD-SBX-A01-002430-Eligible-remainder.md#lld-sbx-a01-002430r02)

#### ARC-SBX-A01-000110#M04

**Place in context.** `analysis/context.py`

Preserve peers, ties, origins and reference calculation when ranking or attributing a revision. Mark changes in the comparison itself.

[Contract ARC-SBX-A01-000110#P04](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p04)

**Detailed decisions (derived).** [LLD-SBX-A01-001600#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/15-LLD-SBX-A01-001600-Monthly-growth-revisions.md#lld-sbx-a01-001600r04) · [LLD-SBX-A01-001760#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/47-LLD-SBX-A01-001760-Panel-example.md#lld-sbx-a01-001760r04) · [LLD-SBX-A01-001780#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/51-LLD-SBX-A01-001780-Panel-reassessment.md#lld-sbx-a01-001780r03) · [LLD-SBX-A01-001880#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/71-LLD-SBX-A01-001880-Contribution-selection.md#lld-sbx-a01-001880r02) · [LLD-SBX-A01-001940#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/83-LLD-SBX-A01-001940-Peer-rank.md#lld-sbx-a01-001940r02) · [LLD-SBX-A01-001950#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/85-LLD-SBX-A01-001950-Peer-reference.md#lld-sbx-a01-001950r03) · [LLD-SBX-A01-001960#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/87-LLD-SBX-A01-001960-Historical-run.md#lld-sbx-a01-001960r03) · [LLD-SBX-A01-001970#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/89-LLD-SBX-A01-001970-Issue-substitutions.md#lld-sbx-a01-001970r03) · [LLD-SBX-A01-001980#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/91-LLD-SBX-A01-001980-Explanation-support.md#lld-sbx-a01-001980r02) · [LLD-SBX-A01-002320#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/31-LLD-SBX-A01-002320-Revision-distribution.md#lld-sbx-a01-002320r03) · [LLD-SBX-A01-002330#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/33-LLD-SBX-A01-002330-Revision-evidence.md#lld-sbx-a01-002330r03) · [LLD-SBX-A01-002410#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/123-LLD-SBX-A01-002410-Connection-scope.md#lld-sbx-a01-002410r02)

### Indicator and interpretation owner

[Logical element ARC-SBX-A01-000120](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120)

#### ARC-SBX-A01-000120#M01

**Bind an expression.** `analysis/expressions.py`

Bind inputs and unit constraints before evaluating a bounded expression. Refuse cycles, unsupported functions and indeterminate termination.

[Contract ARC-SBX-A01-000120#P01](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p01)

**Detailed decisions (derived).** [LLD-SBX-A01-001990#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/25-LLD-SBX-A01-001990-Indicator-definition.md#lld-sbx-a01-001990r02) · [LLD-SBX-A01-002000#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/27-LLD-SBX-A01-002000-Regional-lead.md#lld-sbx-a01-002000r04) · [LLD-SBX-A01-002010#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/29-LLD-SBX-A01-002010-Expression-form.md#lld-sbx-a01-002010r02) · [LLD-SBX-A01-002020#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/31-LLD-SBX-A01-002020-Reference-order.md#lld-sbx-a01-002020r02) · [LLD-SBX-A01-002030#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/33-LLD-SBX-A01-002030-Expression-roles.md#lld-sbx-a01-002030r03) · [LLD-SBX-A01-002040#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/35-LLD-SBX-A01-002040-Expression-evaluation.md#lld-sbx-a01-002040r04) · [LLD-SBX-A01-002050#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/37-LLD-SBX-A01-002050-Indicator-transfer.md#lld-sbx-a01-002050r02) · [LLD-SBX-A01-002060#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/39-LLD-SBX-A01-002060-Indicator-renewal.md#lld-sbx-a01-002060r02) · [LLD-SBX-A01-002070#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/41-LLD-SBX-A01-002070-Candidate-method.md#lld-sbx-a01-002070r02) · [LLD-SBX-A01-002400#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/121-LLD-SBX-A01-002400-Counterpart-roles.md#lld-sbx-a01-002400r01) · [LLD-SBX-A01-002420#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/125-LLD-SBX-A01-002420-Shared-inputs.md#lld-sbx-a01-002420r01)

#### ARC-SBX-A01-000120#M02

**Reopen an indicator.** `analysis/indicators.py`

Resolve the retained definition, grants and actual inputs. Separate a historical selection from a new calculation under changed evidence.

[Contract ARC-SBX-A01-000120#P02](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p02)

**Detailed decisions (derived).** [LLD-SBX-A01-001990#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/25-LLD-SBX-A01-001990-Indicator-definition.md#lld-sbx-a01-001990r04) · [LLD-SBX-A01-002050#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/37-LLD-SBX-A01-002050-Indicator-transfer.md#lld-sbx-a01-002050r03) · [LLD-SBX-A01-002060#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/39-LLD-SBX-A01-002060-Indicator-renewal.md#lld-sbx-a01-002060r04)

#### ARC-SBX-A01-000120#M03

**Correct an interpretation.** `analysis/interpretations.py`

Trace each issued component claim to its premises. Qualify the correction and affected uses even where the aggregate is unchanged.

[Contract ARC-SBX-A01-000120#P03](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000370#R01](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/17-LLD-SBX-A01-000370-Methodology-meaning.md#lld-sbx-a01-000370r01) · [LLD-SBX-A01-000470#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/11-LLD-SBX-A01-000470-Quoting-a-release.md#lld-sbx-a01-000470r03) · [LLD-SBX-A01-002090#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/45-LLD-SBX-A01-002090-Statement-support.md#lld-sbx-a01-002090r02) · [LLD-SBX-A01-002100#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/47-LLD-SBX-A01-002100-Correction-disclosure.md#lld-sbx-a01-002100r03) · [LLD-SBX-A01-002110#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/49-LLD-SBX-A01-002110-Interpretation-repair.md#lld-sbx-a01-002110r02) · [LLD-SBX-A01-002360#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/39-LLD-SBX-A01-002360-Adjusted-issue.md#lld-sbx-a01-002360r02)

### Seasonal analysis

[Logical element ARC-SBX-A01-000130](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130)

#### ARC-SBX-A01-000130#M01

**Specify a run.** `models/seasonal/design.py`

Fix target, calendar, eligible history, breaks and aggregation route. Preserve the alternatives relevant to the interpretation.

[Contract ARC-SBX-A01-000130#P01](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p01)

**Detailed decisions (derived).** [LLD-SBX-A01-002120#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/93-LLD-SBX-A01-002120-Adjustment-target.md#lld-sbx-a01-002120r02) · [LLD-SBX-A01-002130#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/95-LLD-SBX-A01-002130-Seasonal-transition.md#lld-sbx-a01-002130r03) · [LLD-SBX-A01-002140#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/97-LLD-SBX-A01-002140-Seasonal-roster.md#lld-sbx-a01-002140r03) · [LLD-SBX-A01-002150#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/99-LLD-SBX-A01-002150-Seasonal-span.md#lld-sbx-a01-002150r02) · [LLD-SBX-A01-002160#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/101-LLD-SBX-A01-002160-Operating-calendar.md#lld-sbx-a01-002160r04) · [LLD-SBX-A01-002170#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/103-LLD-SBX-A01-002170-Calendar-identification.md#lld-sbx-a01-002170r02) · [LLD-SBX-A01-002180#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/105-LLD-SBX-A01-002180-Seasonal-break.md#lld-sbx-a01-002180r03) · [LLD-SBX-A01-002190#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/107-LLD-SBX-A01-002190-Event-treatment.md#lld-sbx-a01-002190r02) · [LLD-SBX-A01-002200#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/109-LLD-SBX-A01-002200-Decomposition-choice.md#lld-sbx-a01-002200r04) · [LLD-SBX-A01-002210#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/111-LLD-SBX-A01-002210-Component-identity.md#lld-sbx-a01-002210r02) · [LLD-SBX-A01-002220#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/113-LLD-SBX-A01-002220-Adjusted-aggregate.md#lld-sbx-a01-002220r02) · [LLD-SBX-A01-002230#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/115-LLD-SBX-A01-002230-Adjusted-frequency.md#lld-sbx-a01-002230r02) · [LLD-SBX-A01-002240#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/117-LLD-SBX-A01-002240-Seasonal-benchmark.md#lld-sbx-a01-002240r03) · [LLD-SBX-A01-002250#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/17-LLD-SBX-A01-002250-Seasonal-order.md#lld-sbx-a01-002250r01) · [LLD-SBX-A01-002270#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/21-LLD-SBX-A01-002270-Adjustment-association.md#lld-sbx-a01-002270r01) · [LLD-SBX-A01-002280#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/23-LLD-SBX-A01-002280-Adjustment-validation.md#lld-sbx-a01-002280r01) · [LLD-SBX-A01-002290#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/25-LLD-SBX-A01-002290-Seasonal-diagnostics.md#lld-sbx-a01-002290r01) · [LLD-SBX-A01-002300#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/27-LLD-SBX-A01-002300-Seasonal-verdict.md#lld-sbx-a01-002300r01)

#### ARC-SBX-A01-000130#M02

**Qualify an estimate.** `models/seasonal/estimate.py`

Commission the eligible method inside its limit. Check diagnostics and observed coverage before admitting an adjusted reading.

[Contract ARC-SBX-A01-000130#P02](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p02)

**Detailed decisions (derived).** [LLD-SBX-A01-002250#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/17-LLD-SBX-A01-002250-Seasonal-order.md#lld-sbx-a01-002250r01) · [LLD-SBX-A01-002260#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/19-LLD-SBX-A01-002260-Seasonal-attempt.md#lld-sbx-a01-002260r03) · [LLD-SBX-A01-002270#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/21-LLD-SBX-A01-002270-Adjustment-association.md#lld-sbx-a01-002270r03) · [LLD-SBX-A01-002280#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/23-LLD-SBX-A01-002280-Adjustment-validation.md#lld-sbx-a01-002280r03) · [LLD-SBX-A01-002290#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/25-LLD-SBX-A01-002290-Seasonal-diagnostics.md#lld-sbx-a01-002290r03) · [LLD-SBX-A01-002300#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/27-LLD-SBX-A01-002300-Seasonal-verdict.md#lld-sbx-a01-002300r03) · [LLD-SBX-A01-002310#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/29-LLD-SBX-A01-002310-Revision-clocks.md#lld-sbx-a01-002310r01) · [LLD-SBX-A01-002350#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/37-LLD-SBX-A01-002350-Estimate-reuse.md#lld-sbx-a01-002350r01) · [LLD-SBX-A01-002360#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/39-LLD-SBX-A01-002360-Adjusted-issue.md#lld-sbx-a01-002360r01) · [LLD-SBX-A01-002490#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/139-LLD-SBX-A01-002490-Association-request.md#lld-sbx-a01-002490r02)

#### ARC-SBX-A01-000130#M03

**Compare vintages.** `models/seasonal/vintages.py`

Compare origins and separate revisions from refits or changed methods. Limit the replacement claim to the comparable extent.

[Contract ARC-SBX-A01-000130#P03](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p03)

**Detailed decisions (derived).** [LLD-SBX-A01-002310#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/29-LLD-SBX-A01-002310-Revision-clocks.md#lld-sbx-a01-002310r04) · [LLD-SBX-A01-002320#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/31-LLD-SBX-A01-002320-Revision-distribution.md#lld-sbx-a01-002320r02) · [LLD-SBX-A01-002330#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/33-LLD-SBX-A01-002330-Revision-evidence.md#lld-sbx-a01-002330r03) · [LLD-SBX-A01-002340#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/35-LLD-SBX-A01-002340-Refit-policy.md#lld-sbx-a01-002340r01) · [LLD-SBX-A01-002350#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/37-LLD-SBX-A01-002350-Estimate-reuse.md#lld-sbx-a01-002350r04) · [LLD-SBX-A01-002360#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/39-LLD-SBX-A01-002360-Adjusted-issue.md#lld-sbx-a01-002360r01) · [LLD-SBX-A01-002370#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/41-LLD-SBX-A01-002370-Adjusted-evidence.md#lld-sbx-a01-002370r04) · [LLD-SBX-A01-002380#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/43-LLD-SBX-A01-002380-Adjusted-correction.md#lld-sbx-a01-002380r01) · [LLD-SBX-A01-002490#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/139-LLD-SBX-A01-002490-Association-request.md#lld-sbx-a01-002490r02) · [LLD-SBX-A01-002540#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/149-LLD-SBX-A01-002540-Partial-association.md#lld-sbx-a01-002540r03)

### Association search

[Logical element ARC-SBX-A01-000140](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140)

#### ARC-SBX-A01-000140#M01

**Bind pairs.** `models/association/pairs.py`

Admit matched pairs at their actual information dates with the prescribed lag, transformation and exclusions. Recover joint closes, prior bases and support lost to each requested filter. Return the positions in both the intended and the used sample.

[Contract ARC-SBX-A01-000140#P01](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000670#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/51-LLD-SBX-A01-000670-Paired-marks.md#lld-sbx-a01-000670r01) · [LLD-SBX-A01-002440#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/129-LLD-SBX-A01-002440-Paired-closes.md#lld-sbx-a01-002440r02) · [LLD-SBX-A01-002450#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r04) · [LLD-SBX-A01-002460#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/133-LLD-SBX-A01-002460-Paired-support.md#lld-sbx-a01-002460r03) · [LLD-SBX-A01-002470#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/135-LLD-SBX-A01-002470-Effective-lead.md#lld-sbx-a01-002470r03) · [LLD-SBX-A01-002480#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/137-LLD-SBX-A01-002480-Filter-boundary.md#lld-sbx-a01-002480r02) · [LLD-SBX-A01-002490#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/139-LLD-SBX-A01-002490-Association-request.md#lld-sbx-a01-002490r02) · [LLD-SBX-A01-002500#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/141-LLD-SBX-A01-002500-Linear-association.md#lld-sbx-a01-002500r01) · [LLD-SBX-A01-002510#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/143-LLD-SBX-A01-002510-Rank-association.md#lld-sbx-a01-002510r01) · [LLD-SBX-A01-002530#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/147-LLD-SBX-A01-002530-Common-movements.md#lld-sbx-a01-002530r01) · [LLD-SBX-A01-002540#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/149-LLD-SBX-A01-002540-Partial-association.md#lld-sbx-a01-002540r01) · [LLD-SBX-A01-002550#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/151-LLD-SBX-A01-002550-Association-windows.md#lld-sbx-a01-002550r02) · [LLD-SBX-A01-002570#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/47-LLD-SBX-A01-002570-Search-positions.md#lld-sbx-a01-002570r02) · [LLD-SBX-A01-002580#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/49-LLD-SBX-A01-002580-Association-order.md#lld-sbx-a01-002580r01) · [LLD-SBX-A01-002610#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/55-LLD-SBX-A01-002610-Block-support.md#lld-sbx-a01-002610r01) · [LLD-SBX-A01-002650#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/63-LLD-SBX-A01-002650-Confirmation-subject.md#lld-sbx-a01-002650r02) · [LLD-SBX-A01-002660#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/65-LLD-SBX-A01-002660-Reserved-observations.md#lld-sbx-a01-002660r01) · [LLD-SBX-A01-002670#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/67-LLD-SBX-A01-002670-Balanced-confirmation.md#lld-sbx-a01-002670r01) · [LLD-SBX-A01-002680#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/69-LLD-SBX-A01-002680-Confirmation-result.md#lld-sbx-a01-002680r01)

#### ARC-SBX-A01-000140#M02

**Select and challenge.** `models/association/search.py`

Account for examined candidates and selection evidence under the budget. Reject an independence claim on reused evidence. Freeze the selected question and check prospective confirmation on its actual support. A simulated repetition of selection cannot consume a live reservation.

[Contract ARC-SBX-A01-000140#P02](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000670#R04](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/51-LLD-SBX-A01-000670-Paired-marks.md#lld-sbx-a01-000670r04) · [LLD-SBX-A01-002560#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/45-LLD-SBX-A01-002560-Search-family.md#lld-sbx-a01-002560r03) · [LLD-SBX-A01-002570#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/47-LLD-SBX-A01-002570-Search-positions.md#lld-sbx-a01-002570r03) · [LLD-SBX-A01-002580#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/49-LLD-SBX-A01-002580-Association-order.md#lld-sbx-a01-002580r03) · [LLD-SBX-A01-002590#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/51-LLD-SBX-A01-002590-Search-interruption.md#lld-sbx-a01-002590r02) · [LLD-SBX-A01-002600#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/53-LLD-SBX-A01-002600-Inference-purpose.md#lld-sbx-a01-002600r02) · [LLD-SBX-A01-002620#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/57-LLD-SBX-A01-002620-Reference-selection.md#lld-sbx-a01-002620r02) · [LLD-SBX-A01-002640#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/61-LLD-SBX-A01-002640-Repeated-decisions.md#lld-sbx-a01-002640r01) · [LLD-SBX-A01-002650#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/63-LLD-SBX-A01-002650-Confirmation-subject.md#lld-sbx-a01-002650r02) · [LLD-SBX-A01-002660#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/65-LLD-SBX-A01-002660-Reserved-observations.md#lld-sbx-a01-002660r02) · [LLD-SBX-A01-002670#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/67-LLD-SBX-A01-002670-Balanced-confirmation.md#lld-sbx-a01-002670r03) · [LLD-SBX-A01-002680#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/69-LLD-SBX-A01-002680-Confirmation-result.md#lld-sbx-a01-002680r03) · [LLD-SBX-A01-002730#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/79-LLD-SBX-A01-002730-Restored-rank.md#lld-sbx-a01-002730r03) · [LLD-SBX-A01-002740#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/81-LLD-SBX-A01-002740-Changed-competition.md#lld-sbx-a01-002740r03) · [LLD-SBX-A01-002750#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/83-LLD-SBX-A01-002750-Permitted-order.md#lld-sbx-a01-002750r02) · [LLD-SBX-A01-002760#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/85-LLD-SBX-A01-002760-Selected-context.md#lld-sbx-a01-002760r03) · [LLD-SBX-A01-002790#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/91-LLD-SBX-A01-002790-Statistical-wording.md#lld-sbx-a01-002790r02)

#### ARC-SBX-A01-000140#M03

**Release context.** `models/association/context.py`

Preserve the original ranking and feasible baseline. Limit the quotation when failures or selective evaluation alter the apparent lead. Reassess the wording and disclosure on an edited or detached view. Leave delivery and correction authority with the issue owner.

[Contract ARC-SBX-A01-000140#P03](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03)

**Detailed decisions (derived).** [LLD-SBX-A01-002690#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/71-LLD-SBX-A01-002690-Feasible-rival.md#lld-sbx-a01-002690r02) · [LLD-SBX-A01-002700#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/73-LLD-SBX-A01-002700-Origin-evidence.md#lld-sbx-a01-002700r03) · [LLD-SBX-A01-002710#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/75-LLD-SBX-A01-002710-Missed-decision.md#lld-sbx-a01-002710r02) · [LLD-SBX-A01-002720#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/77-LLD-SBX-A01-002720-Predictive-gain.md#lld-sbx-a01-002720r03) · [LLD-SBX-A01-002730#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/79-LLD-SBX-A01-002730-Restored-rank.md#lld-sbx-a01-002730r03) · [LLD-SBX-A01-002740#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/81-LLD-SBX-A01-002740-Changed-competition.md#lld-sbx-a01-002740r03) · [LLD-SBX-A01-002750#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/83-LLD-SBX-A01-002750-Permitted-order.md#lld-sbx-a01-002750r04) · [LLD-SBX-A01-002760#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/85-LLD-SBX-A01-002760-Selected-context.md#lld-sbx-a01-002760r03) · [LLD-SBX-A01-002770#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/87-LLD-SBX-A01-002770-Inspection-intent.md#lld-sbx-a01-002770r01) · [LLD-SBX-A01-002780#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/89-LLD-SBX-A01-002780-Equivalent-readings.md#lld-sbx-a01-002780r03) · [LLD-SBX-A01-002790#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/91-LLD-SBX-A01-002790-Statistical-wording.md#lld-sbx-a01-002790r03) · [LLD-SBX-A01-002800#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/93-LLD-SBX-A01-002800-Detached-association.md#lld-sbx-a01-002800r01) · [LLD-SBX-A01-002810#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/95-LLD-SBX-A01-002810-Comparison-correction.md#lld-sbx-a01-002810r02)

#### ARC-SBX-A01-000140#M04

**Measure association.** `models/association/coefficients.py`

Calculate Pearson and Spearman coefficients on the used pairs. Recompute ranks after exclusions. Consume eligible fit evidence for a partial correlation, identify a constant residual and preserve the original comparison alongside a sensitivity check. Return numerical support without certifying a search or issuing a prediction.

[Contract ARC-SBX-A01-000140#P04](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04)

**Detailed decisions (derived).** [LLD-SBX-A01-002420#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/125-LLD-SBX-A01-002420-Shared-inputs.md#lld-sbx-a01-002420r03) · [LLD-SBX-A01-002490#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/139-LLD-SBX-A01-002490-Association-request.md#lld-sbx-a01-002490r03) · [LLD-SBX-A01-002500#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/141-LLD-SBX-A01-002500-Linear-association.md#lld-sbx-a01-002500r02) · [LLD-SBX-A01-002510#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/143-LLD-SBX-A01-002510-Rank-association.md#lld-sbx-a01-002510r02) · [LLD-SBX-A01-002520#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/145-LLD-SBX-A01-002520-Correlation-precision.md#lld-sbx-a01-002520r02) · [LLD-SBX-A01-002530#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/147-LLD-SBX-A01-002530-Common-movements.md#lld-sbx-a01-002530r03) · [LLD-SBX-A01-002540#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/149-LLD-SBX-A01-002540-Partial-association.md#lld-sbx-a01-002540r03) · [LLD-SBX-A01-002550#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/151-LLD-SBX-A01-002550-Association-windows.md#lld-sbx-a01-002550r03) · [LLD-SBX-A01-002570#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/47-LLD-SBX-A01-002570-Search-positions.md#lld-sbx-a01-002570r02) · [LLD-SBX-A01-002580#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/49-LLD-SBX-A01-002580-Association-order.md#lld-sbx-a01-002580r02) · [LLD-SBX-A01-002590#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/51-LLD-SBX-A01-002590-Search-interruption.md#lld-sbx-a01-002590r02) · [LLD-SBX-A01-002600#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/53-LLD-SBX-A01-002600-Inference-purpose.md#lld-sbx-a01-002600r01) · [LLD-SBX-A01-002610#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/55-LLD-SBX-A01-002610-Block-support.md#lld-sbx-a01-002610r02) · [LLD-SBX-A01-002620#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/57-LLD-SBX-A01-002620-Reference-selection.md#lld-sbx-a01-002620r02) · [LLD-SBX-A01-002630#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/59-LLD-SBX-A01-002630-Tail-comparison.md#lld-sbx-a01-002630r01) · [LLD-SBX-A01-002650#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/63-LLD-SBX-A01-002650-Confirmation-subject.md#lld-sbx-a01-002650r01) · [LLD-SBX-A01-002670#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/67-LLD-SBX-A01-002670-Balanced-confirmation.md#lld-sbx-a01-002670r02) · [LLD-SBX-A01-002680#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/69-LLD-SBX-A01-002680-Confirmation-result.md#lld-sbx-a01-002680r02) · [LLD-SBX-A01-002730#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/79-LLD-SBX-A01-002730-Restored-rank.md#lld-sbx-a01-002730r02) · [LLD-SBX-A01-002760#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/85-LLD-SBX-A01-002760-Selected-context.md#lld-sbx-a01-002760r03) · [LLD-SBX-A01-002790#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/91-LLD-SBX-A01-002790-Statistical-wording.md#lld-sbx-a01-002790r02)

#### ARC-SBX-A01-000140#M05

**Establish a connection.** `models/association/relations.py`

Trace a quantity to its operands and back to the uses in scope. Check counterpart constraints, shared construction, overlap, expiry and permission. Preserve incomplete accounts and unknown dependence. A measured example may illustrate a link only through a separately qualified calculation.

[Contract ARC-SBX-A01-000140#P05](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p05)

**Detailed decisions (derived).** [LLD-SBX-A01-002390#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/119-LLD-SBX-A01-002390-Equivalent-quantities.md#lld-sbx-a01-002390r03) · [LLD-SBX-A01-002400#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/121-LLD-SBX-A01-002400-Counterpart-roles.md#lld-sbx-a01-002400r03) · [LLD-SBX-A01-002410#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/123-LLD-SBX-A01-002410-Connection-scope.md#lld-sbx-a01-002410r03) · [LLD-SBX-A01-002420#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/125-LLD-SBX-A01-002420-Shared-inputs.md#lld-sbx-a01-002420r03) · [LLD-SBX-A01-002430#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/127-LLD-SBX-A01-002430-Eligible-remainder.md#lld-sbx-a01-002430r02) · [LLD-SBX-A01-002560#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/45-LLD-SBX-A01-002560-Search-family.md#lld-sbx-a01-002560r02) · [LLD-SBX-A01-002740#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/81-LLD-SBX-A01-002740-Changed-competition.md#lld-sbx-a01-002740r03) · [LLD-SBX-A01-002760#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/85-LLD-SBX-A01-002760-Selected-context.md#lld-sbx-a01-002760r02) · [LLD-SBX-A01-002790#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/91-LLD-SBX-A01-002790-Statistical-wording.md#lld-sbx-a01-002790r01)

#### ARC-SBX-A01-000140#M06

**Assess uncertainty.** `models/association/uncertainty.py`

Qualify fixed and selected comparisons under the declared reference assumptions. Account for block support, selection repeated within a reference draw, extreme values and unresolved repetitions. Keep the observed search immutable. Return the scope of any inference to the claim owner.

[Contract ARC-SBX-A01-000140#P06](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p06)

**Detailed decisions (derived).** [LLD-SBX-A01-002600#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/53-LLD-SBX-A01-002600-Inference-purpose.md#lld-sbx-a01-002600r03) · [LLD-SBX-A01-002610#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/55-LLD-SBX-A01-002610-Block-support.md#lld-sbx-a01-002610r03) · [LLD-SBX-A01-002620#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/57-LLD-SBX-A01-002620-Reference-selection.md#lld-sbx-a01-002620r03) · [LLD-SBX-A01-002630#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/59-LLD-SBX-A01-002630-Tail-comparison.md#lld-sbx-a01-002630r02) · [LLD-SBX-A01-002640#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/61-LLD-SBX-A01-002640-Repeated-decisions.md#lld-sbx-a01-002640r02) · [LLD-SBX-A01-002720#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/77-LLD-SBX-A01-002720-Predictive-gain.md#lld-sbx-a01-002720r03) · [LLD-SBX-A01-002740#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/81-LLD-SBX-A01-002740-Changed-competition.md#lld-sbx-a01-002740r03) · [LLD-SBX-A01-002760#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/85-LLD-SBX-A01-002760-Selected-context.md#lld-sbx-a01-002760r03) · [LLD-SBX-A01-002790#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/91-LLD-SBX-A01-002790-Statistical-wording.md#lld-sbx-a01-002790r02)

### Regression and prediction

[Logical element ARC-SBX-A01-000150](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150)

#### ARC-SBX-A01-000150#M01

**Fit.** `models/regression/fit.py`

Bind terms, sample and dimensions. Return coefficients with their rank and uncertainty limits separately from the reported fit.

[Contract ARC-SBX-A01-000150#P01](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000670#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/51-LLD-SBX-A01-000670-Paired-marks.md#lld-sbx-a01-000670r03) · [LLD-SBX-A01-000680#R01](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/53-LLD-SBX-A01-000680-Dated-roles.md#lld-sbx-a01-000680r01) · [LLD-SBX-A01-000700#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/57-LLD-SBX-A01-000700-Detached-conclusion.md#lld-sbx-a01-000700r03) · [LLD-SBX-A01-002480#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/137-LLD-SBX-A01-002480-Filter-boundary.md#lld-sbx-a01-002480r02) · [LLD-SBX-A01-002540#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/149-LLD-SBX-A01-002540-Partial-association.md#lld-sbx-a01-002540r02)

#### ARC-SBX-A01-000150#M02

**Project and score.** `models/regression/prediction.py`

Separate conditional inputs from known factors at each origin. Score only the reserved eligible observations and retain unsupported origins.

[Contract ARC-SBX-A01-000150#P02](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000680#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/53-LLD-SBX-A01-000680-Dated-roles.md#lld-sbx-a01-000680r03) · [LLD-SBX-A01-000700#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/57-LLD-SBX-A01-000700-Detached-conclusion.md#lld-sbx-a01-000700r03) · [LLD-SBX-A01-002690#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/71-LLD-SBX-A01-002690-Feasible-rival.md#lld-sbx-a01-002690r03) · [LLD-SBX-A01-002700#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/73-LLD-SBX-A01-002700-Origin-evidence.md#lld-sbx-a01-002700r01) · [LLD-SBX-A01-002710#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/75-LLD-SBX-A01-002710-Missed-decision.md#lld-sbx-a01-002710r01) · [LLD-SBX-A01-002720#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/77-LLD-SBX-A01-002720-Predictive-gain.md#lld-sbx-a01-002720r02)

#### ARC-SBX-A01-000150#M03

**Reopen and qualify.** `models/regression/revision.py`

Compare model, sample and future assumptions with the former derivation. Preserve changed evidence even for an equal prediction.

[Contract ARC-SBX-A01-000150#P03](../02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000680#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/53-LLD-SBX-A01-000680-Dated-roles.md#lld-sbx-a01-000680r03)

### Operation planner

[Logical element ARC-SBX-A01-000160](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000160)

#### ARC-SBX-A01-000160#M01

**Expand.** `planning/expansion.py`

Expand commands, operations, scenarios and cascades into role-compatible work. Resolve conditions and bounded repetition. Preserve the intended result behind each action.

[Contract ARC-SBX-A01-000160#P01](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000230#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/15-LLD-SBX-A01-000230-Obligation-expansion.md#lld-sbx-a01-000230r02) · [LLD-SBX-A01-000250#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/19-LLD-SBX-A01-000250-Feasible-plan-selection.md#lld-sbx-a01-000250r01) · [LLD-SBX-A01-000280#R01](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/05-LLD-SBX-A01-000280-Withdrawal-and-surviving-work.md#lld-sbx-a01-000280r01) · [LLD-SBX-A01-000300#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/11-LLD-SBX-A01-000300-Reach-of-an-unsuccessful-read.md#lld-sbx-a01-000300r02) · [LLD-SBX-A01-000340#R01](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/13-LLD-SBX-A01-000340-Common-method-coverage.md#lld-sbx-a01-000340r01) · [LLD-SBX-A01-001700#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/35-LLD-SBX-A01-001700-Named-composition.md#lld-sbx-a01-001700r01) · [LLD-SBX-A01-001730#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/41-LLD-SBX-A01-001730-Panel-support.md#lld-sbx-a01-001730r01) · [LLD-SBX-A01-002020#R01](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/31-LLD-SBX-A01-002020-Reference-order.md#lld-sbx-a01-002020r01) · [LLD-SBX-A01-002250#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/17-LLD-SBX-A01-002250-Seasonal-order.md#lld-sbx-a01-002250r02) · [LLD-SBX-A01-002570#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/47-LLD-SBX-A01-002570-Search-positions.md#lld-sbx-a01-002570r01) · [LLD-SBX-A01-002650#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/63-LLD-SBX-A01-002650-Confirmation-subject.md#lld-sbx-a01-002650r03)

#### ARC-SBX-A01-000160#M02

**Select.** `planning/selection.py`

Compare equivalent plans with a common capacity and consequence envelope. Preserve each consumer's loss, reuse and retry terms before choosing.

[Contract ARC-SBX-A01-000160#P02](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000120#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/01-LLD-SBX-A01-000120-Statistical-route-admission.md#lld-sbx-a01-000120r04) · [LLD-SBX-A01-000200#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/07-LLD-SBX-A01-000200-Independent-repetition.md#lld-sbx-a01-000200r03) · [LLD-SBX-A01-000250#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/19-LLD-SBX-A01-000250-Feasible-plan-selection.md#lld-sbx-a01-000250r02) · [LLD-SBX-A01-000300#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/11-LLD-SBX-A01-000300-Reach-of-an-unsuccessful-read.md#lld-sbx-a01-000300r03) · [LLD-SBX-A01-000340#R04](../../../05-LLD/01-Stratbox/01-Issue-and-revision-selection/13-LLD-SBX-A01-000340-Common-method-coverage.md#lld-sbx-a01-000340r04) · [LLD-SBX-A01-001700#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/35-LLD-SBX-A01-001700-Named-composition.md#lld-sbx-a01-001700r03) · [LLD-SBX-A01-001730#R04](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/41-LLD-SBX-A01-001730-Panel-support.md#lld-sbx-a01-001730r04) · [LLD-SBX-A01-002250#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/17-LLD-SBX-A01-002250-Seasonal-order.md#lld-sbx-a01-002250r04)

### Execution supervisor

[Logical element ARC-SBX-A01-000170](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170)

#### ARC-SBX-A01-000170#M01

**Run.** `execution/run.py` and `execution/charges.py`

Order admitted physical attempts, account once for shared work and report logical use separately. Enforce time and capacity at actual consumption.

[Contract ARC-SBX-A01-000170#P01](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000190#R05](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/11-LLD-SBX-A01-000190-Reuse-and-live-sharing.md#lld-sbx-a01-000190r05) · [LLD-SBX-A01-000200#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/07-LLD-SBX-A01-000200-Independent-repetition.md#lld-sbx-a01-000200r03) · [LLD-SBX-A01-000260#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r02) · [LLD-SBX-A01-000270#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/23-LLD-SBX-A01-000270-Service-time-comparison.md#lld-sbx-a01-000270r03) · [LLD-SBX-A01-000720#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r03) · [LLD-SBX-A01-000760#R02](../../../05-LLD/01-Stratbox/02-Source-methods/09-LLD-SBX-A01-000760-Retail-election.md#lld-sbx-a01-000760r02) · [LLD-SBX-A01-001100#R02](../../../05-LLD/01-Stratbox/02-Source-methods/77-LLD-SBX-A01-001100-Credit-inquiry.md#lld-sbx-a01-001100r02) · [LLD-SBX-A01-001170#R04](../../../05-LLD/01-Stratbox/02-Source-methods/91-LLD-SBX-A01-001170-Register-issues.md#lld-sbx-a01-001170r04) · [LLD-SBX-A01-001740#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/43-LLD-SBX-A01-001740-Panel-controls.md#lld-sbx-a01-001740r02) · [LLD-SBX-A01-002040#R02](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/35-LLD-SBX-A01-002040-Expression-evaluation.md#lld-sbx-a01-002040r02) · [LLD-SBX-A01-002260#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/19-LLD-SBX-A01-002260-Seasonal-attempt.md#lld-sbx-a01-002260r02) · [LLD-SBX-A01-002570#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/47-LLD-SBX-A01-002570-Search-positions.md#lld-sbx-a01-002570r02) · [LLD-SBX-A01-002630#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/59-LLD-SBX-A01-002630-Tail-comparison.md#lld-sbx-a01-002630r04)

#### ARC-SBX-A01-000170#M02

**Withdraw or fail.** `execution/withdrawal.py`

Remove the departing interest, quarantine unsupported descendants and stop eligible work. Retain uncertainty about started effects and outstanding release duties.

[Contract ARC-SBX-A01-000170#P02](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000190#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/11-LLD-SBX-A01-000190-Reuse-and-live-sharing.md#lld-sbx-a01-000190r04) · [LLD-SBX-A01-000260#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r04) · [LLD-SBX-A01-000280#R02](../../../05-LLD/01-Stratbox/06-Edition-commit-and-recovery/05-LLD-SBX-A01-000280-Withdrawal-and-surviving-work.md#lld-sbx-a01-000280r02) · [LLD-SBX-A01-000300#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/11-LLD-SBX-A01-000300-Reach-of-an-unsuccessful-read.md#lld-sbx-a01-000300r02) · [LLD-SBX-A01-001740#R03](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/43-LLD-SBX-A01-001740-Panel-controls.md#lld-sbx-a01-001740r03) · [LLD-SBX-A01-002260#R02](../../../05-LLD/01-Stratbox/05-Selective-recomputation/19-LLD-SBX-A01-002260-Seasonal-attempt.md#lld-sbx-a01-002260r02) · [LLD-SBX-A01-002590#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/51-LLD-SBX-A01-002590-Search-interruption.md#lld-sbx-a01-002590r03)

#### ARC-SBX-A01-000170#M03

**Explain.** `execution/diagnostics.py`

Select the permitted history with resource and disclosure bounds. Identify gaps separately from observations of no work.

[Contract ARC-SBX-A01-000170#P03](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p03)

**Detailed decisions (derived).** [LLD-SBX-A01-000260#R05](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r05) · [LLD-SBX-A01-000270#R04](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/23-LLD-SBX-A01-000270-Service-time-comparison.md#lld-sbx-a01-000270r04) · [LLD-SBX-A01-000310#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/13-LLD-SBX-A01-000310-Evidence-for-a-bounded-question.md#lld-sbx-a01-000310r03) · [LLD-SBX-A01-001100#R03](../../../05-LLD/01-Stratbox/02-Source-methods/77-LLD-SBX-A01-001100-Credit-inquiry.md#lld-sbx-a01-001100r03) · [LLD-SBX-A01-001110#R03](../../../05-LLD/01-Stratbox/02-Source-methods/79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r03) · [LLD-SBX-A01-001120#R02](../../../05-LLD/01-Stratbox/02-Source-methods/81-LLD-SBX-A01-001120-Credit-proofs.md#lld-sbx-a01-001120r02) · [LLD-SBX-A01-001130#R03](../../../05-LLD/01-Stratbox/02-Source-methods/83-LLD-SBX-A01-001130-Industry-allocations.md#lld-sbx-a01-001130r03) · [LLD-SBX-A01-001140#R04](../../../05-LLD/01-Stratbox/02-Source-methods/85-LLD-SBX-A01-001140-Credit-objectives.md#lld-sbx-a01-001140r04) · [LLD-SBX-A01-001150#R04](../../../05-LLD/01-Stratbox/02-Source-methods/87-LLD-SBX-A01-001150-Credit-preference.md#lld-sbx-a01-001150r04) · [LLD-SBX-A01-001160#R02](../../../05-LLD/01-Stratbox/02-Source-methods/89-LLD-SBX-A01-001160-Credit-edition.md#lld-sbx-a01-001160r02) · [LLD-SBX-A01-001240#R02](../../../05-LLD/01-Stratbox/02-Source-methods/105-LLD-SBX-A01-001240-Register-disclosure.md#lld-sbx-a01-001240r02)

### Independent evaluation

[Logical element ARC-SBX-A01-000180](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000180)

#### ARC-SBX-A01-000180#M01

**Commission a repeat.** `assessment/repeat.py`

Define the failure to challenge and allowed shared inputs. Require fresh work through each disputed point under the agreed precision.

[Contract ARC-SBX-A01-000180#P01](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000180p01)

**Detailed decisions (derived).** [LLD-SBX-A01-000200#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/07-LLD-SBX-A01-000200-Independent-repetition.md#lld-sbx-a01-000200r01) · [LLD-SBX-A01-000210#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/09-LLD-SBX-A01-000210-Reproduction-agreement.md#lld-sbx-a01-000210r01) · [LLD-SBX-A01-000360#R01](../../../05-LLD/01-Stratbox/05-Selective-recomputation/15-LLD-SBX-A01-000360-Comparing-search-decisions.md#lld-sbx-a01-000360r01) · [LLD-SBX-A01-001740#R01](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/43-LLD-SBX-A01-001740-Panel-controls.md#lld-sbx-a01-001740r01) · [LLD-SBX-A01-001850#R02](../../../05-LLD/01-Stratbox/03-Period-and-unit-rules/65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r02)

#### ARC-SBX-A01-000180#M02

**Report scope.** `assessment/comparison.py`

Compare both histories before reconciling values. Qualify the result with untested common dependencies and incompatible inputs.

[Contract ARC-SBX-A01-000180#P02](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000180p02)

**Detailed decisions (derived).** [LLD-SBX-A01-000210#R03](../../../05-LLD/01-Stratbox/05-Selective-recomputation/09-LLD-SBX-A01-000210-Reproduction-agreement.md#lld-sbx-a01-000210r03) · [LLD-SBX-A01-000630#R03](../../../05-LLD/01-Stratbox/07-Delivery-and-reader-evidence/43-LLD-SBX-A01-000630-Economic-reading-assurance.md#lld-sbx-a01-000630r03) · [LLD-SBX-A01-000890#R04](../../../05-LLD/01-Stratbox/02-Source-methods/35-LLD-SBX-A01-000890-Debt-ranges.md#lld-sbx-a01-000890r04) · [LLD-SBX-A01-002070#R03](../../../05-LLD/01-Stratbox/04-Plan-and-value-lifetime/41-LLD-SBX-A01-002070-Candidate-method.md#lld-sbx-a01-002070r03) · [LLD-SBX-A01-002270#R04](../../../05-LLD/01-Stratbox/05-Selective-recomputation/21-LLD-SBX-A01-002270-Adjustment-association.md#lld-sbx-a01-002270r04)

## 3. Isolation, recovery and change

The present action families help users describe different questions. Treating their count as physical executions would charge twice for a shared read and could cancel one user's work on another's withdrawal. In `tests/planning/test_shared_interest.py` distinguish one executed read with two qualifications from a requested independent repeat. In `tests/execution/test_effect_loss.py` close the worker between possible placement and reply. The effect remains open while unused capacity can be released.

Use `tests/methods/test_collection.py` for statement-body, missing-list, duplicate and succession checks in both source and installed forms. Use `tests/models/test_origin_cut.py` for an apparently successful model based on unavailable future evidence. At `tests/models/test_association.py` require a documented counterpart without a second history, unequal statistics on identical pairs, a constant residual and a selected maximum with a tied reference value. Interrupt evaluation after selection. No partial run can overwrite the original population or confirm its own winner.

A solver change is bounded by the controlling assessment, resource envelope and reference cases. A different sample, historical method or independence claim requires a new decision.
