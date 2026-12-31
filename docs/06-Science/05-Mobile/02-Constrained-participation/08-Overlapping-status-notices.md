# Overlapping status notices

A forecast coordinator receives three short reports on a phone. Each says whether a group of tables needs attention. None names a missing table or gives the count. **Together the reports establish that table A still awaited acceptance. Any two would leave that question open.** If the checks took place at different times, A may already have been accepted before the first check.

This is a way to interpret a hypothetical set of notices. It also lets a reviewer test what a proposed message could reveal to someone with earlier messages. It assumes no particular notification service.

## Contents

1. Read the three reports together.
2. Recover the alternatives when one report is missing.
3. Test the order of the checks.
4. Find deductions in a larger set of notices.
5. See why a fixed limit on the number compared can fail.
6. Match the information to the recipient's decision.

## 1. Which table is still pending?

Six tables A through F are due for one forecast round. Each is either **accepted** for this round or **pending**. A submitted table awaiting review is still pending. The deadline could be tomorrow.

Each review group uses three distinct tables. The coordinator knows the membership and the rule. A **warning** means at least two tables are pending. **Below threshold** means at most one is pending. Both are explicit, accurate reports. First take all three at the same instant, for the same editions.

| Report | Tables in the group | Result |
| --- | --- | --- |
| 1 | A, B, D | Warning |
| 2 | B, C, E | Below threshold |
| 3 | C, A, F | Warning |

Try to explain the screen with A already accepted.

1. Report 1 would need **both B and D** pending.
2. B would use up the one place for a pending table in report 2. C and E would have to be accepted.
3. Report 3 would have both A and C accepted. Even if F were pending there could be no warning.

So A is pending. At least one real possibility is essential to this argument. For example, let A, C and D be pending. The groups then have two, one and two pending tables respectively. Two conflicting reports about an identical group at the same instant would instead call the evidence into question.

### What else follows?

In report 2 either B alone is pending, C alone is pending, or neither is pending. Start with A pending and consider those possibilities. Each string below lists **all** the pending tables in one possible outcome.

| B and C | Consequence for the other tables | Possible sets |
| --- | --- | --- |
| Only B pending | E accepted. F needed for report 3. D free. | ABF, ABDF |
| Only C pending | E accepted. D needed for report 1. F free. | ACD, ACDF |
| Both accepted | Both D and F needed. E free. | ADF, ADEF |

Of six possible outcomes, all include A. No other individual table has a fixed status. There are either three or four pending overall. The six cases say nothing about their relative likelihood.

## 2. One missing report

A phone receives only two warnings. The third message might still be in transit. **Silence cannot supply the below-threshold result** unless the reader has separate grounds to know that every warning would have arrived and exactly what its absence means.

| Reports actually available | Possible sets of pending tables | Of those, sets with A accepted | Example with A accepted |
| --- | ---: | ---: | --- |
| 1 and 2 | 12 | 2 | BD |
| 2 and 3 | 12 | 2 | CF |
| 1 and 3 | 20 | 2 | BCDF |
| All three | 6 | 0 | None |

For reports 1 and 2, if B is pending, at least one of A and D is pending, C and E are accepted, and F is free. That gives three choices for A and D times two for F. If B is accepted, A and D are pending, at most one of C and E is pending, and F is free. That adds six more. Exchanging B with C and D with F gives the second row.

For the two warnings alone, if A is pending each of the pairs BD and CF has three choices. E is free. That gives 18 sets. If A is accepted both pairs must be entirely pending, still with E free. The two warnings leave **more** possibilities than a warning and the explicit lower result. Receiving a reassuring message last can disclose the decisive fact.

## 3. The times behind the display

Now let pending tables gain acceptance during the day. An acceptance stands for the rest of the round. Nothing else can change. Compare the times when the groups were checked, even if the phone displayed the three results together.

| Check time | Report | Tables pending then | Pending in that group |
| --- | --- | --- | ---: |
| 09:00 | 1 | BCDF | 2 |
| 09:10 | 2 | CF | 1 |
| 09:20 | 3 | CF | 2 |

B and D gained acceptance between the first two checks. **A could have been accepted all morning.** The status of B at 09:00 cannot be carried forward to 09:10.

### When the inference survives

If report 2 was assessed **at or before both warnings**, A must have been pending at the earlier warning. Suppose A had already been accepted by then. It would have been accepted at both warnings. B must then have been pending at the first group's check, and C at the third group's check. Both would still have been pending when group 2 was assessed. That contradicts its result.

This is the sharp boundary under the stated assumptions.

- If group 2 was checked after either warning, put BCDF pending at the earlier warning. Before the group 2 check accept B and D if group 1 was first, or C and F if group 3 was first. Either choice works for simultaneous warnings. Make that change after both warnings if both came before group 2. All three messages fit with A accepted throughout.
- Even with group 2 first, suppose the warning for group 1 came before the warning for group 3. Start with ACDF pending. Accept A just after the check of group 1, leaving CF. Group 3 still warns. Reverse the roles of the two warning groups for the opposite order. If both were checked together, A could gain acceptance immediately afterward.

The deduction concerns a time in the round. A later correction, withdrawal, change of membership or replacement of a table can invalidate the reasoning. An unknown check time calls for examining the possible orders. The phone's receipt times alone cannot put the checks in that order.

## 4. A test for more groups

Return to one instant. Assume the only constraints are exact reports under this two-of-three rule. Find at least one full assignment that fits them, as in section 1. To test a particular state, assume it and keep applying two rules to every new fact.

| Report | If you know this about a member | Deduction about the other two |
| --- | --- | --- |
| Warning | Accepted | Both pending |
| Below threshold | Pending | Both accepted |

Record a state only the first time it is reached. If the opposite state of the original assumption follows, reject that assumption. If the deductions stop without a contradiction, the assumption is possible. There are only two states to consider per table.

### Why these two rules suffice

A warning forbids any pair of accepted members. A below-threshold result forbids any pair of pending members. Those are all the restrictions. Every deduction works in reverse with the states flipped. For instance, if acceptance of A forces B pending, acceptance of B forces A pending.

If the deductions reach both states of some table, follow one route there and then the other route backwards with the states flipped. This reaches the opposite of the original assumption.

Otherwise take the full assignment that fitted the notices. Change just the tables reached by the deductions to the states recorded for them. Every consequence of a reached state is already included. Could an unchanged table now conflict with one of the changes? The reversed rule from the changed table would have required changing that other table too. Thus the new assignment fits every report and includes the initial assumption.

This proof depends on the pair restrictions and a consistent starting point. For a warning requiring three of five pending, two accepted members can still fit. The same two rules would be wrong.

## 5. How far apart can the decisive reports be?

A reviewer might compare every two or three messages before releasing another. Even a limit of a hundred can miss a deduction.

Take an odd number of groups, at least three, in a circle. Each group shares one table with its predecessor and a different table with its successor. Each has one additional table of its own. Use a distinct table for each link and a distinct extra table for each group. Starting with group 1, every odd group warns and every even group reports below threshold. Call the table shared by the last and first groups A.

If A were accepted, group 1 would force the next shared table pending. Group 2 would force the next accepted. Continuing in this way, the last group would have two accepted tables despite its warning. So A is pending. To see that the reports can coexist, make each group's extra table pending for a warning and accepted otherwise. Start with A pending and alternate accepted and pending around the shared tables. The last group has two pending shared tables. Every other group has one.

**Remove any one report.** With the circle broken, choose either state for A and alternate from A in both directions up to the break. Every remaining group has exactly one pending shared table. The same extra tables still give all the required results. Thus even a review of every set missing just one report can fail to detect the full deduction. For a limit of a hundred take 101 groups. The test in section 4 can follow the entire chain without comparing every subset.

## 6. Which information does the reader need?

A coordinator who must follow up on each review group needs to know which groups warned. Someone deciding whether to reserve **one** support session if **any** group warns may need only the answer to that question.

With BD pending there is a warning and A is accepted. With ACD pending there is also a warning and A is pending. A single answer about reserving the session fits both. It cannot name the groups to call. It may also reveal more when combined with a saved report. If the decision itself distinguishes two histories, changing the wording cannot hide that difference while still reporting the decision exactly.

Consider the information one person could actually combine, including earlier messages seen elsewhere. Two recipients who never exchange reports may see different possibilities. A new permission can restrict the next view without erasing a previous observation. A deduction about A establishes neither who was responsible nor whether the reader may open the table, act for a reviewer or announce that a deadline was missed.

## Related reading

[Disclosure across separate views](03-Disclosure-across-separate-views.md) · [Delayed notices and current permission](01-Delayed-notices-and-current-permission.md) · [Inferring a shared outage](../../03-Engine/02-Coordination-and-failure-models/07-Inferring-a-shared-outage.md)
