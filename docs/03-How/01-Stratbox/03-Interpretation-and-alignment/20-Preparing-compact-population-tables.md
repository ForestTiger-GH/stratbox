# Preparing compact population tables

**Keep the statistics small and the evidence recoverable.** A copy with four columns can support a regional quotation while leaving the cause of an empty rural field unknown.

**Target Stratbox procedure.** For the seven CSV variants of [Rosstat population material](../02-Collection-and-decoding/15-Locating-population-tables-by-issue.md). Use the actual selection and the verification promised to the next reader.

## Contents

1. Choose one portable identity.
2. Write and reread the statistical rows.
3. Confirm a single table or a group.
4. Test detached and integrated use.

## 1. Which filename identifies the role?

**A1 · Match the seven examples in [PT-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#1-collection-and-filenames).** Keep related files together under `records/russia/authorities/rosstat/population-municipalities/` in the reference exchange. No intervening year directory is required. For a stock use the January first date of the issue and POPULATION. Add MUN for municipality or LOC for locality, neither for region. Add OP last for the operational channel. Use the indicated hyphens and CSV extension. Never combine both detail qualifiers.

For a mean use the measured year and POPULATION-AVG. Thus `2023_POPULATION-AVG.csv` calls for the 2024 bulletin. There is no operational mean. Match each requested name against channel, applicable layout, role and existence of material. Require a separate binding for a renamed copy.

## 2. Can I recover the last row?

**A2 · Apply [PT-02](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#2-useful-fields) before and after transfer.** Read UTF-8 comma-separated text with one header. Preserve punctuation through ordinary CSV quoting. Require a consistent field count through the end. Use these exact headers.

| Role | Header |
| --- | --- |
| Regional stock or mean | `region,total,urban,rural` |
| Municipality | `region,municipality,total,urban,rural` |
| Locality | `region,locality,total,urban,rural` |

For each present count require one through thirteen decimal digits without grouping, signs or leading zeros except zero itself. An empty field supplies no number. Apply the [regional field and balance checks](../04-Integration-and-calculation/26-Reconciling-population-and-per-resident-measures.md). Preserve a lost source distinction such as dash versus blank in separately bound evidence if required. Reject displaced and malformed fields. Do not recover a rectangle by dropping the damaged row. Keep operational data and repeated issue labels outside the statistical fields.

**A3 · Check [PT-03](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#2-useful-fields) against an independent roster.** Require the full nonempty regional name with the actual inclusion convention. For detail require region and the [qualified local path](19-Resolving-municipalities-and-localities.md) including occurrence qualifiers where needed. Check uniqueness within each role and the source correspondence. Compare the full set of required identities and components through the last row. Substitution of one supplementary territory can preserve 87 distinct names and 87 balanced triples while losing a required member.

## 3. What common origin can I prove?

**A4 · For [PT-04](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#3-one-table-or-a-group) verify the actual body and claimed scope.** A standalone role can support an offline answer without acquiring a sibling, keeping a workbook or opening a data space. Distinguish the selected population from the whole table. Test a renamed copy, changed cell and truncated final row.

For [PT-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#3-one-table-or-a-group) inventory the promised group and bind each role to channel, issue, version, statistical basis and specific source. A stock and a mean from two revisions with apparently matching names form a local combination. They cannot establish one original release. Check independently requested members separately.

## 4. How strong is the detached reading?

**A5 · Repeat the promised check under [PT-06](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#4-what-a-copy-retains).** With only the compact content and qualified context, identify a count, zero or no number and the actual stock or mean. Mark unproved status, census treatment, publication time, code, physical position and reason for absence as unknown. The copied coordinate belongs to the copy.

For a proposed replacement compare exact roles, entities, dates, components, units, states, required distinctions and any promised order. Two reads with the same omitted territory do not establish completeness. Preserve the prior selection within authority. Acceptance alone cannot replace a shared edition.

Under [PT-07](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#5-reuse) harmonise supported roles, codes, person units and dates early. Preserve source evidence and the controls for a selected [direct report](../01-Discovery-and-preparation/16-Choosing-a-statistical-route.md). A local reading can remain valid without a longitudinal mapping. Require full dated and semantic support before [Universe admission](../04-Integration-and-calculation/07-Admitting-a-Universe-edition.md). Never count a locality alongside its containing subject in one regional sum. Verify the [recipient result](../06-Edition-and-delivery/17-Placing-and-correcting-January-population.md) independently.

**FIXED.** The compact fields preserve statistical content. Stronger claims require their actual supporting evidence.

**BOUNDED_OPEN.** Hand over a qualified singleton, a group or a projection. Test the order of suffixes and the member identities within an apparently complete group.
