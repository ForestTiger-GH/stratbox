# Matching changes across two feeds

**A watch can owe exactly one investigation even when the evidence leaves two different pairs of releases in contention.** An analyst counting cases needs to know which changes may be used twice and which times can be true together.

Suppose a team watches a lending release and a separate set of regional totals. The team wants to check the figures when the totals change shortly after the lending release. This article compares possible meanings of that instruction. It assumes neither a particular monitoring service nor any authority to issue revised figures.

## Contents

1. Count the cases under four readings of the same instruction.
2. Find the largest set of pairs that use each change once at most.
3. Identify the limits of the counting rule.
4. Work out what a shared clock error can hide.
5. Check every possible clock correction with a finite calculation.
6. Reopen the evidence after a late report.

## 1. Four changes in one morning

Call the lending feed A and the regional feed B. Begin with a complete history for the watch, including any earlier change still eligible. Count actual changes of edition. Two reports of the same change count once. Two distinct changes can have the same timestamp. For now the times are exact, on the same clock, and refer to publication. A change of B qualifies with a change of A if it follows A **strictly later and by at most 120 minutes**. All changes in this example concern the same population and period.

| Change of A | B at 09:30 | B at 10:30 |
| --- | --- | --- |
| 08:00 | 90 minutes, qualifies | 150 minutes, too late |
| 09:00 | 30 minutes, qualifies | 90 minutes, qualifies |

| Instruction | Cases | What the analyst would investigate |
| --- | ---: | --- |
| Check every qualifying pair | 3 | Both comparisons at 09:30 and one at 10:30 |
| Check each qualifying B once | 2 | Both B releases. The first still needs a rule for choosing its reference if just one A is wanted. |
| At each B in time order take the latest qualifying unused A | 1 | At 09:30 take 09:00. The 08:00 change has expired by 10:30. |
| Check as many pairs as possible without using any change twice | 2 | Use 08:00 with 09:30 and 09:00 with 10:30. |

Remove the 08:00 change. Both B releases still qualify, but at most one pair can be formed without reuse. Now restore it. A team interested only in the freshest information at each release of B might deliberately compare both against 09:00. Those two comparisons would cover only one of the lending releases.

## 2. Why taking the oldest eligible change works

For the largest possible number of disjoint pairs, start at the earliest remaining change on each side. Denote their times by *a* and *b*. Let *W* be the same positive time limit for every pair.

1. If *b* ≤ *a*, set this B aside. No remaining A is earlier.
2. If *b* > *a* + *W*, set this A aside. Every remaining B is too late.
3. Otherwise pair these two changes and remove both. Continue until one list is empty.

To justify the third step, take a solution with the most pairs. If both changes are unused we could add a pair, contradicting maximal count. If only one is unused, replace the other's pair with the proposed pair. The count survives.

If the solution already uses the proposed pair, keep it. Otherwise the remaining case is that *a* was paired with a later or simultaneous *b′*, and *b* with a later or simultaneous *a′*. Give *b* to *a*. Can *b′* go to *a′*? Yes, because

> *a′* < *b* ≤ *b′* ≤ *a* + *W* ≤ *a′* + *W*.

So a best solution always exists that follows the first step taken. Repeating the argument on the smaller lists proves the count. It does not show that the actual pairings are unique. Two distinct A changes at 08:00 and two distinct B changes at 09:00 admit two complete assignments. Use the edition identities to say which was actually investigated.

With *m* and *n* changes already sorted, each step removes at least one entry. At most *m* + *n* steps are needed. Sorting unordered histories costs additional work. Listing all qualifying pairs can itself require *m* × *n* rows.

## 3. When the earlier change can wait

Keep A at 08:00 and 09:00 and B at 09:30 and 10:30. Give the first A until 11:00 and the second only until 10:00. Taking 08:00 first now leaves no partner for 10:30. Taking 09:00 first permits both comparisons. The earlier publication no longer expires first. The last inequality in the proof is no longer justified for these deadlines.

A condition on the editions can also break the exchange. If both A changes can be compared with the first B but only the older one can be compared with the second, reserving the older one may be essential. Check eligible links with their actual restrictions. Maximizing the number of cases also gives no preference to the largest correction or the most urgent briefing.

## 4. One case, two possible subjects

Start a different day with two releases on each side. A has a reliable clock. B records the time of each publication on a clock that runs at the correct rate but may be fast or slow. **Add the same correction** *d* to both B readings to obtain the times on A's clock. Every correction from −10 through +10 minutes is possible. Assume exact readings apart from this error. Keep the original strict start and inclusive two-hour limit.

| Candidate pair | Time of A | Reported time of B | Actual delay in minutes | Qualifies when |
| --- | --- | --- | --- | --- |
| Morning | 08:00 | 08:00 | *d* | *d* > 0 |
| Afternoon | 12:00 | 14:00 | 120 + *d* | *d* ≤ 0 |

Neither crossed pairing works. The morning B is always before noon. Even the earliest possible afternoon B is more than two hours after 08:00.

If the B clock is five minutes slow, only the morning case qualifies. If it is five minutes fast, only the afternoon case qualifies. With an exact clock, simultaneous changes fail the first test and exactly two hours pass the second. **Every allowed correction gives one case. No pair qualifies for every correction.** Counting all individually possible pairs gives two. Keeping only pairs that are individually certain gives zero.

A reliable observation showing whether the morning B really followed 08:00 would settle both questions under the common correction assumption. Knowing only that the clock was accurate to within one minute would still leave both possibilities. If the clock was reset between readings and each correction can instead vary freely in the same interval, use −5 and +5 to get zero pairs, or +5 and −5 to get two. In that case the first observation alone cannot settle the second.

## 5. A finite check for a continuous range

Suppose an entire list of B times has one unknown correction in a closed interval. For each A time *a* and reported B time *b*, the test is equivalent to

> *a* − *b* < *d* ≤ *a* + *W* − *b*.

Make a list of the two ends of the allowed correction range and every boundary from these pair tests inside it. Remove repeats and sort. Check the first point and each successive point. Between consecutive points no pair can change eligibility. At the right point the set of eligible pairs is exactly the one just to its left. A pair ending there is still eligible and a pair starting there is still excluded. This explains why testing the listed points covers every possibility, even a range consisting of one point.

For the second day the list is −10, 0, +10 minutes. The afternoon pair qualifies at the first two points, the morning pair at the last. Checking only the extremes can fail on another day. For one A and one B both stamped 08:00, a five-minute limit and the same correction range, only corrections above zero through +5 qualify. Both extremes miss the case.

With *m* and *n* changes, there are at most 2 × *m* × *n* + 2 points before removing repeats. One common correction preserves the order of the B readings. The scan in section 2 can therefore be repeated at each point to find the smallest and largest possible **maximum counts**. Keep the feasible alternatives if the actual subjects matter. One maximizing assignment at each point need not list every assignment. For a particular pair, removing that link and checking whether the maximum falls tests whether every maximum needs it at that correction. Removing a link can break the time structure. For a small case enumerate the remaining disjoint assignments directly.

Different endpoint rules may require checking both each boundary and a point in every open interval. Drift, rounded times, missing changes and independently uncertain clocks require their own sets of possible histories.

## 6. The earlier report arrives last

Return to the first morning. The analyst learns about 09:30 and 10:30 while only the 09:00 change of A is visible. One investigation pairs 09:00 with 09:30. A delayed report then establishes that A also changed at 08:00.

- Reconstructing the largest count for the whole morning now gives two.
- Keeping the completed pair fixed leaves **no** additional disjoint pair. The unused 08:00 change was too early for 10:30.
- If the agreement concerns first detection, the newly reported change might follow both detections of B. Its publication time alone cannot establish the required order.

Before declaring that a particular A had no timely successor, establish that the relevant B history is complete through the inclusive deadline on the chosen clock. At a known A time of 08:00, a record complete only through 09:59 leaves a possible 10:00 change. A successful visit at 10:01 can still miss a change that was withdrawn. For competing claims on the same successor also recover the other eligible A changes and any earlier assignments that must stand.

The analyst can update a historical comparison while keeping evidence of the work actually done. Reassigning an investigation on paper cannot withdraw a briefing already sent. A new review, a correction and a further delivery each require their own decision.

## Related reading

- [Recurring observations and missed checks](03-Recurring-observations-and-missed-checks.md) distinguishes a due check from an attempt.
- [Detecting short-lived revisions](04-Detecting-short-lived-revisions.md) tests what repeated visits can miss.
- [Decision times and clock uncertainty](../../05-Mobile/02-Constrained-participation/06-Decision-times-and-clock-uncertainty.md) derives a bound from two observations. Its clock lead is subtracted from the reported time.
- [Scope of an accepted request](02-Scope-of-an-accepted-request.md) asks which work an earlier decision covers.
