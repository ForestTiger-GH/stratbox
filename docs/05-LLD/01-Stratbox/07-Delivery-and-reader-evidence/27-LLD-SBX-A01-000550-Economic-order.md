# LLD-SBX-A01-000550 · Economic order and closed calendars

**Freeze the product and its reporting calendar before searching for figures.** The proposed design turns [an economic request](../../../02-What/01-Stratbox/03-Operation-contracts/05-Economic-book-requests.md#1-choose-the-offer-and-its-scope) into the ordered work that an analyst can [review before acquisition](../../../03-How/01-Stratbox/01-Discovery-and-preparation/25-Ordering-an-economic-book-edition.md). It distinguishes a request for national data from a requirement to produce the regional files as well.

[Direct dependencies](28-Economic-order-dependencies.md#lld-sbx-a01-000550) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000010#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m02) · [R01](#lld-sbx-a01-000550r01). Binds the product, selection and coverage promise before any search for available figures.
- Decides [ARC-SBX-A01-000200#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m01) · [R02](#lld-sbx-a01-000550r02). Determines the applicable closed axes independently of source arrival.
- Contributes [ARC-SBX-A01-000200#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m02) · [R01](#lld-sbx-a01-000550r01). Supplies the expected regional and national output roles.
- Contributes [ARC-SBX-A01-000190#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m02) · [R03](#lld-sbx-a01-000550r03). Preserves actual selection identity when the order uses integrated observations.

## Contents

1. Bind product and coverage.
2. Generate complete calendar axes.
3. Qualify the information available at the cutoff.
4. Preserve work and result scope.

## 1. Bind one request

### LLD-SBX-A01-000550#I01

**FIXED.** The request boundary owns the accepted terms. The book assembler derives the axes and expected positions independently of acquisition. The release authority separately decides whether the actual result can be issued.

### LLD-SBX-A01-000550#R01

Resolve product roles first. Regional requires distinct monthly, quarterly and annual books. National requires one book with contents followed by monthly, quarterly and annual sheets. Joint requires both groups, one authorized basis and evidence that common readings agree. National alone may require economic positions defined in the regional directory without any regional file creation. Resolve purpose, directory edition, named variant, display language, reader, comparison population, output, required checks and consumer rights. Preserve the actual reviewed selection on each route.

Choose the denominator of the coverage claim. Reference uses all planned roles and their explicit coverage rules. An extension or restriction stores the parent and ordered additions, removals and changed responsibilities by stable identity. Discovery fixes a searchable population and permissions before enumerating eligible entries and gaps. Comparable history fixes definition, period and continuity rules before retrieving the members present at both ends. Retain the entrants, exits, breaks and unresolved correspondences. Do not select only survivors and label them the original panel.

## 2. Establish period ends

### LLD-SBX-A01-000550#R02

Use the approved calendar, time zone, closure rule, reporting instant and last requested calendar month. Reject a nonexistent boundary or an ambiguous local instant without a governing disambiguation. For the reference profile require a completed opening close on 31 December 2019. Let n be the number of complete calendar months after it through the accepted last close. For year y and month m in 2020 or later, n = 12(y − 2020) + m. For the opening alone n = 0. An agreed earlier end can truncate later closed months. A later unclosed month cannot be silently included or dropped. Identify the unmet request or confirm a different horizon.

For each stride s in 1, 3 and 12, create the opening once at ordinal zero. For each integer j from 1 through floor(n/s), append the actual last day of the month js months after the opening. Use Gregorian month lengths and the actual leap-year rule. Keep the assigned frequency even when the same end occurs on three axes. For a different opening require a separately defined first period and full-period rule. Include hidden support months independently of display.

### LLD-SBX-A01-000550#R03

For each family fix the applicable definition, native issue calendar, expected historical coverage, explicit lag or terminal horizon, exclusions and pending positions. Determine actual [information eligibility](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) for each occurrence, mapping, exception and revision under the selected participant and cutoff. Late acquisition can satisfy a later restatement. It cannot retroactively qualify information unavailable at the earlier decision. An unreceived applicable release leaves its obligation open.

**BOUNDED_OPEN.** The caller chooses exact material, a predeclared update rule or a new selection. Record substitutions and controls. Compare direct [qualified records](../02-Source-methods/05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r03) with the [pinned integrated route](../04-Plan-and-value-lifetime/07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r02) on the same roster, definitions, actual information and precision. No integrated claim survives unresolved harmonisation. No fresh retrieval can be inserted into a fixed historical input. Changing the route without the required evidence changes what can be asserted.

## 3. Preserve cost and outcomes

### LLD-SBX-A01-000550#R04

Enumerate logical work for each book, hidden contributor, coverage statement, diagnostic, copy, archive, quotation, publication and transfer commissioned. Mark necessary and optional effects separately. Calculate finite calendar extent before allocating the grid. Bound expected role expansion, inputs, memory, working copies, time and external contacts under the [joint feasibility test](../04-Plan-and-value-lifetime/19-LLD-SBX-A01-000250-Feasible-plan-selection.md#lld-sbx-a01-000250r02). Hold an unbounded or unsupported required step. A contact prohibition cannot shrink the original roster. Preserve each attempt and any surviving obligation after client loss.

On return retain due, satisfied, supplemental, excluded, skipped and outstanding positions separately. Only an agreed limited scope can qualify on a subset. Common integrity or disclosure failure can bar even that use. Compare planned uses with the [actual issue disposition](../06-Edition-commit-and-recovery/09-LLD-SBX-A01-000440-Release-eligibility.md#lld-sbx-a01-000440r04). Keep the previous confirmed issue identifiable during review. A discovery question can have a valid empty result. A populated comparison requires usable observations.

## 4. Check the calendar

### LLD-SBX-A01-000550#V01

At 30 November 2026 n is 83. The three lengths are 84, 28 and 7. Their last closes are November 2026, September 2026 and December 2025. Moving to a closed December adds one column on every axis. Moving from September to October adds only a monthly column.

### LLD-SBX-A01-000550#V02

Two indicators each owe three dates. The first has three values. The second loses its only eligible zero. Discovery can now return one qualifying row. The original comparison still has six positions, three satisfied and three outstanding. No effect permission changes with that count.
