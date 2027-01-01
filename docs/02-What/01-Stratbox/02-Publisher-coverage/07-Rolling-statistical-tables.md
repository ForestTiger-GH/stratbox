# Rolling statistical tables

A table headed 2021–2026 can repeat a 2021 balance already present in an older range. The heading identifies coverage. It cannot tell the analyst when the figure changed, which maturity it represents or which revision was available on a past date.

**Target definition RS-1.** This proposed Stratbox offer covers native reading and reconciliation of thirteen rolling Bank of Russia statistical series. It preserves publication evidence for independent review. It grants no automatic economic equivalence across series. See [lending and funding](06-Bank-of-Russia-lending-and-funding.md) for the separate credit portfolio and client balance directory.

## Contents

1. Choose a table, range and revision.
2. Interpret a transaction, percentage, quote or balance.
3. Reconcile overlapping external debt observations.
4. Decide what another reader can use.

## 1. Selection and evidence

**RS-01 · Directory.** The analyst can select one or several named statistical roles within a series. Each series has its own hierarchy. Short series names in the table identify the particular publication within the stated family. A reported growth set contains three separate measures against the preceding month, corresponding period a year earlier and the publisher's year-to-date base. Establish the exact base and whether the entry is a change or an index.

| Series | Selectable content | Role templates |
| --- | --- | ---: |
| Monetary annex `annex_survey_dc` | Unadjusted and seasonally adjusted annex | 2 |
| Credit institution balance `balance_odc` | Balances, loans, deposits in M2X and other deposits | 4 |
| Monetary aggregates `monetary_agg` | Aggregates, sectors and reported growth set | 5 |
| Central bank `survey_cb`, depository corporations `survey_dc_new`, credit institutions `survey_odc` | Positions, transactions and reported growth set in each survey | 15 |
| Exchange rates `exchange_rate` | Monthly, quarterly and annual shares | 3 |
| Household finance `households_bm` and `households_om` | Balances and transactions respectively, each unadjusted and seasonally adjusted | 4 |
| External debt `debt_cur-mat_new`, `debt_maturity`, `debt_new` | Each observed year range within the chosen series | 3 |
| Debt securities `debt_securities` | Nominal and market valuation, each at quarterly and monthly frequency | 4 |

There are 40 templates. If each debt series has two ranges, the same directory describes 43 tables. Account for the ranges actually encountered and the ones required for the request. Sheet order cannot choose a growth horizon.

**RS-02 · Source coverage.** For the chosen edition distinguish visible statistical roles, supporting or hidden sheets, ambiguous matches and unread material. A role needs a unique supported interpretation including the original hierarchy, heading, period, units, scale, status, value as reported and source location. Two matching candidates remain ambiguous. A metadata sheet cannot satisfy a statistical request. Preserve a valid independent table if a sibling fails, with the missing result exposed under [SQ-05 through SQ-08](04-Qualifying-a-source-table.md).

**RS-03 · Period and revision.** Identify the full source edition and coverage of the selection. Allow selection by actual point or inclusive end for a flow, retaining the entire interval. A month and a quarter can share that end. Preserve both when requested and disclose ambiguity if a unique observation is required. A filtered set remains distinct from its parent. A rolling source may change in place. Apply [IS-01 through IS-06](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) to a repeat or a historical question. Neither a year band nor a retained period label establishes earlier access.

## 2. Interpreting a row

**RS-04 · Levels and changes.** Keep stocks, interval transactions and reported growth distinct. A change in the stock need not equal transactions. Preserve adjustment state, comparison base and sign. Keep a quoted percentage, the underlying number, and any display multiplier separately recoverable. A stored fraction 0.125 with supported percent formatting represents 12.5%. A literal 12.5 in percent units already has that magnitude. A percent sign used only as quoted text is insufficient evidence.

For the balance of credit institutions preserve the publisher's signs. An assets and liabilities check requires a single identified total on each side for the same period, scale and unit. Compare the stated values on that common basis. Distinguish a missing side, duplicate total, incomparable basis and actual disagreement. Leave the balance check open on failure. Two equal totals alone cannot certify the rows beneath them.

**RS-05 · Exchange and securities.** For a currency quote identify direction, unit quantity, observation period and whether the quote is an endpoint or average. This reading supports rubles per one US dollar, euro or Chinese yuan. Preserve a different convention as source evidence with the limitation visible. A weight reported in percent cannot stand in for a price. For securities preserve nominal or market value and frequency. A quarter-labelled observation on 2 March cannot establish a 31 March close. A following first day needs a supported closing convention.

## 3. Overlapping debt ranges

**RS-06 · One supported choice.** Within one external debt series, identify a potential overlap by the exact published hierarchy and actual period. Retain every contributing edition, year range and row. A 1 January observation may close the preceding range where the publisher's convention supports it. A new parent in a hierarchy requires review before joining rows. Distinguish original and remaining maturity. Unclear wording leaves the basis unresolved.

| Cases at one position | Entitlement |
| --- | --- |
| The same source occurrence is supplied twice as a different choice | Reject the duplicate choice. |
| Status, value, unit, scale, maturity and relevant qualifications agree | One reproducible representative suffices for the stated reading. Identify it and the full set of alternatives. Make no claim of recency. |
| A field or applicable note differs | Require an explicit selection of an actual candidate with grounds before giving a single selected observation. Preserve the conflict. |
| A named choice is absent, unrelated or unused | Report the selection error. Do not silently substitute another row. |

Two balances of 100 with different maturity bases still conflict for a single reading. Two balances of 100 with equally unresolved maturity can support a repeated native quotation. Neither establishes the amount due within one year. A choice of revision settles only the question it was authorized to settle.

## 4. Further use

**RS-07 · Limit of reliance.** Give the user the source reading, supporting row, unresolved controls and any outstanding independent comparison of original cells. A missing formula result, uncertain interval or unresolved maturity can block a requested use while leaving the underlying evidence useful. For these thirteen series the scope here ends at native reading and supported source comparison. No automatic mapping to a common indicator, historical precedence or [integrated admission under UE-01](../04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md) follows.

On reopening a retained table identify the same selection, any difference of basis and what can still be checked. Agreement by two readers of the same interpretation can preserve the same error. A wider use needs independent evidence for that use, including relevant dates, definitions, cells and permissions. A separate service or a spreadsheet export cannot remove those conditions.
