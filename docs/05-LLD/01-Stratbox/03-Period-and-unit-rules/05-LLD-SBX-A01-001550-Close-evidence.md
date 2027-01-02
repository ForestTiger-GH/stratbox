# LLD-SBX-A01-001550 · Actual closes and previous eligible readings

**A scheduled closure and a missing close lead to different answers.** This proposed [selection decision](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#2-which-calendar-was-used) resolves the [actual observations on each side](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/23-Matching-the-bounds-of-a-comparison.md), including simultaneous returns and a previous eligible value outside the visible history.

[Direct dependencies](06-Close-evidence-dependencies.md#lld-sbx-a01-001550) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001550r02). Chooses a supported earlier reading under the explicit search order.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001550r03). Verifies four actual endpoints for the two specified movements.

## Contents

1. Recover the native observation.
2. Select a close without moving the question.
3. Match two movements.
4. Explain the searched extent.

## 1. Bind the evidence

### LLD-SBX-A01-001550#I01

**FIXED.** The statistical position owner qualifies occurrences. The evaluator selects a temporal relation and keeps each actual reporting history. An incomplete view has no authority to establish a maximum over the series.

### LLD-SBX-A01-001550#R01

For every [required bound](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r04) recover original measurement date or span, quote basis and unit, applicable schedule and exceptions, authorized reporting assignment and [actual availability](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02). Use the calendar and time zone in effect at that position. Place each approved adjustment once, recording the native role and its transformation. A March amount published in April remains a March amount. Matching the two report headings cannot establish two valid observations.

For a complete interval require the actual span or a permitted reconstruction of that span. For a scheduled close resolve the last required session from the schedule and exceptions, then test the quotation at its actual close. If the schedule is in dispute, preserve all candidate required instants. A missing quotation on an open day fails the exact request. An earlier observation cannot move the schedule.

## 2. Search a permitted alternative

### LLD-SBX-A01-001550#R02

**BOUNDED_OPEN.** Exact requests stay fixed. For an expressly requested previous eligible observation restrict the population to times strictly earlier than the current observation. For an as-of choice include the bound itself unless the order excludes it. Apply the [declared age rule](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02) and eligibility separately. Measure age from the actual observation, using the specified calendar, sessions or elapsed time and the declared equality rule. A release cutoff is a second test.

In descending time groups within the agreed horizon, require evidence that every closer admissible group was examined or excluded. At each group resolve repeats and [eligible revisions](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04). Take the first supported winner that no allowed resolution of an uncertain rival could replace. A definitely ineligible closer candidate can be skipped. An unresolved closer candidate, unexamined interval or unresolved tie that can alter identity prevents selection. Equal printed values cannot prove the identity. A fully checked empty range supports absence only within that range.

## 3. Match four endpoints

### LLD-SBX-A01-001550#R03

For simultaneous movements require the declared correspondence of both starts and both ends, actual sessions covered, units and any rebasing. A same-date label across time zones needs the agreed instant or session relationship. Verify the count of steps on each applicable schedule before calling either movement one session.

For a named comparison on successive common observation dates first form the eligible date sets on both sides. Intersect by the admitted correspondence. Order the intersection and choose adjacent entries in it. Prove that no intervening date could join it, including a date missing from both returned pages. Establish the two actual changes anew and retain both native spans. A common pair may span different numbers of sessions.

## 4. Return a bounded answer

### LLD-SBX-A01-001550#R04

Return requested and selected instants, calendars, actual elapsed span, issue and information boundary for every operand. Retain the deciding closures, exclusions, unresolved competitors and off-screen history under the permitted [evidence limits](../05-Selective-recomputation/13-LLD-SBX-A01-000310-Evidence-for-a-bounded-question.md#lld-sbx-a01-000310r04). A recovered quotation changes the relevant inquiry under its new eligibility. Preserve the earlier result. With sorted groups a full two-series pass consumes at most their combined lengths in advances plus qualification and schedule checks. Bound those checks, alternative expansion and elapsed work separately. A stopped scan cannot certify an unseen predecessor.

### LLD-SBX-A01-001550#V01

January 100 and March 120 with no eligible February allow +20 over two months under a complete preceding-eligible search. The strict monthly comparison is unavailable. Hide an eligible February 110 by filtering the page. The correct previous selection becomes February. A search unable to inspect February cannot certify January.

### LLD-SBX-A01-001550#V02

The month ends on Sunday and Friday is scheduled open. A missing Friday leaves the exact close absent despite a Thursday quote. An evidenced Friday closure may make Thursday the scheduled close. For Monday to Wednesday on one series and Tuesday to Wednesday on another, matching only Wednesday cannot establish common movements.
