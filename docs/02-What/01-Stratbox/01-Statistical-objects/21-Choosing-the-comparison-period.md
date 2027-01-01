# Choosing the comparison period

The January close is 100 and the March close is 120. February is missing. **The change since the preceding observed close is +20. The change since the preceding calendar month is unknown.**

**Target definition LY-1.** Proposed temporal choices for an analytical comparison. The unit of observation can be an instant, a reporting period or an interval between two instants. Preserve the actual time covered on both sides.

## Contents

1. What does “previous” mean?
2. Which calendar was used?
3. What counts as a year earlier?
4. Which intervals can be paired?

## 1. What does “previous” mean?

**LY-01 · Calendar neighbour.** For month-on-month and quarter-on-quarter changes use the immediately preceding calendar month and quarter respectively. For year-on-year changes use the corresponding period one calendar year earlier at the requested frequency. A gap at the required position leaves this comparison unavailable. Sorting the observed rows cannot fill it.

**LY-02 · Other choices.** Support explicitly named endpoints, a stated number of calendar periods and the preceding eligible observation as distinct questions. For the latter identify the actual elapsed span and the scope in which no closer eligible observation exists. A gap in a filtered view cannot prove absence from the series.

## 2. Which calendar was used?

**LY-03 · Date roles.** Preserve original measurement dates, any reporting-date assignment and its authority, the calendar, relevant cutoffs and the time basis of an intraday close. A release in April can report March activity. Retain the issue date separately from the period. Where a date is shifted under a domain rule, identify the native observation on each side.

**LY-04 · Closes.** Establish the required closing instant or complete period before selecting inputs. A market closed on the last day of the month can have a valid last scheduled session. A missing quotation on an open day is a different condition. A last-known observation within a permitted age is a separate as-of question. Identify its age, applicable limit and any unresolved later candidate.

## 3. What counts as a year earlier?

**LY-05 · Leap boundary.** Under an explicit complete-calendar-month comparison, February 2024 and February 2023 have 29 and 28 days. Keep both windows and do not adjust for exposure unless requested. [The stricter fiscal comparison under BI-05](14-Budget-increments-changes-and-ratios.md) excludes that pair. An anniversary of the single date 29 February needs its own mapping or remains unresolved.

**LY-06 · Elapsed coverage.** For cumulative series require like elapsed intervals measured from the corresponding [cycle start](23-Since-the-start-of-the-year.md). Identify a short first year, calendar change or reporting break. A comparison of 53 weeks with 52 needs an explicit rule, even where both issues say “annual”. A twelve-month lag is distinct from a lag of 365 days.

## 4. Which intervals can be paired?

**LY-07 · Two returns.** For a comparison of simultaneous movements establish both endpoints on each side, including any treatment of closures, missing sessions and changes to the quoted unit. A Monday-to-Wednesday return and a Tuesday-to-Wednesday return have a common end. They cannot establish matched one-session movements. A comparison on common successive dates is a different request and may span several sessions.

**LY-08 · Evidence.** Return the selected and requested bounds, mapping, omissions, actual elapsed span and [information available at the cutoff](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). If a needed endpoint lies outside the visible history, expose the [support obligation](../03-Operation-contracts/19-Required-history-and-shared-checks.md). A recovered endpoint can enable a comparison while leaving the earlier dated answer unavailable on its original evidence.
