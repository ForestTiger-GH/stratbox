# Resolving members and reading companions

**Keep the edition and the selected occurrence together.** Even an exact copy of a table can give a wrong answer under a later code list.

**Target Stratbox procedure.** For supplied documents, archives, side files and extracted records. The example uses an invented product classification.

## Contents

1. Establish the roles of the parts.
2. Select an occurrence and protect its name.
3. Recover rows and identifiers.
4. Carry context with a detached result.
5. Revisit an interrupted or changed reading.

## 1. Which statements need which parts?

**A1 · Start from the claim.** Under [AE-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#1-what-travels-together) identify the containing issue and the authoritative association of each table, schema, note, code list, coordinate definition and supporting member. Include their own versions and periods of applicability. Treat proximity and equal names as candidates. For two rows marked X with 20 items and Y with 30, the first list includes both products. A later one excludes Y. Replacing the list would change the covered total from 50 to 20 with no change in the table.

Under [AE-02](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#1-what-travels-together) separate a count of physical records, a reading of values and a classification. A missing memo containing a possible exclusion holds the affected membership open. Count physical records independently when the table structure establishes that count. State which other uses remain open. Require positive grounds to treat a missing part as irrelevant.

## 2. Which entry is meant?

**A2 · Preserve the path through the material.** For [AE-03](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#2-which-member-did-the-caller-select) bind each container edition, nesting step, occurrence, sheet and selected region. With two entries called May, a request for the second identified occurrence can succeed. An order for the only May fails. Finding one before an interruption leaves uniqueness unsettled unless independent complete evidence resolves it.

Apply [AE-04](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#2-which-member-did-the-caller-select) before any placement. Compare all intended names and existing occupants under the destination's actual equivalence rules. May and MAY may be distinct at source and identical there. Preserve separate occurrence addresses for inspection. Place neither over the other. Permit a mapped copy only if authorized, distinct and traceable in both directions. Check the actual permitted location at the change. Embedded names supply no placement authority.

## 3. Which bytes belong to one row?

**A3 · Apply the agreed conventions before counting.** Under [AE-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#3-which-text-did-the-reader-recover) establish encoding, heading extent, field boundaries, escaping, record endings, date order, number syntax and missing markers by field and section. Consider a four-field table with a vertical bar separator, double quotes for text containing a separator or newline, doubled internal quotes and decimal commas.

```text
Code|Date|Amount|Note
01|04/05/26|1,25|"North | first
visit"
02|05/05/26|NA|"Use ""A"""
```

With day first, years in 2000–2099 and NA reserved in Amount, read two body records, dated 4 and 5 May 2026. Preserve 01, the internal bar and newline, the absent second amount and the quotation marks around A. The first amount is 1.25 in the table unit. Without the date order the first day is uncertain. An unfinished quoted field at the end of a fragment calls for continuation before declaring a malformed document.

For [AE-06](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#3-which-text-did-the-reader-recover) compare identifiers before and after decoding. If two raw codes become the same replacement text, retain the recoverable source positions under their access terms. Withhold the join and affected groups until a reliable reading separates or equates the codes. A count of two rows can still be correct.

## 4. What must travel with a row?

**A4 · Test removal of the container.** Under [AE-07](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#4-how-far-can-the-answer-travel) read a proposed quotation on its own. If the file name alone bound the month and unit, carry that binding once with the [compact extract](../03-Interpretation-and-alignment/02-Preparing-compact-records.md) or restore it from an authoritative association. A renamed file with no such association cannot support the amount as dated. Preserve a reason for absence when it changes the proposed use.

## 5. What survived a change?

**A5 · Compare the basis before resuming.** For [AE-08](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#4-how-far-can-the-answer-travel) match the earlier issue, selection rule, confirmed extent, conventions and companion versions. Apply the [continuation limits](../../03-Engine/03-Submission-and-supervision/14-Resuming-a-conversion-within-its-limits.md). A new member can defeat uniqueness while leaving an explicitly identified earlier occurrence readable on its earlier basis. A changed exclusion can reopen only the claims depending on that rule if independence of the rest is established. Reassess the downstream totals and the quotations already made.

**FIXED.** Recover role, occurrence, meaning and extent before claiming a complete reading.

**BOUNDED_OPEN.** Use full enumeration or a qualified complete directory for uniqueness. Compare an interrupted prefix with a later duplicate and a sole occurrence with two possible code lists.
