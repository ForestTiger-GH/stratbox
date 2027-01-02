# LLD-SBX-A01-001200 · SME register snapshots and control scope

**The same seven visible counts can require seven or nine source fields.** This proposed [SME register reading](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#1-choose-a-class-and-size) determines the [required controls](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/12-Validating-SME-register-counts.md) from the original question before expanding the evidence. It preserves any conflict that disappears from a reduced table.

[Direct dependencies](98-SME-controls-dependencies.md#lld-sbx-a01-001200) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000070#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m01) · [R02](#lld-sbx-a01-001200r02). Derives the required control population from the original output request.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001200r01). Qualifies the dated issue before response matching.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-001200r01). Preserves the dated level and native subject identity for subsequent matching.

## Contents

1. Confirm the snapshot.
2. Select roles and direct controls.
3. Decode the counts.
4. Distinguish validity and coverage.

## 1. Confirm the snapshot

### LLD-SBX-A01-001200#I01

**FIXED.** The register interpreter owns the dated population and qualification of the reported counters. A unit is one registered SME subject. Keep entrepreneur and legal-entity roles distinct. The legal SME subtotal cannot replace all entities in 1-YUR.

### LLD-SBX-A01-001200#R01

Resolve the [specific register material](93-LLD-SBX-A01-001180-Register-material.md#lld-sbx-a01-001180r01). Require a nonempty collection and complete examination of the date and identity fields within authorized bounds. Check every `stat_date` against the selected day, month, year and midnight. This representation establishes no publication time. A different day outside the visible subset still prevents a single-snapshot conclusion.

Require integer `cnt_level`. At level 0 require `ssrf` in text with one to three decimal digits. Preserve leading zeros. For level 1 use the district name and for level 2 the country name. Require a usable label at every level. Prefer nonempty `cnt_name` and retain `name` and any disagreement. Key by native issue, level and code or applicable label. Reject duplicate identities and unresolved conflicts. A later [territorial assignment](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) still needs an independent dated perimeter.

## 2. Establish obligations before projection

### LLD-SBX-A01-001200#R02

Resolve class and size separately against the [member and alias table](../../../02-What/01-Stratbox/02-Publisher-coverage/14-SME-register-counters-and-controls.md#1-choose-a-class-and-size). In this series `mini` means small and `normal` means medium. Micro alone can denote M04, M07 or calculated M10. Require a definite selection. M01 through M09 are reported. Reserve M10 through M12 for calculations with their own operands.

**BOUNDED_OPEN.** Use standard evidence by default or an expressly chosen regional R4 for the seven eligible subject roles. Keep the requested output set S unchanged while collecting supports. Add separately commissioned controls in either case.

| Control | Trigger on the original standard S | Required reported equality |
| --- | --- | --- |
| Q1 | Any of M02, M04–06 | M02 = M04 + M05 + M06 |
| Q2 | Any of M03, M07–09 | M03 = M07 + M08 + M09 |
| Q3 | All of M01, M02 and M03 | M01 = M02 + M03 |
| Q4 | M01 | M01 = M04 + M05 + M06 + M07 + M08 + M09 |

For R4 require Q4 even for one returned field. A wider requested role outside R4 needs its appropriate profile. For each required check include all named operands once in the evidence set. Never re-trigger the table from operands added solely as support. Additional required checks can need material outside the retained projection. Carry known conflicts even outside the mandatory checks.

## 3. Read the actual token

### LLD-SBX-A01-001200#R03

Record original keys before filtering. Keep each row, field, literal, edition, role and state. Distinguish absent key, null or empty count, protection mark, invalid reading, excluded present field and verified number. Retain an unknown field as a finding. Resolve contradictory aliases before attribution. A dash, ellipsis or x used for protection stays withheld.

For the reference JSON require an exact integer token within 0 to 999999999999999999 inclusive or a canonical unsigned decimal string in that range. The string is a single zero or one to eighteen digits starting with 1 through 9. Reject Booleans, fractional values, signed or padded strings and inexact conversions. Preserve the integer even beyond the exact range of a floating reader. Check the original representation under the declared byte and numeric limits.

## 4. Evaluate the actual controls

### LLD-SBX-A01-001200#R04

At each matching geography, issue, perimeter and edition subtract the right side from the left in exact signed integers. A missing, disputed or protected operand leaves direct verification unavailable. Zero difference passes the arithmetic. A nonzero difference records the conflict, actual operands and expected left side. Preserve sums even above the source token limit. When all four differences are available require d4 = d1 + d2 + d3. A failure of this relation calls the control calculation itself into question. Do not repair published totals with calculated values.

Compare actual and expected level, territory and field combinations. Report requested values, required check outcomes, known conflicts and wider publication coverage independently. Require each mandatory check and all requested positions for an unqualified answer. On interruption retain only established findings, identifying any incomplete whole-snapshot test. With n rows a complete response requires n date and identity checks, up to 9n inspected counters and up to 4n direct equality checks. Bound distinct identities, actual unknown fields, time and retained evidence separately.

### LLD-SBX-A01-001200#V01

For standard M04 require four fields. With R4 require seven. Add explicit Q1 to R4 and require eight. Request M01 and M04 through M09 under the standard profile and require all nine with Q1, Q2 and Q4. Q3 remains an additional check unless commissioned or triggered by the original three totals.

### LLD-SBX-A01-001200#V02

Take legal sizes 6, 3, 1 and entrepreneur sizes 5, 4, 1 with published totals 11, 9 and 20. The differences in order are +1, −1, 0 and 0. Neither passing total resolves the subtotals. Six maximum valid count tokens can sum to 5999999999999999994. A territory code `01` is valid text and an invalid count string.
