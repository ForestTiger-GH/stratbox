# Selecting lending and funding tables

**Choose a publication and the economic role within it.** A request for arrears can require the matching principal table even when the caller wants a single result.

**Target Stratbox procedure.** For the forty lending and funding publications in the Bank of Russia directory. The [rolling survey directory](09-Reconciling-rolling-statistical-tables.md) counts a different set of objects.

## Contents

1. Build the expected list.
2. Check corporate populations and activities.
3. Qualify district and mixed corporate tables.
4. Distinguish household and mortgage measures.
5. Establish the funding perimeter.

## 1. Which tables must be found?

**A1 · Expand the requested roles.** Under [LF-01](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#1-publication-and-roles) choose one role, an explicit set or the full applicable publication. Require an issue date for C07, C08, C17 and C18. For the other 36 identify the actual rolling history. Fix [edition and revision](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md) for both. Separate supporting reads, calculations and requested saving.

Use the [LF-02](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#1-publication-and-roles) patterns with the publication directory below. For every three-way split distinguish the reported total, ruble group and publisher's foreign group including precious metals where specified. Preserve all three even when valued in rubles.

| Pattern | Expand for each publication |
| --- | --- |
| D6 | Outstanding and overdue debt, three roles each |
| I3, Q3, B3 | Three roles for issued amounts, issued counts or balances respectively |
| MR12 | D6 plus three each for acquired claims and inclusive debt |
| M3, P1 | Three denomination tables with mixed measures, or one mixed table respectively |
| B1 | One ruble balance |
| District | Test total debt, overdue debt and issuance separately as conditional roles |

For each expected role establish the actual period, fields, [source checks](../03-Interpretation-and-alignment/01-Qualifying-a-source-table.md) and one supported correspondence. Record unread, absent, conflicting and independently valid parts. Two candidates for a role can coexist with an empty list of missing roles. Neither sheet order nor the total number read proves complete assignment.

## 2. Who and what is in the corporate table?

**A2 · Match the population before comparing.** For [LF-03](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#2-corporate-lending) identify legal entities and individual entrepreneurs in the combined corporate population, small and medium enterprises (SMEs) and entrepreneurs within SMEs. Resolve whether the [territory](../03-Interpretation-and-alignment/03-Resolving-territories-and-reporting-rows.md) describes a borrower, branch or other party. In the first six pairs below the first code takes D6 and the second I3.

| Publication | Population or axis |
| --- | --- |
| C01 and C02 | Regional corporate |
| C03 and C04 | Regional SME |
| C05 and C06 | Regional entrepreneurs within SMEs |
| C07 and C08 | Dated industry matrices by territory |
| C09 and C10 | Corporate source activity groups |
| C11 and C12 | Corporate OKVED2 activities |
| C13 | SME portfolio history by published category, D6 |
| C14 and C15 | SME and entrepreneur-within-SME debt by OKVED2 respectively, D6 each |
| C16 | SME issuance by OKVED2, I3 |
| C17 and C18 | Corporate and SME federal districts by OKVED2 respectively, District each |
| C19 and C20 | SME counts and corporate inclusive portfolio by rate type respectively, P1 each |

Under [LF-04](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#2-corporate-lending) identify the applicable classifier edition and correspondence across changes. Keep C13 parents separate from subgroups. For C16 read the issuance heading and actual interval. A June end can represent June alone or six months. Hold [monthly use](../04-Integration-and-calculation/12-Building-quarterly-and-annual-loan-disbursements.md) pending that distinction. For each C07 or C08 role match the actual list of 96 geographic rows and 26 activities by heading and meaning. Check every assignment after reordering. Preserve overlapping territorial presentations. Requalify a changed layout before claiming coverage. A [calculated industry group](../04-Integration-and-calculation/14-Calculating-agribusiness-and-forestry-aggregates.md) cannot supply the source matrix.

## 3. What needs additional evidence?

**A3 · Check conditional roles.** For [LF-05](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#2-corporate-lending) test C17 and C18 separately by population, heading, issue date, measure and actual point or interval. For each full role cross Central, Northwestern, Southern, North Caucasian, Volga, Ural, Siberian and Far Eastern federal districts with sections A through M, P, R and other. Require all 128 distinct pairs. A second Central A in place of Volga P leaves 128 rows and one missing pair. A general debt description cannot guarantee all three measures.

For C19 distinguish borrowers with debt on a day, recipients in an interval and loans made. For C20 establish a dated balance including acquired claims and the applicable rate category. A fixed portfolio has no benchmark. Check the parent variable category for a named benchmark. Under either heading the balance is money.

## 4. What is the household measure?

**A4 · Inspect the table behind the name.** Under [LF-06](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#3-household-and-mortgage-measures) H01 and H02 cover regional household debt (D6) and issuance (I3). A mortgage-like locator for H01 cannot narrow that scope. Check actual residency, geography, population, transfer basis and valuation. Preserve the reported inclusive portfolio independently.

For each following pair use all mortgages first and shared construction agreements second. Verify inclusion before aggregation.

| Publication | Role |
| --- | --- |
| H03 and H04 | MR12 each |
| H05 and H06 | I3 each |
| H07 and H08 | Q3 each |
| H09 and H10 | M3 each |
| H11 | M3 for individual housing construction only |

For [LF-07](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#3-household-and-mortgage-measures) distinguish amount, count, principal, arrears, weighted rate and weighted term by row, period, scale and unit. A loan count can have a denomination. A stored 0.04 formatted as percent can mean the same rate as a literal four in percent units. Establish weights for each reconstruction. Equal amounts at 4 and 8 percent for twelve and 36 months give 6 percent with amount weights and 7 percent with amount times term. An unavailable weight may leave a reported rate readable.

## 5. Which client funds are included?

**A5 · Check the account perimeter.** Under [LF-08](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#4-funding) use B3 except for F07, which takes B1. Establish stock date, residency, place of attraction, certificate, account, subordination and escrow definitions as applicable.

| Publication | Required distinction |
| --- | --- |
| F01 | Nonbank client funds with applicable subordinated exclusions |
| F02 | Organization accounts |
| F03 | Corporate deposits excluding individual entrepreneurs, with the specified certificates |
| F04 | Individual entrepreneurs' accounts and deposits |
| F05 and F06 | Household funds including and excluding escrow respectively |
| F07 | Real estate settlement escrow of households |
| F08 | Published components of client funds |
| F09 | Budget funds by level in accounts at credit institutions |

Apply [LF-09](../../../02-What/01-Stratbox/02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md#4-funding). Start the F06 comparison on 1 July 2019 inclusive by native date. Preserve earlier source readings separately. Match F05 and F06 perimeters before subtraction and require independent equivalence to F07. Keep the project finance survey separate. F07 has no [three-way currency check](../04-Integration-and-calculation/13-Checking-overdue-shares-and-currency-components.md). For F08 identify actual component ancestry and escrow treatment. For F09 verify the level, parent, account scope, monetary unit and date. Preserve unsupported components with limits. Reassess affected uses after reinterpretation or revision.

**FIXED.** The directory gives 156 roles outside the districts and six conditional district candidates. Each actual reading needs edition-specific evidence.

**BOUNDED_OPEN.** Select narrowly or request a complete set. Swap two labels, omit a principal control and change the coverage under an unchanged title.
