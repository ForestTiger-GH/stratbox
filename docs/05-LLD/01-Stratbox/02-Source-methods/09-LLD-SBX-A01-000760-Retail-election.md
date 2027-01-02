# LLD-SBX-A01-000760 · Election among supplied issues

**Electing the leading issue and electing the latest usable pair can give different answers.** This proposed [selection decision](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/12-Competing-report-deliveries.md#1-what-can-compete) resolves [competing deliveries](../../../03-How/01-Stratbox/01-Discovery-and-preparation/22-Choosing-between-Frank-RG-deliveries.md) within a supplied family. It preserves the prior historical choice.

[Direct dependencies](10-Retail-election-dependencies.md#lld-sbx-a01-000760) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000050#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000050m01) · [R02](#lld-sbx-a01-000760r02). Determines the required unit and the actual eligibility evidence for election.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000760r01). Supplies supported chronology and scoped publisher precedence.
- Contributes [ARC-SBX-A01-000170#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m01) · [R02](#lld-sbx-a01-000760r02). Obtains each independent candidate assessment before the latest usable selection.
- Contributes [ARC-SBX-A01-000300#M01](../../../04-Architecture/02-Forecast/04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000300m01) · [R04](#lld-sbx-a01-000760r04). Preserves the factual selection at the forecast origin.

## Contents

1. Define the unit and ranking event.
2. Decide when qualification precedes rank.
3. Resolve ties without losing material.
4. Preserve updates and examine a returning original.

## 1. Freeze the population

### LLD-SBX-A01-000760#I01

**FIXED.** The issue catalogue owns dated precedence. The supplied report reader applies the chosen rule to a bounded inventory and the eligibility of each requested unit. A successful numerical comparison never selects an original for removal.

### LLD-SBX-A01-000760#R01

Start from the [supplied occurrences](07-LLD-SBX-A01-000750-Retail-supply.md#lld-sbx-a01-000750r01). Freeze family, native issue window, required parts, entrances, selection grain, authority, event, information cutoff and required inspection coverage. Distinguish incoming files, retained originals and an explicitly combined selection. A fresh encounter can point to an existing holding. Count it once at each applicable grain.

For a named-issue question order valid native days within one dated family or compare weekly (year, month, supplier week) lexicographically. For monthly winners partition weekly occurrences by year and month before ranking. Apply supported publisher precedence within the issue through [the actual transition history](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r03). Preserve incomparability when the order is partial. Receipt uses the named participant's encounters. An actual publication cutoff requires the corresponding [eligibility event](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02). A modification time cannot replace either.

## 2. Resolve the elected unit

### LLD-SBX-A01-000760#R02

For a leading-issue request rank the frozen issue identities first and test the elected unit there. For latest usable results the supervising operation first takes a fixed candidate reading per occurrence and obtains [the qualified requested unit](13-LLD-SBX-A01-000780-Retail-positions.md#lld-sbx-a01-000780r02) separately for each. Only then apply the ordered selection to those candidate findings. No candidate computation may request the winner of the same search. A value needs an admissible reading. A pair within one issue needs both positions and their controls on that issue. An original needs exact identity and the required material. Return a per-unit status of established, contradicted or open. Keep that status distinct from the final election.

| Order | Apply the tests in this order |
| --- | --- |
| Fixed occurrence, issue or observation | Restrict to that identity and level, resolve remaining alternatives, test the required use |
| Latest named issue | Determine the highest eligible issue, resolve its competing occurrences, then test the requested transfer or reading there |
| Latest usable among verified candidates | Establish the whole required unit in each candidate, then rank the qualified units and report skipped or unknown rivals |
| Independent latest positions | Apply the selected rule per position and preserve each winner's own basis |

Do not fall back after selecting a leading issue with an unreadable table. Do not mix observations from separate winners into a single-issue claim. For a strict complete inspection an unexamined required candidate prevents success. Otherwise a possible unseen winner limits any positive ranking claim to the verified set. Where a leading issue is unresolved, an independently fixed reading can remain permissible.

### LLD-SBX-A01-000760#R03

Find every maximal candidate under the actual precedence relation. When one higher qualified candidate dominates all rivals use it. For equal rank preserve every occurrence, applicable revision evidence and purpose-specific differences. Multiple incomparable maxima require an accepted resolution or an explicit narrower question. A cycle affecting the selection defeats that ordering claim.

Among proven equivalents for the particular use prefer the matching standardized name, then an agreed locator preference. Retain all original references and the reason for choosing a representative. If the exact occurrence matters and a tie remains, expose the unresolved choice. Equal displayed amounts cannot prove equality of bytes. Unreadable originals cannot establish complete content equality.

## 3. Account for history

### LLD-SBX-A01-000760#R04

**BOUNDED_OPEN.** Traverse a finite issue order or resolve an explicit fixed choice. For a total ranking maintain the current maximal group and skipped evidence. For an explicit partial order compare the eligible candidates and their precedence, retaining all undominated alternatives. Bound candidate comparisons, interpretation work and predecessor reach. With n candidates direct pair comparisons need at most n(n − 1)/2 unordered pairs plus the required precedence evidence. An interrupted or unsupported comparison cannot certify a unique winner.

Revalidate the inventory, current rights and [attribution](07-LLD-SBX-A01-000750-Retail-supply.md#lld-sbx-a01-000750r04) before committing to a use. A failed refresh preserves the earlier confirmed selection within its retention terms. On an authorized change record the previous basis, new election and [affected uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02). A quotation, a Forecast observation and an earlier delivered copy each require their own reassessment. Keep three encounters for A, B and A even when two bodies suffice. A repeated May original received in July remains the May issue.

### LLD-SBX-A01-000760#V01

May supplies a complete pair. June is a named original whose table fails. For those two candidates elect June for the leading archive if it qualifies for carriage. Withhold a numerical answer about June. May can supply the latest verified pair. Add July with only the first observation and August with only the second. May remains the latest qualified single issue. Two separately commissioned latest readings can choose July and August.

### LLD-SBX-A01-000760#V02

For April weeks 4 and 6 and May weeks 1 and 2, monthly winners are April 6 and May 2 in supplier notation. The whole-window winner is May week 2. Now add a different body at that same rank with an equal amount in one cell. Preserve the competing originals even where an exact-cell comparison meets its own equivalence rule.
