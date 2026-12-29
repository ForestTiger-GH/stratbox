# Reading evidence in the regional workbooks

This guide covers the rolling Bank of Russia tables for lending and funding,
the FNS enterprise register and form 1-YUR in the regional mart. It explains
how to distinguish an accepted observation from a derived value, a withheld
number or a territory awaiting review.

Use the edition’s `coverage.json` for the plan, supplementary counts, rejected
inputs, unresolved labels and `qualifications`. Use `observations.jsonl.gz`
for exact decimal values, source coordinates, dates and calculation methods.
The input snapshot and the source list in the edition index identify the files
used for that calculation.

## Contents

1. **Financial measurements** explains monthly issuance, accumulated flows and closing stocks.
2. **Territory rules** explains annotated district totals and unresolved FNS areas.
3. **Register identities** describes the arithmetic checks available for each row.
4. **Excel precision** describes how to reuse large counts without rounding them.

A publisher interprets each value using its header, period, unit and
source coordinates. The product then decides whether that observation
meets a particular sheet obligation. Check the source token and its
qualification together. A withheld value, a missing component and a
reported zero make different contributions to coverage.

## 1. Financial measurements

The regional finance reader validates an amount in millions of rubles against
the worksheet header. An absent unit, competing scales, loan counts and an
ambiguous accumulation period invalidate the measurement. Check the original
header and its sheet before supplying a replacement. A `financial_header`
qualification identifies the metric, scale, frequency, basis and annual reset
where applicable.

| Basis | Source meaning | Monthly operation |
| --- | --- | --- |
| `closing_stock` | Balance on the first day of the following month or at month end | Keep the published observation for that close |
| `monthly_flow` | Issuance for a named calendar month in a registered monthly table | Keep that month's amount |
| `year_to_date` | Issuance explicitly accumulated from the beginning of the calendar year | Keep January and subtract the preceding cumulative observation in February through December |

The subtraction uses one sheet, currency, territory and source revision.
For January through March, cumulative amounts 10, 20 and 30 yield flows 10,
10 and 10 and a first-quarter sum of 30. A missing February leaves the
February and March flows unknown. An observed April can still use the
observed March accumulation. A negative derived flow triggers a data check.
The quarter or year requires every monthly flow in its calendar interval.

The regional reader selects one delivery for each series and issue before
it checks worksheet eligibility. A complete set of typed worksheet records
takes precedence over the original from the same edition. Retained APK
results take precedence over their industry operands. If a sheet was never
retained, an identical verified original can supply the missing coverage.
A pending worksheet control blocks that role, including fallback through
the original or an older delivery. Use an explicit snapshot to reproduce
an earlier selection. Mixed editions or duplicate worksheet roles in a
pinned selection are rejected.

The reader opens each selected table on demand and checks currencies
across the selected siblings. Each monthly observation carries the index
of its own input in the release evidence. Issuance records preserve the
measurement header. A `regional_flow_header_missing` diagnostic calls for
a new extraction from the source workbook.

The offline regression in
`tests/integration/space/test_regional_worksheet_parity.py` compares the
64 lending and funding measures from 17 synthetic publications, in-memory
tables and a reopened records-only space. It checks values, gaps, reporting
dates, calculation methods, period inputs, coverage and worksheet identity.
This comparison covers the fixture layouts. Historical publisher editions
still require their own replay.

The `currency_reconciliation` entry counts signed differences between
published totals and the sum of ruble and foreign-currency groups over
comparable source months, including supporting months. Independent rounding
can produce a difference of one million rubles in either direction. The
workbook preserves the published total.

## 2. Territory rules

### 2.1. Bank of Russia funding

Five funding series publish district totals with an asterisk. They cover
client funds, organization accounts, corporate deposits, entrepreneur funds
and individual deposits including escrow. The reader qualifies exact labels
for the Southern, Siberian and Far Eastern federal districts in the regional
window. The composition changes of 1 August 2016 and 1 December 2018 precede
the opening observation on 1 January 2020. A new unsupported note or a
different marker requires review. The `territory_footnote` entry retains the
source label, marker, original notes when available, mapped role and first
source coordinate. Earlier record files can lack note text.

A historical Crimean district row retains its reported marker. The amount
outside Russia is supplementary in the seven funding series. The domestic
plan counts neither extra row. Read the national total directly. Adding
published districts, provinces including autonomous areas, or the foreign
row to it would change the scope or duplicate amounts.

### 2.2. FNS territory codes

An Arkhangelsk or Tyumen observation may include or exclude autonomous
districts. Codes 29 and 72 alone cannot establish that choice. A confirmed
assignment must identify the FNS series, release date, subject and perimeter.
Each subject contributes one planned slot, even though the workbook offers
two display rows.

If the assignment is pending, inspect `fns_perimeter_pending` qualifications.
Each entry records the issue, label, code, possible perimeters and original
field values with their status and source coordinate. Both candidate cells
stay blank. Adding a rule requires publisher evidence for that release.

## 3. Register identities

Within one date and territory, the reader checks the grand total against
the six supplied components independently of optional subtotal columns.
It checks each legal form against its three size categories and forms each
size total across the two legal forms. A contradictory supplied count stops
assembly. A blank subtotal can be calculated from complete operands while
a disclosure marker stays protected. Zero is a reported count.

A `sme_consistency` entry records checks that remain `unverified` because
operands are missing. For example, a grand total of 999 with six counts of
one is inconsistent even when both subtotals are blank. Five counts and one
unknown leave the six-way comparison unverified.

## 4. Excel precision

The writer stores integers of 16 or more digits as text and verifies those
digits against the exact ledger. This keeps 9007199254740993 intact. Excel
sums may ignore text cells. Use the exact evidence ledger and integer or
decimal arithmetic when those values must participate in calculations.

See [Regional workbooks](regional-mart.md) for admission and publication
and [Period conversion](period-conversion.md) for interval operations.
