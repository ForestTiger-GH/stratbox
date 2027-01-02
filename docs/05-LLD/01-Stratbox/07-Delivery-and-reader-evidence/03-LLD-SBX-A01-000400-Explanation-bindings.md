# LLD-SBX-A01-000400 · Binding explanations to positions

**Associate explanations with expected positions before filtering for amounts.** A blank may need the rule that prevented a sum. A numeric zero may need a different explanation from a small amount displayed as zero.

This proposed decision applies the [position rules](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/18-Explanations-for-selected-positions.md#1-what-can-an-explanation-cover) and [association procedure](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/22-Associating-explanations-with-positions.md) to a selection, table, extract or reader product. It preserves where an explanation applies and the contributions on which it depends.

[Direct dependencies](04-Explanation-bindings-dependencies.md#lld-sbx-a01-000400) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000100#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000100m02) · [R02](#lld-sbx-a01-000400r02). Assigns the effective qualification and role to each occurrence and checks both directions after a transformation.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-000400r01). Supplies native identity and measurement state for a statistical row.
- Contributes [ARC-SBX-A01-000200#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m03) · [R04](#lld-sbx-a01-000400r04). Reconstructs actual economic positions when the object under review is a received book.
- Contributes [ARC-SBX-A01-000210#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m01) · [R04](#lld-sbx-a01-000400r04). Preserves correspondence to the selected position through a change of view.

## Contents

1. Build the expected uses independently.
2. Resolve exceptions and grouping.
3. Reconcile after a transformation.
4. Distinguish missing and wrongly associated uses.

## 1. Bind positions before output

### LLD-SBX-A01-000400#I01

**FIXED.** The register owns the applicability of the statement. The result owner identifies the economic position and actual decision. The assembler owns the correspondence to a visible occurrence. One authoritative association can serve many readers. Reverse lookup is derived from the same associations.

### LLD-SBX-A01-000400#R01

For the selected edition derive the expected positions from the [requested roster](../01-Issue-and-revision-selection/13-LLD-SBX-A01-000340-Common-method-coverage.md#lld-sbx-a01-000340r01) before inspecting populated rows. Key each by result, edition, measure, actual interval, population, dimensions, role and selected occurrence. Distinguish repeated appearances where the claim, role or obligation differs. Give each unresolved requested position its own identity without inventing a source occurrence. Keep excluded positions and their reasons outside the applicable denominator.

For each position retain reported, derived, estimated, exact zero, rounded zero, unresolved alternatives, missing, withheld or inapplicable distinctions as applicable. Store value state separately from how it was obtained. Resolve multiple contributions at the declared precision without merging their identities. The alternatives 7 and 8 can have three supporting inputs 7, 7.0 and 8. Two inputs supporting 7 still require two routes back. An unresolved choice between 7 and 8 is different from no input at all.

## 2. Establish the association

### LLD-SBX-A01-000400#R02

For every required use bind the position, explanation role, scoped claim identity and revision, authority, effective condition, extent, evidence, applicability finding and essential or optional status. Identify whether the claim governs an original input, operation, result, interpretation or display. Retain the [actual decision and precedence](01-LLD-SBX-A01-000390-Treatment-evidence.md#lld-sbx-a01-000390r02) for each exception. An adjustment limited to a national level cannot change territorial amounts by implication. Keep unresolved qualifications visible within permission. Hold the use that needs them.

For a composed answer follow each input to its actual operation and result. Carry material premises through the dependent conclusion. Keep the denominator's closing date where it controls interpretation of a turnover ratio. Its reporting increment remains a property of that input. Determine the ratio's precision separately. An unchanged number provides no evidence that the explanation still fits.

### LLD-SBX-A01-000400#R03

**BOUNDED_OPEN.** Use individual associations or a shared rule with an explicit member predicate, frozen population, exceptions and unambiguous recovery. Expand the rule against all intended positions before acceptance. Require exact agreement with the independently derived associations, including role, selected revision and contribution multiplicity. Reject overlaps that create an unintended duplicate or obscure a conflict. For a table-wide currency check the actual scope of the [common descriptor](../02-Source-methods/05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r02). A July change requires separate effective groups even after sorting.

## 3. Reconcile a changed shape

### LLD-SBX-A01-000400#R04

For every transformation record each retained, changed, added or excluded use and each contributing original occurrence. On sort preserve identity. On filter rebuild membership and exclusions. On aggregation preserve contributing positions and reassess the resulting claims. On conversion retain the prior unit and treatment and bind the actual converted unit. Coordinates alone confer no continuity.

From the actual delivered positions recover the association multiset. Compare to the expected multiset by full position, claim, revision, role, applicability and evidence identity. Check both missing and unexpected pairs. From each claim derive every receiving use and compare the resulting scope to the approved one. Resolve each contribution in the reverse direction, including multiple inputs under one reading. Fail the affected assurance on any discrepancy. A current screen cannot prove a previously delivered file.

Sorting u expanded uses for comparison takes O(u log(u + 2)) key comparisons plus the underlying evidence checks. Count every evaluated group membership and limit expansion before output. On interruption retain the inspected positions and remaining scope, without claiming complete correspondence. A revised definition, exception, extract or representation reopens the dependent uses.

## 4. Distinguishing checks

### LLD-SBX-A01-000400#V01

Collapse November inputs 7 and 7.0 to one reading under declared common precision while retaining the competing 8. Leave December without an eligible input. Both can display a gap. Expect a conflict for November with links to three contributions and a different unsupported position for December. Neither proves delayed publication.

### LLD-SBX-A01-000400#V02

Exchange two references to identical visible text, one for a preliminary observation and one for a restatement. The same row count, words and working links survive. The expected role and revision fail at both positions. Reorder the rows without changing either binding and require both checks to pass.
