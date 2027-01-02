# LLD-SBX-A01-000880 · Monetary surveys and published market readings

**June transactions and a second-quarter figure can share an end date.** This proposed [rolling directory](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#1-selection-and-evidence) resolves [native Bank of Russia observations](../../../03-How/01-Stratbox/02-Collection-and-decoding/09-Reconciling-rolling-statistical-tables.md) before filtering, comparing or reopening them. Each series retains its own hierarchy.

[Direct dependencies](34-Monetary-observations-dependencies.md#lld-sbx-a01-000880) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M05](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m05) · [R01](#lld-sbx-a01-000880r01). Resolves the selected statistical series and expected native roles.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000880r01). Identifies each eligible rolling issue at the agreed event.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R02](#lld-sbx-a01-000880r02). Supplies actual workbook members within the authorized extent.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R02](#lld-sbx-a01-000880r02). Recovers the native period and full hierarchy.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-000880r03). Checks comparability at each monetary reconciliation.

## Contents

1. Expand the roles of the selected series.
2. Recover the actual observation.
3. Check monetary signs, balances and reported growth.
4. Distinguish quotes, weights and security values.

## 1. Select the population

### LLD-SBX-A01-000880#I01

**FIXED.** The rolling series interpreter identifies the native statistical role within a particular edition. A complete answer covers every requested role, period and necessary control. Its scope ends at a supported source reading or comparison. The lending directory has a different population even where its labels resemble a survey.

### LLD-SBX-A01-000880#R01

Freeze the series, selected roles, range obligations, permitted selection, evidence event, cutoff and [eligible release](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04). Expand a growth set into prior month, corresponding period a year earlier and the publisher's year-to-date basis. Keep each horizon independent. Derive the following templates before looking for actual sheets.

| Series | Required distinctions | Templates |
| --- | --- | ---: |
| `annex_survey_dc` | Unadjusted and seasonally adjusted annex | 2 |
| `balance_odc` | Balances, loans, deposits in M2X and other deposits | 4 |
| `monetary_agg` | Aggregates, sectors and growth set | 5 |
| `survey_cb`, `survey_dc_new`, `survey_odc` | Central bank, depository corporations and credit institutions respectively, each with positions, transactions and growth set | 15 |
| `exchange_rate` | Monthly, quarterly and annual shares | 3 |
| `households_bm`, `households_om` | Household balances and transactions respectively, each unadjusted and seasonally adjusted | 4 |
| `debt_cur-mat_new`, `debt_maturity`, `debt_new` | One range template within each debt series | 3 |
| `debt_securities` | Nominal and market value at monthly and quarterly frequencies | 4 |

For the full offer replace each debt template by one role per required range for that series. Account separately for ranges observed, missing, disputed or beyond scope. With two per debt series require 37 + 6 = 43 tables. An incomplete directory cannot prove a full range inventory.

## 2. Establish the coordinate

### LLD-SBX-A01-000880#R02

Check the [actual edition and companions](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r01) and [inspected extent](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02). Identify visible and hidden sheets, metadata, supporting roles and unread areas. A metadata tab cannot discharge a statistical role. Resolve the actual statistical candidate for each role by full heading, hierarchy, series, status, unit, scale, period and controls. Retain competing candidates for an ambiguous role. Distinguish [each native cell](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03) by original location including parent headings. Keep an expression with unavailable result separate from a reported numerical value.

Record a point or both ends and inclusion for each interval. Preserve adjustment state, revision and value as observed. Then apply the requested point or inclusive end filter. For a unique request return ambiguity on more than one eligible interpretation. For a list preserve all requested occurrences. Retain the [parent and omitted extent](05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r04) with a subset. A new copy with the same period label needs the original [historical availability evidence](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) for an earlier-use claim.

## 3. Check the reading

### LLD-SBX-A01-000880#R03

Classify a level, transaction, reported change or index. Bind the actual base, observation interval, adjustment, sign convention and valuation. Preserve the underlying coefficient, displayed symbol and verified multiplier. A stored 0.125 with supported percent formatting and a literal 12.5 in percent units both express 12.5 percent. Quoted punctuation alone supplies no multiplier.

For a supported stock reconciliation take the later level less the earlier level less comparable transactions, on the same perimeter and interval. Keep the signed residual with its precision. Attribute no cause without additional evidence. For the balance check require one actual total per side at a matching period, scale and unit. Compare the stated signed amounts directly. Distinguish missing, duplicated, incomparable, disagreeing and equal totals. A zero difference answers only that test.

### LLD-SBX-A01-000880#R04

For a quote establish the direction, unit quantity, period and endpoint or averaging convention. This reading accepts rubles per one US dollar, euro or Chinese yuan. Preserve other conventions with an explicit limit. A share in percent cannot supply a price. For securities require the actual nominal or market value at the requested frequency and date. A following first day needs a supported closing convention.

**BOUNDED_OPEN.** Traverse a complete edition or an independently delimited role set. Bound ranges, sheets, cells, hierarchy depth, numeric size and comparison effort. Visit each inspected coordinate once after qualification with indexed role and period membership. Return evidence of established independent siblings within rights. A stopped traversal leaves unfinished roles open. Route competing external debt occurrences to the [range decision](35-LLD-SBX-A01-000890-Debt-ranges.md#lld-sbx-a01-000890r02).

### LLD-SBX-A01-000880#V01

A period ending 30 June matches June transactions of 12 and quarter transactions of 35. A unique amount remains unsettled until the interval is fixed. With stocks of 100 at May end and 115 at June end, the comparable monthly residual is 3. Taking 35 instead gives an unsupported −20.

### LLD-SBX-A01-000880#V02

The March quarter has a securities row dated 2 March. The label cannot establish a 31 March stock. A second row on 1 April with the wrong valuation cannot repair it even if the date convention is supported. Exchanging a nominal and a market column can preserve every row count.
