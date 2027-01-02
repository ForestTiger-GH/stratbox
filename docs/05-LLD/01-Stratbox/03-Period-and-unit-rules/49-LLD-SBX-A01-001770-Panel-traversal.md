# LLD-SBX-A01-001770 · Inspecting a comparison across pages

**A short page of values can be the last visible page while several required outcomes remain uninspected.** This proposed [comparison traversal](../../../02-What/01-Stratbox/03-Operation-contracts/20-Complete-and-partial-comparison-tables.md#4-how-can-i-inspect-the-remainder) preserves the [scope of the original account](../../../03-How/01-Stratbox/08-Recipient-verification/14-Accounting-for-a-comparison-table.md) across filters, repeated pages, audience changes and quotation.

[Direct dependencies](50-Panel-traversal-dependencies.md#lld-sbx-a01-001770) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m02) · [R02](#lld-sbx-a01-001770r02). Preserves exact membership and uninspected extent across changes of page size.
- Contributes [ARC-SBX-A01-000410#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000410m02) · [R02](#lld-sbx-a01-001770r02). Checks the current application grant before returning each part.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001770r04). Resolves the combined exposure of the projected positions, order and reasons.

## Contents

1. Bind a specific reading.
2. Traverse the intended projection.
3. Test restriction and independence.
4. Decide what can be released.

## 1. Bind the selection

### LLD-SBX-A01-001770#I01

**FIXED.** The panel owner controls the expected ordered results and records the reviewed extent. The application controls the actual disclosure. A position confirmed by the evaluator, returned to a caller and inspected by a reader can have three different statuses.

### LLD-SBX-A01-001770#R01

Freeze the [original order](45-LLD-SBX-A01-001750-Panel-outcomes.md#lld-sbx-a01-001750r01), adjudication revision, issue, method revisions, information policy, output terms, intended audience, selected projection and permitted evidence. For an ordered request retain its occurrence order. For an explicitly sorted view compare typed keys under the selected direction and missing-state rules, finishing with the unique original occurrence ordinal. A new sort starts a different traversal. Check a [pinned edition](../04-Plan-and-value-lifetime/07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r04) independently where relevant.

Construct the permitted projection from the accounted occurrences under the audience decision. For all outcomes preserve the available reasons and pending distinctions. A values-only selection includes only qualified numeric results, including exact and displayed zeros. It cannot certify full accounting. Keep the route to permitted reasons where allowed. A restricted projection must not disclose suppressed membership through gaps in original ordinals.

## 2. Establish progress

### LLD-SBX-A01-001770#R02

Assign the permitted projected sequence its own order. Keep the expected original positions and actual permission mapping at the responsible authority. Bind continuation to the selection, account revision, representation, order, projection, current visibility scope and last confirmed projected occurrence. A page number alone has no stable meaning across a size change.

Before each disclosure recheck the grant and mapping. Require the exact next uninterrupted subsequence. A replay of an already accepted page can reconfirm correspondence but adds no newly inspected positions. For a partially overlapping retry compare the common extent first and accept only a verified contiguous new suffix. Hold a changed prior result, an unexpected duplicate or a missing projected member. Advance the consumed boundary only for confirmed receipt of the required content. Record actual inspection separately where promised.

Require the complete expected projection or an authoritative end with equivalent coverage evidence. On interruption keep the confirmed prefix, outstanding positions and any uncertainty about the last return. Reconstruct the same binding before resuming. A revised account or incompatible access change requires a newly authorized traversal. Preserve the earlier extent.

## 3. Check one position against the panel

### LLD-SBX-A01-001770#R03

For each requested restriction compare the [same governing conditions](39-LLD-SBX-A01-001720-Panel-anchors.md#lld-sbx-a01-001720r04) including control scope and issue. Check the original identity, values and reasons, unit, method, [numerical decisions](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r04), evidence and accessible interpretation. A new page size cannot change growth. A fresh request for the largest eligible change on one page has a different population from the original full-set claim.

For a fixed ordered result of n positions use at most n distinct advances and account separately for retransmissions, evidence, checks, sorting and disclosure. Bound bytes, work and lifetime of the retained selection. A short page, cursor expiry or a direct link to the last row cannot establish the remaining inspection.

## 4. Release only supported claims

### LLD-SBX-A01-001770#R04

**BOUNDED_OPEN.** Use the authorized complete projection, values alone or a narrower permitted summary. Check cumulative disclosure across values, implied counts, ordering, reasons, links, neighbouring pages, differences and earlier releases. Reassess the exact outgoing combination against the current audience. A hidden value can still be isolated by sorting between known neighbours or by differencing totals. Coarsen, suppress or withhold the affected return. Keep protected counts and the private continuation decision out of an unauthorized view.

A quotation needs the population and support on which its conclusion depends. If an omitted position could change it, name the established subset or withhold the stronger claim. A transport receipt by itself proves no analytical inspection.

### LLD-SBX-A01-001770#V01

For the [eleven-value example](47-LLD-SBX-A01-001760-Panel-example.md#lld-sbx-a01-001760r02) a values-only traversal in pages of four gives 4, 4 and 3. After the first page change the size to three. Correct continuation now gives 3, 3 and 1. Resuming at a numeric page index can repeat a value. Removing the middle page while retaining the last three cannot certify the eleven.

### LLD-SBX-A01-001770#V02

The protected result lies in a published increasing order between exact 6 and 8. If it is known to be a distinct integer the order alone reveals 7. A page split cannot remove that inference. Reject the unsafe ordering even if the amount and its own explanation are hidden.
