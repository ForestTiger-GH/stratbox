# Attributing a review to a revision

**The final figures and the number of review requests can both be right even when the requests identify the wrong revision.** To test a selective check, compare the affected claims at each change with the claims a complete historical review would find.

A regional analyst needs to correct a paragraph. A forecast reviewer needs to explain a change in a score. Both use the same lending figures. The following invented editions let us count exactly which checks can be skipped, what could make a later change look responsible and how to expose a missing input. The example assumes complete observation of the editions. It concerns evidence for a review, with publication left to the responsible issuer.

## Contents

1. Decide what would change each reader's conclusion.
2. Locate the reviews by examining every edition.
3. Reconstruct the mistake made by a selective check.
4. Distinguish four explanations of a perfect test result.
5. Find the parts of a workbook or statement that still need attention.
6. Reopen the affected copy after an interruption.

## 1. What would each reader want to know?

Assume one authorised sequence of complete replacements. All amounts are exact billions of the same currency. For region A, March and June are calendar-year cumulative flows with comparable first quarters, complete dates, identical coverage and a common reset. Region B supplies a directly comparable second-quarter amount. A third region C belongs to a separately fixed roster. The source can omit C from a replacement. Its omission is independently verifiable in this example.

Two readers have different questions.

- **Regional comparison.** Does A lead, tie or trail B? What is the size of the gap to the nearest whole billion? Is C present for the wider chart? A missing C leaves the A versus B comparison intact and the chart incomplete.
- **Forecast assessment.** For a fixed issued forecast of 150 for A, what is the direction and whole-billion magnitude of the error against this edition? Here error means forecast minus actual. This reviewer explicitly follows revised actuals.

Keep the exact differences for calculation. For each reader retain direction separately from rounded magnitude. Round a positive magnitude halfway between two integers to the larger one. A lead of 0.01 and a deficit of 0.01 have the same rounded magnitude of zero. They answer the direction question differently.

Count one review for a reader at a transition if any part of that reader's answer changes. The opening edition supplies the starting answers. A change of supporting evidence alone still needs recording, but these readers have chosen to receive no separate review for it. A reader quoting every decimal, or scoring only against the first release, would have a different history.

## 2. Establish the complete comparison

Subtract March from June for A. Subtract B's quarter from A's quarter for the gap. Subtract A's quarter from 150 for the error. Compare adjacent editions throughout.

| Edition | A March | A June | A quarter | B quarter | C | Gap | Error | Review |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| 0 | 100 | 260 | 160 | 159.99 | Present | +0.01 | −10 | Opening |
| 1 | 100 | 260 | 160 | 150 | Present | +10 | −10 | Regional |
| 2 | 100 | 260 | 160 | 150 | Absent | +10 | −10 | Regional |
| 3 | 130 | 260 | 130 | 150 | Absent | −20 | +20 | Both |
| 4 | 131 | 261 | 130 | 150 | Absent | −20 | +20 | Neither |

Edition 1 changes the size of the lead while preserving its direction. Edition 2 changes only the chart's coverage. Edition 3 increases the March base by 30. The regional gap falls by 30 and the forecast error rises by 30. Edition 4 increases March and June together by one, leaving the difference unchanged.

A complete check evaluates two questions at each of four transitions. Of eight evaluations, four call for a review. A rule watching only the direction of the regional lead would miss the first two. A rule watching just the June figure would miss the reversal.

For an independent national series, suppose the March and June levels remain 500 and 1,000. The national quarter remains 500 if the two bases still qualify. The incomplete regional chart cannot prove that amount. A new national definition could require a separate review even with identical numbers.

## 3. How can an unchanged answer attract two reviews?

Suppose a reader's answer is recomputed whenever at least one of its listed inputs changes. The result is compared with the last answer computed for that reader. Leave the actual formula intact. Change only the list that decides **when** to run it.

| Input | Regional comparison | Forecast assessment |
| --- | --- | --- |
| March A | Required | Required |
| June A | Required | Required |
| B quarter | Required | Outside this question |
| Presence of C | Required | Outside this question |

With all six links, editions 1 and 2 each require one evaluation. Editions 3 and 4 each require two. The six evaluations reproduce the four reviews. Checking the two offsets in edition 4 costs work even though neither answer changes.

Now remove March A from both lists. The first two comparisons still work. At edition 3 neither remaining list sees a change. The stored regional answer still says “A leads by 10, C missing”. The stored error is still −10. At edition 4 June moves. Each formula reads the correct current March and June. Each compares the right result with a stale answer.

| Question | Correct review editions | Review editions with March omitted |
| --- | --- | --- |
| Regional | 1, 2, 3 | 1, 2, 4 |
| Forecast | 3 | 4 |

There are still four reviews. The last gap and error are exactly right. Two reviews were missed and two were attributed to a transition that changed neither answer. The first detectable discrepancy in the complete history is at edition 3. Seeing it for the first time at edition 4 cannot move it there.

If the obligation is only to show the current amount on demand, direct recalculation at 4 can be sufficient. It cannot certify which earlier readers needed a correction. That question requires the history of their uses as well.

## 4. Which missing links can a successful replay rule out?

Keep the formulae, editions and trigger rule fixed. Allow any subset of the six links, with no extra trigger. There are 64 subsets. How many reproduce the exact review editions for both readers?

1. Edition 1 changes only B. A timely regional review forces the link to B.
2. Edition 2 changes only C. Its regional review forces the link to presence.
3. Edition 3 changes only March A. Both March links are necessary.
4. Edition 4 changes both March and June A. The forced March links already cause both calculations to run. Neither June link has been tested in isolation.

Exactly four lists of links pass. Each June link can be present or absent independently. All four even spend the same six evaluations. Comparing a reverse list of readers with a forward list derived from it would also reproduce any shared omission.

**Change June alone.** In edition 5 let June A rise from 261 to 262 with all other inputs fixed. A's quarter becomes 131, the gap becomes −19 and the error becomes +19. Both require reviews. Each needs its own June link. Only one of the original 64 subsets now passes the complete history.

A rise of 0.01 instead would leave both rounded magnitudes and signs unchanged. A seemingly well-targeted test could again leave four passing lists if it checked only the reviews. Testing whether the underlying amount was refreshed would answer a different question. The conclusion about one surviving list holds for these six possible links. An unlisted change of method, a new eligible competitor or a sentence absent from the review inventory can still defeat the wider comparison.

## 5. What can stop at an unchanged total?

Take an isolated increase of 30 in the cumulative March figure with all other closes fixed. Assume complete comparable monthly closes within one year. The March increment increases by 30 and April's falls by 30. For a rolling sum of three increments, inspect the windows that contain either change.

| Window ending | Affected increments included | Change in sum |
| --- | --- | ---: |
| March | March | +30 |
| April | March and April | 0 |
| May | March and April | 0 |
| June | April | −30 |

The cancellation also follows by subtracting the cumulative close three months earlier from the end of each window, using the start-of-year zero where appropriate. A validation rule on each increment can still fail within a window whose sum survives. With only March and June closes, the quarter can be known while the monthly detail remains unknown.

A second form of apparent stability concerns **where** a number appears. Suppose a workbook displays only series with at least one numeric value. At a particular date these are the only values for two series. Active entities precede liquidations whenever both appear.

| Edition | Active entities | Liquidations | First visible row |
| --- | ---: | ---: | --- |
| Earlier | 500 | 0 | Active entities, 500 |
| Replacement | Missing | 0 | Liquidations, 0 |
| Later | 0 | 0 | Active entities, 0 |

Reading the same cell in the first two editions invents a fall to zero. Reading that cell in the last two sees no numerical change and misses a change of subject. Match the measure, population, dates, units and role, including required absences. Then check the labels, positions, ordering and precision actually shown to the reader.

The omission rule matters here too. A patch leaving C unmentioned may preserve it from a named base. A partial extraction may leave C unresolved. An independently qualified smaller comparison can proceed without supplying the missing peer. Redefining the expected set from the surviving rows conceals that difference.

## 6. Which copy still needs a decision?

Imagine a later edition restores the lead of 10. One recipient received only the paragraph based on edition 1. Another received a correction based on edition 3. For the first, the lead may again match while the original chart still needs checking. For the second, the latest paragraph says B led by 20. The same current result raises different review questions.

Reconstruct the last supported calculation, the actual words and chart sent to each audience, and the last review already communicated. A fresh calculation can support a proposed correction. Establish separately who can issue it, which earlier copy it would replace and whether delivery was confirmed. A missing reply leaves a delivery question open. A forecast assessment on revised facts can coexist with the original assessment and the unchanged issued forecast.

When a dependency turns out to be missing, start from the last trustworthy comparison. Recover each intervening edition if possible. Test all affected uses against an independently established set of claims and inputs. If only the last edition survives, report the current discrepancy and the interval of uncertainty. Avoid naming the last revision as its cause.

A full replay is attractive for a small report or a widespread change in method. Selective checking can save expensive work when a change reaches few readers and exclusions are defensible. Include the cost of discovering changes, maintaining the links, checking the excluded scope and recovering after a failure. A full numerical replay over an incomplete register of quotations still leaves the unregistered statements open.

## Related reading

- [Quarterly flows from cumulative amounts](../01-Economic-measurement/01-Quarterly-flows-from-cumulative-amounts.md)
- [Revisions in narrow histories](04-Revisions-in-narrow-histories.md)
- [Reuse of a qualified table](../05-Reproducibility-and-cost/02-Reuse-of-a-qualified-table.md)
- [Detecting short-lived revisions](../../03-Engine/01-Authority-and-work-lifetime/04-Detecting-short-lived-revisions.md)
- [Forecast claims and revisions](../../02-Forecast/01-Assumptions-and-information-sets/01-Forecast-claims-and-revisions.md)
