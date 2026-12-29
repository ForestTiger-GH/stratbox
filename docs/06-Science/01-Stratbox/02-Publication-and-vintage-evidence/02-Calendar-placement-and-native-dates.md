# Calendar placement and native dates

**A monthly heading can identify a reporting position while leaving two different observation days underneath it.** A table marked 30 November might compare a register dated 10 November with a count at the opening of 1 December. Calling both observations “as of 30 November” would create a new factual claim.

The following calendar is a worked convention for monthly stocks. Its inverse gives dates to look for. Whether an issue exists, which edition qualifies and what an analyst actually knew require separate evidence.

## Contents

1. Recover two native dates from one close.
2. Check both directions across a leap day and a year boundary.
3. Distinguish an exceptional issue from a missing one.
4. Calculate three answers to a request for the latest figures.
5. Find the first claim to reconsider after a change.

## 1. The native date, boundary and heading

Suppose each table gives one stock on its **native date**, the day to which the measured value applies. In this example the date used to name the issue agrees with that day. Verify this premise for another source. A title can instead date a release of figures for the previous period.

Let a reporting **boundary** be the first day of a month. The preceding day is the displayed **close**. Use two series.

| Series | Regular native date | Boundary assigned | Candidate for a given boundary |
| --- | --- | --- | --- |
| F, an opening stock | First of the month | That same day | The boundary itself |
| T, a register snapshot | Tenth of the month | First of the following month | Go back one day from the boundary and set the day to ten |

For the close of 30 November 2026 the boundary is 1 December. Look for F on 1 December and T on 10 November. Using T on 10 December moves that observation to the 31 December close. If the two T counts are 13,169 and 13,127, substituting the latter removes 42 from the displayed count without revising the original observation.

The paired native dates are 21 days apart. Someone can have joined the register on 15 November. That person would be invisible in the earlier snapshot and might be present in the later stock. A comparison defined as “T at the tenth against F at the next opening” can use the pair as it stands. A claim about simultaneous membership needs evidence between those dates or a stated model of stability. Moving the heading supplies neither.

A displayed date by itself also leaves the series unknown. The inverse takes the **series and boundary together**. Given a purported close, first check that the next day is a first. Treating 28 February 2024 as a month end would fail this check. Given an actual boundary, passing it through the close conversion a second time would shift the question.

## 2. Calendar arithmetic and its domain

If a month has d days, the distance from its tenth to the next first is d − 9 days. One way to find the next first from the tenth is to add 28 days and set the resulting day to one. Day 38 counted within the starting month lies beyond every possible month end and at most ten days into the successor. This argument depends on starting on the tenth. Applying the same procedure to the first of a 31-day month can return the original first.

| T snapshot | Boundary and F candidate | Displayed close | Days from T to F |
| --- | --- | --- | --- |
| 10 February 2023 | 1 March 2023 | 28 February 2023 | 19 |
| 10 February 2024 | 1 March 2024 | 29 February 2024 | 20 |
| 10 November 2026 | 1 December 2026 | 30 November 2026 | 21 |
| 10 December 2026 | 1 January 2027 | 31 December 2026 | 22 |

Over a full 400-year Gregorian cycle, 100 candidate leap years lose the three century years that are not divisible by 400. The 4,800 months therefore give 303 gaps of 19 days, 97 of 20, 1,600 of 21 and 2,800 of 22. A constant shift of 22 days, for instance, lands on 3 March in February 2024. The rule must also preserve the year change in the last row.

For every regular T, the day before its assigned boundary is the last day of the original month. Setting that day to ten recovers T exactly. In reverse, starting at an eligible first, the tenth recovered from the preceding month maps forward to that first. F is the identity on its eligible first days.

**Reversibility depends on the common domain.** For example, a placement rule might accept any first for F, while a search catalog starts with 1 January 2012. A first of December 2011 has a position under the placement rule and no permissible search candidate in that catalog. Likewise, with regular T starting on 10 September 2016, the first regular pair has boundary 1 October 2016. Searching for the September boundary cannot create an August tenth. An invalid boundary such as 2 October is a different error again.

## 3. Exceptions, gaps and field availability

Consider a valid extra register issue dated 1 August 2016. It is not a tenth. A convention admitting only regular pairs keeps this observation separately without an assigned boundary. A regional display covering every issue by its native month could instead show it under 31 August. Under that second convention a reader might see it next to F on 1 September. The first-day rule for F cannot justify applying the same rule to the register.

If a later exceptional month also contains a regular tenth, placing both under that month gives two T candidates. An inverse would have to return both or justify its selection. Choosing the later issue may fit a request for the last snapshot of the month. It fails a request for the exceptional issue. Reusing the regular inverse in that setting silently drops a candidate.

| Evidence | Defensible result | Additional evidence needed |
| --- | --- | --- |
| A valid T on the exceptional first, without a placement rule | Retain the issue with its own date | An applicable exception before pairing |
| F for 1 July 2015 is expected but missing from the inspected holdings | The 30 June close lacks that member in those holdings | Evidence of publication, receipt or an accepted replacement for the intended use |
| A table is present but its older layout has no field for proceedings | The other fields may be usable | The applicable field definition and an observed value, including any genuine zero |
| The calendar reaches January 2027 but the reviewed field mappings stop in December 2026 | The December T and next F are candidates | Confirmation of the new layout and issue before reading F |

One can count positions before finding a single file. October 2016 through December 2026 inclusive has 3 + 10 × 12 = 123 monthly boundaries. If a necessary field first applies in February 2021, at most 11 + 5 × 12 = 71 of those positions support it. These counts describe the opportunity for a comparison. They cannot establish 123 complete pairs or 71 observed values.

## 4. Latest by series, latest together and latest at the time

Consider an invented release history. Both October members are available, no other relevant issues exist, and within a position a released correction replaces the earlier edition for a fresh calculation. All dates in the release column are public availability dates on one clock in 2026. Take each cutoff at the end of the day.

| Close | Series and native day | Edition | Value | Public from |
| --- | --- | --- | --- | --- |
| 31 October | T, 10 October | 1 | 90 | 12 October |
| 31 October | F, 1 November | 1 | 150 | 3 November |
| 30 November | T, 10 November | 1 | 92 | 12 November |
| 30 November | F, 1 December | 1 | 155 | 8 December |
| 30 November | T, 10 November | 2 | 91 | 9 December |
| 31 December | T, 10 December | 1 | 94 | 12 December |

1. **Latest separately on 12 December.** T is 94 and F is 155. Their closes differ. Reporting both with individual dates is possible. The December heading is a placement for an already released snapshot even though the month is still in progress.
2. **Latest complete close on 12 December.** Intersect the eligible closes before taking the latest. November gives T of 91 and F of 155. Looking up the two maxima first and rejecting a mismatch would miss this answer.
3. **Latest complete close as known publicly on 8 December.** November still qualifies but the pair was 92 and 155. One day earlier only the October pair of 90 and 150 qualified. The new correction changes the retrospective calculation while leaving the earlier information set intact.

If a local reader received F for November on 10 December, that reader could still have had only the October pair on 8 December. If arrival is unknown, the public comparison remains possible and the local one stays open. Receipt alone also leaves actual use open. A record of which edition entered the calculation would distinguish an intentional freeze from an unnoticed correction only if it also established why the edition was selected.

## 5. Consequences of a changed convention

Start with the exact question and keep enough evidence to reverse each placement. For a displayed figure that means the source series, original measure and day, issue and edition, rule and any exception, assigned boundary and heading. Add the applicable release, receipt or use evidence when the question has a cutoff. Retaining only a final column can make a later remapping impossible.

Changing a caption alone can leave every allocation intact. Changing the exceptional rule can remove a pair, alter a latest common month or move a comparison across a year end even with unchanged inputs. A correction at an already selected position can change a number without moving the date. Recheck the affected pair, downstream comparisons and any claim to have reproduced an earlier selection. Keep the original result available for questions about what was delivered under the earlier rule.

## Related reading

[Identify the information available at a cutoff](01-Information-available-at-a-cutoff.md) · [Bound membership and change](../03-Comparability-and-geography/02-Bounds-on-membership-and-change.md)
