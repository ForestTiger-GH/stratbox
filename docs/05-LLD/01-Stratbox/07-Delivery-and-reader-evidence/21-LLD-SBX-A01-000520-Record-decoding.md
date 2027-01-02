# LLD-SBX-A01-000520 · Decoding records across fragments

**A chunk boundary is never a record boundary by itself.** This proposed [record profile](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#3-which-text-did-the-reader-recover) reads the [fragmented table](../../../03-How/01-Stratbox/02-Collection-and-decoding/05-Resolving-members-and-reading-companions.md) with quoted notes, decimal commas and fixed-width identifiers. It returns confirmed records, unfinished state and the exact supported uses.

[Direct dependencies](22-Record-decoding-dependencies.md#lld-sbx-a01-000520) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R02](#lld-sbx-a01-000520r02). Maintains decoding and record state across fragments of one selected input.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R03](#lld-sbx-a01-000520r03). Preserves field identity and qualifications when decoded positions enter statistical use.

## Contents

1. Establish the decoding contract.
2. Resolve quotes, field endings and incomplete input.
3. Convert values without merging identities.
4. Resume at every possible boundary.

## 1. Bind the input

### LLD-SBX-A01-000520#I01

**FIXED for this profile.** The member reader consumes one qualified occurrence in order. Preserve the correspondence between source positions, decoded fields and committed records. Repartitioning identical bytes cannot change admitted content, errors or positions. The input owner selects an explicit profile before relying on its inference.

### LLD-SBX-A01-000520#R01

Require the [selected occurrence](19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02), edition, authorized extent and field definitions. For this test use strict UTF-8 without a signature, vertical bar as field separator, double quotes for quoted fields, doubled inner quotes, and LF or CR followed by LF for a line break. Preserve the actual break sequence inside quoted material. Outside quotes accept either line ending as one record boundary. A bare CR is invalid in this profile. No automatic trimming. The header has exactly Code, Date, Amount and Note in that order. Each body record requires four fields. Retain the original token and half-open byte interval for the field, including its quoting and excluding the next separator, under the retention grant.

Bind limits for input and decoded extent, field length, columns, rows, carried bytes and time. Reject an unbounded allocation before growth. Check available limits again when extending a token. Charge carried material only once for retained occupancy and charge actual reinspection separately.

## 2. Resolve each token

### LLD-SBX-A01-000520#R02

Process complete decoded characters once in source order. Carry an incomplete multibyte sequence to the next fragment. Hold a pending CR until the next character resolves the ending. Report a decoding or ending defect only on incompatible continuation or confirmed final input. Keep the token state, partial field, committed fields of the current row, original offsets, line position and whether a record has begun.

| State | Quote | Separator | Complete line break | Other character |
| --- | --- | --- | --- | --- |
| At field start | Enter quoted | Finish empty field | Finish empty field and row | Append and enter plain |
| Plain | Invalid | Finish field | Finish field and row | Append |
| Quoted | Enter after quote | Append | Append the actual ending | Append |
| After quote | Append one quote and resume quoted | Finish field | Finish field and row | Invalid |

Finishing a field enters field start. Finishing a row checks the field count and header or body role, records its outcome once, and resets the row. The first consumed token opens a record, including an empty field or a line break. A completed line ending alone at the end of a record creates no additional row on finalization. A blank line in the middle forms a one-field row and fails this profile.

At a fragment boundary keep all states. At proven end reject an incomplete character, pending CR or unclosed quoted field. In plain or after quote finish the field and the row. At field start after a final separator finish an empty last field and the row. At an untouched new record do nothing. Require a validated header even for a table with no body. A structural defect stops the affected traversal. Do not recover a later boundary by guessing where an unmatched quotation ended.

## 3. Preserve field meaning

### LLD-SBX-A01-000520#R03

For this profile Code is an exact two-character decimal identifier using digits 0 through 9. Preserve leading zeroes. Date uses two digits each for day, month and year, separated by slashes, in that order. Expand the year into 2000 through 2099 and validate the Gregorian date. Amount is either the exact absent marker NA or an optional minus followed by one or more digits, optionally followed by a comma and at least one fractional digit. No grouping or exponent. Convert by integer coefficient and decimal scale. Keep zero, missing and invalid separate. Note is uninterpreted decoded content. It can contain NA without indicating absence.

**BOUNDED_OPEN.** Other declared conventions require separately qualified profiles. With no authoritative date order preserve alternatives rather than choosing a locale by the device. Before a join compare the qualified raw and decoded identifier relation. A substitution or normalization that collapses distinct unresolved keys prevents the affected grouping. Preserve unambiguous fields and independently proved structural counts. A malformed structural boundary cannot support a full count. When detaching an amount carry the applicable [common context](19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r04).

### LLD-SBX-A01-000520#R04

Checkpoint the exact occurrence and verified byte prefix, next offset, partial decoding and token states, confirmed row identities, profile and remaining limits together. Resume only on the same supported prefix and conventions, checking current authority. If state is missing replay from an earlier confirmed safe boundary within allowance and reconcile any already committed records by occurrence and ordinal. Never append a partial record twice. Protect the unfinished text under the same access conditions as complete records. If retention is unavailable, return the recoverable prefix and the need for a fresh read.

Each token advances the input or produces a bounded finalization. Processing work is linear in examined bytes plus retained output for bounded field conversions. Memory for scanning is bounded by the current record, decoding carry and configured buffers. A cross-record identity comparison consumes its own bounded index or a separately accounted pass. A limit hit returns incomplete examination.

## 4. Exercise boundaries

### LLD-SBX-A01-000520#V01

Read the two-record sample in the procedure. Require code 01, 4 May 2026, coefficient 125 with scale 2 and a first note containing its bar and line break. The second row has 5 May, missing Amount and a quoted A within the note. Split between two inner quotes, within an ending and within a multibyte character. Each resumed result must equal the single-fragment reading. Stop after the first physical line of the note without a final marker. Require continuation. Mark that same prefix final and require the unfinished quotation finding.

### LLD-SBX-A01-000520#V02

End the last row after the third separator. The empty note is valid. Omit that separator and the row is short. Add a terminating break to a complete row and require exactly the same number of records. Substitute a single replacement character for two distinct undecodable identifiers in a separate reader. Reject the resulting identity equivalence.
