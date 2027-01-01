# Population bulletins and January estimates

A 2024 bulletin can report the population on 1 January 2024 and the average for 2023. A separate operational estimate can give another count for that same January. The reader must be able to ask for any one of these statements without acquiring the others.

**Target definition PB-1.** These proposed Stratbox obligations cover the Rosstat municipal bulletins for 2012–2024 and operational January estimates for 2020–2025. They identify the material that can support each claim. Use [PJ-01 through PJ-06](../04-Data-identity-and-reuse/10-Population-editions-at-a-cutoff.md) for the choice between editions and [PN-01 through PN-04](../01-Statistical-objects/17-Population-counts-means-and-estimates.md) for interpretation in persons.

## Contents

1. Choose a channel and a table.
2. Identify the material.
3. Find the right regional observations for a year.
4. Check headings, dates and methodology.
5. Establish the limits of an independent request.

## 1. The requested table

**PB-01 · Four roles.** A reader can request the regional stock, the municipal stock, locality stock where published, and the regional annual mean where available. Each table distinguishes total, urban and rural permanent population in persons. The first three refer to 1 January of the issue year. The mean covers the entire preceding calendar year. Only bulletins from 2018 through 2024 supply the mean in this scope. No detail-level annual mean is included.

A request for one or more roles must identify them and their source channel. Distinguish an unavailable role in this edition, a role with no published detail, an unqualified table and an eligible table with missing fields. A country control and a district subtotal have different uses from a regional observation.

## 2. Two kinds of material

**PB-02 · Issue identity.** The bulletin family uses `BUL_MO_YYYY` with ZIP or RAR for 2012–2021 and XLSX for 2022–2024. The operational family uses `Chisl_MO_01-01-YYYY.xlsx`. Accept the recorded Cyrillic initial in place of the first Latin C in the operational names for 2020, 2021, 2024 and 2025. The 2022 and 2023 Site forms carry `chisl_MO_Site_01-01-YYYY.xlsx` with Cyrillic letters in the MO segment for 2022 and Latin letters for 2023. Preserve the actual spelling.

A filename is candidate evidence. An opaque operational filename needs the publisher's matching January municipal series label, year and channel. A conflicting native name, unrelated population file or reference to another year cannot establish the choice. Bind the actual workbook or archive, member, role, title and date under [RX-03 through RX-05](19-Rosstat-publications-and-document-evidence.md). A repacked archive has its own identity even when its relevant member is identical.

## 3. Reference editions

**PB-03 · Subject positions.** The table shows the expected number of regional reporting positions and the number represented by distinct subject entries on the municipal sheet. The latter counts each confirmed repeated subject once. Neither column counts municipalities. An eligible roster must establish exactly which positions belong, with their perimeters.

| Bulletin or estimate | Source of regional stock | Municipal material | Regional positions | Subject positions on municipal sheet |
| --- | --- | --- | ---: | ---: |
| 2012 bulletin | Municipal subject entries | Table 35 | 84 | 84 |
| 2013–2014 bulletins | Table 4 | Table 33 | 85 | 84 |
| 2015 bulletin | Table 4 | Table 34 | 87 | 86 |
| 2016 bulletin | Table 4 | Table 36 | 87 | 86 |
| 2017 bulletin | Table 4 | Table 36 | 87 | 87 |
| 2018–2019 bulletins | Table 1 | Table 26 | 87 | 87 |
| 2020 bulletin | Table 1 | Table 25 | 87 | 87 |
| 2021 bulletin | Table 1 | Table 27 | 87 | 87 |
| 2022 bulletin | Table 1 | Table 27 | 87 | 87 |
| 2023–2024 bulletins | Table 1 | Municipal population sheet | 87 | 87 |
| 2020–2025 operational estimates | Municipal subject entries | Municipal population sheet | 87 | 87 |

In 2013–2016 the Arkhangelsk position excluding Nenets is present in the regional material alone. A request for those subject rows on the municipal sheet must recognize the exception. In 2017 expect the exclusive position on both sides. Retain the distinct perimeters of [PN-04](../01-Statistical-objects/17-Population-counts-means-and-estimates.md#3-territorial-and-country-evidence).

**PB-04 · Source of the regional triple.** For 2012 and the operational channel require the published subject entries themselves. A sum of subordinate rows cannot replace them. For 2013–2017 require the closing count in column G independently on the all-persons, urban and rural sheets of Table 4. Require aligned occupied positions and matching subject and perimeter at each position. The 2013 archive's reviewed Table 4 member carries the suffix 12. Its actual closing date, headings and issue control the reading.

For 2018–2024 require the January stock in Table 1, distinct from the previous-year mean on the same table. The reference stock columns are B–D and the mean columns E–G, each in total, urban, rural order. A value in thousands at a different precision cannot supply an exact person count by assumption. A separately selected municipal subject row can provide a check. A local detail extraction by itself cannot certify the regional table.

## 4. Date and basis

**PB-05 · Headings.** Require the edition-specific title evidence, date, class headings, unit in persons, and where present the territory code headings. For 2022–2024 check the bulletin title year as well as the table. On a municipal sheet the three population columns follow the territorial name, with any code before the name. An unsupported year, date conflict, displaced component or unexplained header change leaves the affected reading unqualified. A 2026 filename alone does not extend the reference set.

**PB-06 · Release qualifications.** Preserve any evidence of preliminary status, census treatment, boundaries, exclusions and retrospective changes, with the original note and its scope. Distinguish a count before census adjustment from one incorporating it. If a necessary note is unavailable, report the basis as unknown. The bulletin label alone cannot establish finality. A publication on the operational channel remains a publisher estimate distinct from a reconstruction by the analyst.

## 5. One role or several

**PB-07 · Independence.** A user may request a single table without keeping an original, or several roles together. A 2024 regional request can use the separate Table 1 without interpreting every municipality. An unreadable municipal section need not defeat it when the regional and shared evidence are sound. A 2012 regional request depends on the municipal sheet. A failure of that shared evidence reaches the regional result as well.

For a joint request establish the common source and all required roles before confirming the group. When separate results are permitted, identify each supported member and every unresolved dependency. Show a disagreement between regional and municipal subject entries against both occurrences. Do not repair one by copying the other. See [ML-01 through ML-07](23-Municipalities-and-localities.md) for detail and [PT-01 through PT-06](../04-Data-identity-and-reuse/11-Compact-population-tables.md) for a copied table.
