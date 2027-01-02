# LLD-SBX-A01-001650 · Annual totals, pace and compound growth

**A 2% rise over one quarter and 8.243216% at an equivalent annual pace answer different questions.** This proposed [annual comparison](../../../02-What/01-Stratbox/01-Statistical-objects/26-Annual-rates-and-compound-growth.md#1-which-annual-question-is-being-asked) separates [measured amounts, repeated flows and compound rates](../../../03-How/01-Stratbox/04-Integration-and-calculation/33-Calculating-annual-equivalents-and-compound-rates.md).

[Direct dependencies](26-Annual-basis-dependencies.md#lld-sbx-a01-001650) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R04](#lld-sbx-a01-001650r04). Establishes the eligible annual interpretation and exact factor.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001650r03). Verifies actual flow duration, spacing and overlapping exposure.

## Contents

1. Decide what was observed.
2. Scale a regular flow.
3. Establish duration and spacing.
4. Calculate an annual factor.

## 1. Bind the annual claim

### LLD-SBX-A01-001650#I01

**FIXED.** The comparison evaluator identifies the native amount, measurement window, horizon, unit and annual convention. A scaled flow or equivalent growth rate supplies no additional observation. A projection based on repetition requires a separately attributed assumption.

### LLD-SBX-A01-001650#R01

Resolve all [economic bases](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r01), including actual dates, exposure, currency, prices, adjustments, prior scaling, population, evidence and revision. Distinguish the following before inspecting displayed labels.

| Question | Required support |
| --- | --- |
| Annual amount | Eligible complete year on the named cycle |
| Trailing twelve months | The specified window ending at the chosen month |
| Change in a level over twelve months | Two comparable closes at the actual requested spacing |
| Growth of annual flows | Two full comparable amounts over corresponding years |
| Published annual rate | The original definition, interval, compounding and publication |

Use the [actual cycle decision](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r04) or the [complete window decision](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r02) as applicable. A trailing year ending in June cannot substitute for an unobserved calendar year. An already annualised quote retains its native terms.

## 2. Establish annual pace

### LLD-SBX-A01-001650#R02

For an eligible unscaled flow measured over one full regular period take its amount F and the declared number m of such periods per year. Under an explicit uniform repetition convention return mF, in the flow unit per year at that pace. Require the period's actual completeness, definition and authorized scaling. For monthly m = 12 and for quarterly m = 4 under this convention. An irregular interval needs its own conversion policy. Reject a closing stock, an already scaled rate or an unsupported partial period. Keep the actual amount available.

## 3. Count the intervals

### LLD-SBX-A01-001650#R03

For comparable positive levels let h be the positive number of regular steps between the actual observation boundaries. Determine m from the effective annual convention. Use exponent m/h. For levels separated by y positive years use 1/y. Count intervals, excluding the starting instant from the step count. Require the actual rule for any fraction of a year, leap treatment or change of calendar. If both representations purport to apply, require agreement on the same horizon.

For flow momentum require like windows and determine the spacing of their ends separately from the length of each window. Establish the [actual overlap](19-LLD-SBX-A01-001620-Window-differences.md#lld-sbx-a01-001620r01). Two consecutive nonoverlapping calendar quarters have one quarter of spacing. Two trailing quarters ending a month apart have one month of spacing and two months in common. Require explicit grounds for annualising the overlapping comparison, including the intended interpretation of repeating a movement between overlapping totals. Without that basis retain only the supported ordinary comparison.

## 4. Return the compound result

### LLD-SBX-A01-001650#R04

**BOUNDED_OPEN.** Use the commissioned regular or elapsed-year convention. Require a positive start b and end x on a comparable ratio scale. Keep the exact ratio R = x/b and positive exponent e. The annual factor is the positive R^e. Return 100(R^e − 1) percent per year. Verify the [requested digits](27-LLD-SBX-A01-001660-Compound-precision.md#lld-sbx-a01-001660r03) from the original expression. Retain the source amount, spacing, convention and actual versus conditional origin.

A missing start, nonpositive endpoint or unsupported interval leaves this positive compound method unavailable. A verified positive base falling to zero can still support [ordinary growth](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) of −100%. Bound horizon, calendar reconstruction, input precision and power comparisons. A computation limit leaves the exact expression where qualified and the unproved digits open. A different evidence boundary starts a new calculation.

### LLD-SBX-A01-001650#V01

A monthly flow of 100 million gives 1,200 million per year at that pace. A quarterly flow of 100 gives 400. A quarterly level from 100 to 102 gives (102/100)^4 = 1.08243216, distinct from a simple addition of four two-percent changes.

### LLD-SBX-A01-001650#V02

The closes of 2024 and 2026 are two annual intervals apart. From 100 to 121 the positive annual factor is 1.1. An intervening close of 80 leaves the endpoint rate at 10% and disproves a claim of uninterrupted growth. With an end of zero withhold this compound rate.
