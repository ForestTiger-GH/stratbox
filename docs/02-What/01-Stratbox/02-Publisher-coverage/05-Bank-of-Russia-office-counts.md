# Bank of Russia office counts

Use `OFFICES` to investigate an institution in a territory and `OFFICES-REG` to read the published territorial breakdown by office type. Keep both within reach. Even when the totals agree, these tables alone can leave a bank's share of mobile offices entirely open.

**Target definition BO-1.** The two records tables belong to one discoverable family. These proposed Stratbox obligations define their source roles and the interpretation of a count. The dated classification below is the basis for the specified comparisons. Using it on a particular issue requires support in that issue.

## Contents

1. Choose the correct observation and date.
2. Identify the bank, territory and reported total.
3. Build the stationary and mobile counts.
4. Isolate a missing or disputed value.
5. Explain what a nearby observation can supply.
6. Read an institutional claim about mobile offices.

## 1. Which observation

**BO-01 · Bank observation.** For the daily `OFFICES` series identify each bank by its source registration, its territory and relevant section, the reported categories and the observed capture. Preserve distinctions between repeated visits even if content is identical. A historical label can identify a supplied copy without proving the capture instant. If an official measurement date is also supported, the reader must be able to distinguish it from the capture. A missing day is a gap in the available observations.

**BO-02 · Territorial observation.** For monthly `OFFICES-REG` identify the publication and revision, official reference day, territorial role and applicable counts. Preserve country totals, intermediate aggregates, components and perimeters with their source meaning. The territorial breakdown lacks a bank dimension. The date the workbook arrived and the date the figures describe can differ. Use [OG-04](02-Publication-calendars-and-observation-gaps.md) for acquisition evidence and [CR-01](../04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md) to find the two families of observations under the same date.

## 2. What the row counts

**BO-03 · Reported total.** Keep the publisher's total distinct from a subtotal of selected bank rows and from a reconstruction by category. Identify the unit counted, applicable bank identity and population, territory, exclusions and duplicate or competing entries. A selected group of banks cannot establish an all-bank total without independent coverage. An independently reported total can remain readable when a component is unresolved. A discrepancy requires a visible qualification and a separate assessment of the requested use.

A bank total labelled “all subdivisions” can be used as a stationary count only if its coverage is established for that issue. Inferring the number of mobile units by subtracting stationary classes from a total that already excludes mobile units would return a meaningless zero. [TP-04 and TP-05](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md) govern the territorial rows and sums.

## 3. Which categories enter

**BO-04 · Stationary count.** Use the official reference date of the territorial observation to identify the required components in this comparison. Each required role needs one supported contribution in the same eligible issue. Preserve how the native headings correspond to those roles.

| Reference day within supported coverage | Required stationary components |
| --- | --- |
| Before 1 April 2022 | Head offices, branches, additional offices, operating cash desks outside the cash unit, credit and cash offices, and operating offices |
| From 1 April 2022 | Head offices, branches and additional offices |

Exclude representative offices, mobile categories and already combined totals. A changed layout, unmatched caption or earlier date with only three known components cannot be repaired by assuming that missing classes were empty. A count for the later classification can be valid while a like-for-like comparison across the change remains unresolved. Check the bank table's own layout separately.

**BO-05 · Mobile and combined counts.** Under this comparison use the designated mobile cash points before 1 October 2023 and the mobile offices category from that date. Keep the actual published term. Check the applicability of the rule where the headings or notes differ. Competing definitions require resolution. A claim of unchanged economic coverage across the break requires supporting evidence.

A requested combined service count adds the accepted stationary and mobile counts for the same population and date only if the two classes are disjoint and cover the requested concept. Report this as a calculation. The mobile count stays outside [stationary office density under ND-04](../01-Statistical-objects/02-Office-network-change-and-density.md).

## 4. A damaged value

**BO-06 · Scope of a defect.** Counts must represent nonnegative whole units. A verified zero counts as zero. Preserve a blank, dash, unresolved token and confirmed suppression with their different evidence. A marked heading can identify a known class while retaining a note that limits use. A marker on an amount requires a supported reading of that amount. Keep the defect local where its reach is established. A competing column or unresolved common note can affect a wider set. Follow [SQ-03 through SQ-07](04-Qualifying-a-source-table.md) for the applicable controls.

Suppose a post-transition issue reports one head office, two branches, four additional offices, three representative offices and `4**` under mobile offices. The stationary count is seven if its own checks pass. The combined count is open until the marked entry is resolved. A verified mobile four with a note confirming the same perimeter gives eleven. A supported zero gives seven. A dash alone establishes neither result.

## 5. A nearby observation

**BO-07 · Date of a comparison.** A request for an exact date requires that observation. The reader can separately request a retrospective snapshot comparison, with the original date, direction, age or forward distance, limits and selection basis visible. Restrict candidates to eligible observations for the same assignment, perimeter and definition. Apply any explicitly agreed age bound and the evidence cutoff before selection.

For the retrospective option prefer an exact date, then the latest eligible earlier observation. Only in their absence may the earliest eligible later observation within seven calendar days be shown against the requested date. A caller must be able to disallow later observations. Where an earlier observation is used, state the permitted age or the explicit choice to allow an unbounded age. A distance limit includes its endpoint. If equally preferred observations conflict, apply [IS-02](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) or retain the ambiguity. Without agreed fallback terms leave the exact-date gap visible.

For 31 October, a qualifying 28 October takes priority over 1 November under this option. With no earlier eligible observation, 7 November is the last possible following date. A later sighting cannot have informed an earlier decision before it was available. Separately, a report may place a first-day stock against the previous close under [IS-03 and IS-04](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). Neither convention turns a nearby snapshot into a measured close. Neither changes the date required for the January density.

## 6. Who owns the mobile offices

**BO-08 · Attribution.** A December 2026 methodology note associated with `OFFICES-REG` attributes an overwhelming majority of the country's mobile offices to Sberbank. Preserve the statement as an attributed assessment with its applicable date, supporting scope and limits where known. Distinguish the date of the note from the date of the counts. A reader must be able to tell whether the evidence establishes the assessment, a particular threshold or an exact share.

Suppose the territorial table counts 12 mobile offices. One bank accounts for 90% of the stationary network. Without further constraints that bank could own none or all 12 mobile offices. Multiplying 12 by 90% would produce a model estimate requiring its own justification. A separate verified count of at least seven for the same bank, date and national population establishes a strict majority. It still leaves the exact share unknown.

For a numerical share require a compatible institutional numerator and positive total. A threshold claim can also use independently established bounds that settle the stated threshold. A qualitative expression has no automatic percentage. Preserve the absence of support for a stronger claim without exposing protected detail. See [ND-08](../01-Statistical-objects/02-Office-network-change-and-density.md) for what follows a comparison to its next reader.
