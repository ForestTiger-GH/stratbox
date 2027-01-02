# LLD-SBX-A01-001130 · Conditional industry allocations

**A classification choice controls which allocations can explain the same loan.** The proposed [conditional correspondence](../../../02-What/01-Stratbox/01-Statistical-objects/10-Industry-correspondence-for-regional-credit.md#1-allowed-destinations) checks both margins, each [alternative allocation](../../../03-How/01-Stratbox/04-Integration-and-calculation/19-Testing-industry-correspondences.md) and the declared degree of compatibility with the smaller portfolios. Keep the primary result independently.

[Direct dependencies](84-Industry-allocations-dependencies.md#lld-sbx-a01-001130) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m04) · [R02](#lld-sbx-a01-001130r02). Requires one conserved allocation to reproduce the two classification systems.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001130r01). Resolves permitted pairs and the applicable membership edition.
- Contributes [ARC-SBX-A01-000170#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m03) · [R03](#lld-sbx-a01-001130r03). Accounts for the actual coverage of cases and bounds.

## Contents

1. Compile the two classifications.
2. Conserve each component.
3. Prove the extent of a scenario.
4. Combine the supported alternatives.

## 1. Compile the exact memberships

### LLD-SBX-A01-001130#I01

**FIXED.** The regional credit interpreter owns the conditional model and its comparison. Each case names its correspondence edition and whether it uses corporate restrictions with individual limits or all three portfolios simultaneously. Neither mapping confers official equivalence.

### LLD-SBX-A01-001130#R01

Freeze the [actual geographic and class support](75-LLD-SBX-A01-001090-Credit-supports.md#lld-sbx-a01-001090r02), [traditional readings](75-LLD-SBX-A01-001090-Credit-supports.md#lld-sbx-a01-001090r04), day, unit, step, component basis, scenarios and obligations. Expand the [permitted pair table](../../../02-What/01-Stratbox/01-Statistical-objects/10-Industry-correspondence-for-regional-credit.md#1-allowed-destinations) by part number and two-digit class. Reject a duplicate pair, unknown key or altered membership even at equal cardinality. Core has 89 economic pairs over parts 1 through 24 and 88 pairs for technical part 25. Broad has all of these and exactly 28 listed additions. A permission requires no positive flow. Only part 25 may use all classes.

Read the two lists of the [heading definition](../../../02-What/01-Stratbox/01-Statistical-objects/10-Industry-correspondence-for-regional-credit.md#2-traditional-headings) independently. Generate a set of parts for each heading, requiring 25 memberships in Total and 42 across the other 25 headings. Nested headings share their underlying terms. Check each restriction separately. Never distribute a parent total over headings as if those headings formed a partition.

## 2. Establish conserved flows

### LLD-SBX-A01-001130#R02

For each basic region, each of the four [corporate components](79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r01) and each permitted pair create one nonnegative real allocation in millions of rubles. All forbidden entries are exactly zero. The full sets contain 60,180 Core and 69,700 Broad allocations. Keep a single number for each pair. Sum across destinations to obtain the part component. Sum across parts to obtain the corresponding class component, requiring equality to that corporate variable. This makes the two total amounts identical at each region and component. Keep the amount for part 25 visible even when its destination remains uncertain.

For each traditional reading sum the indicated parts of its area and apply its measure form. Check the original [reporting bin](79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r02) on this sum. Apply the class controls on the same corporate assignment. Part 10 is already in machinery with part 11. Prints of eight for machinery and five for part 10 at unit step leave the part 11 amount strictly between two and four before further restrictions. Neither endpoint can be obtained because it requires an excluded upper endpoint of a contributing amount.

## 3. Establish scenario evidence

### LLD-SBX-A01-001130#R03

For a corporate-only conditional question retain the precise independently established component limits, the scope excluded and the grounds for each restriction. For a joint question impose all qualified portfolios and their nesting on these very same variables. Require [existence on that domain](79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r03). Individual bounds cannot certify a simultaneous allocation. A stronger question therefore needs another check even when every individual number remains inside its earlier limits.

For each case, direction and target report a checked witness, proved infeasibility or unresolved feasibility. Keep certificates of bounds, endpoint attainment, unfinished work and their exact domains. Charge each inspected membership, model expansion, proof and alternative under [the agreed limits](77-LLD-SBX-A01-001100-Credit-inquiry.md#lld-sbx-a01-001100r02). A missing method or exhausted search leaves its affected question open.

## 4. Compare alternatives

### LLD-SBX-A01-001130#R04

**BOUNDED_OPEN.** Evaluate Core, Broad or both. Preserve each requested result. To answer across alternatives take the union of the verified projections, retaining gaps. Discard only proved impossible cases. For a finite union the least lower and greatest upper endpoints are attained when at least one included case attains that extreme. Mark a partially examined union as limited. An identified claim requires existence plus [exclusion of every competing answer](79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r04) across the whole requested domain.

For otherwise identical controls, observations and components, extend each Core assignment by zero on the additional pairs. Every old sum is unchanged, so Broad covers the union when the additions impose no new restriction. Retain the separate Core question. Recheck containment on a changed date, positive-share provision or other revised premise. Two isolated possibilities 3 and 5 do not warrant 4.

### LLD-SBX-A01-001130#V01

Force one unit in forestry part 17 and the entire class amount in 01, with other parts zero. Broad fits and Core fails. Require class 24 from parts 6 and 9 with a total of one. Shares 0.4 and 0.6 fit. Counting one for each violates conservation.

### LLD-SBX-A01-001130#V02

Take one component with four regions and classes A through D. Give every corporate row and column two units with binary entries. Require SME row and column totals 1, 1, 0, 0 and zero entrepreneurs. The upper left two-by-two block must support one of its two diagonals. If it contains neither, some required row or column is empty even for divisible SME amounts. Among the 90 possible corporate grids 49 pass and 41 fail. Rows CD, AB, AC and BD give a failure. Rows AC, BD, AD and BC give a witness.
