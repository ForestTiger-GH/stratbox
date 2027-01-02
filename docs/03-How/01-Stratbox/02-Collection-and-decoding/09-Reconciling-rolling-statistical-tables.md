# Reconciling rolling statistical tables

**Match observations by their source hierarchy and actual period before choosing between overlapping ranges.** A wider year band can contain an older figure, a revision or a different measure.

**Target Stratbox procedure.** For native reading and supported source comparison across thirteen Bank of Russia series. Establish wider analytical use separately.

## Contents

1. Expand the selected series.
2. Recover the actual observation.
3. Check growth, signs, prices and valuation.
4. Resolve overlapping debt ranges.
5. Report the scope of verification.

## 1. Which tables should be present?

**A1 · Expand the [RS-01](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#1-selection-and-evidence) directory.** Choose the required statistical roles and preserve the hierarchy of each series. A growth set contains three separate bases, prior month, corresponding period a year earlier and the publisher's year-to-date base. Establish whether the entry gives a change or an index.

| Series | Selectable roles | Templates |
| --- | --- | --- |
| `annex_survey_dc` | Unadjusted and seasonally adjusted monetary annex | 2 |
| `balance_odc` | Balances, loans, deposits in M2X and other deposits | 4 |
| `monetary_agg` | Aggregates, sectors and growth set | 5 |
| `survey_cb`, `survey_dc_new`, `survey_odc` | Positions, transactions and growth set for each of the central bank, depository corporations and credit institutions | 15 |
| `exchange_rate` | Monthly, quarterly and annual shares | 3 |
| `households_bm`, `households_om` | Household balances and transactions respectively, each unadjusted and seasonally adjusted | 4 |
| `debt_cur-mat_new`, `debt_maturity`, `debt_new` | Each requested year range within its own debt series | 3 |
| `debt_securities` | Nominal and market value each at monthly and quarterly frequencies | 4 |

There are forty templates. Replace the three debt templates by the actual required ranges. Two for each gives 37 + 6 = 43 tables. Account for observed and expected ranges separately.

## 2. Which entry is being read?

**A2 · Recover the source coordinate.** For [RS-02](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#1-selection-and-evidence) fix the edition, original hierarchy, heading, period, unit, scale, status, value as reported and location. Identify supporting and hidden sheets, ambiguous candidates and unread material. A metadata tab cannot satisfy a statistical role. Resolve multiple matches before giving a unique answer. Preserve independent qualified siblings and disclose omissions within rights.

Apply [RS-03](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#1-selection-and-evidence) before filtering. Keep a stock date or full interval even when selecting by its end. June and the second quarter may match the same last day. Return both if requested or hold a unique choice open. Bind the subset to its parent and check the [historical edition and cutoff](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md) for claims about earlier use. A rolling replacement can change that June figure in place.

## 3. What do the digits represent?

**A3 · Preserve the publisher's units and signs.** For [RS-04](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#2-interpreting-a-row) distinguish levels, transactions and reported growth, including adjustment state and actual base. If a stock rises from 100 to 115 while transactions give 12 on that basis, investigate the remaining 3. The level change alone cannot identify its cause. A stored 0.125 with supported percent formatting and a literal 12.5 in percent units both give 12.5 percent. A quoted percent character alone cannot decide the multiplier.

For a credit institution balance check identify one total on each side for the same period, unit and scale. Compare the stated amounts under their actual signs. Distinguish absence, a duplicate, incomparable bases and disagreement. Equal totals leave the contributions to verify.

Under [RS-05](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#2-interpreting-a-row) check period, direction, unit quantity and endpoint or average for an exchange quote. This reading accepts rubles per one US dollar, euro or Chinese yuan. Preserve other conventions with a limitation. A percentage weight cannot supply a price. For securities check frequency and nominal or market valuation. A quarter label on 2 March cannot establish the 31 March close. Require a supported correspondence before using a following first day.

## 4. Which debt observation survives?

**A4 · Compare the actual alternatives.** Under [RS-06](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#3-overlapping-debt-ranges) group within one series by exact published hierarchy and actual period. Preserve every range, occurrence and row. Review a new parent before joining. Accept 1 January as a prior close only on an applicable convention. Compare maturity at origination with remaining maturity explicitly.

1. Reject a second presentation of the same occurrence as another choice.
2. If status, value, unit, scale, maturity and all relevant qualifications agree, choose a reproducible representative from the actual alternatives. For example, take the earliest starting range among distinct starts as a stated tie rule. Retain the others. Make no recency claim.
3. If any relevant field differs, require a reasoned explicit selection of an actual candidate for this use. Preserve the conflict. Reject an absent, unrelated or unused named choice.

Two occurrences of 100 with equally unresolved maturity can support the same native quotation. They cannot establish 100 due within a year. A known original maturity and a known remaining maturity are different bases even at 100.

## 5. What can another analyst rely on?

**A5 · State the outstanding checks.** Under [RS-07](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#4-further-use) return the supported reading, source row, actual comparison and any unresolved controls or pending independent comparison against original cells. A missing formula result may leave a visible expression available. On reopening identify the same selection and any changed basis, evidence or authority. Two readers using one faulty interpretation can agree. Require separate dated evidence before cross-series equivalence, precedence or [Universe admission](../04-Integration-and-calculation/07-Admitting-a-Universe-edition.md).

**FIXED.** Source comparison preserves range, hierarchy, basis and unresolved distinctions.

**BOUNDED_OPEN.** Use a fixed representative rule only for true ties. Change only maturity, the reporting parent or a footnote and repeat the choice.
