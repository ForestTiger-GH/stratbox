# Territorial identity and reporting perimeters

A region can have one recognized name and two different totals in a single publication. An analyst must be able to keep both rows, identify which places each includes and choose the right population for a comparison.

**Target definition TP-1.** These proposed Stratbox obligations cover territorial labels, reporting rows and their reuse across dates and publishers. A reporting perimeter is the population or area included by the source for the measure at that time. A map label alone cannot define it.

## Contents

1. Decide how much a name or code establishes.
2. Select the right reporting row.
3. Prove coverage before adding rows.
4. Compare across sources or a boundary change.
5. Preserve the result through a handover.

## 1. From a label to a subject

**TP-01 · Native evidence.** For a territorial observation retain the publisher's label, code as issued with its code system, source family, date, place in the table and relevant qualifications. Distinguish the role of the geography, such as location of an office, registration of a business or residence of a borrower. A leading zero, administrative category or exclusion in a title can change the identification. Keep the original text recoverable through spelling and display changes.

**TP-02 · Matching decision.** A reader can distinguish the following outcomes and identify what evidence could resolve a limit. A spelling adjustment can propose a match. Confirmation requires an applicable rule. Only use a code on its own where the publisher, code system and relevant period support that identification.

| Result | What the analyst can rely on |
| --- | --- |
| Confirmed name or verified alias | One supported subject under the stated conditions. Its reporting perimeter can still be open. |
| Missing or unfamiliar label | No name-based assignment. Independent qualified identification may still be possible. |
| More than one eligible subject | Keep the ambiguity. Do not select by list order or by the value the analyst expects. |
| Rule outside its scope or missing necessary context | Identify the missing or incompatible condition, such as a date, field role or source family. |
| Code and name conflict | Withhold the disputed assignment until there is evidence for a resolution. |

For example, Moscow city and Moscow Oblast remain different. “Altai” by itself need not distinguish the republic from the territory. Two candidate rules with the same short display text can still refer to different subjects. A search result can legitimately show both.

**TP-03 · Reference in force.** For a confirmed assignment identify the selected rule, relevant dates, authority, reference edition and context that made it applicable. A supplied correspondence can support an authorized exercise without acquiring the status of the shared reference. Missing context cannot broaden a restricted rule. A current mapping alone cannot establish what an earlier edition meant. Apply [SP-02](01-Statistical-positions-and-permitted-routes.md) to reference material and [FS-07](05-Finding-and-fixing-a-series.md) to changed selections.

## 2. A territory with two totals

**TP-04 · Reporting role.** Distinguish the place from its occurrence as a country total, district, constituent territory, inclusive parent, remainder after exclusions, component, other group or unassigned observation. Preserve simultaneous valid roles. Establish the role from the applicable source structure and evidence. A display parent, neighboring row, recognized place or familiar ordering alone cannot supply it.

For Arkhangelsk Oblast check whether the Nenets Autonomous Okrug is included. For Tyumen Oblast check the Khanty-Mansi and Yamalo-Nenets autonomous areas. The named oblast, an entry explicitly excluding autonomous areas and rows for the areas themselves may all be present. The same place name on an unrelated sheet cannot inherit one of these perimeters automatically.

## 3. Proving coverage

**TP-05 · Aggregation.** Before forming a total, establish the target population, the contributing set and that each required unit contributes exactly once under an additive measure. Show overlaps, gaps, unallocated units and any legitimate exclusions. Preserve a publisher's independent total and explain discrepancies or unresolved coverage. A sum of selected parts must retain its derived status. If the required relationship cannot be established, the reader may still inspect permitted native entries.

Suppose a source confirms one parent and its complete disjoint parts on a given day. The figures below are invented.

| Reported row | Sites |
| --- | ---: |
| Entire parent | 40 |
| Remainder | 23 |
| Area A | 12 |
| Area B | 5 |

The reported 40 and the reconstruction 23 + 12 + 5 agree. Summing all four gives 80. If the source instead reports 41, retain 41 and the reconstructed 40 with the discrepancy of one. Recheck the apparent coverage and the source totals before claiming a reconciled figure. Without further evidence that difference cannot identify where a site is missing. If the 5 is suppressed, a published total and the other detail can disclose it. Apply [CR-03](02-Compact-records-and-detached-extracts.md) before sharing any combination.

## 4. Joining and comparing

**TP-06 · Correspondence across uses.** For a join or change identify each side's geography, subject role, native date, perimeter and relevant classifications. Demonstrate the relationship for the actual measures. A rename may preserve a population. A division, merger, change of attribution or altered inclusion can require a common reconstruction. Keep any estimate using weights distinct from an observed or exactly reconstructed count. Unknown allocation bars a claim that depends on it.

A bank may register a loan in one region and serve a resident of another. Both labels can be correct. A count by servicing region cannot replace a count by residence. Likewise two annual totals can support a difference in published counts while leaving the change for a constant area unresolved. See [ND-01 through ND-03](../01-Statistical-objects/02-Office-network-change-and-density.md) for the corresponding office comparison.

## 5. Handover and correction

**TP-07 · Reusable assignment.** A reader can keep an original row and its reviewed interpretation together through ordering, filtering, label shortening and export. Distinct rows with the same visible name must remain distinguishable. Account for rejected, ambiguous, missing and repeated positions. If a necessary association is lost, limit the use to what survives. Apply [CR-05 through CR-08](02-Compact-records-and-detached-extracts.md) to the extract and [FS-08](05-Finding-and-fixing-a-series.md) to what the recipient may see.

A revised territorial rule can affect a denominator, a comparison or a statement even if the displayed amount does not move. Reassess the affected uses under [IS-07](04-Issue-selection-and-historical-use.md). For the two related banking tables, start with [BO-01 and BO-02](../02-Publisher-coverage/05-Bank-of-Russia-office-counts.md).
