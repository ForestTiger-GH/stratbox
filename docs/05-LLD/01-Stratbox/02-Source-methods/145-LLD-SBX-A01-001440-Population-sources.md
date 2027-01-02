# LLD-SBX-A01-001440 · Population material and dated subject rosters

**A 2024 bulletin can give a January 2024 stock and a mean for calendar 2023.** This proposed [population interpretation](../../../02-What/01-Stratbox/02-Publisher-coverage/22-Population-bulletins-and-January-estimates.md#1-the-requested-table) locates the [actual statement and regional roster](../../../03-How/01-Stratbox/02-Collection-and-decoding/15-Locating-population-tables-by-issue.md) separately from municipal and locality detail.

[Direct dependencies](146-Population-sources-dependencies.md#lld-sbx-a01-001440) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R03](#lld-sbx-a01-001440r03). Establishes the actual January or mean source for the claimed population.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001440r01). Supplies the applicable annual occurrence and vintage.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R01](#lld-sbx-a01-001440r01). Verifies package identity, selected member and original material.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001440r02). Checks compatible territorial coverage across the two rosters.

## Contents

1. Bind supported issue and material.
2. Generate two independent rosters.
3. Identify the source of each regional count.
4. Decide how far a defect reaches.

## 1. Bind the actual publication

### LLD-SBX-A01-001440#I01

**FIXED.** The population interpreter identifies the source table for each requested claim. Require total, urban and rural permanent population in persons for a whole triple. A subordinate sum cannot replace a required published subject entry.

### LLD-SBX-A01-001440#R01

Resolve the [eligible source and revision](143-LLD-SBX-A01-001430-Population-selection.md#lld-sbx-a01-001430r03) for the selected year. Bind channel, issue, actual attachment, member, table, title and date. Require January regional, municipal and available locality stocks as separately requested. A regional mean needs a bulletin from 2018 through 2024 and covers the previous calendar year. Local means lie outside this profile.

Use [the recorded name forms](../../../02-What/01-Stratbox/02-Publisher-coverage/22-Population-bulletins-and-January-estimates.md#2-two-kinds-of-material) as candidate evidence. For bulletin `BUL_MO_YYYY` seek ZIP or RAR in 2012–2021 and XLSX in 2022–2024. For the 2020–2025 operational series seek the January workbook. Preserve the recorded initial-letter variants in 2020, 2021, 2024 and 2025 and the Site forms with Cyrillic MO in 2022 and Latin MO in 2023. Compare actual characters before matching variants. For an opaque operational name require matching publisher series label, year and channel. Hold any contradiction. A new 2026 name alone cannot extend this reference.

Require the [actual archive and member](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02). Preserve a new package identity on repacking even for an identical workbook.

## 2. Establish two rosters

### LLD-SBX-A01-001440#R02

Generate the dated regional reporting units and the distinct subject entries on the municipal sheet separately under the [issue directory](../../../02-What/01-Stratbox/02-Publisher-coverage/22-Population-bulletins-and-January-estimates.md#3-reference-editions). Check identities and actual perimeters independently of counts. The last two columns below count subject positions, never subordinate municipalities.

| Issue | Municipal material | Regional | Municipal sheet |
| --- | --- | --- | --- |
| Bulletin 2012 | Table 35 | 84 | 84 |
| Bulletin 2013–2014 | Table 33 | 85 | 84 |
| Bulletin 2015 | Table 34 | 87 | 86 |
| Bulletin 2016 | Table 36 | 87 | 86 |
| Bulletin 2017 | Table 36 | 87 | 87 |
| Bulletin 2018–2019 | Table 26 | 87 | 87 |
| Bulletin 2020 | Table 25 | 87 | 87 |
| Bulletin 2021–2022 | Table 27 | 87 | 87 |
| Bulletin 2023–2024 | Municipal population sheet | 87 | 87 |
| Operational 2020–2025 | Municipal population sheet | 87 | 87 |

In 2013–2016 the Arkhangelsk position excluding Nenets belongs to the regional roster alone. In 2017 require it on both. Resolve each [inclusive and exclusive perimeter](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02). Keep country and district controls outside subject membership. A repeated subject can count once only after the actual repetition check.

## 3. Establish the three readings

### LLD-SBX-A01-001440#R03

For 2012 and all six operational issues require the published subject entries in the municipal material. For the 2013–2017 bulletins take Table 4 closing G on each of the all-persons, urban and rural sheets. Require aligned occupied positions with the same subject and perimeter at each. The 2013 Table 4 member carries suffix 12. Verify the actual closing date, title and issue. Never derive the reporting year from that suffix alone.

For an independent country role in a 2013–2024 regional table require the actual full-country control, with the correct date, population and exclusions, in the same applicable source columns. Distinguish district and partial-country controls by heading and scope. Check the source authority for the published national position independently of subject coverage. For 2012 and the operational channel the subject headings on their own establish no country reading. A separate national claim needs its own qualified source.

For 2018–2024 use Table 1 B–D for January and E–G for the previous-year mean, each in total, urban, rural order. Check actual year in the bulletin title as well in 2022–2024. On municipal sheets require any code before the name and the three population values after it. Require independent [header, coordinate and unit support](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03). Hold a shifted component, unknown code heading, changed date or unexplained unit. A rounded figure in thousands cannot establish an exact number of persons by multiplication alone.

## 4. Establish dependence

### LLD-SBX-A01-001440#R04

**BOUNDED_OPEN.** Check one supported table or the group of all requested roles. Bind the actual preliminary status, census treatment, boundary notes, exclusions and revisions with their scopes. Keep unknown treatment explicit. A bulletin does not guarantee finality. An operational estimate remains a publisher observation with that status, distinct from an analyst's reconstruction.

For each claim require all shared and local evidence. Separate an unavailable role, absence of published detail, failed interpretation and missing applicable field. Distinguish conflicts between regional and municipal subject readings from isolated damage to subordinate detail. Keep both original observations. A group requires common origin and all requested members. A return-only reading need not retain the original. State the actual replay limit. Bound issues, actual sheets, candidate rows, expanded bytes and elapsed time. An unfinished shared check affects every dependent role.

### LLD-SBX-A01-001440#V01

Both 2016 and 2017 use Table 36. A municipal roster of 86 fits the former count and is short by one in the latter. An unexpected substitute at the right count still fails identity. A valid January 2024 stock cannot fill the 2023 mean.

### LLD-SBX-A01-001440#V02

Lose an unrelated municipality in a 2024 sheet. Independent Table 1 evidence can still support the regional count. Lose the relevant published subject block in 2012 or an operational issue and the dependent regional claim fails. The sum of surviving detail cannot restore that original.
