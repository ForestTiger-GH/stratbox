# LLD-SBX-A01-000580 · Regional date and territory coverage

**Count distinct obligations before counting eligible values.** This proposed [coverage design](../../../02-What/01-Stratbox/05-Product-and-release-obligations/10-Regional-coverage-by-territory-and-date.md#1-identify-the-reporting-rows) builds the [regional position set](../../../03-How/01-Stratbox/06-Edition-and-delivery/19-Counting-regional-obligations.md) from dated rules. The example is a plan through November 2026 with a separate industrial horizon. Its counts make no claim about which sources actually arrived.

[Direct dependencies](34-Regional-obligations-dependencies.md#lld-sbx-a01-000580) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000200#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m02) · [R03](#lld-sbx-a01-000580r03). Classifies each expected combination once and keeps supplemental observations separate.
- Contributes [ARC-SBX-A01-000200#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m01) · [R02](#lld-sbx-a01-000580r02). Generates the due end positions using the applicable measurement windows.
- Contributes [ARC-SBX-A01-000060#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m03) · [R02](#lld-sbx-a01-000580r02). Qualifies actual housing survey terms on their distinct calendars.

## Contents

1. Build the reporting roles and alternative perimeters.
2. Generate dated eligibility.
3. Match a contribution to one duty.
4. Reconstruct the totals and challenge gaps.

## 1. Form the territorial sets

### LLD-SBX-A01-000580#I01

**FIXED.** The book assembler owns the expected position and its verdict. A duty is the tuple of product profile, frequency, measure identity, assigned end and required reporting role or explicitly allowed choice group. Retain the component definition versions and selection boundary with that identity. An additional value cannot repair a different missing duty.

### LLD-SBX-A01-000580#R01

For each [selected measure sheet](31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r01) construct the [ordered roster](../../../02-What/01-Stratbox/05-Product-and-release-obligations/10-Regional-coverage-by-territory-and-date.md#1-identify-the-reporting-rows). Emit the country, then each of the eight districts followed by its named reporting positions. Check the names and perimeters as well as district lengths 18, 12, 8, 7, 14, 7, 10 and 11. Append the seven [additional roles](../../../02-What/01-Stratbox/05-Product-and-release-obligations/10-Regional-coverage-by-territory-and-date.md#1-identify-the-reporting-rows) without promoting them into the first 96. Preserve 103 display roles. An unidentified row cannot supply the specified other category.

Identify the inclusive and exclusive forms of Arkhangelsk and Tyumen using the [dated perimeter decision](../02-Source-methods/03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02). In a choice profile replace the two required roles of each pair by one duty accepting either identified form. Preserve both actual display positions. Keep Nenets, Khanty-Mansi and Yamalo-Nenets independently. Select the following sets at each due date.

| Family | Required reporting roles | Count |
| --- | --- | ---: |
| Lending, funds and industrial comparisons | Country, districts and all subject positions | 96 |
| Legal register and survey outside rates | Same with both pair choices | 94 |
| SME register | Subject positions with both pair choices | 85 |
| January population | All subject positions | 87 |
| Survey rates | Districts only | 8 |

## 2. Establish the eligible dates

### LLD-SBX-A01-000580#R02

Start with [the closed axes](27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r02) and intersect each measure's declared eligibility with the commissioned horizon. In the example the end is 30 November 2026, the information date is 17 December 2026 and industry stops at August 2026. Due membership is independent of observed releases. Apply the evidence cutoff after generating obligations. Keep uncovered requests beyond confirmed definition windows explicit pending a supported extension.

Lending, funds, SME counts, Y1 and Y3 use all closes. Begin Y2 at January 2021 using the following February issue. Population uses every December, including one whose required January evidence is missing. For industry use both monthly measures through August and full-year comparisons only on the annual axis. Keep the 2019 opening on every applicable axis.

For survey closing roles 1 through 8 require the immediately following first to lie inside the respective inclusive [survey window](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#2-survey-calendar). Never extend the older definition to meet a later gap. In the two rate roles the change from simple average to weighted rate does not authorize splicing their values. For roles 9 and 10 generate every contributor of the [full interval](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r02). Here the eligible monthly profile begins July 2026 under the August issue. Require every month in that interval to be inside the applicable window for the particular field. An earlier accumulation cannot fill a month. Require actual evidence separately for each due term.

### LLD-SBX-A01-000580#R03

For each unique due tuple collect admissible candidates under its exact definition, geography, date, qualifier and controls. Resolve rival editions before counting. For a fixed position require one determinate supported reading. Preserve other equivalent support as evidence. Conflicting readings with no governing resolution leave the affected duty open. For a choice group qualify each form separately. Two determinate forms can both be shown. Count one satisfied duty and one supplement. Preserve any unresolved matter on the other form. A single ambiguous row qualifies for neither. A fixed-perimeter comparison must establish like terms independently.

Distinguish verified zero, reported zero awaiting controls, structural zero, withheld, not applicable, missing and disputed. Credit a structural zero only where the definition establishes it as the required number. Never infer one from a blank. For each due item record one satisfaction or one open status with the set of actual causes. Keep source absence, missing member, unsupported period, geography, revision, validation, calculation and access separate. Maintain cause-to-position incidence as well as the distinct open count. A joint cause is not a new gap on top of each affected occurrence.

**BOUNDED_OPEN.** Traverse a materialized expected set or generate it in directory, axis and role order. Require a checked unique key and complete coverage in either case. A sorted comparison consumes each required and observed role once after ordering, retaining the current choice group. Bound material, active candidates and evidence separately. On interruption retain the proven prefix, pending group and remaining denominator. Verify summaries against actual positions before exposing permitted totals.

## 3. Rebuild the reference plan

### LLD-SBX-A01-000580#R04

For each frequency use N = (84, 28, 7) and Y2 counts Y = (71, 23, 5) in monthly, quarterly, annual order. Sum 64 × 96 × N, 94 × (2 × N + Y), 12 × 85 × N and 87 × 7 for the base. Independently enumerate the following counts by survey position.

| Axis | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Month | 74 | 74 | 26 | 68 | 11 | 73 | 47 | 34 | 5 | 5 |
| Quarter | 24 | 24 | 8 | 23 | 3 | 24 | 15 | 12 | 1 | 1 |
| Year | 6 | 6 | 2 | 6 | 0 | 6 | 3 | 3 | 0 | 0 |

Multiply columns 7 and 8 by eight districts and all others by 94. Add 96 × 162 monthly and 96 × 7 annual industrial positions. Require 672,635 monthly, 218,995 quarterly and 55,707 annual. Compare actual identities in both directions. Totals alone cannot detect an omitted period replaced by a duplicate.

### LLD-SBX-A01-000580#V01

The base contains 886,021 duties. With the survey it contains 931,113. The full set has 947,337. Of 941,378 eligible values suppose 6,286 are supplements and all other values satisfy distinct duties. Then 935,092 positions are satisfied and 12,245 remain open. Counting every value understates the remainder by 6,286.

### LLD-SBX-A01-000580#V02

Lose one January stock for all required subjects. Count one missing underlying population per subject, 87 distinct stock gaps and 261 missing appearances across three books if no alternative evidence exists. Adding two supplementary perimeter readings cannot close these duties. If three causes affect one occurrence, count that occurrence once and preserve all three causes.
