# Compact population tables

A colleague can read a regional stock from a qualified four-column table. The same file alone cannot prove when Rosstat released it, which alternative was available or why a particular cell was empty. State which evidence must accompany the table for its intended use.

**Target definition PT-1.** These proposed Stratbox obligations specialize [CR-01 through CR-08](02-Compact-records-and-detached-extracts.md) for the [population roles under PB-01](../02-Publisher-coverage/22-Population-bulletins-and-January-estimates.md). They define the portable CSV offer, what a recipient can recover without a source workbook and when a stronger claim requires additional evidence.

## Contents

1. Recognize seven table variants.
2. Interpret the visible fields.
3. Judge a standalone table and a group.
4. Decide what can be recovered after transfer.
5. Check reuse in a calculation or integrated edition.

## 1. Collection and filenames

**PT-01 · Portable identity.** Keep related tables together in `records/russia/authorities/rosstat/population-municipalities/` in the reference exchange, without a year folder. The date, table name, territorial qualifier and any operational suffix distinguish the roles. The following examples all refer to issues for 2024. The year in the mean filename is the year measured.

| Channel | Role | Example |
| --- | --- | --- |
| Bulletin | Region stock | `2024-01-01_POPULATION.csv` |
| Operational | Region stock | `2024-01-01_POPULATION-OP.csv` |
| Bulletin | Municipality stock | `2024-01-01_POPULATION-MUN.csv` |
| Operational | Municipality stock | `2024-01-01_POPULATION-MUN-OP.csv` |
| Bulletin | Locality stock | `2024-01-01_POPULATION-LOC.csv` |
| Operational | Locality stock | `2024-01-01_POPULATION-LOC-OP.csv` |
| Bulletin | Region mean | `2023_POPULATION-AVG.csv` |

For a stock use the issue year and 1 January. For a mean recover the bulletin year by adding one to the year shown. No operational mean or simultaneous municipal and locality qualifier belongs to this offer. Confirm eligibility for that issue and the actual existence of the requested role. The filename alone does not establish either. A different name requires an independently retained binding before the same interpretation can be claimed.

## 2. Useful fields

**PT-02 · Exchange shape.** Supply UTF-8 comma-separated text with one header, ordinary CSV quoting and the exact field order below. Quoted punctuation belongs to the field. Each subsequent row has the corresponding number of fields. Administrative entries, run data, repeated issue labels and technical evidence stay out of the statistical rows.

| Role | Header |
| --- | --- |
| Region stock or mean | `region,total,urban,rural` |
| Municipality | `region,municipality,total,urban,rural` |
| Locality | `region,locality,total,urban,rural` |

Use whole persons as unsigned decimal integers of at most thirteen digits, without grouping or leading zeroes except the single digit zero. An empty population field carries no number. Apply the required regional fields and balance limits of [PN-02 and PN-03](../01-Statistical-objects/17-Population-counts-means-and-estimates.md#2-component-checks). A dash in the original can therefore become an empty visible field while the source evidence, if retained, still records the dash. Reject malformed or displaced fields. Do not silently drop a row in order to recover a plausible table.

**PT-03 · Row identity.** Require the full recognizable subject name, explicitly distinguishing the inclusive and exclusive forms under [PN-04](../01-Statistical-objects/17-Population-counts-means-and-estimates.md). Detail requires the qualified path and any necessary occurrence qualifier under [ML-03 through ML-06](../02-Publisher-coverage/23-Municipalities-and-localities.md). Keep names nonempty, readable and unambiguous. Require unique keys within each role, including the region for a local path. Preserve the correspondence to source labels outside the statistical fields where it matters.

A selected list can contain only the requested territories. A claim of full regional coverage requires a complete reading through the last row, the applicable roster and the component checks under [PN-02 through PN-05](../01-Statistical-objects/17-Population-counts-means-and-estimates.md). Replacing one required territory by a recognized supplementary one can leave 87 unique names and 87 balanced triples. The result still lacks a required territory.

## 3. One table or a group

**PT-04 · Independent use.** A user can receive a selected role without opening a data space, retaining a workbook or acquiring a sibling. A copied table with qualified context can support its declared statistical content offline. Identify whether the result covers the full edition role or a selection. Verify the table actually supplied and any agreed identity evidence. An absent final row, a changed cell or an unverified renamed file can limit the claim even when the first row is valid.

**PT-05 · Common origin.** When several members are promised together, establish the exact declared set and each member's role, channel, issue, version, statistical basis and relationship to the claimed release. A joint original claim needs common source evidence. A regional stock from one revision and a mean from another can both bear the expected names. Combining them locally creates a new selection. It cannot certify common publisher ancestry. A valid singleton can still satisfy an independent request.

## 4. What a copy retains

**PT-06 · Scope of proof.** A recipient of only the compact fields in their bound context can distinguish an available value, a reported zero and no number, and read the appropriate stock or mean. Report source status, census basis, publication time, code, physical position and the reason for a missing value as unknown wherever the surviving evidence cannot establish them. The address of a copied cell describes the copy. A request to verify the publisher cell requires the corresponding source evidence under [CR-08](02-Compact-records-and-detached-extracts.md).

When a replacement table claims to preserve an earlier selection, compare the exact requested roles, qualified entities, dates, components, units, value states and all distinctions required by that claim. Check ordering if promised. Preserve disagreements and recoverability of the prior selection. An identical series after two readings of the same omitted rows cannot prove original completeness. A new accepted table still requires separate permission to replace a shared edition.

## 5. Reuse

**PT-07 · Permitted inference.** An analyst can request a table, a projection of particular fields or a subsequent calculation. Respect the source controls required for that selection. Preserve the channel, actual reference date or interval, perimeter, person unit, status, qualifications and constituent evidence. A mean cannot become a stock by assigning the issue's January date. A locality and the parent subject cannot both contribute to the same regional count.

Apply the supported early harmonisation of [CR-05](02-Compact-records-and-detached-extracts.md). A qualified direct report can use the appropriate subset under [SP-03 through SP-06](01-Statistical-positions-and-permitted-routes.md). For a [Universe edition under UE-01 through UE-04](03-Harmonised-Universe-editions.md) require full harmonisation of each admitted observation, including its dated territory and definition. A local path that has no supported mapping remains usable at its native scope. It cannot enter a canonical longitudinal series by name alone. Check the recipient's actual result under [PV-01 through PV-07](../05-Product-and-release-obligations/07-Population-coverage-and-corrections.md).
