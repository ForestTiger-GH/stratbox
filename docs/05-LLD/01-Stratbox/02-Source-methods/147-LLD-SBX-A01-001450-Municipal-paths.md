# LLD-SBX-A01-001450 · Municipal paths and territorial correspondence

**A municipal unit and a populated locality can have the same name and count.** The proposed [local reading](../../../02-What/01-Stratbox/02-Publisher-coverage/23-Municipalities-and-localities.md#1-which-level) preserves the [subject, hierarchy and legal role](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/19-Resolving-municipalities-and-localities.md) needed to resolve one occurrence. A historical correspondence requires further evidence.

[Direct dependencies](148-Municipal-paths-dependencies.md#lld-sbx-a01-001450) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R01](#lld-sbx-a01-001450r01). Resolves the municipal or locality role within the effective parent chain.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R02](#lld-sbx-a01-001450r02). Checks preservation of distinct identities through compact rendering.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R04](#lld-sbx-a01-001450r04). Resolves changes of parent and territory against dated reference support.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R04](#lld-sbx-a01-001450r04). Supplies the source and mapping vintage for the requested cutoff.

## Contents

1. Recover context along the sheet.
2. Build an unambiguous local identity.
3. Preserve codes and homonyms.
4. Decide a historical match.

## 1. Recover the context

### LLD-SBX-A01-001450#I01

**FIXED.** The population interpreter identifies the actual level and role for this publication. A local reading can remain valid after a proposed cross-year join fails. A source row number distinguishes physical occurrences in its own layout only.

### LLD-SBX-A01-001450#R01

Resolve the [dated municipal material and subject roster](145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r02). Traverse the actual sheet in order under verified heading spans. At each row record physical location, merged text, applicable subject, headings, indentation, declared level, legal type, current parents and evidence for the classification. Keep subject entries, group titles, municipalities, localities, totals, notes, exclusions and unresolved material distinct. A number in a group row, including a rural zero, cannot establish that the group is a separate place.

At a new subject clear all prior parents. At a verified parent or sibling close the prior context at that level and below. Attach a detail only to a supported chain of enclosing roles. A merged cell can apply only within its actual extent. Never infer a missing parent from an equal count. With competing parents mark the occurrence and the dependent block unresolved. Resume only from a new independently verified context. A later subject cannot remove the prior uncertainty.

For the municipal role include published municipal districts, municipal and urban okrugs, intracity units, urban and rural settlement municipalities and inter-settlement territories. For locality require evidence of an actual populated place. Under a Moscow or St Petersburg administrative group a city-like name can indicate an intracity municipality. Require the context even with a familiar suffix.

## 2. Establish the identity

### LLD-SBX-A01-001450#R02

Key a native reading by channel, issue and revision, date, subject and perimeter, table role, ordered original parent names and types, local type, original name, supported code where available and any necessary occurrence qualifier. Preserve all literal forms with their positions. Separate a reported parent and child even when one has the entire population of the other.

For a compact qualified path use ` / ` between successive levels and `∕` for a slash inside an original name. Preserve the structured originals independently. Before publication compare all rendered keys within their intended scope back to the original identities. If a literal division slash or another normalization produces a collision, add a verified distinguishing qualifier. If none exists, withhold unique identity. Never recover the source spelling solely by splitting a displayed path.

## 3. Establish code evidence

### LLD-SBX-A01-001450#R03

For bulletin years 2016–2021 and 2024 and operational years 2020–2022 and 2024–2025 expect the TERSON-MO field. Check the actual heading and column order against [the applicable layout](145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r03). Require exact text with original leading zeros. Preserve an absent row code even in a verified code column. Verify any unexpected code system before use. A TERSON-MO value cannot be assumed to be OKTMO.

Keep both uncoded 2013 Adygea homonyms using rows 73 and 74 as local qualifiers in that edition. In 2021 keep both Inkerman occurrences and their original codes `6736500000` and `673650000011000`. Preserve the actual level and path even when a code distinguishes the two.

## 4. Establish correspondence

### LLD-SBX-A01-001450#R04

**BOUNDED_OPEN.** Return the local identity alone or assess a stated correspondence at a dated boundary. For a transfer, split, merger or parent change require the [qualified perimeter bridge](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r04), governing reference editions, effective dates, source and destination memberships and limits of each claim. Check complete disjoint support separately before any aggregation. A matching name, count or similar code cannot establish continuity.

Bound inspected rows, depth, cumulative path length, reference edges, candidate identities and elapsed time. On interruption retain the last established context and its actual supporting occurrences. Reconstruct the parent state under the same evidence on resumption. An unresolved historical match can still leave a permitted local quotation. Revisit dependent labels and comparisons after revised parentage.

### LLD-SBX-A01-001450#V01

River under North District and River under South District each have 720 inhabitants. A join on name and amount gives four possible ordered pairs across two identical editions. Requiring the actual two parent identities leaves two corresponding pairs if the perimeters also agree.

### LLD-SBX-A01-001450#V02

The original names `A/B` and `A∕B` both render as `A∕B`. They cannot share an unqualified key. A parent named A and a child named B instead render with the separator `A / B`. Losing the spaces and original parts can destroy the distinction.
