# LLD-SBX-A01-001400 · Regional industrial comparisons

**January can contain three industrial comparisons even when two date pairs coincide.** The proposed [regional reading](../../../02-What/01-Stratbox/02-Publisher-coverage/21-Regional-industrial-production.md#1-which-workbook) preserves [each published role](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/18-Reading-regional-industrial-comparisons.md), the relevant activity weights and the territorial perimeter before selecting any book position.

[Direct dependencies](138-Industrial-periods-dependencies.md#lld-sbx-a01-001400) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m01) · [R03](#lld-sbx-a01-001400r03). Qualifies the activity, weight vintage and actual district basis for the comparison.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001400r01). Establishes the actual issue and dated eligibility of the workbook.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R01](#lld-sbx-a01-001400r01). Verifies the selected body and its archive association.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R02](#lld-sbx-a01-001400r02). Binds each measured and base interval to the correct heading span.

## Contents

1. Establish the applicable workbook.
2. Recover the three comparison calendars.
3. Establish weights and territorial vintage.
4. Verify the grid and its use.

## 1. Select the workbook

### LLD-SBX-A01-001400#I01

**FIXED.** The economic indicator interpreter owns the actual comparison, industrial coverage and eligibility. The reported country, district and constituent positions each have their own population and weights. An apparent total in the same column does not define the other series.

### LLD-SBX-A01-001400#R01

Resolve the [actual regional issue and material](131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r02). Require archive, member, companions and association evidence or independent support connecting the supplied XLSX to this issue. A unique relevant name can direct the inspection. Require the actual industrial title, continuation sequence and comparison headings even for a sole workbook. Preserve unresolved competitors. Two plausible members with no basis to choose leave the selection open.

Use the June and August 2026 layouts as references only. Verify each issue and its actual notes. July needs its own review. Exclude another activity, a swapped sheet or a different comparison convention pending supported interpretation.

## 2. Establish two intervals per observation

### LLD-SBX-A01-001400#R02

Generate the ordered months from the commissioned start within the supported history, as early as January 2016, through the selected issue or earlier requested end. Check year blocks and every printed month. Verify the range of each shared heading against every covered column. Identify later material separately. Reject a repeated block replacing a required year even if both have twelve months.

For year Y and month m require the [three source positions](../../../02-What/01-Stratbox/02-Publisher-coverage/21-Regional-industrial-production.md#2-three-questions) in the stated order. Use full calendar months, including the actual last day of the respective February.

| Role | Measured | Base |
| --- | --- | --- |
| First | Month m of Y | Month m of Y − 1 |
| Second | January through m of Y | January through m of Y − 1 |
| Third | Month m of Y | Immediately preceding calendar month |

Keep the comparison role in the observation key even for m = 1. The previous calendar month is then December of Y − 1. Bind source issue, actual occurrence, territory, activity, measured and base intervals, index at 100 and methodology. Never infer these roles by comparing the printed figures.

## 3. Establish the economic basis

### LLD-SBX-A01-001400#R03

For each sheet resolve the actual note, activity scope, price and adjustment basis, weighting definition and effective dates. In the June reference verify mining, manufacturing, electricity, gas, steam and air conditioning, and water, sewerage, waste and remediation. The 2023 composition of gross value added by activity applies from January 2026. Preserve both facts. The first June 2026 base is still June 2025. A constant-weight history needs evidence for the earlier years and weighting method.

Bind the complete label, [effective territory](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) and applicable historical correspondence. Note numbers are local to the sheet. In the June reference the Far Eastern Federal District includes Buryatia and Zabaykalsky Krai retrospectively from 2016. An older edition can group them differently. Require the relevant [perimeter decision](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r04) before comparing the two district series. Relocating two labels supplies neither the new aggregate nor its weights.

## 4. Establish the usable extent

### LLD-SBX-A01-001400#R04

**BOUNDED_OPEN.** Check a stated excerpt or all applicable positions. Rows 5 through 100 offer 96 candidates per column, including aggregates. Generate combinations of actual territory, comparison role and reporting month. Match every occurrence to the selected roster and apply [the numerical convention](135-LLD-SBX-A01-001390-Indicator-tokens.md#lld-sbx-a01-001390r02) and [actual state](135-LLD-SBX-A01-001390-Indicator-tokens.md#lld-sbx-a01-001390r03). Preserve missing, excluded, duplicated, conflicting and unsupported readings and any additional material. Bound months, rows, header spans, notes, width and time independently. Report the unexamined remainder on interruption.

Qualify first and third roles for their respective monthly uses. Only a verified January–December comparison under the second role can supply the annual comparison. No interim cumulative or quarter-end month supplies an individual quarter. Preserve the earlier occurrence and [all dependent uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) after a retrospective correction. A national reuse requires separate country support, including its definition, population and weights.

### LLD-SBX-A01-001400#V01

For four rows and eighteen months the three roles need 216 occurrences. Keeping just one per row and ending month loses 144. With two Januaries in that span, collapsing by the two intervals alone would merge eight distinct pairs of roles even if every other date were unique.

### LLD-SBX-A01-001400#V02

The eligible span January 2016 through June 2026 contains 126 months. At 96 candidate rows and three roles the grid has 36,288 positions before exclusions. Replacing the 2020 block with a duplicate 2021 leaves this count unchanged and loses 3,456 intended positions. A revised district perimeter can also invalidate a comparison while preserving every printed date.
