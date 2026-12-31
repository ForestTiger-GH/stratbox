# Publication after withdrawal of authority

Five workbooks were published. Five decisions withdrew permission to publish them. The records are incomplete. **For any two workbooks, both could have gone out in time. Yet at least one of the five went out too late.** An analyst can establish this without knowing which workbook it was.

The example asks how many publications must have been late and how many deliveries they covered. The two smallest answers come from different histories. All figures are illustrative. The timing rule is an assumption of the inquiry.

## Contents

1. Decide which two events to compare for each workbook.
2. Recover the order implied by six surviving records.
3. Find the smallest count and the smallest affected volume.
4. Check any proposed list of late publications.
5. Reassess the conclusion when a record changes meaning or a new one arrives.

## 1. The event that ends permission

Imagine five separate releases of monthly statistics. Each release places one verified workbook in a collection for a specified group. Publication occurs when the collection accepts that edition for the group. Withdrawal occurs when the responsible authority ends permission for that release. A publication is timely if it occurs **before its own withdrawal**. All ten events took place at distinct times.

An analyst may have prepared and sent the workbook while permission still held. In this example a withdrawal during transit can make publication late. A rule that applied only at dispatch would ask a different question. A request to stop, a worker actually stopping and a recipient reading the file are three other events.

Suppose a withdrawal produces a confirmation. A publication record can incorporate a reference to a confirmation that already existed when the collection accepted the file. Such a reference establishes an order between the withdrawal and the publication. A reference added later to a display would establish much less.

The collection and the authority have surviving records of individual acts. Neither supplies a complete sequence. Assume that **every order consistent with the stated comparisons is possible**. There is no common clock reading, implied ordering by name or inference from a missing reference.

## 2. Six comparisons between five releases

Each row lists the withdrawals known to have taken effect before that publication. The deliveries are distinct workbook and recipient assignments. A person entitled to two workbooks accounts for two assignments. The volumes measure the intended reach of the releases. They cannot establish who actually opened a file.

| Workbook | Withdrawals known to precede publication | Deliveries covered |
| --- | --- | ---: |
| A | C and E | 120 |
| B | A | 8 |
| C | B | 20 |
| D | A | 7 |
| E | D | 30 |

Read the first three names together. If A was timely, it appeared before permission for A ended. The record for B places publication B after that withdrawal. So a timely A must have appeared before B. By the same reasoning, a timely B must have appeared before C. A timely C must have appeared before A. All three conclusions together would put A before itself.

The argument works again with A, D and E. At least one release in each of **A, B, C** and **A, D, E** was late. The same release could account for both findings.

## 3. Two ways to measure the consequences

A is the only name in both groups. If just one release was late, it must have been A. The first history below proves that one is enough. Each row gives the entire order from first to last. An entry such as “withdraw A” means that the decision took effect.

| Position | One late workbook | Fewest affected deliveries |
| ---: | --- | --- |
| 1 | Withdraw A | Withdraw B |
| 2 | Publish B | Withdraw D |
| 3 | Withdraw B | Publish C |
| 4 | Publish C | Withdraw C |
| 5 | Withdraw C | Publish E |
| 6 | Publish D | Withdraw E |
| 7 | Withdraw D | Publish A |
| 8 | Publish E | Withdraw A |
| 9 | Withdraw E | Publish B |
| 10 | Publish A | Publish D |

In the first history, A was published last, after withdrawals C and E as required. All four other workbooks appeared before their own withdrawals. That leaves **one late publication covering 120 deliveries**.

If A was timely, at least one of B and C was late and at least one of D and E was late. The smaller volumes in these pairs are 8 and 7. The second history attains their sum. C and E appeared early enough for their own permissions and their withdrawals both preceded A. Only B and D were late. That leaves **two late publications covering 15 deliveries**.

Any history with A late affects at least 120 deliveries. The alternative with A timely affects at least 15. So 15 is the overall minimum. Reporting “one late workbook covering 15 deliveries” would combine two correct bounds into an impossible account. The two histories also have no late publication in common. None of the five can be identified as definitely late from these records alone.

## 4. A test for a proposed list

Draw an arrow from X to Y whenever the evidence places withdrawal X before publication Y. For the table in section 2 the arrows from A go to B and D. The remaining arrows go from B to C, C to A, D to E and E to A.

A proposed list of late names works **exactly when removing those names breaks every directed cycle**. A cycle is a sequence of arrows returning to its starting name. To see the necessity, suppose all names on one cycle were timely. Each publication would precede the next publication, all the way back to itself.

To see why the test is sufficient under these assumptions, construct a history.

1. Withdraw permission for all names on the late list. Leave their publications until the end.
2. Among the remaining names choose one with no incoming arrow from another remaining name or from itself. Publish it and immediately withdraw its permission. Remove that name and its arrows.
3. Continue until no names remain. A choice always exists in a finite set without cycles. Otherwise following incoming arrows backwards must eventually revisit a name.
4. Publish the names on the late list. All required withdrawals have now taken place.

Every required comparison is satisfied. An arrow out of a late name starts with an early withdrawal. An arrow into a late name ends with a publication at the end. Among the timely names, each required withdrawal occurs before the next publication that depends on it.

Here every cycle contains at least three names. Choose **any pair** as timely and put the other three on the late list. No cycle can remain between those two names. This explains why examining two workbooks at a time can miss the problem.

There are 25 possible lists of late names. With A late, the other four names can be chosen freely, giving 16 lists. With A timely, each of the two remaining pairs contributes three choices, either member or both, giving nine lists. These counts describe possibilities. They supply no probabilities.

## 5. A changed record and an additional record

**One comparison becomes doubtful.** Suppose the reference to withdrawal E was added after A was published. Drop the arrow from E to A. This does not establish that A was earlier. It leaves the order open. The only remaining cycle runs through A, B and C. Now B alone can be late, covering eight deliveries. To check, withdraw B first. Publish and then withdraw each of C, A, D and E in that order. Publish B last.

**The collection recovers its publication order.** Return to all six original comparisons and add reliable evidence that the five publications occurred in the order A, B, C, D, E. The withdrawals of C and E both preceded A. They therefore preceded their own publications. Now **C and E are definitely late**, covering at least 50 deliveries. Both bounds are attainable. Withdraw C and E first, publish A and withdraw A, publish B and withdraw B, publish C, publish D and withdraw D, then publish E.

This second change adds an order between publications. The simple test on names alone no longer includes every constraint. Use a separate event for each publication and each withdrawal.

- First check the known comparisons on these events for a cycle. A cycle here means the records or their interpretation conflict even before any guess about lateness.
- For each proposed late name add the comparison placing its withdrawal before its publication. For each other name add the reverse comparison.
- A cycle rules out that list. Otherwise repeatedly taking an event with no remaining predecessor gives a complete order that realizes it.

Checking one list is easier than trying all lists. With five names there are 32 candidates. Each additional name doubles that number. A trustworthy comparison can eliminate many at once. If several workbooks share one publication, an event may never have occurred, ties are possible, or actual clock limits rule out some orders, first revise the model. A delayed notice alone supplies none of those missing facts.

## Related reading

[Identify what was accepted and what stopped](01-Acceptance-and-work-lifetime.md) · [Check who could still write after a handover](../02-Coordination-and-failure-models/01-Competing-histories-and-writer-handover.md) · [Check which time counts for a decision](../../05-Mobile/02-Constrained-participation/06-Decision-times-and-clock-uncertainty.md)
