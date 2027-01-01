# Office network change and density

A net gain of two offices does not tell an analyst how many sites opened. A correct count can also produce a misleading density if the population belongs to another area. State which comparison is wanted before interpreting a change in the network.

**Target definition ND-1.** These proposed Stratbox obligations cover change between office counts and the density of stationary offices per 100,000 permanent residents on 1 January. Direct, notebook and application readers are entitled to the same answer for the same qualified inputs and scope.

## Contents

1. Decide whether the network is comparable.
2. Interpret a change between two observations.
3. Choose the January inputs.
4. Calculate and combine densities.
5. Check what survived a handover.

## 1. Which network

**ND-01 · Comparison basis.** The analyst can request a change between two identified observations of the same measure. Specify the earlier and later dates and their meaning, institution or group, geographic perimeter, office classes, unit, source issues and applicable revisions. Distinguish two snapshots, two official reference dates and two revisions of one reference date. A revision difference describes a change to the reported picture. It cannot establish movement between two dates.

**ND-02 · Continuity.** Establish the institution and reporting population on both sides. A name match or current registration entry alone cannot settle continuity through a transfer, split or merger. For a fixed group, resolve all contributing members together, including entrants, departures and any overlapping predecessors. A selected group at each date can answer a different question about changing membership. Identify that choice and any resulting limits.

A regional count can grow because the reporting boundary expanded. An institution can gain branches by acquiring another network with no new site anywhere. Show a supported published comparison separately from a reconstruction on constant terms. A claim of comparable change needs evidence for the affected classes, participants and [dated territory under TP-06](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md). If those conditions fail, the reader may still be entitled to the two individual levels.

## 2. Change in counts

**ND-03 · Net change.** For comparable exact counts report the later count minus the earlier count, in offices. If relative change is requested, report 100 times the difference divided by the positive earlier count, in percent. With an earlier zero the absolute change can be known while the relative result is unavailable. Identify an absent operand rather than treating it as zero. Distinguish an observed zero change from an unsupported comparison.

From 20 to 22 the change is +2 offices, or +10%. Two openings and no closures fit these levels. Five openings and three closures also fit. Gross openings and closures require evidence of the individual events, with transfers and reclassifications resolved. A rise from zero to two is a gain of two with no defined percentage growth.

## 3. Which January inputs

**ND-04 · Numerator.** For the direct density use the qualified Bank of Russia territorial stationary count on 1 January, with the classification of [BO-04](../02-Publisher-coverage/05-Bank-of-Russia-office-counts.md#3-which-categories-enter). Count each required component once from the same eligible territorial issue. Exclude bank snapshots, mobile and representative offices and combined service counts. A zero numerator requires evidence for all required components. A published total for a wider category cannot repair a missing contribution.

**ND-05 · Denominator.** Require the positive reported 1 January stock of permanent residents in persons for the same year, territory and perimeter. Identify the selected Rosstat bulletin or operational population series, edition, status and basis. Keep conflicting readings unresolved until a defensible selection exists. An annual mean, an estimate of another date, a count of households or an unsupported mapping cannot stand in for that stock. A population of zero gives no defined rate.

Use the actual measurement dates. A January stock displayed against the preceding December close still refers to January. The publications may have arrived on different days. Both must be eligible by the specified cutoff under [IS-02 through IS-05](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). A ratio reconstructed today can be valid even when it could not have been used at the earlier decision.

## 4. Density and arithmetic

**ND-06 · Numerical result.** For exact eligible counts express density as 100,000 times stationary offices divided by permanent residents. State the unit and retain the exact numerator, denominator and multiplier for this result. For a displayed density or percentage use the requested nonnegative number of decimal places, two by default, rounding the exact result once to nearest with ties to even. Distinguish a rounded zero from an exact zero. A comparison or threshold uses the unrounded quantity unless the question explicitly concerns a displayed value.

| Offices | Permanent residents | Offices per 100,000 at two places |
| ---: | ---: | ---: |
| 30 | 150,000 | 20.00 |
| 1 | 160,000 | 0.62 |
| 3 | 160,000 | 1.88 |
| 0 | 160,000 | 0.00 |

The middle rates are exactly 0.625 and 1.875. For a question about exceeding 0.62 the second row qualifies. Its displayed value equals 0.62. Moving an intermediate rounding step before multiplication can change the answer.

**ND-07 · Combined territory.** A requested reconstruction across territories needs complete, disjoint and compatible coverage for the numerator and denominator separately. Establish both against the same target under [TP-04 and TP-05](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md). Compute a new rate from the totals. A simple mean describes an equally weighted collection of areas. It cannot substitute for the density experienced per resident across them. Keep reconstruction distinct from the direct comparison for a published territory.

Take two disjoint areas with 8 offices for 45,000 persons and 22 for 105,000. The combined rate is 30 × 100,000 / 150,000 = 20. Their individual rates are about 17.78 and 20.95. Including the whole parent as a third component gives 60 offices for 300,000 persons. The quotient is still 20. The combined counts are wrong. A matching benchmark cannot replace the coverage check.

## 5. What follows the result

**ND-08 · Evidence and limits.** For each requested place and date, report the qualified answer or the applicable limitation. Keep a supported subset distinct from a complete result. Preserve the selected count, population, dates, source roles, correspondence, classification, precision and scope of checks within the reader's rights. A changed input can require a new assessment even when the displayed rate is identical. If a necessary distinction cannot travel, limit what the next reader may infer.

A compact direct table and a [Universe selection under UE-01 through UE-04](../04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md) can support the same ratio. Any restrictions, duplicate mappings or missing cells still matter on either route. Apply [AR-05 through AR-07](../03-Operation-contracts/01-Analytical-requests-and-result-scope.md) to the returned scope and custody and [IS-06 through IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) to a revised result. A new calculation leaves an earlier [forecast input under FC-03](../../02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md) identifiable on its own terms. A [Windows evidence view under DW-06](../../04-Desktop/01-Local-and-connected-workspaces/01-Windows-work-and-client-exit.md) and a [short view under MR-03](../../05-Mobile/01-Remote-capabilities/01-Remote-inspection-and-decision-limits.md) must retain the limits without exposing protected values by subtraction.
