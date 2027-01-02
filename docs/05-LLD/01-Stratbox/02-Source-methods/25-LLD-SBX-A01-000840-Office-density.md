# LLD-SBX-A01-000840 · Stationary offices per resident

**A correct-looking density can hide two duplicated populations.** This proposed [January measurement](../../../02-What/01-Stratbox/01-Statistical-objects/02-Office-network-change-and-density.md#3-which-january-inputs) binds [stationary offices per 100,000 permanent residents](../../../03-How/01-Stratbox/04-Integration-and-calculation/11-Calculating-office-network-change-and-density.md) to the underlying counts. It also specifies the display of an office change percentage.

[Direct dependencies](26-Office-density-dependencies.md#lld-sbx-a01-000840) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R03](#lld-sbx-a01-000840r03). Computes the qualified network rate or percentage with its exact basis.
- Contributes [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R01](#lld-sbx-a01-000840r01). Establishes the dated permanent resident stock and its perimeter.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000840r01). Resolves competing issues at the specified cutoff.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-000840r02). Compares the two qualified measurement populations.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-000840r04). Controls inference from combined application answers at release.

## Contents

1. Establish the two native readings.
2. Prove coverage on each side.
3. Compute and display one exact fraction.
4. Qualify the delivered answer.

## 1. Resolve the January inputs

### LLD-SBX-A01-000840#I01

**FIXED.** The banking interpreter decides fitness for the requested rate. The population interpreter identifies the actual stock of residents. For each requested year and territory accept only a supported simultaneous pair or return the independent status of each operand. An unresolved rate need not invalidate either native observation.

### LLD-SBX-A01-000840#R01

Freeze year, native 1 January, territory, perimeter, unit, source roles, use, allowed revisions, availability event and cutoff. Require the [territorial stationary classes](21-LLD-SBX-A01-000820-Office-counts.md#lld-sbx-a01-000820r02) and [verified contributions](21-LLD-SBX-A01-000820-Office-counts.md#lld-sbx-a01-000820r03) for that day in a single eligible Bank of Russia `OFFICES-REG` issue per direct reading. A zero needs every required term. Reject a bank capture, nearby observation, combined service total or substituted mobile or representative count. A first-day stock displayed at the prior close retains its native January date.

Take the Rosstat bulletin or operational population series. Bind the actual publication, status, edition, locality mapping, observation date, resident definition and reported precision. Require an exact positive integer stock of permanent residents in persons on the same 1 January and perimeter. A reported value in another scale qualifies only if the exact person count is recoverable. Exclude annual means, households, estimates for another day and unresolved mappings. Preserve competing readings until the [selection rule](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04) resolves them.

Apply the [availability decision](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) separately to both publications and required correspondence. A late population issue can support a subsequent reconstruction while leaving an earlier decision unsupported.

## 2. Establish two partitions

### LLD-SBX-A01-000840#R02

**BOUNDED_OPEN.** Use a direct pair for the published territory or a separately requested and evidenced reconstruction. Start from the independent target perimeter. For each operand separately require the [complete partition test](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r03) on its own actual contributions. Check repeated assignments within a territory as well as a parent included with its children. The two partitions may have different components if their common coverage is established. Resolve time, unit and applicable classification for each contribution. Hold a contested side even if the rate would be unchanged.

After both checks sum offices exactly as O and persons exactly as P. Require O ≥ 0 and P > 0. Preserve totals and each inclusion. An unweighted average of local rates gives each area the same weight regardless of population.

## 3. Calculate once

### LLD-SBX-A01-000840#R03

For density take a = 100,000 × O and b = P. For network percentage change take a = 100 × (later − earlier) and b = earlier under the qualified change decision. Require b positive. Retain the signed fraction, original counts, multiplier and unit. Compare a/b to a threshold c/d with d positive by comparing ad and bc. Use display values only for an explicitly displayed comparison.

For a requested nonnegative integer precision k, default two, compute q and r from the integer division of |a| × 10^k by b with 0 ≤ r < b. Increase q once if 2r > b or if 2r = b and q is odd. Restore the sign, place the decimal point k digits from the right and retain trailing zeros. Show a zero magnitude without a minus sign. Preserve the underlying sign and distinguish exact from rounded zero. Reject negative or nonintegral precision. Bound input digits, products, work for 10 to the power k and display length before expansion. On overflow or exhaustion withhold the affected representation and give the supported fraction within rights. Never reduce k silently.

## 4. Carry evidence

### LLD-SBX-A01-000840#R04

For every requested position give the supported result or the applicable limitation. Preserve count and population origins, classifications, native dates, issues, perimeter, correspondence, control scope, arithmetic and revision basis. Check those facts on a direct [compact record](05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r02) and at the end of a [pinned Universe read](../04-Plan-and-value-lifetime/07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r05). Require harmonised inputs on the latter route. A partly read selection cannot justify complete coverage.

Review [uses of changed operands](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) even when the display survives. Retain the [previous forecast selection](../../../02-What/02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md#2-what-the-author-stands-behind) under its original terms. A desktop or short mobile answer must carry the decisive limits or restrict the supported use. At release examine possible inference by subtraction with other available answers. Apply [evidence limits](../05-Selective-recomputation/13-LLD-SBX-A01-000310-Evidence-for-a-bounded-question.md#lld-sbx-a01-000310r04) and the effective application disclosure decision. Preserve the constrained scope without revealing a protected small cell.

### LLD-SBX-A01-000840#V01

January 2022 requires six stationary terms. January 2023 requires three. One and three offices respectively per 160,000 persons give 0.625 and 1.875, displayed as 0.62 and 1.88. The first exceeds 0.62. One office per 25 million displays 0.00 with a positive exact rate. A verified zero displays identically.

### LLD-SBX-A01-000840#V02

Eight offices per 45,000 people and 22 per 105,000 give 30 per 150,000 or 20.00 per 100,000. Include the parent again on both sides. The displayed rate stays 20.00 while R02 rejects both totals. Supply the parent on the population side alone in place of its children. This can pass if the target coverage and dates agree.
