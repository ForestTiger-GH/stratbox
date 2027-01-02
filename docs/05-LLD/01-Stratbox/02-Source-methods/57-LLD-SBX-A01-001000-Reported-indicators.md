# LLD-SBX-A01-001000 · Actual percentages and consolidated balances

**Five identical titles can identify five different balance positions.** This proposed [direct reading](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#1-actual-percentages) resolves [the actual percentages on 135 and 805 and reported group balances on 802](../../../03-How/01-Stratbox/04-Integration-and-calculation/16-Reading-direct-indicators-and-signed-adjustments.md). It preserves the native fields and establishes no regulatory judgment.

[Direct dependencies](58-Reported-indicators-dependencies.md#lld-sbx-a01-001000) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R03](#lld-sbx-a01-001000r03). Determines direct reporting fields, order and consolidated statement hierarchy.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-001000r01). Resolves the actual direct observation and subject.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001000r02). Qualifies the comparison of the two percentage positions.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001000r04). Controls combined exposure across the application views.

## Contents

1. Establish one direct position.
2. Resolve a percentage code.
3. Walk the balance hierarchy.
4. Preserve coverage across views.

## 1. Bind the actual observation

### LLD-SBX-A01-001000#I01

**FIXED.** The form interpreter reads the eligible publisher field. The model identifies the observation under a named definition. The source remains independently addressable. No arithmetic with an adjacent field can replace a required direct position.

### LLD-SBX-A01-001000#R01

For each [typed registration](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r02) bind form, original occurrence, source revision, dataset and active [field](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r03), native date, perimeter, definition, code, measure, valuation, unit, status, precision and applicable notes. Require a single established reading for each position. Preserve original code and transformations. Distinguish an absent subject, missing position, blank, withheld, disputed and verified zero. A second reading on a different revision needs its own assignment.

## 2. Read percentages

### LLD-SBX-A01-001000#R02

Expand the [two percentage sets](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#1-actual-percentages) independently by form. For 135 use bank section 3 actual `C2_3` on `C1_3`. For 805 select the bank or group and the admissible pairing of `NAME_NORM` or `C1_3` with `FAKT_ZN` or `C2_3`. Check the actual layout before applying the mapping.

Preserve case, spacing and original letter evidence. Within the approved identifier layout recognize the reviewed Cyrillic counterpart of H, normalize case to H and ignore supported spacing variations. Map `H20_2` and `H20_4` to `H20.2` and `H20.4` respectively. Admit only an exact resulting member of that form's set. An extra alias occupies the same bucket and needs resolution. Require 13 unique positions for a complete 135 reading and seven for 805. Never borrow a similarly named code from another form.

Preserve the percentage level. A supported 11.45 is 11.45 percent. For two comparable levels calculate later less earlier in percentage points with exact decimal arithmetic. Verify the common definition and measurement terms before interpreting any difference.

## 3. Read the group statement

### LLD-SBX-A01-001000#R03

For 802 use the group `REGN_GKO` and exact `STR` position. Require the `VSEGO` stock on the reporting day in thousands of rubles. Keep optional `KORR_P`, `KORR_M` and `KORR_GR` as separate observations. A missing optional correction can leave a supported total usable. A blank total cannot be rebuilt from the corrections. A balance change cannot establish issuance.

Read the [explicit statement directory](../../../02-What/01-Stratbox/01-Statistical-objects/07-Reported-form-indicators-and-adjustments.md#2-group-balance-on-form-802) in root order. Within each root retain declared child order and place each listed grandchild under the declared child sharing its first two code components, in the listed order. Require every referenced parent to exist exactly once. A dash in that directory identifies no listed descendant. It has no numerical interpretation. Establish the corresponding source meaning and label for each position. Never generate an extra line from the apparent sequence of codes.

### LLD-SBX-A01-001000#R04

**BOUNDED_OPEN.** Use named positions, a root overview or the complete hierarchy under the order. Enumerate and check distinct roots, children and grandchildren independently. Require 34, 44 and eight respectively with the exact parent relations for a complete 802 result. A root-only overview intentionally omits 52 descendants. The full view includes the expected slots and any finding of absence. A disclosed subset need not exhaust its parent. Read line 14 independently of all asset components.

Use a bounded index on the exact form and code within the selected subject and occurrence. The three complete directories together have 106 positions before subject and date expansion. Bound observations, alias work, display alternatives and supporting checks. A partial scan cannot establish complete assignment. Apply [correction reach](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) separately to each affected role and view. Enforce release restrictions also on reconstructed differences and labels.

### LLD-SBX-A01-001000#V01

Receive both `H20_2` and `H20.2` at one 805 position. Six other expected codes make eight rows but the competing pair still needs resolution. After a supported selection of 11.45 percent and a comparable later 11.95 percent, the change is +0.50 percentage points. A new measurement basis reopens the comparison.

### LLD-SBX-A01-001000#V02

Line 14 reports 100 and an adjustment of 20. The direct answer is 100. Exchange two amounts at 4.3 and 5.4 while preserving the shared digital financial asset title. The roots may stay unchanged. Compare the full keys including valuation and preserve those two positions alongside 6.6, 15.7 and 16.7. Moving 6.2.1 to 6.1 also fails even if the 86 amounts survive.
