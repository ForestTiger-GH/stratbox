# Identifying a table entry

In the first workbook, Central D5 shows 117. In the next, Central C6 shows 115. **The addresses identify where to look. They cannot establish that the same forecast fell by two.**

**Target definition FY-1.** Proposed identity of a recognized forecast entry under [FC-02](01-Forecast-ownership-and-independent-use.md). A coordinate is the combination of dimensions identifying a position within a defined table and forecast.

## Contents

1. Where did the value occur?
2. Which economic position does it represent?
3. How are the headings related?
4. Which ambiguities remain?

## 1. Where did the value occur?

**FY-01 · Occurrence.** Preserve the contribution, document, revision, source occurrence, sheet or table, local address or entry key and any additional fragment needed to establish the reading. A manually entered value can have a document and entry identity without a workbook address. A repeated quotation of an amount can be a second occurrence of the same claim.

**FY-02 · Reading evidence.** Keep the supplied token or cell state, the context used to interpret it, the proposed mapping, the accepted interpretation and the party entitled to confirm it distinguishable. A new interpretation of old material must leave the earlier reading recoverable within its retention terms.

## 2. Which economic position does it represent?

**FY-03 · Coordinate.** Identify the applicable author or contribution, table scope, [scenario](04-Scenarios-and-alternatives.md), measure and kind, population and perimeter, calendar, period or event, units, scale and other differentiating dimensions. A document can reuse the same label for distinct tables. A stable local key requires its applicable definition. A direct entry need not have an external statistical series identifier.

**FY-04 · Distinguishing dimensions.** The following entries are compatible with one workbook and can all display 115. A reader must be able to distinguish them before comparison.

| Table | Scenario | Quantity | Target |
| --- | --- | --- | --- |
| Loans outstanding | Base | Corporate balance | Close of 2028 |
| Loans outstanding | Alternative | Corporate balance | Close of 2028 |
| New lending | Base | Corporate originations | All of 2028 |
| Loans outstanding | Base | Corporate balance | Average over 2028 |

A consistent currency and scale cannot eliminate a difference of measure, alternative or timing.

## 3. How are the headings related?

**FY-05 · Header scope.** Preserve the relationship of row labels, column groups, repeated years, measure names, unit lines and notes to the actual data area. For two blocks both headed “Total”, identify the parent group and the members each total covers. A change of column order alone can leave those relationships intact.

**FY-06 · Time and codes.** Distinguish a year from a date, an interval from a closing date, a numeric identifier from an amount and a display label from a stable definition. For a date encoded as a number, establish the applicable date convention. Preserve significant leading zeros in identifiers such as `0012`. A fiscal Q1 cannot be treated as January through March without its calendar.

## 4. Which ambiguities remain?

**FY-07 · Multiplicity.** Identify competing claims, repeated quotations, distinct observations and positions lacking a unique interpretation. Two rows with equal economic keys and amounts can still come from different authors or different source evidence. Preserve both until their relation is established. An unresolved duplicate cannot be settled by taking whichever occurred last.

**FY-08 · Correspondence.** If the first Central D5 and the later Central C6 both refer to the same comparable year-end corporate balance, currency, scale, portfolio and base path in related submissions, the numerical revision is −2 in those units. An unrelated author, changed perimeter or unresolved second candidate changes that conclusion. Apply [CM-01 through CM-06](12-Comparing-two-tables.md) to the pair.
