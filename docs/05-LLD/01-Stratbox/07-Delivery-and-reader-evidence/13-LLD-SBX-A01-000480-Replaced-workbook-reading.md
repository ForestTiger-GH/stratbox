# LLD-SBX-A01-000480 · Recovering a workbook reading across editions

**Recover a reading from its economic identity in each edition.** The same worksheet address can hold two unrelated zeroes. This proposed design implements the [recipient's comparison](../../../02-What/01-Stratbox/05-Product-and-release-obligations/29-Reopening-a-replaced-workbook.md#1-which-number-did-the-address-contain) when [a workbook has been replaced](../../../03-How/01-Stratbox/08-Recipient-verification/08-Checking-a-replaced-workbook.md).

[Direct dependencies](14-Replaced-workbook-reading-dependencies.md#lld-sbx-a01-000480) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000220#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m02) · [R04](#lld-sbx-a01-000480r04). Assigns recoverability and the affected prior claims for the inspected editions.
- Contributes [ARC-SBX-A01-000200#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m03) · [R01](#lld-sbx-a01-000480r01). Locates and compares the reading by economic role within each actual workbook.
- Contributes [ARC-SBX-A01-000250#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m03) · [R01](#lld-sbx-a01-000480r01). Establishes file identity, actual contents and inspection limits.
- Contributes [ARC-SBX-A01-000220#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m01) · [R03](#lld-sbx-a01-000480r03). Supplies the approved compositions against which the retained members can be checked.

## Contents

1. Reconstruct the intended occurrence.
2. Compare underlying and visible values.
3. Identify the common issue and recoverable extent.
4. Check a displaced row and a repeated close.

## 1. Locate a position twice

### LLD-SBX-A01-000480#I01

**FIXED.** The correction authority owns the finding on a prior issued claim. The book reader establishes what each copy actually contains. A new measurement cannot establish which previous claim was made.

### LLD-SBX-A01-000480#R01

Freeze the reading requested, allowed evidence, relevant release decisions and comparison direction. For each edition independently construct the expected tuple of measure, definition revision, unit, time support, frequency, basis, territory, population, value role, actual source selection and occurrence within the product. Distinguish the repeated roles of one observation. Recover any accepted cross-edition correspondence on meaning before matching.

Resolve the authorized coverage entry first. Locate candidates by book role, sheet, enclosing headers, row caption and dimensions, date heading, status and notes. Accept one unambiguous counterpart per requested occurrence. Preserve all relevant candidates on a collision. Check reported absence against the omission policy and the actual inspected range. A missing row with no supported explanation is unresolved. A disclosed missing position differs from a hidden cell or a measured zero. Preserve native addresses for evidence after identification.

## 2. Compare three levels

### LLD-SBX-A01-000480#R02

Compare measurement identity and state first. For qualified numeric operands apply [the declared precision test](../05-Selective-recomputation/09-LLD-SBX-A01-000210-Reproduction-agreement.md#lld-sbx-a01-000210r02) after exact unit alignment. Record original values and scales, underlying difference, measurement limits, displayed values, rounding and the actual rendered interpretation separately. Compare formula, cached result, recalculated result and final rendering only for stages actually tested. A passed stored-value check makes no assertion about an unexamined application.

For each changed source identity traverse its expected appearances and dependent totals. Match each role once to its evidence. Count a single source revision once even if three sheets repeat it. Count the affected placements separately. A repeated display is an input to a sum only when the economic rule independently requires that contribution. Report separate differences in labels, coverage, ordering and interpretation even for unchanged numbers.

## 3. Establish an issue and the strength of recovery

### LLD-SBX-A01-000480#R03

For each retained member construct the set of approved compositions that attest that exact role, version and representation. Include a derivative only for a use covered by its verified equivalence. Start with the requested eligible issues. Intersect the sets over all required occurrences including travelling companions. For each survivor check the complete roster in both directions, common evidence, any approved overlay, effective period, rights and actual coverage. A duplicate cannot stand in for a missing role. Exclude a survivor with unsupported required evidence. Preserve unknown evidence as a limitation, separate from a disproved membership.

If no survivor qualifies, withhold the common claim. If several qualify, identify them and permit only a reading supported in each unless the actual issue can be resolved independently. A claim of a particular issue requires that issue's own attribution. A claim that it stayed current additionally needs the uninterrupted currency test at the designation owner. Stop within the granted reading allowance. Exhaustion leaves the unexamined remainder explicit.

### LLD-SBX-A01-000480#R04

**BOUNDED_OPEN.** The reader can narrow the question to independently qualified positions. Label the strongest supported result per use. Exact historical copy requires its original recoverable content and provenance. Equivalent reading requires the requested facts, roles, context and precision under an independently established correspondence. A rebuild from retained inputs has a new production history. A fresh report has a new selection. Record which evidence remains unavailable even if a weaker result succeeds.

Identify the actual chart, passage, decision or citation that consumed each changed occurrence. Apply [ordered replay](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r03) to its own earlier basis. Supply the previous visible reading, current support and unresolved scope for separate decisions by recipient. Preserve unrelated claims. A reader check grants no update.

## 4. Detect a misleading match

### LLD-SBX-A01-000480#V01

The first E43 shows 500 active entities. The next issue omits the active row under an evidenced rule and E43 becomes zero dissolutions. The third E43 shows zero active entities. Return 500, unavailable and zero for the requested active series. Withhold an unchanged claim between the latter two. Removing the second coverage account changes the omission explanation to unresolved.

### LLD-SBX-A01-000480#V02

One closing count changes from six to seven. Monthly, quarterly and annual sheets all repeat it. Require one source change of one and three placement checks. Separately compare 15,347.7 and 15,347.8 billion. Both round to 15,348 at whole precision. A decimal claim changes by 0.1 billion despite an unchanged whole-number reading.

### LLD-SBX-A01-000480#V03

With two distinct complete editions of four roles and no permitted overlay, sixteen role selections are possible. Only two have nonempty intersection over the authorized full sets. A later selection can have the same four names and still leave one original role unavailable for exact recovery.
