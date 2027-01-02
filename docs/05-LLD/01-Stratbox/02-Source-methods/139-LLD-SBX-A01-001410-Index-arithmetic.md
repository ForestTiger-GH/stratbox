# LLD-SBX-A01-001410 · Index changes, weights and chains

**Monthly indices of 90 and 110 do not determine the direction of their combined change.** This proposed [index decision](../../../02-What/01-Stratbox/01-Statistical-objects/16-Index-growth-and-period-comparisons.md#1-two-periods) distinguishes [reported growth, weighted aggregates, chains and quarters](../../../03-How/01-Stratbox/04-Integration-and-calculation/25-Calculating-growth-and-comparing-indices.md). Each result names the base actually supported.

[Direct dependencies](140-Index-arithmetic-dependencies.md#lld-sbx-a01-001410) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m01) · [R03](#lld-sbx-a01-001410r03). Decides which aggregate or chain the actual inputs support.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001410r01). Supplies the eligible revision for the selected comparison.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001410r03). Verifies actual additive coverage, units and equivalent weights.
- Contributes [ARC-SBX-A01-000030#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m01) · [R03](#lld-sbx-a01-001410r03). Determines each eligible quarter amount before a quarterly ratio.

## Contents

1. Bind the comparison and operation.
2. Calculate growth or a level difference.
3. Establish an aggregate or endpoint chain.
4. Qualify precision and correction.

## 1. Bind the comparison

### LLD-SBX-A01-001410#I01

**FIXED.** The economic indicator interpreter owns the definition, weighting and meaning of the return. When asked for the publisher's reading require the actual qualified index. A reconstruction receives its own scope, method and evidence. A lost level can defeat reconstruction without invalidating the reported comparison.

### LLD-SBX-A01-001410#R01

Freeze the measure, definition, territory, frequency, price and adjustment basis, unit, weights, actual reporting and comparison intervals, release, revision, precision and permissions. Require the [actual national calendar](133-LLD-SBX-A01-001380-KEP2-calendar.md#lld-sbx-a01-001380r03) or [industrial comparison role](137-LLD-SBX-A01-001400-Industrial-periods.md#lld-sbx-a01-001400r02) and its effective [weights and perimeter](137-LLD-SBX-A01-001400-Industrial-periods.md#lld-sbx-a01-001400r03) as applicable. A previous-period request takes the immediately preceding like interval. Q1 follows Q4 of the previous year. Year-on-year takes the corresponding interval one calendar year earlier. Keep distinct publication roles even where both bases coincide.

## 2. Establish the numerical question

### LLD-SBX-A01-001410#R02

For a [qualified percent index](135-LLD-SBX-A01-001390-Indicator-tokens.md#lld-sbx-a01-001390r02) I at scale one with equality at 100 compute signed growth I − 100 percent exactly. Preserve the source and status. A reported 100 gives zero, a reported zero gives −100% and a blank gives no estimate. An evidenced fraction 1.035 normalizes to 103.5 before subtraction. An already stated growth of +3.5% needs no such operation. Exclude shares and percentage-point movements.

For compatible levels convert both to the same units without rounding. Subtract earlier B from later A. For B > 0 return relative growth 100 × (A − B) / B when requested. A verified B = 0 leaves a supported difference and an undefined relative change. A negative base lies outside this positive-base rule. Current-price growth cannot supply an independent comparable-price volume claim.

For like rates use later less earlier in percentage points when requested. From 2% to 5% this gives +3 points. Dividing 105 by 102 instead compares two indices and cannot establish output movement across incompatible bases.

## 3. Establish the requested scope

### LLD-SBX-A01-001410#R03

For an authorized additive reconstruction require disjoint, exhaustive, compatible measured quantities Aᵢ and base quantities Bᵢ in common units. Require positive total base. Compute 100 × sum(Aᵢ) / sum(Bᵢ). With exact compatible component indices Iᵢ and strictly positive Bᵢ the same result equals sum(Iᵢ × Bᵢ) / sum(Bᵢ) by substitution. Without actual bases or equivalent weights with a justified method, leave the aggregate open. Industrial weights need their own applicable rule. An average wage needs the appropriate exposure and averaging method.

For an endpoint chain require every successive exact ratio on one positive level with matching adjacent endpoints, comparable definitions and no unresolved method change. Multiply the factors Iᵢ / 100 and return 100 times the product. The common intermediate levels cancel. A missing link prevents an exact chain. This comparison of endpoints cannot substitute for a comparison of period totals.

For a quarter reconstruction use the [quarter qualification](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) and [exact subtraction](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r03) only on eligible cumulative amounts on each side. Require the same quarter definition and a positive resulting base before forming the index. Never subtract cumulative percentages or substitute a single month.

## 4. Preserve uncertainty and display

### LLD-SBX-A01-001410#R04

**BOUNDED_OPEN.** Use exact supported inputs or an expressly qualified approximation. For rounded positive links with justified nonnegative factor enclosures multiply the lower endpoints together and the upper endpoints together and scale by 100. Preserve possible exclusions. These products give an enclosure even with dependence. A missing bound cannot support stated exactness. Preserve unknown direction where admissible results straddle equality.

Retain exact decimals and fractions. Apply analytical thresholds before display unless the display is the question. For p nonnegative requested places, default two, multiply the absolute fraction by 10 to the power p and take quotient and remainder. Increment when twice the remainder exceeds the denominator, or on equality with odd quotient. Restore the sign, retaining the underlying direction of a displayed zero. Bound p, intermediate digits, links, reference reads and time. A stopped product is incomplete. Follow [affected uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) after changed weights, notes, bases or later observations.

### LLD-SBX-A01-001410#V01

Indices 90 and 110 with base quantities (1, 3), (3, 1) and (2, 2) yield 105, 95 and 100. As successive exact links 110 then 90 instead give 99. Two rounded hundreds can hide links of 99.8 each or 100.2 each. Their endpoint indices are 99.6004 and 100.4004.

### LLD-SBX-A01-001410#V02

Prior Q1 and Q2 of 100 and 100 against current 100 and 110 give a March cumulative comparison of 100, a June cumulative 105 and Q2 of 110. Replace the prior amounts by 300 and 100 and current by 300 and 120. March and June still give 100 and 105. Q2 now gives 120.
