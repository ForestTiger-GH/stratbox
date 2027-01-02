# LLD-SBX-A01-001090 · Regional credit observation supports

**Count source positions before consolidating the restrictions they support.** This proposed [SORS selection](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#1-stock-selection) produces the qualified inputs to a [regional credit reconstruction](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/10-Qualifying-the-SORS-credit-populations.md). A total can have two independent locations and only one weight.

[Direct dependencies](76-Credit-supports-dependencies.md#lld-sbx-a01-001090) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m04) · [R04](#lld-sbx-a01-001090r04). Consolidates only supported observations of the same stock and retains every original.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001090r01). Chooses the eligible source slice on the specified day and cutoff.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001090r02). Qualifies the dated territorial and classification membership of each comparison.

## Contents

1. Bind measurements to a dated role.
2. Expand both perimeter systems.
3. Match positions and distinguish conflicts.
4. Reconcile the strict population.

## 1. Bind the measurement

### LLD-SBX-A01-001090#I01

**FIXED.** The regional credit interpreter owns the qualified stock evidence. Its return carries the edition and both directions of the correspondence between occurrences, interpreted positions and restrictions. It cannot certify a regional estimate merely from matching source margins.

### LLD-SBX-A01-001090#R01

Freeze the reporting day, [information cutoff and relevant observer](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02), effective geographic and classification editions, borrower and residence rules, allocation, currency perimeter, definitions, unit in millions of rubles and one positive reporting step. Resolve the [actual occurrence](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r01) behind each of the [ten mandatory roles](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#1-stock-selection). Slice a rolling series at that day. Verify separately dated publications against the same key. Reject issuance, an estimate, a wrong revision or a conflicting reading offered as a reported stock.

Expand the stock positions by publication role. Use corporate C07, C09, C11 and C17, SME and its entrepreneurs in C13, the respective national activity tables C14 and C15, SME districts C18 and territory tables C03 and C05 for SME and its entrepreneurs. C13 contains two portfolios. Keep the four reporting views of geography, traditional activity, national classes and district sections separate. At each full group of measures expect outstanding and overdue debt in rubles, the foreign category including precious metals and the total. C17 and C18 supply only the two all-currency measures.

## 2. Establish support by membership

### LLD-SBX-A01-001090#R02

Expand each [territory](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) into the basic region keys of the selection. Check 85 disjoint units, each in exactly one of eight districts, two inclusive parents and the national total. For Arkhangelsk compare Nenets and the remainder to the parent. For Tyumen compare Khanty-Mansi, Yamalo-Nenets and the remainder. Require the [disjoint target cover](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r03) for each sum. Store parent memberships as sets of basic keys. Never concatenate a parent's contributors with that parent.

Use the [exact section ranges](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#2-reporting-areas-and-activities) to build the ordered set of 88 two-character classes. Require a disjoint cover. Map the national 80 named classes to singletons and the residual to 80, 84, 87, 88, 96, 97, 98 and 99. For each district and measure independently expand A through M, P and R. Their complement must add exactly 77, 78, 79, 81, 82, 86, 94 and 95 to the national residual. Reject any other actual assignment, even one preserving every count. A comparison of the district residuals to the corresponding national amounts needs all eight extra classes and common geographic support.

## 3. Match the positions

### LLD-SBX-A01-001090#R03

Generate a required position by book, population, geography, native heading or category, measure and day. Index actual readings by that key. Require multiplicity one, with sheet, row, column, raw value, interpretation and unit. Preserve six distinct industry sheets for C07. Report missing, unexpected and multiple matches separately. Require a finite nonnegative multiple of the step for each print. Retain the reported precision. Hold an unresolved reading and every dependent comparison.

Check currency identities, overdue containment, geographic and class partitions, duplicate totals and nested portfolios on the admissible rounding intervals. Keep endpoint inclusion in sums and intersections. These screens can reject a set. Passing them supplies inputs to a common feasibility test.

**BOUNDED_OPEN.** If the caller includes C01, require all 96 × 6 matching area and measure readings on this date, including the same print and basis as each C07 total. Preserve mismatches and hold affected comparisons. This optional history adds no separate economic restriction and cannot fill a missing role.

## 4. Consolidate only equivalent restrictions

### LLD-SBX-A01-001090#R04

Reconcile 52 groups. Count C07, C09, C11, C17, C13, C14 with C15, C18 and C03 with C05 as 14,976, 156, 486, 256, 12, 972, 256 and 1,152 positions. Retain all 18,266. Keep 14,550 traditional non-total readings apart from the strict set. Group the remaining 3,716 by day, portfolio, region set, class set, measure and compatible measurement basis. Intersect every restriction of the same quantity and retain all its evidence. Require exactly six duplicated national totals per portfolio. Check the distinct sets against 1,318 corporate, 1,318 SME and 1,062 entrepreneur keys generated independently. Count an agreed centre once.

Bound actual source reads, rival occurrences, expanded memberships and evidence bytes separately. An interrupted match reports its verified part and outstanding keys. No complete source selection can result until all mandatory matches and controls finish. On correction recompute affected support in both directions, including rejected duplicates.

### LLD-SBX-A01-001090#V01

Replace P with Q in just one district. The new residual gains 85 and loses 86, 87 and 88. Stable district sums and the presence of P in seven other districts cannot recover the missing coverage.

### LLD-SBX-A01-001090#V02

At step one the intervals for two national prints 5 and 6 touch only at 5.5, excluded by the first. Hold the conflicting selection. Two sixes on the same quantity leave one scored centre and two supports. With matching C01 there are 18,842 source positions and still 3,698 distinct strict aggregates.
