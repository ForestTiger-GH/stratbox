# Form 1-YUR and legal kinds

**A fall in the number shown under liquidation does not measure a negative flow of liquidations.** The form supplies two stock concepts and a third count whose accumulation interval remains open. Even the same printed code can describe a different group after a revision.

**Target definition YR-1.** This proposed Stratbox definition covers the reviewed Part I population of [FR-01 and FR-06](12-Federal-Tax-Service-publications.md). It establishes the identity of a reported count and the evidence required to use it. It offers no legal determination about a particular entity.

## Contents

1. Distinguish the three quantities.
2. Find the printed field for an issue.
3. Identify the legal kind.
4. Check the territory and the competing totals.

## 1. Distinguish the three quantities

**YR-01 · Population.** Return an exact nonnegative number of entities, scale one, for the selected date, geography, legal kind and measure. Keep the published cell and count status. Exclude sheets counting registration entries. An entity subject to special registration can itself belong to a valid kind. A monetary amount, percentage or number of records cannot be read as an entity count.

| Code | Published meaning | Limit |
| --- | --- | --- |
| Y1 | Legal entities that have not ceased activity, including those in bankruptcy proceedings | Registration status gives no assurance of active trading. |
| Y2 | Entities in proceedings under the definition in force | A stock within Y1 on matched scope. Adding it to Y1 counts those entities twice. |
| Y3 | Entities liquidated through bankruptcy | Source quotation only. The start of accumulation and any resets are unresolved. |

**YR-02 · Comparisons.** Require the effective status definition at both ends of a Y2 comparison, including the covered stages of proceedings. Preserve a continuity question even within a single layout if that evidence is missing. Require Y2 no greater than Y1 for an asserted subset on like terms. A conflict calls for review of both scope and counts. Keep Y3 out of stock change, time sums, monthly differences and shares. A lower later Y3 can be consistent with a reset, revision or change in coverage. See [SC-06 and SC-07](../01-Statistical-objects/12-Register-subtotals-changes-and-shares.md).

## 2. Find the printed field for an issue

**YR-03 · Dated reading.** Use the [native issue](12-Federal-Tax-Service-publications.md), the national kind list, the printed indicator numbers and the actual captions and geometry. Check Part I and any explicit dates against the selected issue. Preserve the actual workbook, member, sheet, row, column, literal and caption evidence for a cell. An offset alone cannot identify it. Use these inclusive issue months. A dash in this table means the role was outside the layout.

| Layout | First to last month | All / commercial / nonprofit | Y1 | Y2 | Y3 |
| --- | --- | --- | --- | --- | --- |
| A | 2012-01 to 2013-04 | 1010 / 1020 / 1030 | 01 | — | 11 |
| B | 2013-05 to 2019-02 | 1010 / 1020 / 1040 | 01 | — | 11 |
| C1 | 2019-03 to 2021-01 | 1000 / 1100 / 1200 | 01 | — | 12 |
| C2 | 2021-02 to 2023-01 | 1000 / 1100 / 1200 | 01 | 09 | 13 |
| C3 | 2023-02 to 2026-12 | 1000 / 1100 / 1200 | 01 | 08 | 12 |

For all kinds combined, January 2023 gives `c09_1000` for Y2 and February gives `c08_1000`. The two fields answer the same search. The move establishes no effective date for a change in covered statuses. Before February 2021 an empty Y2 place in a common table is inapplicable. Even a literal zero there needs investigation.

## 3. Identify the legal kind

**YR-04 · Member selection.** Select Y1, Y2 or Y3 alone for all forms. Append a dot and the reference kind for a narrower member, for example Y1.1100 for commercial entities. Each measure has 37 logical choices including the total. The following table gives direct correspondences for the earlier layouts. In C1, C2 and C3 use the reference number itself, subject to the issue and the actual published measures. A dash gives no direct counterpart.

| Kind | Meaning | A | B |
| --- | --- | --- | --- |
| 1000 | All legal forms | 1010 | 1010 |
| 1100 | Commercial organizations | 1020 | 1020 |
| 1110 | General partnerships | 1021 | 1021 |
| 1120 | Limited partnerships | 1022 | 1022 |
| 1130 | Limited liability companies including additional liability companies | 1023 | — |
| 1131 | Additional liability companies | — | 1024 |
| 1140 | Joint-stock companies | 1024 | 1025 |
| 1141 | Public joint-stock companies | — | — |
| 1142 | Non-public joint-stock companies | — | — |
| 1143 | Open joint-stock companies | — | 1027 |
| 1144 | Closed joint-stock companies | — | 1026 |
| 1150 | Production cooperatives | 1025 | 1028 |
| 1151 | Agricultural production cooperatives | — | — |
| 1160 | Peasant farms | — | — |
| 1170 | Unitary enterprises | 1026 | 1029 |
| 1171 | Federal unitary enterprises | — | — |
| 1172 | Regional unitary enterprises | — | — |
| 1173 | Municipal unitary enterprises | — | — |
| 1174 | Federal treasury enterprises | — | — |
| 1175 | Regional treasury enterprises | — | — |
| 1176 | Municipal treasury enterprises | — | — |
| 1180 | Other commercial organizations | — | — |
| 1190 | Commercial organizations with special registration by the Bank of Russia | — | — |
| 1200 | Nonprofit organizations | 1030 | 1040 |
| 1210 | Consumer cooperatives | 1031 | 1041 |
| 1220 | Real estate owners associations | — | — |
| 1221 | Nonprofit gardening associations | — | — |
| 1222 | Homeowners associations | — | — |
| 1230 | Institutions | 1032 | 1042 |
| 1231 | Federal institutions | — | — |
| 1232 | Regional institutions | — | — |
| 1233 | Municipal institutions | — | — |
| 1240 | Nonprofits subject to special registration | — | — |
| 1241 | Nonprofits with special registration by the Ministry of Justice | — | 1043 |
| 1242 | Nonprofits with special registration by the Bank of Russia | — | — |
| 1250 | Other nonprofit organizations | — | — |
| 1251 | Personal foundations | — | — |

**YR-05 · Historical gaps.** In A, 1023 includes additional liability companies. In B, 1023 excludes them. Retain the latter with its own meaning. A proposed sum with B 1024 needs separate authorization and evidence of disjoint and exhaustive coverage. It cannot supply a reported 1130. Likewise keep open and closed distinct from public and non-public. A kind reporting Y1 only cannot supply the other measures. Require a new binding for later layouts or a discrepancy with this table.

## 4. Check the territory and the competing totals

**YR-06 · Geographic coverage.** Compare each relevant kind's country, district and constituent territory membership with the established population. A change of row order alone need not lose a value. Preserve the original name and code together where a code recurs, including historical code 50. Require independent assignment under [TP-01 through TP-04](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md). Record duplicate coordinates, missing and additional rows and their effects.

On 1 June 2019 the reviewed exception retains only 1000. The 32 other kind sheets lacked Novgorod Oblast, code 53. Require the exact issue and matching restriction, including no extra geography. A selective reading must establish the same scope from the inventory and the relevant sheets. Do not extend the exception to another date, to an unverified subset or to an inferred zero.

**YR-07 · Reconciliation.** For the same issue and measure distinguish three checks. Identify operands, outcome and the positions affected. A narrower answer can carry evidence of broader checks without returning all their inputs as requested cells.

| Check | What a discrepancy means |
| --- | --- |
| Country against the sum of constituent territories | Review coverage and overlap before making an additive claim. Do not include districts as extra constituents or overwrite the reported country. |
| Kind sheet against the corresponding territorial sheet | A conflicting value disputes that subject and field. A repeated code or absent check sheet can leave the check unavailable. |
| All forms against commercial plus nonprofit | When all three are applicable on the same perimeter, require exact equality. A disagreement implicates all three terms. Missing support cannot count as agreement. |

**YR-08 · Scope of reliance.** Show missing, protected, disputed and unchecked positions separately. An unresolved header or competing identity blocks that reading. A missing comparison prevents a claim of successful reconciliation. A verified all-forms figure can still answer a narrower question where the omitted kinds are outside that use. Carry the qualification to [RP-04](../04-Data-identity-and-reuse/08-Register-profiles-and-reuse.md) and the [book or panel](../05-Product-and-release-obligations/04-Register-comparisons-and-monthly-books.md).
