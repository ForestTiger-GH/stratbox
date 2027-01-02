# LLD-SBX-A01-001240 · Joint disclosure of register counts

**Two individually permitted views can jointly identify a protected subject count.** This proposed [release decision](../../../02-What/01-Stratbox/01-Statistical-objects/12-Register-subtotals-changes-and-shares.md#3-check-what-the-recipient-can-infer) checks the [information available to the actual recipient](../../../03-How/01-Stratbox/04-Integration-and-calculation/21-Calculating-and-disclosing-register-measures.md) before the selected register material leaves its protected context.

[Direct dependencies](106-Register-disclosure-dependencies.md#lld-sbx-a01-001240) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000070#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m02) · [R02](#lld-sbx-a01-001240r02). Establishes the possible subject counts on the qualified margins and precision.
- Contributes [ARC-SBX-A01-000170#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m03) · [R02](#lld-sbx-a01-001240r02). Accounts for the evidence and remaining limits of the bounded review.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R03](#lld-sbx-a01-001240r03). Reserves and rechecks exposure against earlier and concurrent application releases.
- Contributes [ARC-SBX-A01-000010#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m03) · [R03](#lld-sbx-a01-001240r03). Checks the actual authority for an independent direct return.

## Contents

1. Bind the release context.
2. Check exact disclosure under a bounded rule.
3. Order competing releases.
4. Recover a lost decision.

## 1. Define the audience and information

### LLD-SBX-A01-001240#I01

**FIXED.** The register owner supplies the relationships among counts, partitions, periods and calculated readings. The authority controlling exposure decides the release. A direct caller needs a qualified decision where the use requires one. The application must enforce its own decision at the point of exposure. A successful internal calculation grants no right to reveal the result.

### LLD-SBX-A01-001240#R01

Freeze audience, purpose, current rights, rule edition, protected positions, proposed exact material, prior authorized and possibly completed disclosures and other relevant information still accessible to the audience. Include overlapping audiences where the governing policy requires it. Record the evidence basis for what remains accessible. Expiration of a link cannot prove that a previous reader lost a copy.

Reconstruct the relationships actually supported across members, windows and editions. Include released totals, [valid register equalities](97-LLD-SBX-A01-001200-SME-controls.md#lld-sbx-a01-001200r04), [calculated results](101-LLD-SBX-A01-001220-SME-calculations.md#lld-sbx-a01-001220r04), [fractions](103-LLD-SBX-A01-001230-Register-arithmetic.md#lld-sbx-a01-001230r03), rounding conditions, explanations, missing states and information implicit in the response. Apply a relation across releases only with evidence of a shared population and definition. A missing relevant history, unexplained overlap or unknown relationship that could change the verdict leaves clearance open. Restrict the material pending resolution.

## 2. Test the combined view

### LLD-SBX-A01-001240#R02

**BOUNDED_OPEN.** Where exact identification is the authorized test on small populations, use finite integer ranges justified for the actual positions. Enforce all valid known constraints and the proposed view simultaneously. For a common compatible population use nonnegative disjoint elementary counts and sum them once per established margin. For a released percentage apply its actual rounding rule, retaining the whole admissible interval. Never impose a false exact ratio from a preview.

Enumerate the independent bounded coordinates in fixed order. At a partial assignment prune only by a proven contradiction, such as a known margin outside the minimum and maximum possible remaining sum. Verify every complete assignment against the original evidence. Track a witness and a different feasible value for each protected position. If the set is empty report inconsistent premises privately. If the nonempty set forces even one protected position to a single value, withhold the risky output. A variation witness for every protected position can clear this specific test. It gives no assurance against a stronger applicable rule.

For k independent counts bounded by B₁ through Bₖ the enumeration has at most the product of (Bᵢ + 1) full tuples. Cap partial assignments, integer widths, memory, evidence reads and time separately. On exhaustion without adequate proof withhold clearance. Apply all stronger required controls independently. A smaller proposed response must be assessed again with the same prior information.

## 3. Order exposure

### LLD-SBX-A01-001240#R03

Under an application bind the full decision to the effective audience history and reserve the exact release against prior and pending disclosures at one ordered decision point. Include each unresolved possible disclosure in the conservative input to subsequent decisions. If another action changes relevant history, permissions, purpose, content or references, require a fresh decision before exposure. Recheck the reservation and authority at actual release. If the authority cannot protect this interval, withhold the joint guarantee and the affected release.

A reservation records possible exposure. Keep the actual attempt and receipt separately. A direct invocation with no relevant shared context can return an authorized internal result. It cannot certify a wider audience from a local check. Keep restricted evidence and exact values away from public denial details and diagnostics.

## 4. Recover and re-evaluate

### LLD-SBX-A01-001240#R04

For a lost response inspect the [original effect](../06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r03) under a fresh recovery grant. Retain possible exposure until absence of the protected effect is established. Do not remove prior knowledge merely because a later publication corrects a figure. Recheck a proposed correction or another copy against the augmented history. Preserve only authorized review evidence, rule, inspected extent, decision and remaining limits.

### LLD-SBX-A01-001240#V01

Three nonnegative integer sizes totaling ten have 66 possible triples. Adding small = 3 leaves eight. Adding medium = 1 alone leaves ten. Combining both leaves one. Under a rule protecting the micro count, neither separate variation test can clear the combined disclosure. A total of zero already fixes all three.

### LLD-SBX-A01-001240#V02

Two concurrent releases inspect the same earlier total of ten. The first reserves the small figure. The second must now consider it and cannot release the medium figure on its old check. Lose the first reply. Possible exposure remains relevant. Reversing the order changes the held request while preserving the joint protection.
