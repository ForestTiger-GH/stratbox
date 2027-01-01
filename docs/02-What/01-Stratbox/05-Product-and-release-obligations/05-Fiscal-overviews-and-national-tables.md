# Fiscal overviews and national tables

A machine view can contain both reported balances and a calculated amount. A national workbook can present three different year-end results on separate sheets. The recipient needs to tell which question each number answers, what is missing and which evidence can still be checked.

**Target definition FV-1.** These proposed Stratbox obligations cover two machine-readable fiscal overviews and the Minfin contribution to the national workbook. They apply to direct use and authorized application requests. The fiscal contribution alone cannot certify the entire workbook.

## Contents

1. Check the three members of a budget overview.
2. Check both parts of the fund overview.
3. Identify the nine national rows and their actual periods.
4. Distinguish an available answer from a delivered edition.

## 1. Budget overview

**FV-01 · Selection.** A caller can request a budget overview for a selected [perimeter and publication](../02-Publisher-coverage/15-Ministry-of-Finance-publications.md), cadence, interval set, edition and evidence cutoff. A collection of such overviews keeps each selection distinct. Require one reported revenue, expenditure and signed balance for each applicable interval. A complete numeric triple and a successful [balance check](../01-Statistical-objects/13-Budget-balances-and-release-comparisons.md) are different conclusions. A reported discrepancy stays visible where permitted. Never replace the reported balance with the implied one.

**FV-02 · Reader contract.** For either machine overview support a CSV reading with metric, perimeter, frequency, actual date or inclusive period, basis, unit, scale, value and value status. Preserve source, issue, origin, precision, coverage, qualifications and authorized verification evidence with the result as in [FT-01 through FT-08](../04-Data-identity-and-reuse/09-Fiscal-tables-and-evidence.md). A detached copy must still distinguish the direct and calculated readings it promises. If conversion to a preview loses that distinction, the preview cannot meet this request.

**FV-03 · Additional flows.** A user may separately request [individual budget flows](../01-Statistical-objects/14-Budget-increments-changes-and-ratios.md) alongside the corresponding reported amounts. Preserve the exact input selection and derivation for each. For six monthly closes of all three headlines there are eighteen required reported positions. A complete six-month breakdown adds eighteen calculated positions. January can give identical amounts in the two groups. Their roles remain different. Missing May can make two months of flows unavailable while leaving the June reported triple intact.

## 2. Fund overview

**FV-04 · Two required parts.** For every requested date the source part contains the reported closing total and amount in other permitted assets under [NF-07 and NF-08](../02-Publisher-coverage/17-National-Wealth-Fund-movements.md). The derived part contains the separately qualified [residual](../01-Statistical-objects/15-Fund-residual-and-position-changes.md) of that exact pair. Require the same edition, actual day, unit, scale, subject, valuation and perimeter and the link from result to operands. Require authority for both the inputs and the derivation. A second format of the source pair cannot supply the derived role.

For a total of 130 and other assets of 95, the derived value is 35 billion RUB. A residual of 35 from 140 and 105 is arithmetically correct for another pair. It fails this request. A source-only offer can be usable on its own while leaving the overview incomplete. Never present the result as independently reported official liquidity.

## 3. National fiscal block

**FV-05 · Membership.** The national workbook reader must be able to locate the public finance block from the contents and identify Minfin as the issuing body in the source column. On each monthly, quarterly and annual sheet distinguish the following nine native headline rows in billion RUB. Identify the measure, perimeter and applicable time basis in the reading. Preserve exact underlying dates and source evidence even where several rows share a heading.

| Perimeter | Revenue | Expenditure | Balance |
| --- | --- | --- | --- |
| Federal | Annex 3 line 1 | Annex 3 line 2 | Annex 3 line 3 |
| Consolidated including state extra-budgetary funds | Annex 8 line 1 | Annex 8 line 2 | Annex 8 line 3 |
| Aggregate of consolidated budgets of constituent entities | Annex 6 line 1 | Annex 6 line 2 | Annex 6 line 3 |

**FV-06 · Time basis.** Use the corresponding monthly and quarterly cumulative publications with explicit year-to-date meaning. Label the annual rows as annual amounts and use the annual issue. Omit a redundant “since the start of the year” in the annual title. A single December date can have three different published readings. Keep them on their proper sheets. A missing annual result remains missing even if the two other December readings agree.

A one-year request with twelve months, four quarters and one year has 108 monthly, 36 quarterly and nine annual fiscal positions before any documented exclusions. One sheet with all nine rows cannot prove coverage of the other two. The national block reports the publisher's three perimeters. A country observation carried from a regional book, a sum of territories and a consolidated fiscal report need separate [population evidence](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md). None automatically replaces another.

## 4. A correction after delivery

**FV-07 · Scope and acceptance.** Set expected members, qualifying conditions, allowed partial outcomes and effects before the request. Account for each affected position by role, period and edition. Distinguish an absent publication, missing cell, unresolved basis, withheld amount, unverified control and failed calculation. A reader permitting partial work gets the remaining supported scope and explicit omissions. If complete verified figures are required, one unresolved mandatory position prevents that verdict. A related successful overview can remain usable within its own terms.

**FV-08 · Custody.** Under [AR-03 through AR-07](../03-Operation-contracts/01-Analytical-requests-and-result-scope.md) a returned result, a retained table, a shared edition and a recipient's copy have separate outcomes. No save follows from preview alone. A required write with lost acknowledgement leaves its effect uncertain. Check the accepted work and original effect under [EA-06 through EA-08](../../03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md) and [PS-04 and PS-05](../../06-Plugins/01-Provider-capabilities/01-Optional-services-and-effect-evidence.md) before another consequential request. A closed application or an expired offer cannot establish that the earlier issue was withdrawn.

**FV-09 · Reissue.** On a correction identify changed material and every affected control, derivative, view and [forecast reference](../../02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md). Recheck basis, access and joint disclosure for the intended audience. A later blank replacing a value explicitly differs from silence about that position. Preserve the meaning of the original quotation under [IS-06 through IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). A revised report does not authorize overwriting an accepted edition, retrieving a withdrawn copy or sending another. Identify which earlier uses remain valid, which are disputed and which require a new decision.
