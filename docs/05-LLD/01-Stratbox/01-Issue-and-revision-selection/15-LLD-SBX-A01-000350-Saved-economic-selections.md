# LLD-SBX-A01-000350 · Reopening a saved economic selection

**Keep a question, a selection and a citation as three different objects.** A new catalogue can expand the answer to an old question without expanding a favourite or changing a quoted fact.

This proposed catalogue decision covers the [saved choices](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/30-Saved-searches-favourites-and-subscriptions.md#1-what-is-fixed) and [return procedure](../../../03-How/01-Stratbox/01-Discovery-and-preparation/14-Reopening-a-saved-selection.md). It establishes how a stored choice is interpreted. A watch, recalculation or replacement requires its own authority.

[Direct dependencies](16-Saved-economic-selections-dependencies.md#lld-sbx-a01-000350) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-000350r02). Orders the saved choice against its predecessor in the selected history. Preserves tuple multiplicity, revision and inquiry on loss.
- Contributes [ARC-SBX-A01-000230#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m01) · [R01](#lld-sbx-a01-000350r01). Reopens a dynamic search under the confirmed interpretation without expanding a fixed favourite or changing a citation.
- Contributes [ARC-SBX-A01-000220#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m03) · [R02](#lld-sbx-a01-000350r02). Reconciles the attributed disposition when a separate destination can decide the save.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-000350r04). Traces the uses affected by changed definitions or lost historical support.

## Contents

1. Bind the object and its custody.
2. Recover the exact relationship.
3. Reconcile a replacement or a lost reference.
4. Distinguish an edit from a new undertaking.

## 1. Freeze the choice

### LLD-SBX-A01-000350#I01

**FIXED.** The owner of a saved choice decides who can read, change or retire it. The catalogue determines whether the historical selection corresponds to a current meaning. The release owner retains authority over an issued fact. A later search cannot reconstruct a lost historical observation by similarity.

### LLD-SBX-A01-000350#R01

Before saving show the chosen kind, owner, audience, destination, recoverable material, retention boundary, existing revision and permitted actions. Assign one scoped identity with distinct immutable revisions. Preserve the original catalogue, selected evidence time, effective language and definitions, ordered restrictions, accepted alternatives, remaining questions, permitted changes and method. Bind the choice to the following minimum contents.

| Object | Stored meaning | Return operation |
| --- | --- | --- |
| Saved search | Original question, approved interpretation, filters, membership rule and dynamic scope | Run the permitted [current discovery](09-LLD-SBX-A01-000320-Visible-catalogue.md#lld-sbx-a01-000320r04) under those terms |
| Favourite | Accepted series and source tuples, variant, effective dates, ordering, and explicit continuity policy | Test each correspondence and select issues only within that policy |
| Citation | Exact assertion, issue, operands, calculation or reported occurrence, selection and permitted qualifications | Recover the earlier statement on its original evidence |

**BOUNDED_OPEN.** The custodian may retain an authorized copy or a named reference with an availability term. A reference supplies no independent right to read. A copy supports only the claims whose evidence and allowed lifetime it preserves. A claim of fresh execution always needs another decision.

### LLD-SBX-A01-000350#R02

Store one record per ordered occurrence with group, ordinal where required, series, quantity, territory, period, issue restriction, role, direction, baseline, unit, method and membership rule. Preserve repeated occurrences with distinct obligations. Encode unresolved alternatives as alternatives. On recovery compare both directions by occurrence and role, including order and multiplicity. For a dynamic question compare the rule first, then report actual membership changes.

Check effective write authority and the intended predecessor at commitment. Commit the new revision and its attributable decision together before reporting success. On concurrent replacement only the winner on that predecessor may advance. Present the competing revision to the authorized owner. After loss of reply inspect the original intention and apply the [protected repetition test](../06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r04) before another save. An earlier unconfirmed write can still matter. Retire a reference under the same change controls.

## 2. Resolve a return

### LLD-SBX-A01-000350#R03

Recheck the current participant, audience, destination, terms and time before exposing names, prior searches, counts, hints, values or links. Resolve each permitted historical identity by the actual [issuer and occurrence](01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r01). Compare the effective definitions, population, units, series dimensions, geography, valid interval, permissible use and change relationship. Follow a rename automatically only on proven continuity under an accepted policy. Retain the historical label.

For a split, merger, lost mapping, same code with a changed population or expired evidence, withhold the affected automatic continuation. Offer permitted alternatives and the missing test. A combined amount cannot by itself reconstruct an earlier component. Keep independent members within their terms. Recheck [shared eligibility](13-LLD-SBX-A01-000340-Common-method-coverage.md#lld-sbx-a01-000340r04) before making a joint claim. An inaccessible or missing citation may leave an authorized narrower quotation. Neither a new candidate nor a higher search rank can replace the missing historical evidence.

## 3. Account for the consequences

### LLD-SBX-A01-000350#R04

Compare the earlier and current coverage and identify [affected claims](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02). Give any corrected calculation a new binding. Preserve the original quotation and identify later uses, explanations, forecasts and existing watch rules that require their own review. Apply the authorized projection to the whole response after combining retained and current information.

A watch requires a separate application acceptance defining membership rule, activation, history boundary, changes, destinations, permissions, time and actions. For a dynamic question include eligible additions. For a fixed rule examine the named members and permitted successors. Retiring a favourite removes no accepted visit or outstanding notification. Resolve each previously accepted obligation at its owner.

For n positions compare two ordered sequences in linear visits, or sort exact keyed positions in O(n log(n + 2)) comparisons before testing multiplicities. Bound history expansion, evidence retrieval and follow-up separately. After interruption return only the established scope and reopen on its verified revision. A changed policy, destination, coverage or grant reopens the dependent finding.

## 4. Distinguishing checks

### LLD-SBX-A01-000350#V01

Save (A, amount) and (B, count). Add (A, count) and (B, amount) to the catalogue after saving. Restore the original two occurrences only. With A as numerator and B as denominator, reversing the visible order must preserve the direction. Remove evidence of direction and require clarification.

### LLD-SBX-A01-000350#V02

Retain A less B as 160 less 150 or +10 million. At a later comparable issue A becomes 130 and the result becomes −20. A fresh calculation can support −20. The citation stays +10. Split A into two successors and withdraw the correspondence. A full permitted copy still supports the old assertion. A bare inaccessible reference cannot confirm it. Neither grants authority to alter a forecast or start a watch.
