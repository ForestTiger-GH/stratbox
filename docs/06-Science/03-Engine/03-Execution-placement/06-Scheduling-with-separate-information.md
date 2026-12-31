# Scheduling with separate information

**A feasible schedule for every pair of inputs can still be impossible to choose locally.** Two workers checking a briefing can each know all the rules and have a free choice of time in every case. The difficulty is making choices that agree when neither worker knows which input the other received.

This article derives a limit for two workers choosing between two windows. The checks, costs and timing rule are fictional. They illustrate how to test a proposed division of work before relying on it.

## Contents

1. Build a feasible schedule for every pair of checks.
2. Test rules agreed before the inputs arrive.
3. Calculate the cost of guessing or holding back.
4. Identify what a single timely answer can change.
5. Check a larger list of possible inputs for consistency.

## 1. Two checks and three units of capacity

A lending table and a funding table need verification before a briefing. Worker A checks lending and worker B checks funding. Each must choose the early window or the late one. The common store has three units of temporary space in each window. A check occupies its allocation for the entire window and releases it before the next.

Each worker learns which check its own table needs.

- **Live.** Check a current entry against a register. This takes one unit.
- **Fixed.** Check a complete retained copy. This takes two units.

The briefing has a timing condition. If either check is live, both checks must take place in the same observation window. For example, the reviewer may require evidence that the retained copy was still available when a current figure was checked. Two fixed copies already carry evidence for the same past edition. They can be checked at different times.

All four input pairs are possible. Assume exact window boundaries, stable inputs, authority for both checks and no competing use of space. No other condition restricts the choice.

| A | B | Units if together | Permitted choices for A and B |
| --- | --- | ---: | --- |
| Live | Live | 2 | Both early or both late |
| Live | Fixed | 3 | Both early or both late |
| Fixed | Live | 3 | Both early or both late |
| Fixed | Fixed | 4 | Early and late, in either order |

A coordinator who knows both inputs can always put A early. It puts B late only for two fixed copies. Either worker can also have either window in every row if the other worker takes the corresponding time.

## 2. Why separate choices fail

Suppose the workers can agree on different rules in advance. Each rule can use the worker's identity and its own input. Neither sees a signal, reservation, queue change, previous decision or any other clue about the other input before committing. They have one opportunity, with no second choice after a conflict.

Start with two live checks. Whatever time A uses for a live check, B must use that time for a live check too.

1. In the live and fixed case A sees exactly the same thing. B must therefore put its fixed check at that same time.
2. In the fixed and live case B sees exactly the same thing as in the first row. A must put its fixed check at that time too.
3. Both workers now have to put their fixed checks together. They need four units and have three.

Starting late gives the same contradiction. The problem survives after counting all four rows correctly and proving that each has two acceptable schedules. A solver allowed to see the whole row has more information than either worker.

**Three successful tests can be misleading.** If the two fixed checks really cannot occur together, both workers can always choose early. If instead the live and fixed pair in the second row is impossible, A can always choose early and B can put only its fixed check late. Either rule fails on the very row excluded in its justification. A missing test case gives no evidence that the case is impossible.

## 3. How often can a blind choice work?

Consider four equally weighted trials, one for each pair, with the same rules and no information carried between trials. Each worker writes two entries, one time for each type of check. The four entries yield 16 possible pairs of rules.

Choosing early everywhere misses just the last row. To count all possibilities, change a single entry. It reverses success and failure on exactly two rows because either value of the other input is possible. The number of failures therefore stays odd. All rules miss one row or three. Exchanging early and late for B alone swaps these two groups. Eight pairs succeed three times and eight succeed once.

Even shared random choices made independently of the inputs cannot give a better average than **three successes in four**. Fix all the random choices first. The resulting pair of rules has the same limit. Averaging over such pairs preserves it. This says nothing about a signal correlated with the inputs.

If some cases matter more, assign nonnegative weights to the four rows. With failure as the only cost, the least possible total lost weight is the smallest of the four weights. At least one row must fail. Any single row can be made the exception by satisfying the other three. To see this, start at one end of the remaining chain of three relations. Assign the first entry early, then keep or switch times as each relation requires. The omitted row must then fail. A small lost weight can still represent an unacceptable missed briefing.

**What if a worker may decline?** Suppose the two choices are tentative. If either declines, neither check runs. The decision to decline uses only the same local information. To eliminate every incompatible pair of submitted times, some worker must decline for at least one of its input types. That removes two or more of the four rows. Two successful rows are attainable. Let A decline on fixed, and otherwise have both workers choose early. This guarantee depends on the ability to suppress both checks before either consumes resources. It does not justify an unconfirmed partial execution.

## 4. One answer before commitment

Allow A to tell B whether its input is fixed. With A always early, B can choose late exactly when its own input is fixed and A says yes. One reliable binary answer from A suffices. Section 2 rules out zero information under the same conditions. This counts the distinction needed for this decision, excluding the cost of identifying the request, confirming authority and delivering the answer on time.

| Change | Consequence |
| --- | --- |
| An old “live” answer is reused after A switches to fixed | If B has a fixed copy, both choose early and exceed capacity. |
| An old “fixed” answer is reused after A switches to live | If B has a fixed copy, it chooses late and loses the common observation. Space is sufficient. |
| No reply arrives | Either history can still hold. With a fixed copy B cannot safely infer a time from silence. With a live input B knows early works **if** A is still committed to early and both will run. |
| The missing type may not be disclosed | The proposed message is unavailable. Even a bare instruction to use the late window can reveal A's type to a worker with a fixed copy. |
| The store offers four units in each window | Both can always choose early. |
| The observation rule is removed | A can always choose early and B late, with three units in each window. |

A joint reviewer can choose both times if it may obtain the necessary evidence and issue the decision before either check starts. A review after both checks can identify the error yet never recover a missed live observation. A central reservation that rejects and reschedules an attempt also changes the problem. It introduces feedback and another opportunity to act.

## 5. A consistency test for more input types

Keep two time choices. For each possible pair of local observations suppose the rule requires either the same time or different times. Both alternatives within that relation must be allowed. The following test works even when only some pairs can occur.

Draw one point for each observation of A and another set for B. Join points for every possible pair. Mark each link **same** or **different**. A local rule assigns one time to each point.

**A pair of rules works exactly when every cycle contains an even number of “different” links.**

- **Necessity.** Walk around a cycle. Every “different” link changes the time. An odd number of changes would assign two times to the starting point.
- **Sufficiency.** Give any starting point the early time. Follow links to unassigned points, keeping or changing time as marked. Save the link used to reach each new point. If a link between already assigned points disagrees with their times, that link and the unique path through the saved links between its ends make a cycle with an odd number of changes. In the absence of such a cycle every assignment agrees. Start again in each disconnected group. A point with no links has no constraint.

The four rows in §1 form a cycle with one change. Removing any one row leaves a chain. A larger table can hide the problem even when it contains no complete four-row rectangle. Suppose the only possible pairs are A1 with B1 or B2, A2 with B2 or B3, and A3 with B3 or B1. Require equality everywhere except between A3 and B1. The other five links force their times to agree. All six links are needed to see the contradiction.

Rebuild the test if new information lets a worker distinguish two cases it previously saw as one. In §4 the answer from A splits B's view of a fixed check. Conversely a missing or stale answer can bring the ambiguity back. A mandatory early time, a choice among three windows, a third worker or a partially completed check needs a fresh feasibility argument. The cycle rule alone does not cover those conditions.

## Related reading

- [Execution placement and shared capacity](01-Placement-and-capacity.md) explains when apparently separate checks compete for one resource.
- [Grouping inquiries across a connection](05-Grouping-inquiries-across-a-connection.md) compares the cost of obtaining answers when further questions are allowed.
- [Disclosure across separate views](../../05-Mobile/02-Constrained-participation/03-Disclosure-across-separate-views.md) examines what a recipient can infer by combining authorized signals.
- [Compatibility of delegated permissions](../../06-Plugins/01-Substitutability-and-trust/04-Compatibility-of-delegated-permissions.md) tests whether the proposed action can be authorized at all.
