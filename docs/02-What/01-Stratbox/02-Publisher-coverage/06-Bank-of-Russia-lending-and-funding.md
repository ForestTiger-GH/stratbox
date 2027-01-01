# Bank of Russia lending and funding

The same heading can identify debt in one table and a portfolio including purchased claims in another. Choose the publication, population and measure together. An issuer total, a count of borrowers and a calculation on the underlying loans answer different questions.

**Target definition LF-1.** This proposed scope gives a Stratbox user a choice of 40 Bank of Russia publications and their native table roles. The directory describes the target coverage. Availability and qualification remain specific to an edition and requested use. For monetary surveys and external debt see [rolling statistical tables](07-Rolling-statistical-tables.md).

## Contents

1. Select the publication and the expected tables.
2. Identify corporate, small business and district populations.
3. Distinguish household, mortgage and construction measures.
4. Identify which funds are included and which claims survive a change.

## 1. Publication and roles

**LF-01 · Scope of selection.** The analyst can ask for one native table, a named set or the full applicable set for one publication. Identify each requested role within that publication. Distinguish a dated occurrence from a rolling history that can replace earlier data. C07, C08, C17 and C18 require a specific issue date. The other 36 are rolling. In both cases fix the [material and revision under IS-01 through IS-04](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). A filename, tab position or familiar spelling alone cannot establish a role.

**LF-02 · Expected membership.** Each directory row below names the roles that a user must be able to distinguish. For a three-way split, keep the published total, rubles and the publisher's foreign group separately, even when all amounts are expressed in rubles. Keep the actual foreign perimeter, including precious metals where specified. The shorthand in the directory counts tables by subject, never observed rows or successful readings.

| Pattern | Required distinction | Roles |
| --- | --- | ---: |
| D6 | Outstanding debt and its overdue part, each with a three-way split | 6 |
| I3 | Amount issued, three-way split | 3 |
| MR12 | D6 plus acquired claims and inclusive debt, each with a three-way split | 12 |
| Q3 | Number of loans issued, three-way split | 3 |
| B3 | Balance, three-way split | 3 |
| B1 | Ruble balance alone | 1 |
| M3 | Mixed measures in three denomination tables | 3 |
| P1 | One table of mixed components | 1 |
| District | Total debt, total overdue and total issuance as conditional roles | 3 |

There are 156 roles outside the two district publications and six district candidates. For each requested role identify the actual period, applicable fields and any supporting checks, unread parts, ambiguity or absence. An overdue request may require reading the principal as a control even when the caller wants only the overdue result. Two visible candidates for the same role leave a conflict even when every expected name appears. Preserve unaffected roles under [SQ-02 through SQ-07](04-Qualifying-a-source-table.md). A complete set cannot be inferred by counting successes. Selecting or saving the result of a calculation is a separate choice.

## 2. Corporate lending

**LF-03 · Portfolio and location.** For the corporate total identify the published perimeter of legal entities and individual entrepreneurs. Distinguish small and medium enterprises (SMEs) and individual entrepreneurs within SMEs. Preserve whether a regional assignment concerns the borrower, a qualifying branch or another party. Confirm [coverage and geographic role under TP-04 through TP-06](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md) before comparison. Within a pair below the first code has the first pattern.

| Code | Publication scope | Pattern |
| --- | --- | --- |
| C01, C02 | Regional corporate debt and issuance | D6, I3 |
| C03, C04 | Regional SME debt and issuance | D6, I3 |
| C05, C06 | Regional debt and issuance of entrepreneurs within SMEs | D6, I3 |
| C07, C08 | Dated corporate industry matrices by territory | D6, I3 |
| C09, C10 | Corporate debt and issuance by source activity group | D6, I3 |
| C11, C12 | Corporate debt and issuance by OKVED2 economic activity | D6, I3 |
| C13 | SME portfolio history by published category | D6 |
| C14 | SME debt by OKVED2 | D6 |
| C15 | Debt of entrepreneurs within SMEs by OKVED2 | D6 |
| C16 | SME issuance by OKVED2 | I3 |
| C17, C18 | Federal districts by OKVED2 for the corporate and SME populations respectively | District each |
| C19 | SME loan and borrower counts | P1 |
| C20 | Corporate portfolio including acquired claims by interest rate type | P1 |

**LF-04 · Activity and period.** Keep the classifier edition and grouping in force. An older sector and a new activity class need a supported correspondence. In C13 preserve the subgroup and parent as different observations. For C16 require an issuance heading and an actual interval. A June amount and a January through June amount can both have that heading. An unresolved accumulation basis blocks [monthly use under LD-02 through LD-04](../01-Statistical-objects/03-Loan-disbursements-across-periods.md).

For C07 and C08 keep the 26 published activities and 96 geographic rows of the defined layout separately for each native role. Require the actual roster, order-independent assignments, relevant headers and controls for a claim of full coverage. A changed layout needs fresh qualification. The geographic rows include overlapping presentations. For scope, dates and the difference between published and calculated columns see [industry aggregates](../01-Statistical-objects/05-Industry-loan-aggregates.md).

**LF-05 · Conditional readings.** Qualify each district role by the actual population, heading, issue date, measure and point or interval. The complete grid for one such role covers the Central, Northwestern, Southern, North Caucasian, Volga, Ural, Siberian and Far Eastern federal districts, each with sections A through M, P, R and other. Require all 128 distinct pairs. A duplicate and an omission can still give 128 rows. A declaration of debt for a book cannot establish an issuance interval or guarantee the presence of all three roles.

In C19 distinguish borrowers with debt at a point, recipients during an interval and loans made. Two loans can have one recipient. One borrower can appear in several months. In C20 require a dated monetary balance, the inclusive rights perimeter and the rate category. A fixed portfolio has no benchmark. A named benchmark requires support within its variable-rate parent. The amount under a rate heading remains an amount.

## 3. Household and mortgage measures

**LF-06 · Rights and construction.** The household scope of H01 and H02 extends beyond mortgages. H01 covers household debt even where a locator suggests a mortgage publication. Require the published residency, geography and population of the requested row. Keep shared construction agreements and individual housing construction distinct. A narrower scope can be inside the wider one. Require the basis of transfer and valuation before testing a portfolio against purchased claims. Preserve the reported inclusive portfolio independently.

| Code | Publication scope | Pattern |
| --- | --- | --- |
| H01, H02 | Household loan debt and issuance by region | D6, I3 |
| H03, H04 | Mortgage debt, all and under shared construction agreements | MR12 each |
| H05, H06 | Mortgage amounts issued, all and under shared construction agreements | I3 each |
| H07, H08 | Mortgage loan counts, all and under shared construction agreements | Q3 each |
| H09, H10 | Mixed mortgage measures, all and under shared construction agreements | M3 each |
| H11 | Mixed mortgage measures for individual housing construction | M3 |

**LF-07 · Mixed rows.** Identify amount, count, outstanding or overdue debt, weighted rate and weighted term by the row's meaning, unit, scale and period. A loan count can have a denomination without being a currency amount. Preserve the rate as a percentage and the term in the specified time unit. Distinguish 0.04 shown as 4% from a literal four already expressed in percent.

Any combined rate or term requires its own compatible weight rule and inputs. With equal amounts at 4% for twelve months and 8% for 36 months, amount weights give 6%. Weights proportional to amount times term give 7%. A reported rate alone cannot decide which rule applies. A missing weight can leave the published rate usable while blocking reconstruction.

## 4. Funding

**LF-08 · Coverage of a balance.** Identify the date, residency, account, certificate, subordination and escrow boundaries that apply to the requested funding population. Preserve whether the geographic role concerns the place of attraction. Never infer a disjoint partition of all funds from the labels below.

| Code | Publication scope | Pattern |
| --- | --- | --- |
| F01 | Nonbank client funds within the applicable exclusions for subordinated funding | B3 |
| F02 | Organization account balances | B3 |
| F03 | Corporate deposits excluding individual entrepreneurs, with the applicable deposit certificate scope | B3 |
| F04 | Individual entrepreneur funds, including accounts and deposits | B3 |
| F05 | Household funds including escrow | B3 |
| F06 | Household funds excluding escrow | B3 |
| F07 | Household escrow balances for real estate settlement | B1 |
| F08 | Client funds by published component | B3 |
| F09 | Budget funds by level on accounts at credit institutions | B3 |

**LF-09 · Limits on reuse.** In this definition, eligibility for the F06 comparison starts at the native date 1 July 2019. An earlier row can retain its source meaning. The F05 and F06 difference requires a matching perimeter and still needs separate evidence to equal F07. The latter is distinct from a project finance survey. It has no three-way [currency check under OC-05](../01-Statistical-objects/04-Overdue-shares-and-currency-checks.md).

A component of F08 requires its own supported identification, including whether household funds include escrow. A catalogue entry alone cannot resolve it. For F09 require the budget level, supported parent, account scope, monetary unit and stock date. An unqualified component retains its native evidence with the limitation visible. A new interpretation or replacement issue requires [reassessment under IS-07 and IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) for the affected results before further use.
