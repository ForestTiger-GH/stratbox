# Intersections of group warnings

Work 12 on SYN-001 U. At ac8821a566c9374fca79c71da0c251467b731839 use verification/EVD-039 and SYN-161 §5. Explain the inferences supported by the authorized observations, independently of whether further disclosure would be justified. The numerical rule is invented. Preserve source distinctions at coverage/SRC-184. This is a deduction from a proposed reading exercise, with no claim about installed behavior.

## 1. The smallest example used here

Let the six requested contributions A to F be either pending or accepted. Use only a single round with one status per contribution at the assessment instant. No prior knowledge of the answers. Each notice covers three known, distinct inputs. W says at least two are pending. L says at most one is pending. A missing reply makes no statement. Use W on ABD, L on BCE, W on CAF. If A is accepted, the first notice requires B and D pending. The second requires C accepted. The last then requires A pending. So A is pending. By direct enumeration of the six binary indicators, possible sets are ACD, ABF, ADF, ABDF, ACDF and ADEF. Only A is always pending. None is always accepted. No attribution of a cause or proof of a missed deadline.

| Report positions present | Cases agreeing | Cases with A already accepted | One such case |
| --- | ---: | ---: | --- |
| None | 64 | 32 | Empty |
| 1 or 3 alone | 32 each | 8 each | BD or CF respectively |
| 2 alone | 32 | 16 | Empty |
| 1,2 | 12 | 2 | BD |
| 2,3 | 12 | 2 | CF |
| 1,3 | 20 | 2 | BCDF |
| All | 6 | 0 | Impossible |

The all-report examples also satisfy each weaker comparison. The table counts logical possibilities, with no sampling model. Replacing the explicit L with a missing reply leaves the strongest pair of warnings compatible with twenty assignments. A selective warning feed needs actual negative evidence before silence has the force of L.

## 2. Exact inference at one instant

For a W group, no two members are both accepted. An assumed acceptance of one forces each other member pending. For L reverse the states. These rules cover every forbidden pair in either kind of report. Each implication X to Y also has the implication opposite Y to opposite X. Make nodes for both states of each member. Follow implications to exhaustion. In a consistent report set, a proposed state can be excluded exactly when it reaches its opposite. Necessity of rejecting this state is immediate.

For sufficiency suppose that the proposed state does not reach its opposite. Its reachable set cannot contain both states of any member. Otherwise reverse and negate the chain to one of the opposing states, then concatenate it to the other chain to reach the original opposite. Start from any compatible assignment and replace precisely the reached members by their reached states. Every rule from a reached state is satisfied. If a surviving true state outside the set lost its consequent, the opposite of that consequent was reached. The reversed implication would then reach the opposite of the surviving state too. Impossible. The modified assignment is a witness. Establish consistency first, for example by finding one witness. A pair of contradictory notices about the identical triple cannot justify either conclusion.

For an independent finite cross-check choose one to four different triples from the 20 triples of six members. For each family test all W and L labels. Compute reachable states with a Boolean table on twelve states by allowing each of the twelve in turn as an intermediate. For comparison scan all 64 assignments by direct counts. In this check also compare lack of an assignment with the presence of a member for which each state reaches the other.

| Triples | Labelled families | Consistent | Satisfying assignments summed over labels | Forced individual states summed over consistent families |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 40 | 40 | 1,280 | 0 |
| 2 | 760 | 760 | 12,160 | 360 |
| 3 | 9,120 | 9,120 | 72,960 | 16,200 |
| 4 | 77,520 | 71,850 | 310,080 | 238,500 |

All 981,240 individual state queries on the consistent families agreed. The sum in the fourth column is independently 64 times the number of unlabelled families. Each assignment induces exactly one label vector per family. The finite contradiction check is a control. The publication can assume a witness and need not rely on a general inconsistency algorithm.

## 3. No fixed partial review suffices

For an odd number n at least three, use distinct shared members X0 through X(n−1), with Xn another name for X0. Group i contains X(i−1), Xi and a distinct additional member Yi, for i from 1 to n. Odd groups warn and even groups give L. X0 is in two warning groups. Set each extra member pending for W and accepted for L. This choice relaxes the restrictions on shared members as far as each reported result allows.

Assume X0 accepted. Group one forces X1 pending. Group two forces X2 accepted. Continue to obtain X(n−1) accepted, contradicting group n. A witness has X0 pending and X1 accepted with the remaining shared statuses alternating to X(n−1) pending. Now delete any one report. The remaining links form a chain, so alternate accepted and pending from X0 in each direction along surviving links. Either choice for X0 works with the same extra members. Every proper subset therefore loses the inference. Choosing n greater than a proposed fixed bound defeats a review of every subset up to that size. The complete implication calculation still works. This is a limitation of checking subsets in isolation, independent of how many are checked.

## 4. Which assessment times preserve the result?

Work 10, post-theme return across H, E, F and U. Hold the member identities fixed for the same edition. At later instants a pending contribution can become accepted, and acceptance persists. Use the actual time of each assessment, with equal times describing the same instant. Receipt at a later time is different. In the odd family of §3, the sharp condition forcing X0 ever pending is that **each L assessment occurs at or before both neighboring W assessments**. If this holds, X0 must be pending through the earlier of its two W assessments. This is the latest forced instant when arrivals are otherwise unrestricted.

To prove it, suppose X0 accepted by that earlier W. It is then accepted at both W endpoints. Carry the implications along the chain. A pending observation at W persists backwards to the neighboring L. An accepted observation at L persists forwards to the next W. Thus the same contradiction as in §3 follows. For sharpness give X0 a pending state through the earlier endpoint, then accept it. Alternate X1 through X(n−1) so the member facing X0 in the earlier W is accepted and the member in the later W is pending. With the extra members as before, every report holds. If the two times agree choose either endpoint first. No later bound follows.

If the condition fails, choose an adjacent W strictly earlier than its L. At their shared member allow pending at W and accepted by L. Keep X0 accepted throughout. Alternate outward from X0 along both portions up to the chosen member. Each traversed W has a pending extra member and each L has an accepted one. At the break the other shared member of W is accepted and the other shared member of L is pending, so both results hold with that single change. These assignments respect arbitrary order elsewhere. For ABD, BCE, CAF assessed in that order at three successive instants, BCDF then CF then CF is such a counterexample. Conversely put BCE first and ABD second. ACDF through the second instant followed by CF at the third leaves A pending at the second, accepted at the third.

Check all assessment schedules with each group assigned to one of times 1,2,3. Give each member an integer k in 0 through 3, pending at time t exactly when k is at least t. For each of the four possible k for X0, start a count of one there. Along each link sum the counts over the old shared value and the extra value for every new shared value producing the required report at that link's time. At the end keep only the closing shared value equal to the initial one. Compare the smallest initial k with any witness to the condition and earlier endpoint above. There were no discrepancies.

| Groups | Schedules | Schedules requiring X0 pending at some observed time | Sum of compatible histories across schedules |
| ---: | ---: | ---: | ---: |
| 3 | 27 | 14 | 12,432 |
| 5 | 243 | 70 | 5,640,384 |
| 7 | 2,187 | 353 | 2,555,515,392 |
| 9 | 19,683 | 1,782 | 1,157,829,356,544 |

## 5. Disclosure and utility

Reports that describe a timetable for follow-up can reveal a specific outstanding contribution without saying how many are missing, who owns them or why. A permitted summary of the need to hold any of the three reviews would answer that one question in the example. It is compatible both with A accepted and BD pending and with A pending in ACD. It does not answer which two reports warned. A person entitled to schedule each review needs more evidence. If the approved decision itself differs between otherwise indistinguishable histories, answering it exactly reveals that difference. No wording alone can avoid the deduction while preserving that answer.

Consider the information a single recipient can actually combine, including earlier views on another device. Separate recipients need not collectively form such a reader. A change of grant cannot establish loss of memory. A changed roster, different round, replacement of an earlier acceptance, uncertain timing, a selectively suppressed negative, extra restrictions on which answers are possible or an inexact threshold needs its own admissible histories. A contribution still pending can be on time. No conclusion of delay, fault, blocking of the full product, reading, permission or delivery follows without a further rule. Reopen for those changes, a contradictory enumeration or a different consumer decision. Current Windows observations remain at SYN-161 §3 and the named return. No claim about a real release, general protection, user policy or independent review.
