# LLD-SBX-A01-002000 · A regional lead from two quarters

**Subtract the two quarterly flows after qualifying each one.** This proposed [worked personal indicator](../../../02-What/01-Stratbox/03-Operation-contracts/21-Defining-a-personal-indicator.md#3-what-should-the-example-show) applies the [distinct-territory definition](../../../03-How/01-Stratbox/01-Discovery-and-preparation/30-Defining-a-personal-indicator.md) to cumulative figures. A June difference alone measures the lead since the reset.

[Direct dependencies](28-Regional-lead-dependencies.md#lld-sbx-a01-002000) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000120#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m01) · [R04](#lld-sbx-a01-002000r04). Distinguishes the signed lead from a separately defined relative premium.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002000r01). Checks the actual eligible territories and correspondence of amounts.
- Contributes [ARC-SBX-A01-000030#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m01) · [R02](#lld-sbx-a01-002000r02). Returns each direct quarter on the prepared cumulative selection.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-002000r03). Computes the ordered difference in one compatible monetary unit.

## Contents

1. Bind the two territories.
2. Close both quarter decisions.
3. Return the ordered lead.
4. Distinguish the adverse cases.

## 1. Prepare the pair

### LLD-SBX-A01-002000#I01

**FIXED.** The indicator owner decides whether the ordered pair meets the lead definition. The quarter evaluator decides each individual quarter on its own evidence. A valid number for one territory can survive failure of the pair.

### LLD-SBX-A01-002000#R01

Freeze the [definition and allowed choices](25-LLD-SBX-A01-001990-Indicator-definition.md#lld-sbx-a01-001990r02). Require exactly one first and one second role, distinct effective territories on the applicable perimeter, a common year and quarter, same additive economic quantity, compatible population definitions, valuation, unit, calendar, reset convention and revision policy. Resolve actual territory identities and any applicable [dated correspondence](../02-Source-methods/03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) before testing distinctness. Different aliases, files or values for one territory still fail.

Select each source under the requested information boundary. Preserve series and positions separately by role. An all-territory coverage control can govern a broader comparison. Apply it here only when this pair is actually in its mandatory scope. A different unavailable member cannot defeat the pair solely because both readings appear in the same table.

## 2. Establish two flows

### LLD-SBX-A01-002000#R02

For each role issue a distinct [direct quarter selection](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01). For the second quarter require the compatible calendar-year reset, the full cumulative through 31 March, the full cumulative through 30 June and evidence that the earlier subtotal used by the selected later issue is unchanged or consistently restated. Require that relationship within each territory. Comparing A's March with B's June tests no such inclusion.

Preserve each [quarter disposition](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) with its actual offending position. A successful answer supplies its exact base-unit difference and precision. A refusal supplies no operand. An interrupted direct invocation supplies no completed answer. Retain the safe disposition of the independent sibling where authorized. The pair cannot rewrite a quarter's refusal priority or synthesize an omitted operand from the desired gap.

## 3. Combine the two answers

### LLD-SBX-A01-002000#R03

On two eligible comparable results let F and S be the amounts for first and second. Return F − S in the stated unit. This difference is signed even where each constituent flow is restricted to nonnegative values. Convert base units exactly before the reporting scale. Preserve both underlying selections and all four boundary roles for a second-quarter reconstruction.

Under the [quarter allowance rule](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r04), for intervals [f0,f1] and [s0,s1] use the enclosure [f0 − s1,f1 − s0]. A strict lead requires positive lower bound or separate proof over all feasible assignments. Unknown precision can leave the nominal arithmetic supported while the underlying direction is open. Apply no independent rounding to the two flows before subtraction.

### LLD-SBX-A01-002000#R04

**BOUNDED_OPEN.** Use the selected ordered pair, reverse it or bind another eligible pair. Reversal exchanges the actual roles and negates the gap. It preserves any zero but cannot establish equality of the underlying series. Bound work to two qualified selections for one trial plus their actual preparation and controls. On changed evidence revisit the specific affected quarters and the paired conclusion.

For a proposed premium over S require a different approved definition with S positive. Report 100(F − S)/S percent only under its own domain and evidence. A separately saved result retains the original lead and its method.

## 4. Challenge the calculation

### LLD-SBX-A01-002000#V01

In millions A has 100 then 260. B has 90 then 240. The eligible flows are 160 and 150. The ordered lead is +10 and the reverse −10. The cumulative June lead is +20 because it still includes the March lead of +10. Re-expressing both amounts in thousands gives the same economic lead of +10,000 thousand.

### LLD-SBX-A01-002000#V02

End B on 29 June and the full close fails. Remove B and retain A's 160 where independently qualified. Submit A twice and the distinct-role check fails before a zero lead can be admitted. With two genuinely distinct eligible flows of 160 each the supported lead is zero.
