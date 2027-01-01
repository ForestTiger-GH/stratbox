# Selecting observations in a report

A reader asks for a change in one region. There is a number for both dates, yet the first covers mortgages and the second covers cards. Each date is populated. The change remains unanswered.

**Target definition DS-1.** These proposed Stratbox obligations cover a numerical request on [supplied Frank RG reports](../02-Publisher-coverage/24-Frank-RG-supplied-reports.md). Direct Python, SDK, notebook and application use share the analytical meaning under [AR-01 through AR-03](01-Analytical-requests-and-result-scope.md). A request may end with a single cell, a table, a comparison or a qualified absence.

## Contents

1. What is due — selection and required controls.
2. A product disappears — how to judge a pair or a table.
3. What the next reader can rely on — saving, reopening and release.

## 1. What is due

**DS-01 · Purpose and inputs.** A caller can distinguish review of available material, preparation from a supplied or retained workbook and reading existing records. Identify the selected report and issue, interpretation, required output, permitted reuse, cost and preservation obligations. A read of existing results cannot silently become a new import. A numerical request grants no authority for [source changes under DC-01](04-Changes-to-supplied-files.md) or distribution.

**DS-02 · Expected set.** A reader can specify measure, subject kind and members, periods, dimensions including bank and product, coverage and required controls. Establish the combinations due independently of the available rows. Distinguish a list of specified combinations, a full crossing of the selected axes and a request for whatever matches. For the last case disclose what was searched and why no broader completeness follows. A period-end filter can retrieve several intervals ending on that day. A region filter cannot select a bank simply because the bank has the same name.

**DS-03 · Required support.** For each due combination establish the [workbook reading under DL-05 through DL-08](../02-Publisher-coverage/25-Reading-a-delivered-workbook.md), full period, unit, perimeter and attributable row. Check the controls required by that reading, including any outside the selected rows. Separate a missing member, a conflicting duplicate, an expected exclusion, a failed reading, a protected entry, a present nonvalue and a reported number including zero. A complete accounting of positions can still leave the calculation incomplete.

## 2. A product disappears

Assume one bank and two regions, two products and two stock dates. The table shows amounts in millions of rubles. A dash in North has no established numerical meaning. A blank is a known empty cell. The request names both products on both dates in both regions.

| Region and product | 31 May | 30 June | Supported change |
| --- | ---: | ---: | --- |
| North, housing | 5 | — | Unresolved |
| North, cards | Blank | 7 | Unresolved |
| South, housing | 5 | 0 | −5 |
| South, cards | 2 | 4 | +2 |

**DS-04 · Paired result.** A requested change needs both compatible numbers under [FA-05](../01-Statistical-objects/18-Retail-banking-amounts-and-comparisons.md) for that exact pairing. Eight addressed cells here give six numbers and two of four changes. The apparent increase from 5 to 7 in North switches products. In South the zero is evidence of a reported amount. Removing the North cards row would lose the June reading and evidence of the May blank.

**DS-05 · Partial or strict.** When full coverage is required, report the unmet requirement and withhold the complete result. If an independent partial offer is allowed, give the supported combinations with their own qualifications, unresolved obligations and exclusions. In the example the South changes can survive a missing North amount. Failure of a required control on the whole sheet can instead defeat both. Restrict results, counts, explanations and combinations of answers that would disclose protected facts under [FS-08](../04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md).

## 3. What the next reader can rely on

**DS-06 · Retained table.** A full retained table can support a new offline choice where identity, actual values, source meanings, qualifications and permission remain verifiable. A selected extract must state its scope, parent, omissions and remaining checks under [CR-04 through CR-08](../04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md). Avoid repeating constant delivery details on every row. A surviving receipt may prove that a table contributed earlier without enabling an authorized read now. If the caller requires the original, an extract alone is insufficient.

**DS-07 · Reopening the answer.** Distinguish reopening a fixed result, calculating again on the same observations and making a [new delivery choice under DI-03 through DI-05](../04-Data-identity-and-reuse/12-Competing-report-deliveries.md). State which one succeeded. Recheck the affected extent after a changed input, lost association or revised rule. An expired result must remain distinguishable from a request that never produced a value. A caller's retained copy can still support the more limited check it actually preserves.

**DS-08 · Next use.** A permitted report can consume a qualified selection directly under [SP-04 through SP-06](../04-Data-identity-and-reuse/01-Statistical-positions-and-permitted-routes.md). For contribution to a shared statistical edition require full harmonisation and stated membership under [UE-01 through UE-03](../04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md). Matching region names and monetary units alone give no cross-source equivalence. Identify the evidence for any contribution to an integrated book separately. Delivery of the [original files in a ZIP](../05-Product-and-release-obligations/08-Report-archives-and-receipts.md) certifies no such numerical use.
