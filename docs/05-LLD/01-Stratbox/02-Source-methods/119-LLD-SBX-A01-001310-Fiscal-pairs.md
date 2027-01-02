# LLD-SBX-A01-001310 · Comparable fiscal releases

**No differences across zero eligible pairs cannot establish agreement.** This proposed [release comparison](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#3-a-comparison-needs-a-denominator) establishes [the full expected population](../../../03-How/01-Stratbox/04-Integration-and-calculation/22-Reconciling-budget-balances-and-releases.md) before intersecting monthly, quarterly and annual observations.

[Direct dependencies](120-Fiscal-pairs-dependencies.md#lld-sbx-a01-001310) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m02) · [R02](#lld-sbx-a01-001310r02). Accounts for all pairs expected on the selected cadences.
- Contributes [ARC-SBX-A01-000080#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01) · [R01](#lld-sbx-a01-001310r01). Supplies the independently evidenced statement on each side.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001310r01). Establishes compatible measurement and time support.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001310r04). Traces the dependent comparisons of a revised annual observation.

## Contents

1. Enumerate the comparisons.
2. Resolve and count both sides.
3. Preserve signed differences.
4. Reassess the exact comparison.

## 1. Enumerate the comparisons

### LLD-SBX-A01-001310#I01

**FIXED.** The fiscal calculation owner determines comparability on the stated definitions and dates. A repeated observation can support two different comparisons. Each comparison retains its own identity, coverage, direction and decision.

### LLD-SBX-A01-001310#R01

Freeze the releases, left and right roles, revision convention, perimeter, definition, reporting basis, representation, dates, selection rule and information boundary. Resolve each [actual attachment history](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r03) and [measurement band](111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r01) independently. Generate a key for each required line and interval in each comparison family below. Retain the expected roles even where both sides are absent.

| Left | Right | Required common window |
| --- | --- | --- |
| M at March, June, September or December | Q through the corresponding quarter | First of January to the same actual quarter end |
| M at December | Y | The full calendar year |
| Q through the fourth quarter | Y | The full calendar year |

Require the same measurement definition, unit, scale, disposition of revisions and actual dates for the comparison claimed. A deliberately different vintage needs an explicit release comparison with both revisions. A single three-month increment cannot stand in for the cumulative through June. July cannot stand in for June. Never synthesize a missing annual publication from the other two.

## 2. Establish the denominator

### LLD-SBX-A01-001310#R02

For every expected pair retain both candidate lists, occurrences and rejected alternatives. Resolve repetitions on the agreed terms. Collect all applicable reasons. For a disjoint coverage account assign the first applicable category below, keeping the other reasons visible within authority.

1. Outside the prespecified applicability rule, with the rule itself.
2. Both sides absent, only the left absent or only the right absent, where absence is established.
3. Unresolved competition on either side.
4. Unusable or unfinished evidence, including missing values inside identified material.
5. Present but noncomparable operands.
6. Comparable pair with both observed values.

A failed search cannot prove absence. A stopped review retains unfinished evidence and the unexamined population. Record a proved absence on one side and an unknown state on the other without claiming that the other exists. Use the side-specific absence category for the proved gap alone. An unexpected extra candidate still requires review. Report expected, applicable and compared denominators. Require every applicable pair for full comparison.

## 3. Preserve the measured difference

### LLD-SBX-A01-001310#R03

For each comparable pair align the two signed decimal amounts to the same billion RUB scale and compute left less right. Apply the [per-operand precision rule](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r02) to these two values only. Add the absolute error limits if supported. Preserve an unknown allowance otherwise. Count exact agreements and nonzero differences only among actual comparisons. Report separately the relationship of each difference to its allowance. Two rounded tenths permit a combined limit of 0.1. A nonzero difference inside this limit remains observable.

**BOUNDED_OPEN.** Compare qualified originals, issuer displays or a prescribed preview on the same roster. Apply [the selected rounding treatment](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r03) consistently to both sides. A switch of representation changes the comparison identity. Distinguish a separate successful arithmetic reconciliation within each frequency from agreement between them.

## 4. Revise without replacing a source

### LLD-SBX-A01-001310#R04

Index each side by actual body, period, role, rule and controlling evidence. A changed annual figure reopens both its December and fourth-quarter comparisons and all affected uses. Recheck even a stable displayed value when eligibility, precision or definition changes. Keep earlier decisions and [disclosure limits](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r04). A record of conflict grants no permission to overwrite an observation.

Bound the requested pair count, competing observations, reference checks, decimal widths, output and elapsed time. With unique resolved operands, one visit to each expected key suffices after indexing. Charge evidence retrieval separately. A verified subset retains its own denominator and unanswered comparisons.

### LLD-SBX-A01-001310#V01

Three perimeters with three headlines need nine M versus Y and nine Q versus Y pairs for one complete year end. Losing a single annual balance prevents two comparisons. Losing its monthly counterpart too changes one reason to both absent. The two comparison populations still contain nine intended pairs each.

### LLD-SBX-A01-001310#V02

The left side has revenue and the right side only expenditure on an intended triple. One right absence, one left absence and one double absence give no comparable pair. Reporting zero observed differences is accurate only with that empty denominator. It cannot certify consistency.
