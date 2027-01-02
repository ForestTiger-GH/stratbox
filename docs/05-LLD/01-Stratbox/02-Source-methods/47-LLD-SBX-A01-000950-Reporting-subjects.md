# LLD-SBX-A01-000950 · Bank and group reporting positions

**Bank 7 and group 7 are distinct reporting subjects. Bank 007 and bank 7 repeat one subject.** This proposed [roster and field decision](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#3-banks-and-groups) resolves the [effective selection](../../../03-How/01-Stratbox/01-Discovery-and-preparation/23-Selecting-reporting-forms-banks-and-groups.md) for a particular form and preserves the exact evidence of absence.

[Direct dependencies](48-Reporting-subjects-dependencies.md#lld-sbx-a01-000950) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R01](#lld-sbx-a01-000950r01). Decides the effective subject roster and permitted field set by form.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R02](#lld-sbx-a01-000950r02). Binds typed registration and dated position.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-000950r02). Qualifies reporting continuity across selected populations.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R03](#lld-sbx-a01-000950r03). Resolves the actual member and inspected field evidence.

## Contents

1. Resolve the effective roster.
2. Establish identity and continuity.
3. Match the form and financial field.
4. Distinguish an absent subject from a missing amount.

## 1. Identify the selected subjects

### LLD-SBX-A01-000950#I01

**FIXED.** The banking interpreter returns an ordered, accepted population and a position decision for each selected [form issue](45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r04). A scoped registration, its presentation label and its membership of a consolidated group are separate facts.

### LLD-SBX-A01-000950#R01

Resolve all options by form before inspecting reported values. Reject an unknown form override. An explicit per-form selection replaces the general selection there. Reject ineligible subjects in that override. For general options disclose any ignored subject type. Distinguish omission from a supplied empty selection. An empty required selection fails.

| Form | Eligible types and order |
| --- | --- |
| 101, 102, 123, 134, 135 | Banks |
| 802, 803 | Consolidated groups |
| 805 | Explicit banks alone, groups alone or groups followed by banks when both are supplied |

**BOUNDED_OPEN.** Allow explicit lists or accepted defaults. For a workbook with defaults enabled use the applicable identified roster only for an omitted selection. On 805 with neither type specified use the group roster. An explicit bank selection on 805 does not bring in default groups. Preserve order within a type. Show effective entries, origin, ignored options, roster edition and scope. Require acceptance of any default before reliance. A new roster requires renewed review.

### LLD-SBX-A01-000950#R02

Compare decimal registration digits as positive integers within type. Preserve the observed token. Reject zero, invalid syntax, unsupported interpretation and repeated (type, number) keys even under alternative spelling. Require nonempty distinct labels within a labelled form under the agreed presentation convention. Resolve collisions before issuance without merging keys. Renaming or reordering preserves membership but changes the presentation.

For comparisons check effective dates, reporting scope, continuity, transfers, entries, exits, reorganizations and actual group membership in the dated reference. Require supported correspondence of every relevant predecessor for a fixed population. A registration number or a current list cannot prove earlier membership or national coverage. Preserve qualified levels on their own populations if continuity is unresolved.

## 2. Establish the observation

### LLD-SBX-A01-000950#R03

For an active financial observation resolve the member, physical position and source field under the original issue. Use `REGN` for banks and `REGN_GKO` for groups. For 805 identify the actual subject type before reading the registration. Require the [physical replay conditions](51-LLD-SBX-A01-000970-Form-replay.md#lld-sbx-a01-000970r04) if the observation depends on reconstruction. A participant register can identify an entity without supplying any amount.

| Form | Key within subject and date | Reading to establish |
| --- | --- | --- |
| 101 | `PLAN`, `NUM_SC`, `A_P` | Opening, turnover or closing channel with its window |
| 102 | `CODE` | `SIM_ITOGO` or the applicable `SIM_ITOG` or `SIM_R` variant for the verified interval |
| 123 | Capital code `C1` | `C3` stock |
| 134 | Published field `C1` | `C3` stock with explicit basis |
| 135 | Section 3, `C1_3` | Actual `C2_3` percentage |
| 802 | `STR` | `VSEGO` stock, with any `KORR_P`, `KORR_M` and `KORR_GR` kept separately |
| 803 | `RAZDEL` and `STR` | `KORR_P`, `KORR_M` and `VSEGO` on a supported interval and explicit basis |
| 805 | `NAME_NORM` or `C1_3` | Actual `FAKT_ZN` or `C2_3` percentage under that layout |

Bind the complete designation, selected revision, encoding, identifier interpretation, perimeter, number convention, [actual time basis](45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r03), original unit, scale, precision, status and permitted value. Check thousands of rubles for the modeled monetary fields of 101, 102, 123 and 802. Resolve aliases under the effective layout. Two plausible fields require a decision even if the printed numbers match. Keep the native basis and restrict an unsupported modeled use.

### LLD-SBX-A01-000950#R04

First establish the issue and the coverage of the relevant active subject population. If verified complete, a key with no matching subject is absent for this issue. If subject presence is known, check coverage of the requested row role and its actual field. Return missing row only with sufficient evidence. Keep blank, unreadable, withheld, disputed and verified zero distinct. An unresolved member, failed issue or unattempted position cannot prove absence.

Use separate bounded indexes for typed registrations and active field positions. Check duplicates before selecting. Bound registration length, rows, links to dated references and inspection time. An unfinished pass holds any unproved uniqueness or absence claim. Preserve a new absence on the replacing issue. [Review affected prior uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) without silently filling from another revision.

### LLD-SBX-A01-000950#V01

Request banks 007 and 7 for 805. Reject the duplicate. Select group 7 and bank 007. The two remain distinct, in that order. Give them one display name. A labelled book must resolve the collision while the two underlying positions stay distinct.

### LLD-SBX-A01-000950#V02

The selected May replacement drops bank 7 and retains bank 8. Full active coverage can establish absence of bank 7 and still supply a supported amount for bank 8. Remove one required member from the inspection. The earlier conclusion of absence now lacks support. The previous May number remains attributable to its own issue.
