# LLD-SBX-A01-001510 · Portable population rows and common origin

**One verified table can answer a regional question while a requested common issue remains unproved.** This proposed [population exchange](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#1-collection-and-filenames) specifies how to construct and reopen [compact statistical rows](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/20-Preparing-compact-population-tables.md) at their actual scope.

[Direct dependencies](160-Population-exchange-dependencies.md#lld-sbx-a01-001510) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m03) · [R02](#lld-sbx-a01-001510r02). Constructs the role-specific compact body and retains field distinctions.
- Contributes [ARC-SBX-A01-000250#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m03) · [R03](#lld-sbx-a01-001510r03). Verifies actual delivered members and their interpretation.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R04](#lld-sbx-a01-001510r04). Preserves the native identity retained by each statistical row.
- Contributes [ARC-SBX-A01-000190#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m01) · [R04](#lld-sbx-a01-001510r04). Decides admissibility for a fully harmonised edition.

## Contents

1. Bind one of seven roles.
2. Parse the body through its last record.
3. Reconcile source and recipient selections.
4. Decide standalone and integrated use.

## 1. Select the exchange identity

### LLD-SBX-A01-001510#I01

**FIXED.** The population exchange owner constructs the selected table. File verification inspects the actual supplied instance. The scope of common origin is a distinct conclusion from the content of any member.

### LLD-SBX-A01-001510#R01

Resolve [available material](145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r01) before naming it. In `records/russia/authorities/rosstat/population-municipalities/` use a common directory without year subdivisions. For issue year Y as four digits prefix the six stock roles with `Y-01-01_POPULATION`. Append one entry from this table, concatenating literally.

| Scope | Bulletin | Operational |
| --- | --- | --- |
| Region | `.csv` | `-OP.csv` |
| Municipality | `-MUN.csv` | `-MUN-OP.csv` |
| Locality | `-LOC.csv` | `-LOC-OP.csv` |

For the seventh role prefix `_POPULATION-AVG.csv` with the four-digit preceding measured year. Its source is the following bulletin year. No operational or local mean is defined. Reject any other suffix combination as a reference name. A renamed file needs a separate binding to equivalent role, source and specific body. Two revisions can share a name. Preserve the selected instance outside that name.

## 2. Interpret the table

### LLD-SBX-A01-001510#R02

Read valid UTF-8 comma-separated records. Emit one header and the following exact field order. Quote a field containing a comma, double quote or line break with double quotes, doubling each internal quote. Count a line break inside the quotes as content. Accept a complete final record with or without a terminal line ending. Reject a stray quote, unclosed field, extra record of the wrong width or unknown header.

| Scope | Fields |
| --- | --- |
| Regional | `region,total,urban,rural` |
| Municipal | `region,municipality,total,urban,rural` |
| Locality | `region,locality,total,urban,rural` |

Require full nonempty regional labels with inclusion scope and the [qualified path](147-LLD-SBX-A01-001450-Municipal-paths.md#lld-sbx-a01-001450r02) where applicable. Counts are empty or one through thirteen ASCII decimal digits, with a leading zero allowed only for zero itself. No trimming, signs, grouping or automatic scale conversion. Empty supplies no number. Apply the [regional stock](151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r02) or [mean decision](151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r03). Keep precise source absence, status and other common evidence in the [bound context](05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r02) where promised. A table cannot shed a malformed row to achieve conformity.

## 3. Reconcile a selection

### LLD-SBX-A01-001510#R03

For each role construct the expected dated identities and fields independently. Compare through the end by role, territory, qualified path and any necessary occurrence qualifier. Require unique keys, the correct source correspondence, persons, actual basis, components, value states, permitted distinctions and order where promised. Reconcile [physical detail](149-LLD-SBX-A01-001460-Population-blocks.md#lld-sbx-a01-001460r03) separately. For a full regional claim apply the roster and [applicable controls](153-LLD-SBX-A01-001480-Population-controls.md#lld-sbx-a01-001480r02). Include controls held outside the table when required. Report omissions, substitutions, additions, duplicates and changed assignments separately.

At receipt repeat against the [actual readable material](../07-Delivery-and-reader-evidence/23-LLD-SBX-A01-000530-Editable-return.md#lld-sbx-a01-000530r04). Compare the entire requested group and every source association, including channel, year, release, revision, common material and role. A retained singleton cannot discharge another obligation. Verify any claim of preserved selection against the earlier verified instance. A second equally incomplete copy supplies no independent roster.

## 4. Set the reliance limit

### LLD-SBX-A01-001510#R04

**BOUNDED_OPEN.** Return an independently supported table, group or selected projection. A detached recipient with qualified context can read an amount, zero or absence without any sibling, source workbook or running data space. Mark status, census treatment, publication time, code, physical position and reason unknown where unproved. A copy coordinate describes that instance alone.

Apply [supported early harmonisation](05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r03). Direct reporting requires the controls of the selected question. Full [Universe admission](../06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r02) needs the actual dated mappings and definitions. A native local path can remain usable without a longitudinal bridge. Keep subordinate detail outside a subject sum. Bound bytes, row lengths, records, key storage and checks. A partial read cannot prove an entire table. Qualification grants no replacement authority.

### LLD-SBX-A01-001510#V01

Check a quoted name containing a comma, an empty rural field on the last row, 0, 00 and a fourteen-digit count. The first three are representable. The last two numeric tokens fail. Change a single rural zero to empty. Both bodies can parse while the promised selection changes.

### LLD-SBX-A01-001510#V02

Take `2024-01-01_POPULATION.csv` and `2023_POPULATION-AVG.csv` from two different revisions. Both can pass separately. Their joint original claim fails. Substituting a supplementary subject for one of 87 required subjects can preserve width, row count and balances. R03 detects the missing identity.
