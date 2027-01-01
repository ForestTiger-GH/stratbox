# Reading, writing and retaining file features

A contributor can generate a workbook of numbers. An analyst supplies a workbook with formulas and attachments. **What does the ability to write a workbook tell the caller about this edit?**

**Target definition IB-1.** Proposed terms for a public service participating in [file work](../../01-Stratbox/03-Operation-contracts/37-Which-file-operation-is-supported.md). These examples describe the scope of a claim when offered.

## Contents

1. What is the direction?
2. Where does interpretation stop?
3. What can cross the edit?
4. What must be available?

## 1. What is the direction?

**IB-01 · Offer.** Identify the supported variant, action, required parts, features and limits for each input and output. Distinguish recognition, structural reading, interpretation for a stated purpose, new production and modification. An object carrier can support [faithful transfer](03-Objects-names-and-reads.md) with no format reader at all.

**IB-02 · Partial coverage.** A workbook reader may recover a stored value while leaving the expression unavailable. A writer may accept a number yet lack any way to create a formula. State the treatment of absent, unsupported, corrupt, protected and unexamined parts within the caller's authority. Preserve the difference between confirmed absence and inability to inspect.

## 2. Where does interpretation stop?

**IB-03 · Text.** State the applicable character repertoire, treatment of undecodable input, field separators, quoting, line boundaries and numerical conventions. Distinguish a stream of individual records from one structured document. A complete first record cannot establish that the remainder belongs to the same valid document.

**IB-04 · Economic context.** Reading XML or a character table alone cannot establish the meaning of an XBRL fact or an SDMX observation. For the former identify the applicable concept definition, context and unit where required. For the latter identify the flow, structure, dimensions and attributes governing the observation. Name the limits of any semantic claim and the definitions still needed.

## 3. What can cross the edit?

**IB-05 · Retention.** Distinguish content interpreted and rewritten, content retained unchanged, authorized replacements, omissions and uncertain features. A contributor can carry an unchanged embedded object while lacking authority or ability to open it. Retention of the object alone offers no assurance about references to a renamed sheet.

**IB-06 · Literal output.** A string beginning with an equals sign can be intended as a label. A receiving editor may treat it as a calculation. State which reading the offered output preserves. If retaining literal meaning for that reader requires different bytes, identify the changed representation and preserve the original evidence under the agreed terms.

## 4. What must be available?

**IB-07 · Conditions.** State the need for repeated access, a particular companion, local space, temporary material, installed features or an outside resolution. A source permitting one sequential pass can be unsuitable for a reader needing an earlier region again. Keep [effective readiness](../02-Compatibility-and-permissions/04-Determining-readiness.md) and authority for side effects separate.

**IB-08 · Outcome.** Report actual coverage, losses, relevant limits and evidence for the next consumer. Distinguish an unavailable reader, a flawed input and an unsupported combination. Apply [the replacement checks](../02-Compatibility-and-permissions/10-Testing-a-change-of-reader-or-writer.md) before extending a former promise to a new reader, writer or destination.
