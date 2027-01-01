# SORS credit source populations

A regional balance by economic activity can require evidence from all ten publications below. Asking for one region narrows the output. It leaves the controls on corporate credit, small and medium enterprises and their individual entrepreneurs in force.

**Target definition SV-1.** This proposed Stratbox reference profile defines the Bank of Russia stock inputs for SORS, the regional corporate credit reconstruction. It applies to a selected date supported by this classification and geographic edition. Confirm their applicability before using a new date. Counts describe expected positions and give no assurance of delivery.

## Contents

1. Select the stock observations.
2. Resolve reporting areas and economic activities.
3. Identify the two residual groups.
4. Test agreement and repeated totals.

## 1. Stock selection

**SV-01 · Common basis.** Fix the native reporting date, permitted availability cutoff, selected source occurrences, definition, reporting step and unit in millions of roubles. Require comparable borrower, residence, allocation and currency boundaries. Record how each chosen revision qualifies under [IS-01 through IS-06](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). A rolling publication may provide several dates. Use only its qualified slice for the selected stock. Verify the dated versions separately.

**SV-02 · Ten mandatory inputs.** The short codes refer to the [LF-01 through LF-05 directory](06-Bank-of-Russia-lending-and-funding.md). Six groups mean outstanding debt and overdue debt, each in roubles, the foreign category including precious metals, and all categories. Two groups mean outstanding and overdue totals only. Keep the two scopes inside C13. The count column gives expected source positions for this profile.

| Publisher key | Book | Required stock coverage | Groups | Count |
| --- | --- | --- | ---: | ---: |
| 01_05_A | C07 | 96 reporting areas by 26 traditional headings | 6 | 14,976 |
| 01_02_A | C09 | 26 national traditional headings | 6 | 156 |
| 01_02_C | C11 | 81 national corporate activity categories | 6 | 486 |
| 01_03_C | C17 | 8 districts by 16 corporate sections or residuals | 2 | 256 |
| 01_11 | C13 | National SME total and its individual entrepreneurs | 6 | 12 |
| 01_11_F | C14 | 81 national SME activity categories | 6 | 486 |
| 01_11_I | C15 | 81 national activity categories for entrepreneurs within SMEs | 6 | 486 |
| 01_12_A | C18 | 8 districts by 16 SME sections or residuals | 2 | 256 |
| 01_13_F | C03 | 96 SME geographic totals | 6 | 576 |
| 01_13_I | C05 | 96 geographic totals for entrepreneurs within SMEs | 6 | 576 |

The ten inputs give 52 groups and 18,266 positions. A district publication can also contain issuance. Its presence does not change this stock selection. Preserve the full six-sheet industry evidence of C07. For other publications identify whether the reader checked a stock slice or the whole book. A slice cannot certify an unexamined sheet.

**SV-03 · Optional history.** The separate 01_05_D history in C01 may add six groups and 576 positions. When included, require full correspondence to the selected regional corporate totals by area, measure and date. Show mismatches and hold the affected comparison. History supplies no substitute for C07 and no additional independent restriction on the same corporate stock. Its absence alone leaves the ten-role request intact.

## 2. Reporting areas and activities

**SV-04 · Geographic membership.** Require the 85 disjoint regional units of the selected reference, their two inclusive parents, eight federal districts and the national total. Preserve the edition and the roster, with every basic unit assigned to exactly one district. The 96 source positions cannot be added together. The Arkhangelsk parent includes Nenets and the remainder. The Tyumen parent includes Khanty-Mansi, Yamalo-Nenets and the remainder. Use [TP-01 through TP-06](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md) to qualify every assignment. A missing remainder cannot be replaced by its inclusive parent alongside the other members.

**SV-05 · Class membership.** Use the OKVED2 edition with the following 88 two-digit class codes. Ranges include both ends. Preserve leading zeros. A more detailed subclass, a translated caption and a traditional heading are separate identifiers. [CW-01 through CW-03](../01-Statistical-objects/10-Industry-correspondence-for-regional-credit.md) define the traditional population and the two conditional correspondences.

| Section | Classes | Section | Classes | Section | Classes |
| --- | --- | --- | --- | --- | --- |
| A | 01–03 | H | 49–53 | O | 84 |
| B | 05–09 | I | 55–56 | P | 85 |
| C | 10–33 | J | 58–63 | Q | 86–88 |
| D | 35 | K | 64–66 | R | 90–93 |
| E | 36–39 | L | 68 | S | 94–96 |
| F | 41–43 | M | 69–75 | T | 97–98 |
| G | 45–47 | N | 77–82 | U | 99 |

## 3. Two meanings of Other

**SV-06 · Published category.** At national level require 80 separately reported classes and an Other covering codes 80, 84, 87, 88, 96, 97, 98 and 99. At district level require sections A through M, P and R individually and an Other covering sections N, O, Q, S, T and U. Validate each district and measure independently. An entry elsewhere cannot fill a local omission.

The district residual includes eight more classes than the national one, namely 77, 78, 79, 81, 82, 86, 94 and 95. Under consistent definitions and full disjoint coverage, the sum of district residuals can be compared with national Other **plus** the eight additional national amounts, allowing for rounding. A separate national value for class 86 and its inclusion in district Other are consistent.

Replacing P by Q throughout the named district headings preserves their number but adds 85 to the residual and removes 86, 87 and 88. Reject the old assignment for that comparison. Do not recover a lost roster from a plausible total or assume that a missing class has zero debt.

## 4. Agreement and repetitions

**SV-07 · Qualification.** Require every intended position exactly once per role with a traceable occurrence, sheet, row, column, source value, interpretation and unit. Validate membership as well as counts. A swapped caption or duplicate replacing a missing row can preserve the expected count. An unresolved amount, negative stock or reconstructed activity presented as a native observation fails this source use. Preserve the disputed evidence under [SQ-01 through SQ-08](04-Qualifying-a-source-table.md).

Check currency totals, overdue within debt, disjoint geography, agreement across sources and nesting of portfolios at the supported precision. Preserve any open endpoint in [RC-03](../01-Statistical-objects/09-Regional-credit-reconstruction.md). Two numerical intervals touching at one excluded boundary have no common value. A successful local comparison leaves the joint test in [RC-04](../01-Statistical-objects/09-Regional-credit-reconstruction.md) outstanding.

**SV-08 · What enters the strict comparison.** Across C07 and C09 only their total headings supply the strict corporate totals. Retain the other 97 × 25 × 6 positions for their own traditional and conditional uses. Of the 18,266 mandatory positions, 3,716 enter the strict aggregate comparison. Each portfolio has six national totals represented both by a country row in the territorial table and by a national reading. Intersect the qualifications on each shared quantity and preserve both sources. These eighteen repetitions leave 3,698 distinct aggregates.

A check from the opposite direction gives 96 geographic and 81 national activity positions for each of the six measures per portfolio. Add 128 district positions for two measures in the corporate and SME populations only. This gives 1,318 corporate, 1,318 SME and 1,062 entrepreneur aggregates. An incompatible intersection blocks reliance. An identical repetition cannot silently double a weight in [CE-01](../01-Statistical-objects/11-Credit-estimates-and-competing-values.md).
