# Independent cancellations and release coverage

**Two people can each cancel a different check correctly and leave a release with no check at all.** Even checking every pair can miss a loss caused by three cancellations. For a monitoring schedule, the important question is which cancellations may all become final before anyone hears from the other participants.

This is a calculation for an invented schedule over one interval. It concerns the checks that remain scheduled. A check can still fail, or miss a correction that appears and disappears between visits.

## Contents

1. Find the smallest cancellations that break coverage.
2. Determine which people can decide independently.
3. Compare discretion with the cost saved.
4. Calculate the value of one timely answer.
5. Change the allocation while an old answer is outstanding.

## 1. Five checks for three releases

An analyst expects a lending table, a deposits table and a rates table. Five checks are scheduled before the briefing. A combined check can look for all three releases. A separate visit can cover just one.

| Check | Lending | Deposits | Rates | Cost saved if cancelled |
| --- | :---: | :---: | :---: | ---: |
| A | Yes | | | 2 |
| B | Yes | Yes | Yes | 10 |
| C | | Yes | | 2 |
| D | | | Yes | 3 |
| E | | | Yes | 5 |

The costs are additive units of work. Each check has a different person responsible for it. Each person may ask to cancel their own check once. If refused, or if no request is made, that check remains. For this interval there are no replacements or other changes. Every check named for a table is an acceptable substitute for the others named for that table.

The rule is to **keep at least one check for each release**. Suppose A and B each read the complete original schedule. A sees that B can cover lending. B sees that A can cover lending, C deposits and D or E rates. Both cancel. Each changed only their own record. Neither encountered an incorrect version of that record. Every later reader can see both changes exactly. Lending has lost its last check.

Write AB for the set containing A and B, without regard to order. The smallest sets of cancellations that break the rule are AB for lending, BC for deposits and BDE for rates. They are the full columns of the table. Any larger loss contains at least one of these sets. Each pair in BDE is safe on its own. A test limited to pairs would miss the third way to break coverage.

## 2. Decisions before another reply

An organizer can specify in advance who may finalize a cancellation on request. Suppose these people can all act independently, without a new message. A granted option remains usable for the interval. Any combination of requests is possible.

**Test the schedule with every outstanding option exercised.** If the schedule fails, that combination is possible. If it passes, exercising fewer options leaves every surviving check in place. This test works because keeping an additional check cannot reduce coverage in this model.

There are 32 subsets of the five checks. To find the safe sets of options, separate the cases by B.

- Keep B scheduled and any subset of A, C, D and E can cancel. That gives 16 sets including the empty set.
- Allow B to cancel and both A and C must stay. At least one of D and E must stay too. The only sets containing B are B, BD and BE.

Thus 19 of the 32 sets are safe. Only three cannot be enlarged safely.

| Independent options | Checks protected against cancellation | Maximum number cancelled | Greatest saving |
| --- | --- | ---: | ---: |
| ACDE | B | 4 | 12 |
| BD | A, C, E | 2 | 13 |
| BE | A, C, D | 2 | 15 |

The same bound applies if each person follows a rule based only on their own request and the agreed initial situation. Nobody can cancel without a request. For a positive request each person's answer is fixed. The people who would answer yes form exactly such a set of options. A common draw made in advance can rotate who has discretion. If coverage must always hold, every possible draw must still give a safe set.

A different arrangement lets a shared authority reconsider coverage with each final change. It can accept a request if the resulting schedule still covers every release, with no other relevant change between that test and acceptance. Starting from a covered schedule, each accepted change then leaves a covered schedule. This can require a wait. The order can matter for cost. Accepting A first rules out a later cancellation of B, even when B would have saved more.

## 3. What can waiting save?

For a comparison, use each of the 32 request sets once, starting over with the original schedule each time. Count the cost saved by cancellations actually granted. A person with no request saves nothing. These totals describe the comparison, with no assumption about real request frequencies.

With a fixed set of options each named check appears in 16 request sets. ACDE therefore saves 16 × 12 = 192 units. BD saves 208. BE saves **240**. A smaller fixed set cannot improve the saving because all costs are positive.

Suppose instead the organizer can wait for the full request list and choose a safe subset before giving any final answer.

| Requests | Cases | Best choice among requested checks | Total saving |
| --- | ---: | --- | ---: |
| B absent | 16 | Allow every request. Each of A, C, D and E occurs eight times. | 96 |
| B and E present | 8 | Allow B and E. | 120 |
| B and D present, E absent | 4 | Allow B and D. | 52 |
| B present, D and E absent | 4 | Allow B. | 40 |

Why always take B when requested? Without B the most that can be saved is the larger requested rates check plus at most 4 for A and C and at most 3 for the other rates check. The extra 10 for B beats those additional 7. When both rates checks are requested, E saves more than D.

The total is **308**. The difference of 68 is the greatest additional saving over the best fixed choice in this comparison. Waiting for all the answers can cost time, delay a briefing or leave a check too near its start to cancel. A decision about waiting needs those costs in the same units.

## 4. Which one person should answer first?

Suppose one named person can tell everyone whether they requested cancellation. The person is chosen in advance. Everyone receives the same accurate answer before acting. Each person still knows their own request. Nobody learns the others' choices through timing or silence.

For each answer the argument of section 2 applies again. All unreported requests can occur together. A person known to have made no request can be ignored. Choose the most valuable of the three sets in the table for each answer, granting only requested cancellations.

| Person answering | No request, best set and saving over 16 cases | Request, best set and saving over 16 cases | Total |
| --- | --- | --- | ---: |
| A | BE, 120 | BE, 120 | 240 |
| B | ACDE, 96 | BE, 200 | 296 |
| C | BE, 120 | BE, 120 | 240 |
| D | BE, 120 | BD, 128 | 248 |
| E | BD, 104 | BE, 160 | 264 |

To reproduce any cell, count the speaker's own saving 16 times if requested and allowed, and zero otherwise. Count the saving for each other allowed check eight times. For example, when D requests cancellation, BD saves 16 × 3 + 8 × 10 = 128. BE still saves 120 and ACDE gives 16 × 3 + 8 × 9 = 120.

Asking B first recovers 56 of the 68 units. The remaining 12 are exactly the four cases with B and D requested and E absent. The fixed response to B in those cases keeps D scheduled even though E will stay. Asking E when B says yes resolves that loss. Allow BE if E asks and BD otherwise. These two answers suffice to match the complete list. In this comparison the second inquiry is made 16 times. If each costs one unit it costs 16 to recover 12. At half a unit each it costs 8.

The bound of 296 applies to one person's report of their own request. A coordinator who has already read all five requests could send different information. The cost of acquiring that knowledge would then belong in the comparison.

## 5. When an earlier option can still be used

At first A, C, D and E can cancel. Later the organizer wants to allow B and E instead. Both sets pass the coverage test on the original schedule. A has yet to reply to a message withdrawing the earlier option.

| What can be established about A? | Consequence for B in the same interval |
| --- | --- |
| A already cancelled | B must stay to cover lending. |
| A has yet to act and the earlier option can still be used | A and B could both cancel. A final grant to B can break coverage. |
| A remains scheduled and the earlier option can no longer be used | The lending condition holds. Check deposits and rates as well. |

Apply the test to cancellations already committed, outstanding options that could still be used together and the proposed new ones. If the history is uncertain, check each possible history consistent with the evidence. A combined list containing mutually exclusive possibilities can be too restrictive. For example, an enforceable choice allowing either A or B alone preserves coverage even though the union AB fails. A pending request that requires a further decision is also different from a final grant.

If the promise changes, repeat the calculation. To withstand the failure of any one remaining check, each column needs two scheduled checks. That protects A, B and C. At most one of D and E can be cancelled. Conversely, if only one inspection can actually run in the available time, retaining extra checks on paper provides no general guarantee of observing three releases. The ability to cancel, the remaining schedule and the observations made each need their own evidence.

## Related reading

- [Recurring observations and missed checks](../01-Authority-and-work-lifetime/03-Recurring-observations-and-missed-checks.md) distinguishes a duty from an actual visit.
- [Conditional changes and past decisions](03-Conditional-changes-and-past-decisions.md) considers two changes aimed at the same place.
- [Scheduling with separate information](../03-Execution-placement/06-Scheduling-with-separate-information.md) tests whether workers who know different facts can choose compatible times.
