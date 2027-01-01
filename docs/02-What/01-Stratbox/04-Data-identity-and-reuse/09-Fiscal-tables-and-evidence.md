# Fiscal tables and evidence

An analyst can receive a compact file, recover every number and still be unable to say which source cell was absent. First decide whether the recipient needs a figure, a calculation, a check against the original or evidence of what was available before a deadline.

**Target definition FT-1.** These proposed Stratbox obligations specialize [compact records](02-Compact-records-and-detached-extracts.md) for the Ministry of Finance. They cover ten source matrices, three document roles and five calculated roles. The exchange examples define recognizable readings. They impose no storage arrangement on a caller.

## Contents

1. Recognize the table, edition and time convention.
2. Distinguish a missing position from an empty field.
3. Identify a document reading or a derived table.
4. Check a restricted extract and a harmonised edition.

## 1. What the name and header can establish

**FT-01 · Collection.** Within permitted discovery keep each budget's M, Q and Y editions together and the fund's matrix and reports discoverable as one family. A caller can distinguish a moving selection, a named occurrence, a dated issue and a timed capture of undated material. An observation date cannot select the issue of a rolling table. Two captures with different bytes can require separate identities even under the same name.

| Reference designation | Source role | Measurement columns |
| --- | --- | --- |
| ANNEX3-M, ANNEX3-Q, ANNEX3-Y | Federal execution | Monthly, quarterly or annual |
| ANNEX8-M, ANNEX8-Q, ANNEX8-Y | Consolidated including state extra-budgetary funds | Monthly, quarterly or annual |
| ANNEX6-M, ANNEX6-Q, ANNEX6-Y | Consolidated budgets of constituent entities in aggregate | Monthly, quarterly or annual |
| NWF-M | Fund movements and positions | Monthly with actual days where applicable |

For example, `2026-11-12_ANNEX3-M.csv` names a table assigned the issue day 12 November. `CAP-20261112T093000Z_NWF-M.csv` identifies a capture at 09:30 UTC on that day. Both need corroboration for any claim about publication, bytes, competing occurrences or prior access under [IS-01 through IS-06](04-Issue-selection-and-historical-use.md).

**FT-02 · Economical matrix.** The reference CSV has UTF-8 text, one header and one row per selected line. Budget rows start with `line,indicator`, fund rows with `line,indicator,unit`. Keep line identifiers as text and retain the meaning of any qualified detail address. The remaining fields correspond to ordered, unique measurement columns. Identify months, quarters and years unambiguously, for example `2024-02`, `2024-Q1` and `2024`. Carry an explicit position day when material. If one shared heading cannot carry all dates, supply the distinct dates with the affected roles or limit the export.

Keep constant perimeter, currency, scale, edition and definitions once at their actual scope. Preserve the units varying by fund row, any exceptional scale, notes and access conditions. Separate operational history from useful statistical fields. A copied line must still carry or resolve the context needed by its recipient.

## 2. What an empty field cannot prove

**FT-03 · Values.** Preserve reported decimal magnitudes exactly, including zero and sign. Keep a plain dash distinct from zero. In the compact profile an empty field can represent a missing cell, an observed blank or an inapplicable position. Recover exclusion only from the [effective line definition](../02-Publisher-coverage/16-Budget-execution-lines-and-history.md) and actual year. For an applicable empty field, the file alone establishes no reason. Preserve the reason separately with a verified link to the exact table and position whenever it matters. Protect withheld values and their inference. Never encode a failed interpretation as harmless emptiness.

**FT-04 · Independent coverage.** For a full matrix require all expected roles and periods under [BL-08](../02-Publisher-coverage/16-Budget-execution-lines-and-history.md) or [NF-07](../02-Publisher-coverage/17-National-Wealth-Fund-movements.md), including explicit accounting for exclusions. Establish both endpoints, internal gaps and the requested combinations separately. Each active line must account for the same selected columns. Report missing values even in a structurally complete rectangle. A new measured line, unexplained omission, ambiguous date, duplicate or unaccounted position precludes a full export. A safe subset may be identified explicitly.

One file has 36 months of all three headlines. A second drops the final month on every line. The second can have unique, consecutive columns and an internally complete rectangle. It fails the original 36-month request. A third file retains 36 months but only one of the three measures. Counting dates misses that loss.

## 3. Other readings

**FT-05 · Statement table.** A volume, preferred-share or VEB-deposit table identifies its own report, date, subject and field meanings under [FD-01 through FD-08](../02-Publisher-coverage/18-Fund-volume-shares-and-deposits.md). Keep each verified institution and instrument distinct where needed. A subject name in a placement is no entitlement to a regional series. Preserve the bounded assessment and, for converted material, the original and conversion evidence needed for the promised checks. A row selected from one table cannot convey complete document coverage.

**FT-06 · Calculated table.** A reader can distinguish the following outcomes independently of how the table was obtained. Retain the calculation definition, original occurrences and operands, effective settings, result status, perimeter, frequency, actual date or interval, unit, scale, precision and permissions at the smallest adequate scope.

| Result | Additional evidence needed |
| --- | --- |
| Budget period flow | Reset or preceding cumulative, current close and common earlier basis |
| Budget change | Earlier actual window, later window and comparison rule |
| Budget ratio | Ordered measures, paired source occurrence and denominator status |
| Fund residual | Exact pair, common date, valuation and authority for the derivation |
| Fund position change | Prior and current stock, dates and reporting convention |

A missing value for an undefined ratio requires an explicit status. An unlabelled blank cannot supply it. The basic table can carry numbers while the assessment and original source evidence remain elsewhere. Reopening it without those premises limits verification. A reported balance, a [budget increment](../01-Statistical-objects/14-Budget-increments-changes-and-ratios.md) and a [fund residual](../01-Statistical-objects/15-Fund-residual-and-position-changes.md) retain distinct origins even in a common view.

## 4. A narrower handover

**FT-07 · Reuse.** A caller can select one line and period without claiming the rest. Maintain the required controls for the intended use and disclose which were checked, lost or never supplied. A reported figure without a formula, cell position or original may still be quotable within its evidence. A fresh audit needs the exact original details. Reordering or filtering must preserve the connection to the surviving entries. If that connection fails, withhold the stronger claim.

**FT-08 · Harmonisation.** Resolve supported codes, calendar and units when forming records. Preserve the original and unresolved distinctions where applicable. Require a fully qualified interpretation for each contribution to [Universe under UE-01 through UE-03](03-Harmonised-Universe-editions.md), with release competition, missing states and origin preserved across supported engines. A qualified records subset can supply a [direct fiscal view](../05-Product-and-release-obligations/05-Fiscal-overviews-and-national-tables.md) on its own evidence under [SP-03 through SP-08](01-Statistical-positions-and-permitted-routes.md). That use creates no automatic archive, shared edition or right to recover it after the last copy disappears.
