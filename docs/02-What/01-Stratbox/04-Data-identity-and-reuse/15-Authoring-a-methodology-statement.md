# Authoring a methodology statement

An editor needs to clarify whether a quarterly amount includes every month. **The editor should be able to find one plain text file, read the whole claim and discover which results a change could affect.** A new sheet or application should not require another editable copy.

**Target definition HM-1.** Proposed authoring experience for the shared Stratbox methodology collection. These are reader-visible requirements for the source material. An individual analyst's calculations and working comments have their own authors.

## Contents

1. Where does a colleague look?
2. What belongs in the file?
3. How can an editor find the right text?
4. What changes together?

## 1. Where does a colleague look?

**HM-01 · One collection.** Maintain one authoritative collection under `src/stratbox/methodology/` in the Stratbox repository. Assemble the admitted texts automatically from that home. A colleague may read them with an ordinary text viewer. Copies in books, clients and search results are derived from identified editions. A similarly named attachment elsewhere confers no membership.

**HM-02 · Topics.** Organise the collection by responsibility. A period convention used in several domains belongs with common analytical concepts. A statement interpreting a reference classification belongs with that subject. A qualification specific to one publisher or source family belongs with that domain. Keep a single home through a change in the implementation. Give the editor a visible route from a specialised exception to the general claim it limits.

## 2. What belongs in the file?

**HM-03 · Editing unit.** Use one plain UTF-8 text file per [statement](../01-Statistical-objects/20-What-a-methodology-statement-asserts.md). Its body is one nonempty line of Russian prose, with a final line break permitted. Use one or two short sentences where sufficient. Keep an indispensable exception with the claim when separating them would change the meaning. Give independently revisable propositions separate files. The author need not repeat the title, key or date, supply markup or write executable conditions in the text.

**HM-04 · Recognisable name.** Begin the filename with the four-digit year and two-digit month of introduction of the meaning in the collection. Use a valid Gregorian month. Follow with the [six-digit identifier](16-Statement-identity-and-revision.md) and a short English subject in sentence case. Separate the fields and words with single hyphens and use the lowercase `.txt` extension. Preserve proper names and conventional abbreviations. No letter prefix is required for the number.

For example, the following two subjects are distinguishable before opening either text.

| Topic | Filename |
| --- | --- |
| `03-Domains/01-Offices` | `2026-12-000001-Sberbank-share-of-mobile-offices.txt` |
| `01-Core/01-Periods` | `2026-12-000002-Quarterly-and-annual-loan-disbursements.txt` |

## 3. How can an editor find the right text?

**HM-05 · Lookup.** Support browsing a topic in date order, finding the exact identifier and searching by words in the subject and original body. Keep the original spelling and show where a match came from. A digit sequence inside the subject is a word match. Only the complete identifier field is an exact key match. Broader spelling equivalents may aid discovery if the reader can distinguish them from literal matches.

**HM-06 · Reading in context.** Let the editor read neighbouring statements together, identify the single source of each and tell current and historical formulations apart. A combined reading view must retain separate subjects and references. In a limited search distinguish no match in the inspected selection from a verified absence across the permitted collection.

## 4. What changes together?

**HM-07 · Reuse.** Share a statement only where the same future clarification should reach every use. Two balances may both refer to residents at the start of the year. If only one includes temporary residents, a common date statement and separate population qualifications can be appropriate. Editing the first population must leave the other intact.

**HM-08 · Review of an edit.** Before acceptance, an authorised editor can compare the proposed text with the original, see the intended change of meaning or wording and identify dependent subjects and exceptions within the available scope. Surface incomplete impact evidence. A proposed edit remains distinct from accepted wording. [Revision rules](16-Statement-identity-and-revision.md) govern concurrent changes and [issued copies](../05-Product-and-release-obligations/16-Carrying-and-correcting-explanations.md) retain their own history.
