# Detecting short-lived revisions

**The longest gap between successful observations determines how long a correction can remain visible and still escape detection.** The number of checks alone gives no such bound. Even two schedules with the same longest planned gap can behave differently when one visit fails.

An economist wants to know whether a revised bulletin was visible before a briefing. The source offers only the current file. A copy can replace the original at the same address and the original can return. We will compare five-visit schedules under explicit assumptions. The result concerns what an observer could have seen. It does not prescribe a checking interval or establish a service guarantee.

## Contents

1. Decide what would count as a late publication.
2. Bound an unseen change from the successful visits.
3. Choose five visits for a ten-minute window.
4. Find which plans withstand one failed check.
5. Check whether detection came in time to use the result.

## 1. Which deadline passed?

A calendar lists a monthly bulletin for Tuesday. A local planner suggests checking at 09:00. An analyst needs a confirmed amount by 09:10. At 09:03 the index still shows Monday's date. Before calling the bulletin late, identify the obligation.

| Basis for expecting a release | What it can establish | What could defeat a stronger conclusion |
| --- | --- | --- |
| A monthly series | Which periods might have a report | The release date may be unknown. A change of frequency can alter the expected set. |
| A pattern of recent arrivals | A starting point for the next visit | A change of visiting hours alone can change the observed pattern. |
| An official day in a named time zone | A release window, if the day applies to this stage | A time early on Tuesday leaves most of that window open. |
| An official instant and a promise of continuous availability | An obligation that a complete, fresh check of the promised place can test | Checking a different index or a cached copy can leave performance unresolved. |
| A local briefing | The latest useful time for the analyst | The issuer can honour Tuesday's schedule after the briefing. |

Suppose the first estimate was published yesterday and only the release of a fuller table has been postponed. Seeing yesterday's estimate today says little about the second stage. Even a cancelled bulletin may leave some components available separately. Keep the announcement that applied when the check was planned and the evidence of any later change.

Consider two histories. In one, a file appears at 08:59, disappears at 09:01 and returns at 09:06. In the other it first appears at 09:06. A complete negative observation at 09:03 and a positive one at 09:07 fit both. The negative observation can contradict a promise of continuous availability from 09:00. It cannot settle whether the file first appeared by 09:00. A trustworthy publication history, or a valid assumption that publication persists, can distinguish these questions.

## 2. How long could a correction escape notice?

Use elapsed minutes on one clock. Each successful visit reads the entire current file instantly and recognises the revision if it is present. It becomes visible at time *s* and disappears at time *e*. A read at *s* sees it. A read at *e* sees the next version. Assume the whole episode lies within the observation window and both ends of the window are successfully checked.

Suppose two consecutive successful reads are at minutes 2 and 5. A correction visible from 2.1 to 5 lasts 2.9 minutes and escapes both. A correction lasting exactly three minutes cannot fit between these reads unseen. Starting at 2 exposes it to the first read. Starting later makes it persist past 5 if it lasts three minutes.

In general let *G* be the largest separation between consecutive successful reads. An unseen episode must start strictly after one read and end no later than the next. Its duration is strictly less than *G*. Conversely, for any positive duration less than *G*, end the episode at the right end of a largest gap and work backwards. Its start lies strictly inside that gap. This constructs a missed episode.

Thus *G* is the smallest duration for which detection is guaranteed in this model. The gap argument permits fractional start times. If changes can occur only on a whole minute, the candidate hidden intervals change. If a reader sees only the date, even an all-day replacement with that same date may be invisible. A detector must be able to recognise the relevant difference.

## 3. Five visits at equal cost

Keep successful reads at minutes 0 and 10. Place three further visits at distinct whole minutes from 1 through 9. There are 9 × 8 × 7 / 6 = 84 choices. Four positive gaps must sum to ten. Four gaps of at most two minutes span only eight. Three minutes is attainable, for example with gaps 2, 3, 2, 3.

How many schedules achieve that limit? Start with four gaps of three minutes. Remove two minutes in total. Taking both from one gap gives four possibilities. Taking one each from two gaps gives six. All ten schedules are equally good if the only objective is the longest gap with successful visits throughout.

Now compare two of those ten.

| Planned visits | Gaps | Longest gap if minute 7 fails |
| --- | --- | ---: |
| 0, 2, 4, 7, 10 | 2, 2, 3, 3 | 6 |
| 0, 2, 5, 7, 10 | 2, 3, 2, 3 | 5 |

A correction begins at 4.5 and ends at 10. With the missed visit, the first schedule never sees it. The second catches it at minute 5. Both made five attempts and obtained four readings.

## 4. Which plans survive one failure?

Name the four gaps *a*, *b*, *c* and *d*. Losing one interior visit joins its two neighbouring gaps. Depending on which visit fails, the new interval is *a + b*, *b + c* or *c + d*. Each original gap occurs in at least one of these sums, so the largest sum also covers every surviving single gap.

The first and last sums together equal ten. At least one must reach five. To keep every sum at most five, both outside sums must equal five and the middle sum must be at most five. Substitute *b = 5 − a* and *d = 5 − c*. The middle condition reduces to *c ≤ a*.

With positive integer gaps, *a* ranges from 1 through 4 and *c* from 1 through *a*. This gives 1 + 2 + 3 + 4 = 10 schedules attaining five under the worst single failure. These ten differ from the earlier ten. For example, gaps 1, 4, 1, 4 survive a failure with a maximum of five but allow four minutes without one.

To meet **both** best bounds, each gap must also be at most three. Then *a* and *c* can each be only 2 or 3. The middle condition leaves exactly three schedules.

| Visits | Joined gaps for the three possible failures |
| --- | --- |
| 0, 2, 5, 7, 10 | 5, 5, 5 |
| 0, 3, 5, 7, 10 | 5, 4, 5 |
| 0, 3, 5, 8, 10 | 5, 5, 5 |

The count is a comparison of possible schedules. It makes no assumption that a particular check is likely to fail. If the middle check is especially unreliable, the second schedule offers a shorter gap for that failure. If an endpoint can fail too, the original observation window may no longer be covered.

## 5. Would the analyst have the number in time?

Give every captured file a further two minutes of validation. Assume validation can overlap later checks. For a decision at minute 10, inclusive, the last useful capture is minute 8. A successful visit at minute 10 may prove that a correction was available then even though it cannot supply a newly qualified value for the decision.

For example, consider a revision that appears at 7.5 and persists through the briefing. With all visits successful, the last schedule in the table captures it at 8. The first two capture it at 10. Equal worst gaps do not imply equal usefulness at a fixed deadline. This example includes an episode that extends beyond the window. Its purpose is to test readiness by a cutoff.

If a check runs from minute 7 to minute 9, establish which version it read and when. A completion time alone need not locate the observation. If clocks are uncertain, use the widest gap consistent with the evidence for a guarantee, and the latest possible qualification time to establish timely use. Distinguish a failed attempt from a successful read of a different representation.

Shorter intervals cost additional reads. No finite set of visits can guarantee detection of arbitrarily brief revisions on a continuous clock. An accessible archive of every version can instead allow later reconstruction. It must cover the relevant occurrence and its order. It cannot retroactively make that version available to a reader who needed it earlier. When comparing two plans, report missed episodes separately from delays among detected episodes. A plan that misses the hardest cases can have an excellent median delay.

## Related reading

- [Recurring observations and missed checks](03-Recurring-observations-and-missed-checks.md)
- [Delivery order and retained revisions](../../01-Stratbox/02-Publication-and-vintage-evidence/05-Delivery-order-and-retained-revisions.md)
- [Information available at a cutoff](../../01-Stratbox/02-Publication-and-vintage-evidence/01-Information-available-at-a-cutoff.md)
- [Monitoring evidence after restart](../../04-Desktop/02-Feedback-and-error-recovery/03-Monitoring-evidence-after-restart.md)
