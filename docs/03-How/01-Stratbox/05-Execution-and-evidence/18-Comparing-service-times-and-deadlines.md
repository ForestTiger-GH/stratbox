# Comparing service times and deadlines

**A lower median can coincide with a longer wait for most of the same users.** Establish the action, the matched requests and the time of the promised event before comparing services.

**Target Stratbox procedure.** For a reader making a measured claim about analytical operations. Apply the [work account](17-Bounding-work-and-measuring-resource-use.md) for actual consumption. Use only evidence permitted for this comparison.

## Contents

1. Establish the action measured.
2. Recover the eligible requests.
3. Compare distributions and matched cases.
4. Bound the deadline result.
5. Reassess after missing evidence returns.

## 1. Did the proposed action occur?

**A1 · Check the starting observation.** For [WC-09](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#5-which-requests-got-faster) identify the request, effective settings, initial condition, observation process, qualifying event and supporting evidence. If an inspection brings a table from five applied changes to seven, the final seven establish readiness after inspection. Charge the intervening work on its actual terms. Establish any claim of readiness at opening from earlier evidence. An unchanged table after an alleged repeat is consistent with the repeat never starting. Seek evidence of the act before claiming safe repetition.

## 2. Which requests count?

**A2 · Fix the population before comparing.** For [WC-10](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#5-which-requests-got-faster) establish eligibility, actual members on each side, exclusions, unit, endpoints and statistic. Keep setup, warmup, retries and repeated measurements identifiable. For an original request served after three attempts count one request for a request-level deadline. Preserve all applicable effort for the cost account. Protect request identities in any permitted aggregate.

## 3. Was the same request faster?

**A3 · Test whether correspondence matters.** Consider three extracts with these waits in seconds, measured on the same basis.

| Request | A | B with confirmed pairing | A different possible B pairing |
| --- | ---: | ---: | ---: |
| North | 10 | 11 | 5 |
| South | 20 | 21 | 11 |
| East | 30 | 5 | 21 |

Both B columns have median 11, against 20 for A. In the first pairing two readers wait longer. In the other all three wait less. With only the sorted columns, report the medians and leave a majority improvement unresolved. A paired claim requires authorised evidence supporting that pairing or a bound that holds for every possible pairing.

## 4. What if the final contact was early?

**A4 · Count by the original deadline.** Under [WC-11](../../../02-What/01-Stratbox/03-Operation-contracts/12-Work-limits-and-cost.md#5-which-requests-got-faster) require delivery of a usable result by second 12 inclusive on the agreed clock. For five requests, two such deliveries are confirmed by then and two others are known still pending at second 12. The fifth was pending at second 8 when observation ended. Confirm two successes by the deadline, two misses and one unknown. The supported range is two to three out of five, or 40% to 60%.

A refusal delivered promptly might meet a separate response promise. It cannot deliver the requested usable table. A stopped service, a missing response and an established late delivery need their own evidence. A success-only timing must identify its smaller denominator.

## 5. Does later recovery settle the earlier claim?

**A5 · Examine the event and its time.** If the fifth delivery is now established at exactly second 12, count three under the inclusive rule. An event first seen at second 15 with no trustworthy event time can leave the earlier interval unresolved. Retrying adds effort without resetting the original start. Check [the age of a client observation](../../04-Desktop/02-Selection-and-dispatch/13-Checking-progress-and-remaining-time.md) separately from actual completion. Restrict any bound that would expose protected work.

**FIXED.** The measured event, correspondence, denominator, deadline convention and unresolved interval govern the claim.

**BOUNDED_OPEN.** Use a distribution, a matched comparison or supported bounds. Delete the pairing and change only the endpoint from response to usable delivery.
