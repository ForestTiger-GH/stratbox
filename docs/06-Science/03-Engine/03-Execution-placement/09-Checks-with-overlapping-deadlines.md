# Checks with overlapping deadlines

An analyst needs two observations of each of four sources for a briefing. Two of the early checks have already succeeded. Their names are still on the way. **Waiting one more turn for that list can raise the necessary allowance from five new checks to seven.** The sources stay available throughout.

The deciding fact is which choices the analyst must make before learning the names. Even two lists of the same length can be worth different amounts if they rule out different possibilities.

## Contents

1. The one turn that can serve both requests.
2. Five, six or seven new checks.
3. How to test a proposed beginning.
4. When a delay consumes the entire saving.
5. What changes if the checks must be separate?

## 1. The one turn that can serve both requests

Call the sources A, B, C and D. The first reviewer wants a verified reading of each during an early window ending with turn 4. A second reviewer wants one reading of each in the window from turn 4 through turn 7. Both accept the same observation on turn 4. For example, a single inspection of A at the agreed review time can both close the first review and open the next one.

| Opportunity | First reviewer | Second reviewer |
| --- | --- | --- |
| Earlier in the first window, before the interruption | Two different sources already checked | Outside the window |
| Turns 1, 2, 3 after contact returns | Eligible | Outside the window |
| Turn 4 | Eligible | Eligible |
| Turns 5, 6, 7 | Too late | Eligible |

The analyst can check one source per turn or wait. Every new check succeeds in its turn, costs one unit and establishes the required evidence. Waiting costs no checks. Repeating an inspection is permitted. No read can reveal which sources were checked before the interruption. The list is reliable, arrives at a known time at no cost and names the exact earlier checks. All meet the first reviewer's conditions. The new allowance excludes those earlier checks.

A guarantee covers every earlier pair consistent with the information available. Until the list arrives, the analyst has to use the **same beginning** for every such pair. Afterward the choices can depend on the names. No likelihoods are assumed.

The second reviewer needs four readings in four turns. Turns 4 through 7 must therefore contain each source once. Only the choice on turn 4 can help the first reviewer too. Consequently **at least three different sources must already qualify for the first reviewer by the end of turn 3**. The fourth can then be checked on turn 4, followed by the other three in any order.

## 2. Five, six or seven new checks

Suppose first that the names arrive just before turn 3. Wait twice. If the earlier pair was AB, read C on turn 3, D on turn 4, then A, B and C. For any other pair use the two sources still missing in turns 3 and 4. Five new checks suffice. Four cannot work because only one of those four later checks can fill an early gap.

Now let the list arrive just **before turn 4**. In the table, AB means that A and B were the two earlier checks. The analyst knows the alternatives in the first column before turn 1.

| Possible earlier pairs | One sufficient choice during turns 1–3 | What to read on turn 4 | Least guaranteed allowance |
| --- | --- | --- | ---: |
| AB or AC | Read D and wait twice | C after AB, B after AC | 5 |
| AB or CD | Read A and C and wait once | D after AB, B after CD | 6 |
| Any of the six pairs | Read A, B and C | D | 7 |

Each row leaves three turns to finish the second review. The early choices in the table are necessary in number.

- With AB or AC, D is definitely missing. Reading D adds a third source in either history. Waiting through all three turns would leave two gaps.
- With AB or CD, any one early read could repeat a completed check. Reading one source from each pair always adds at least one.
- With all six pairs possible, any two early choices could both be covered by the earlier pair. Even a repeated choice can be covered. Three distinct early reads guarantee three sources regardless of the list.

The first two rows each allow exactly two histories. In one row the possible pairs have a common omission. In the other no source is known to be missing. Merely counting the alternatives misses that distinction.

A list arriving just before turn 4 can still change which source to read at that turn. With seven checks and all pairs possible the analyst can even use the fixed order A, B, C, D, A, B, C. This works without credit for any previous inspection.

## 3. How to test a proposed beginning

Take *n* sources. Turn *n* is the shared boundary. There are *n* turns from that boundary through turn *2n − 1*. Each source needs one check in each window under the same conditions as before. Let *h* be the number of turns already spent when the names become available, from zero to *n − 1*. Specify a nonempty collection of possible sets of earlier checks. The sets can even differ in size.

Choose a set *P* of at most *h* distinct sources to read before the answer. Wait in any unused turns. Repeating a source during this part cannot improve either review. Each first read already counts for the early window, and none of these turns can count for the later one.

For each possible earlier set *C*, count the sources in neither *P* nor *C*. Call this number *m*. Check the time limit first and then count the reads.

- **Feasibility.** There are *n − h* opportunities left for the first review including the boundary. If *m* exceeds that number, the proposed beginning fails.
- **Cost.** When feasible, make **max(0, m − 1)** more checks strictly before the boundary. Read one remaining source at the boundary if any is still missing, otherwise choose any source. Finish the second review with the others.

Those extra checks before the boundary are necessary because only one missing source can be served at the boundary. The construction attains the lower bound. If every possible history is feasible, take the largest missing count *M* across the histories. The exact allowance for this beginning is

**number of sources in P + n + max(0, M − 1).**

Compare the allowances of all feasible beginnings and take the smallest. For four sources there are at most sixteen subsets to try. Choosing a different beginning for each possible history would spend information that has yet to arrive.

For example, take *h* = 3 and the possible pairs AB and CD. With A alone the missing counts are two and one. The worst exceeds the single remaining early opportunity. With A and C both counts are one. Two checks before the answer plus four from the boundary give six.

## 4. When a delay consumes the entire saving

Suppose exactly *k* distinct sources have qualified earlier, **any** set of that size is possible, and *k* is less than *n*. The following two cases give the minimum for all such sizes.

| When the names become available | Least new checks |
| --- | ---: |
| After at most *k* turns | 2n − k − 1 |
| After more than *k* turns, by the boundary | 2n − 1 |

**Early answer.** Wait for the list. There are at least *n − k* early opportunities left including the boundary. Use the last of those for one missing source and read the other *n − k − 1* missing sources before it. Every plan needs those extra reads in addition to the *n* later ones.

**Late answer.** Suppose the analyst has checked *p* distinct sources in the first *h* turns. There is a possible earlier set overlapping those *p* as much as possible. If *p* is at most *k*, that earlier set can contain all of them. Otherwise it can lie entirely inside them. In this history only **max(p, k)** sources qualify so far. At least *h* must qualify because only *n − h* early opportunities remain. Since *h* exceeds *k*, the analyst must check a different source in every one of the first *h* turns.

The earlier set could then be entirely inside those *h* choices. In that case every turn up to the boundary is needed and all later turns are occupied too. Conversely, reading all *n* sources in any order through the boundary, then the other *n − 1* after it, works for every earlier set. The guarantee costs the full *2n − 1* checks.

If all *n* sources already qualify for the first review and this fact is known, just the *n* later reads are needed. If none qualifies, every turn is needed even with an immediate answer.

## 5. What changes if the checks must be separate?

Suppose the second reviewer needs a new observation distinct from the first reviewer's. Every turn from the boundary onward is already occupied by the second review. The first reviewer now has to finish strictly before the boundary.

In the test in section 3, allow only **n − 1 − h** remaining early opportunities. Each missing source costs a separate check, so a feasible beginning needs **number of sources in P + n + M** checks in the worst case.

For four sources and any earlier pair, an immediate answer permits two early checks and four later ones. If the names arrive just before turn 3, whatever the analyst did in turns 1 and 2 could repeat the earlier pair. That leaves two missing sources and just one free turn. **Even seven checks cannot guarantee both reviews.** Extra permission to make calls would help only if there were time to use it.

Before applying the count, establish which sources really were observed, what each reviewer accepts and when earlier evidence becomes usable. An accepted request could still be waiting for a worker. A saved notice could record a change of settings. Neither can stand in for the two completed checks. If another attempt could issue a second report, first establish what happened to the original action and whether any further action is allowed.

Recalculate if the reviews need different editions, a source can fail, one request can inspect several sources, waiting consumes the budget, or the answer itself takes a turn. In particular, evidence of an earlier inspection cannot restore a missed opportunity to observe a source at its original time.

## Related reading

- [Count the occasions still owed](../01-Authority-and-work-lifetime/03-Recurring-observations-and-missed-checks.md).
- [Distinguish acceptance from completion](../01-Authority-and-work-lifetime/01-Acceptance-and-work-lifetime.md).
- [Compare choices by two workers with different information](06-Scheduling-with-separate-information.md).
