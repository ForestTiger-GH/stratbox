# LLD-SBX-A01-000380 · Admitting a methodology collection

**A complete list of numbers can describe the wrong collection.** Approve the meaning, wording and intended location of every statement against a separately established expectation. A lost directory and two exchanged bodies can each survive a freshly generated inventory.

This proposed register decision joins [preparation of a methodology edit](../../../03-How/01-Stratbox/01-Discovery-and-preparation/26-Preparing-a-methodology-edit.md) to [acceptance of an edition](../../../03-How/01-Stratbox/06-Edition-and-delivery/22-Accepting-a-methodology-edition.md). A reading copy or a search index derives from an admitted edition. Neither can settle editorial priority.

[Direct dependencies](20-Methodology-edition-dependencies.md#lld-sbx-a01-000380) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000100#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000100m01) · [R04](#lld-sbx-a01-000380r04). Commits wording, identity, predecessor and approved collection membership in one editorial decision.
- Contributes [ARC-SBX-A01-000410#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000410m02) · [R04](#lld-sbx-a01-000380r04). Enforces the current editorial grant when an application mediates the change.

## Contents

1. Check the source and find its neighbours.
2. Decide whether the meaning survives.
3. Reconcile identifiers and membership.
4. Commit one decision and recover it.
5. Exercise the missing and misplaced cases.

## 1. Inspect the authoritative source

### LLD-SBX-A01-000380#I01

**FIXED.** The collection authority accepts a single revision against a specific predecessor. Each independently revisable proposition has one editable home under [the methodology collection](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/15-Authoring-a-methodology-statement.md#1-where-does-a-colleague-look) at `src/stratbox/methodology/`. Each meaning has one permanent scoped identity, with separately citable versions of its words. Distribution and actual application have their own decisions.

### LLD-SBX-A01-000380#R01

Resolve a fixed collection edition. Use the common analytical subject for shared conventions, the reference subject for classification and the source domain for a publisher-specific qualification. Record the general statement limited by an exception. Test sharing by asking whether a future change should affect all proposed uses. One common date rule can coexist with two different resident definitions.

Check the final filename, never a partial path match. Read four ASCII year digits from 0001 to 9999, two month digits from 01 to 12, six ASCII identifier digits from 000001 to 999999, then one or more English subject words. Separate fields and words by single hyphens. Require lowercase `.txt`. Preserve the exact subject. The editor checks short sentence case, proper names and conventional abbreviations. A well-formed subject is still subject to semantic review.

Read strict UTF-8. In this profile accept an optional initial encoding mark and at most one final LF or CRLF as framing. Require a single nonblank line of Russian prose without embedded line breaks, controls or markup. Keep the original file and exact decoded words. The editor checks language, one proposition, essential exceptions and absence of redundant filing fields or executable conditions. A structural check alone cannot certify these. No unapproved correction of the source is permitted.

Browse by topic, introduction month and exact identifier as a tie breaker. For example recover `2026-12-000001-Sberbank-share-of-mobile-offices.txt` under `03-Domains/01-Offices` and `2026-12-000002-Quarterly-and-annual-loan-disbursements.txt` under `01-Core/01-Periods`. Match a key only against the complete six-character field and collection. Distinguish a word in the body or subject, including digits, from that key. Label broader matches and preserve the original spelling, revision and extent searched. Grouped reading retains each separate source. Automatically assemble the admitted selection without allowing a second editable copy to compete.

## 2. Compare the decisions

### LLD-SBX-A01-000380#R02

Freeze the proposal identity, predecessor, prior and proposed location, text, [authority and scope](17-LLD-SBX-A01-000370-Methodology-meaning.md#lld-sbx-a01-000370r01), intended change, grounds, terms of effect and known uses. Compare the cases each proposition can justify, including the boundary of each exception. Divide overlapping scopes at every change of interval, population, purpose or governing condition. For each intersection keep the independent decisions, proven precedence or an explicit conflict. Hold activation in a disputed intersection. A restricted acceptance needs a separately approved scope with the unresolved remainder visible.

A move, spelling change or clarification preserving every justified use retains the identifier and introduction month. Keep both wordings addressable. Correct a filing month only with separate grounds and history. A potentially different treatment under the original conditions requires a new identity even when no current number changes. Preserve all predecessor and successor links and their covered portions on split or merger. Hold uncertain continuity for review. A successor governs an earlier observation only with authority to do so.

## 3. Check all assignments

### LLD-SBX-A01-000380#R03

Use the accepted predecessor plus approved additions, retirements, moves and amendments to derive the expected active relation of meaning, number, introduction month, path, exact words and approved applicability. On first acceptance require a declared starting relation. Maintain all prior allocations including retired numbers. A new meaning can take its proposed number only if unused throughout the collection across all topics and dates. On collision return the conflict and preserve the proposal. Offer the least free number for review, rebind every affected reference and check again before commitment. On exhaustion make no new assignment.

Independently enumerate the actual candidate, including unexpected entries and unresolved aliases. Require one file per active meaning and one meaning per key. Count before deduplication. Reconcile the full expected relation in both directions. Reject missing or extra entries, invalid sources, mismatched words, unresolved aliases and duplicate numbers even across different topics. Identify any missing evidence for affected uses and hold claims that depend on it.

Derive `methodology.ids` from the eligible current selection only. Emit one six-digit identifier per line in ascending order, with no headings or other fields. For canonical output use UTF-8 without an encoding mark and LF after each identifier. The empty selection has an empty list. Compare the sequence to the full qualified enumeration. The inventory never authorizes its own population.

## 4. Admit and reopen

### LLD-SBX-A01-000380#R04

**BOUNDED_OPEN.** The authority may consider separate edits or one approved group. Bind the exact proposal, decision identity, prior accepted revision, assignments and applicable permissions. At commitment compare current authority, predecessor, complete current reservations including retirements and reviewed contents together. On a changed predecessor return the proposal for reassessment. For an identical decision inquiry return the original permitted disposition. Conflicting reuse of the decision identity fails.

Publish one durable decision with the immutable edition, complete source selection, assignments, history and inventory. Withhold an admission guarantee if they can become visible separately. Before commitment a failed preparation advances nothing. After an interrupted reply inquire about that same decision before repeating. Preserve uncertain status if the history cannot be recovered. A second accepted edit in one month receives a distinct revision. Register supersession and the affected uses. A changed statement never silently replaces words already delivered.

A scan inspects every entry and all bytes. Sorting n proposed identifiers takes O(n log(n + 2)) comparisons. Identifier search is bounded by 999,999 positions. Bound scope intersections, expanded references and history work separately. On exhaustion return the checked subset and hold full acceptance. Reopen on changed words, dependencies, predecessor, authority or inclusion.

## 5. Distinguishing checks

### LLD-SBX-A01-000380#V01

Give two topics the same apparently free 000107 against one predecessor. Commit either one first. The other cannot also take it. Retire the winner and try again. It remains occupied. Compare fixed offices only with fixed and mobile offices in a period containing none of the latter. One mobile office in an admissible case separates the meanings.

### LLD-SBX-A01-000380#V02

Lose the offices directory and regenerate the list. A comparison against that list alone passes. The predecessor test rejects the loss. Restore both files and exchange their bodies. Identifier and path checks both pass, while the approved words by meaning fail. Introduce a conflicting exception for July alone. Preserve the supported June decision and require a resolution for July.
