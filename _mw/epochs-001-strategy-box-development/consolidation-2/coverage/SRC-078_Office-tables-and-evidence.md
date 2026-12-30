# Which information can move out of an office table?

Work 12, evidence for SYN-078. Bind DEC-043 and sources/SRC-008 at `17025a58e3c7edbdc63a5421fbe439b02250b4ec`. The latter fixes the entire family, including guides and multiplicity. For the comparison with the library use T from sources/SRC-007. No inference that one repository produced every file of the other. The question concerns the field, its permitted scope and the effect of loss. No product execution or change.

## 1. Completeness and literal differences

Use every CSV occurrence in SRC-008. Decode as UTF-8 preserving strings, split at delimiters outside quotes, honour doubled quotes and exclude the header. Check rectangularity, distinct strictly increasing decimal source positions, changes in the second field and the complete ordered vector of headings. Inspect measure tokens after the five leading fields of OFFICES and three of OFFICES-REG. Count once per path for storage and retrieval. The 161 distinct bodies need only one structural pass each. All rows match their own header widths. No entire field is constant within any of the 176 bodies by occurrence. The following counts are observations of strings, without a numerical interpretation of absence.

| Check | Bank by region | Territorial |
| --- | --- | --- |
| Data rows | 201,358 in 86 files, 2,192 to 3,107 per file | 8,120 in 90 files, 40 of 88 and 50 of 92 |
| Header width | 9 files of 12 through 1 April 2022 and 77 of 9 from 29 June 2022 | 33 files of 11 through March 2022 and 57 of 8 thereafter |
| Measure fields inspected | 882,211 including 433,019 empty and no literal zero | 49,312 including 9,429 literal zeros and no empty token |
| Positive gaps between first and last physical positions, in skipped positions | 13 files with 7, 72 with 8 and 1 December 2022 with 20, total 687 | Every file with 8, total 720 |
| Runs of the second field, including the first of each file | 760, with 220 empty and 1,272 single hyphen **rows** | 860, with 290 empty and no single hyphen **rows** |
| Distinct second-field strings versus runs per file | Equal in all 86 | Equal in 40. In 50 files nine strings form ten runs. |

Two bank and five territorial literal header vectors. Of the 57 narrower territorial tables, one on 1 April 2022 has a digit on the additional-offices caption. Twenty have that caption unmarked and the earlier travelling cash-service category. One on 1 October 2023 uses a starred mobile-offices caption. The 35 from February 2024 use the unstarred mobile caption. The isolated appearance before the stable run defeats a single chronological split. These changes establish neither economic continuity nor discontinuity. Check definitions and note scope. Counts omit no occasional form.

The three guides in SRC-008 supply the period and grouping semantics. Apply bank-offices lines 3–11 to the capture day, older supplied labels, published headers, leading text and trace fields. Apply territorial-offices lines 3–15 to reference day, totals, nested populations, literal headings, missing categories, formula caches, removed layout and notes. That guide describes separate evidence. I did not verify every historical conversion or formula against a publisher workbook. Neither count of skipped positions identifies the contents of the gaps.

## 2. Reconstruction on selected members

The test concerns order-sensitive recovery. It uses both endpoints of each series, both March 2022 tables, the exceptional physical numbering and both December 2026 tables on the same day. Index the retained rows from zero. Store the physical position at index zero and whenever it departs from its predecessor plus one. Independently store the section at index zero and whenever its literal value changes. Reattach the first field by increment between stored positions, the second by exact carry between section starts, and compare the entire ordered string matrix with the input through its last row.

| Date | Full table designation | Rows | Physical starts | Section starts | First and last physical positions |
| --- | --- | ---: | ---: | ---: | --- |
| 2019-07-01 | OFFICES-REG | 88 | 9 | 9 | 4–99 |
| 2020-03-28 | OFFICES | 3,107 | 8 | 8 | 3–3,116 |
| 2022-03-01 | OFFICES-REG | 88 | 9 | 9 | 4–99 |
| 2022-03-01 | OFFICES | 2,727 | 8 | 8 | 3–2,736 |
| 2022-12-01 | OFFICES | 2,610 | 20 | 8 | 3–2,632 |
| 2026-12-01 | OFFICES-REG | 92 | 9 | 10 | 4–103 |
| 2026-12-01 | OFFICES | 2,194 | 9 | 9 | 3–2,204 |
| 2026-12-30 | OFFICES | 2,198 | 9 | 9 | 3–2,208 |

All 13,104 rows round-trip with 81 physical starts and 70 section starts. A jump can skip more than one position. First and last alone cannot locate it. Swapping the first two retained rows of each member while keeping the map would assign two distinct physical positions to the wrong distinct fields. A changed mapping or an ambiguous repeated row calls for a checked correspondence. Reconstructing the fields supplies no new evidence for a deleted formula, actual day, or information absent from the source extraction. This experiment neither mandates a map file nor establishes that a reader should have to reconstruct a business dimension.

## 3. What the current readers actually require

At T abbreviate src/stratbox/domains/russia/cbr as D, D/methods/tables/service_network as N and src/stratbox/sdk/space as P.

| Owner and lines | Consequence for the comparison |
| --- | --- |
| D/routes.py 98–103, N/README.md 3–9, N/context.py 4–12 | Two members in one prefix, different capture and day bases. Use the actual table context. |
| N/bank_offices/representation.py 17–64 and observations.py 5–36 | Canonical order, mandatory leading fields and identifiers. Physical row locates evidence. Section joins region in the dimensions. Blank, dash and text have distinct treatment. |
| N/territorial_offices/representation.py 12–32, 38–70 and 73–122 | Header recognition can remove markers. Canonical input retains literal headings and the trace columns. The replay check additionally uses declared sheet, rows, columns, scope and formula locations. |
| N/territorial_offices/observations.py 15–72, D/methods/interpretation/service_network.py 11–62 | Duplicate recognised labels, unknowns and unresolved fields can prevent a projection or restrict it. Preserve national and territorial scope, unparsed evidence, period basis and partial assessment. The bank branch needs a capture even if an official date is supplied. |
| P/intake/offices.py 21–58 and P/acquisition/records.py 70–95 | Dated archive names are skipped in the manual instant selector. On the wide capture route, check material, counts and issue against a reference, derive a UTC+03 day, then expand. Matching a basename alone does not reproduce this proof. |
| P/layout/naming.py 44–59, 94–125 and tests/integration/space/test_record_filenames.py 16–102 | UTC conversion and conditional slot, profile, selection and part. Name examples with arbitrary payloads establish naming expectations only. The day in the name can differ from a local capture day. |
| tests/fixtures/universal_core/offices-basic.csv 1–3, blob `4f92d2c86d7a075b614b7af41da8765d9927dbb6` | Recheck SYN-069 §3 on a two-row example with leading zeros, quoted punctuation, a zero, blanks and a dash. Test vocabulary absent in some measured populations. |

Removing a trace column from a stored input breaks both inspected validators. It can also break interpretation or the formulas-to-cells test. Keep that finding for Current HOW and any future design of the reader. A projection for economic use has a different purpose. A proposed table view cannot be substituted into a current validator as an undocumented change.

## 4. Cost and disposition

One deliberately redundant exchange would repeat the date and designation, each followed by a comma. Unquoted ASCII at 19 and 23 bytes per data row adds 3,825,802 and 186,760 bytes respectively, 4,012,562 in total. The date alone with delimiter adds 2,304,258. This is hypothetical extra text over the 29,898,478 bytes already present, excluding new header text, indexing, compression, external evidence, transfer and recovery. No claim that these fields occur in the sample or that this ratio carries to another storage engine.

Route the guides and membership to SYN-078 §1, fields and recovery to §§2–3, the period, transformations and missing distinctions to §4. Preserve all negative limits above. A changed file, header class, evidence objective or interpretation reopens its population and any relying projection. Uniform aggregation over unexamined families, proof of effective permissions and a benchmark remain outside this check.
