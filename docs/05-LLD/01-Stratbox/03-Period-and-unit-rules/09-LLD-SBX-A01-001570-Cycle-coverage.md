# LLD-SBX-A01-001570 · Stocks and additive flows since reset

**A stock opening can be missing at the very boundary where a flow has a verified zero.** This proposed [cycle decision](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#1-where-did-the-cycle-start) establishes [what is supported since reset](../../../03-How/01-Stratbox/04-Integration-and-calculation/30-Measuring-activity-since-reset.md) and keeps a reported total distinct from a composition of its parts.

[Direct dependencies](10-Cycle-coverage-dependencies.md#lld-sbx-a01-001570) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-001570r03). Proves one complete accumulation and preserves its coverage.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001570r01). Establishes inclusion and the effective cycle basis.

## Contents

1. Bind cycle and opening evidence.
2. Select the stock or flow answer.
3. Prove coverage of an extension.
4. Compare corresponding cycles.

## 1. Find the boundary

### LLD-SBX-A01-001570#I01

**FIXED.** The comparison evaluator chooses the applicable time operation by quantity kind. A cycle label cannot supply the prior stock, establish zero or prove a complete first flow.

### LLD-SBX-A01-001570#R01

For each requested result fix the effective calendar, cycle identity, reset condition, inclusion convention, target instant or last included interval, frequency, basis, source revisions, evidence cutoff and required supporting periods. Resolve the start S from the calendar and governing measurement. For a calendar year take 1 January. For a fiscal year require the actual effective start. Resolve the next start and check that the target belongs to the selected cycle. Preserve a short first cycle, an exceptional reset or an unresolved break.

For an additive accumulation establish whether zero immediately before the first contribution is part of the definition and applies on that edition. Distinguish an explicitly evidenced opening carried from a predecessor. The first cumulative amount gives a first full period only with a verified zero and complete coverage through its end. Check coverage again if the first available release reports only a partial period.

## 2. Establish the economic answer

### LLD-SBX-A01-001570#R02

For a stock take the [scheduled close](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01) immediately before S and the comparable target close. Return the [signed movement](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r02). Reject an inferred zero or the first available later balance in place of the opening. A separate named pair can establish a shorter movement.

For a flow require time additivity over the intended partition. A count of distinct people during a year cannot be obtained by summing distinct monthly participants without an independent disjointness claim. Permit a qualified cumulative for exactly the requested span or a composition under R03. Where the obligation includes the [individual lending months](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03), assess those positions even when a publisher's independent total is available.

## 3. Prove a complete composition

### LLD-SBX-A01-001570#R03

For each declared route express all terms as included start and excluded successor, in the same [time basis](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r01), units and coverage. A cumulative anchor must start at S and support the whole prefix on the intended basis. Make that prefix a single term. Check each remainder term against its own source, definition, perimeter and revision. Preserve a confirmed zero at its position.

Order terms by start, end and occurrence after resolving [multiplicity](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r03). Set a cursor to S. Reject nonpositive widths or any end beyond the target successor. A start before the cursor overlaps, one after it leaves a gap. On equality add the term once in exact common units and move the cursor to its end. Accept only if the final cursor equals the required successor and every applicable control passes. Equal net widths alone cannot detect an overlap offset by a gap.

For n terms, allow O(n log(n + 1)) comparisons and n cursor advances plus qualification. Bound contenders, calendar conversions, digits and inspection effort. Return the checked prefix and outstanding support on interruption. Never extrapolate the unexamined remainder.

## 4. Compare cycles

### LLD-SBX-A01-001570#R04

**BOUNDED_OPEN.** Use a direct amount, complete composition or extension as permitted, with distinct labels. Preserve any discrepancy across independent routes under the actual agreement policy. A supported total cannot subdivide its own anchor. For a comparison reconstruct the [corresponding elapsed window](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r03) from the earlier cycle separately. Apply the [growth decision](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) only to a qualifying pair. Keep the amount since reset, its annual comparison, a single period change and any separately requested annual equivalent distinct. Annual book suppression of a redundant cumulative column leaves the full-year comparison available.

### LLD-SBX-A01-001570#V01

With December close 100, January 110 and March 120, the stock movement since reset is +20. Losing December leaves a supported +10 since the January close. Separately reported new loans of 45 cannot restore December. Under a July fiscal reset, a complete July cumulative of 12 can establish July activity only with the verified opening.

### LLD-SBX-A01-001570#V02

A first-half total of 80 plus July 12 and August 9 gives 101 through August. Repeating July in place of August fails even if the two are numerically equal. The valid total gives no June increment. June cumulative 120 versus prior June 100 gives +20% on an eligible basis. A prior full year of 200 cannot establish −40% as the like-period answer.
