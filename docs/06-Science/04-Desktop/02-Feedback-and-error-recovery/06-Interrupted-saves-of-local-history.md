# Interrupted saves of local history

The case says a workbook was delivered. The list of outputs is empty. The assignment still asks someone to send it. **Even when each saved file is intact, the three statements can come from different moments.** Under a strict writing order, two carefully chosen files can sometimes settle whether a mixture survived. Let a second writer in and the same check can miss a mixture even when both writers finish.

Consider a desktop that saves recent activity in five files. The assumptions below let us work out exactly what evidence would suffice. The example grants each file a reliable label for the save that produced it. A desktop that preserves only the contents may offer much less evidence.

## Contents

1. Locate the first point at which the histories can diverge.
2. Recover the possible sets after three interrupted saves.
3. Choose what to inspect when only two labels are known.
4. Test the same check with two writers.
5. Establish what can be recovered about one delivery.

## 1. Five files in a fixed order

An analyst starts with yesterday's history. A save replaces whole files in order. A stop partway through leaves a prefix of new files and the rest untouched. For the moment assume that the save starts with a fixed, consistent picture of the work, that one writer acts alone and that the analyst reads after writing stops.

| Position | Collection | After a stop following the second replacement |
| --- | --- | --- |
| 1 | Cases | Today's case says the run finished. |
| 2 | Events | Today's entry records a reply. |
| 3 | Output references | Yesterday's list contains no workbook for this case. |
| 4 | Logs | Yesterday's entries end before the run. |
| 5 | Assignments | Yesterday's request to send is still open. |

If all five files change, a single pass admits four mixed sets, from a stop after position one through a stop after position four. It also permits the two complete sets. A new assignment file beside an old case file would defeat this explanation.

Check what actually loaded. A missing file, an unreadable list and a genuinely empty list can all appear blank. A reader might skip only one damaged entry and display the others. Even the right file from the right save can then give an incomplete view.

## 2. Three attempts in succession

Start with all five files labelled 0. Saves 1, 2 and 3 each replace between zero and five files. Use the same order each time, never reuse a label and allow no other changes. The example follows the last completed replacement of each file.

| Save | Number replaced | Labels afterwards in file order |
| --- | ---: | --- |
| 1 | 5 | 1, 1, 1, 1, 1 |
| 2 | 3 | 2, 2, 2, 1, 1 |
| 3 | 2 | 3, 3, 2, 1, 1 |

A later position can never have a higher label than an earlier one. Any pass reaching the later file also reaches the earlier file. The converse is useful for diagnosis. **Every sequence of five labels that stays level or falls is attainable.** For save 1 count the desired final labels at least 1 and replace that many files. For save 2 count those at least 2. Repeat for save 3. Each pass leaves the correct lower labels alone.

The counts of files at levels 3, 2, 1 and 0 determine the whole sequence. To split five files among four levels, insert three dividers among the five file symbols, allowing empty groups. Choosing the three divider positions out of eight gives 56 possible final sequences. Four are uniform.

There are more histories than sequences. Each save has six possible stopping points, giving 216 histories. A final uniform set at level 3 requires a complete last save and allows any of the 36 earlier pairs. A uniform set at level 2 requires a complete second save followed by zero replacements, allowing six first saves. A uniform set at level 1 requires a complete first save and two empty passes. Level 0 requires three empty passes. Together these account for 44 histories, leaving 172 mixed. These are counts of possibilities. The example gives no frequencies of interruptions.

## 3. What can two labels settle?

Under these assumptions the first and last labels bound all the others. Equal labels at the ends establish one common save. The common label might be 1 even though two more saves were attempted.

Suppose cases carry 3 and assignments carry 1. The three unknown positions admit ten sequences, obtained by distributing three positions among the levels 3, 2 and 1 in descending order. Reading the central file, the output list, narrows the search.

| Output label | Possible event labels | Possible log labels | Remaining sets |
| --- | --- | --- | ---: |
| 1 | 3, 2, 1 | 1 | 3 |
| 2 | 3, 2 | 2, 1 | 4 |
| 3 | 3 | 3, 2, 1 | 3 |

An output label of 3 also settles the event label. It leaves the log uncertain. If the disputed fact concerns an assignment, knowing that the output list is current still leaves that question with the older file.

A modification time rounded to a second may be shared by two saves. A reused label after a reset can also match at the ends. Either loss of identity breaks this test. A selective repair, replacement in a different order or removal of one file changes the set of possible histories.

## 4. Two complete writers

Let A and B each write all five files once, in the same order, from their own fixed captures. The later replacement of each file wins. B writes the first file. A writes the first four. B writes its remaining four. A writes its last file. The labels now read **A, B, B, B, A**. Even the first and last files agree.

In fact every one of the 32 possible patterns of A and B can occur. Finish both writes to the first file before either writer moves on. Let the desired winner go second. Repeat that choice independently at each file. In this model, checking any four files can miss a different fifth.

How often does the two-file test miss a mixture in the set of possible orders? Choose A's five turns among ten. There are 252 orders. The writer who starts loses the first file and the writer who finishes last wins the last file. Matching ends therefore require different writers on the first and last turns. Choose either starter, then four of the eight middle turns for A. This gives 140 orders.

For A to win every file, B must have completed at least as many replacements as A at every step. Count the orders that break this condition. Up to and including the first time A takes the lead, exchange A and B. The changed order has six B turns and four A turns. The operation reverses exactly at the first time B leads in the changed order. Thus 210 orders, the ways to choose four turns in ten, break the condition. That leaves 42 in which A wins every file. The same count holds for B. Of the 140 orders with matching ends, **56 still leave a mixture**. An actual scheduler need not give equal weight or even admit every order.

## 5. Evidence for the disputed delivery

A single save label establishes which pass wrote a file under the stated rules. A pass that reads cases before a change and assignments afterwards can faithfully preserve a combination that was never current. Conversely a file with an older label may still be adequate when the relevant entry, scope and interpretation are independently known to be unchanged.

| Reader's question | Evidence that would help |
| --- | --- |
| Can I show the last local selection? | A readable selection with its workspace and observation time may suffice. |
| Can I reconstruct one state of the case and its assignments? | Identify a consistent capture, every required member and a successful read, or reconstruct the relevant state from a retained history. |
| Did the destination accept this workbook? | Match the order, intended edition and destination to authoritative evidence of acceptance. A reliable individual receipt can survive loss of the local list. |
| Should I send again? | Establish the outcome of the previous attempt, whether it can still act, the outstanding duty and current permission. An empty local list leaves these questions open. |

Keeping a prior complete set while preparing the next one costs additional space. Replaying a history instead depends on retained changes and the ability to interpret them. A fresh inquiry can settle today's assignment even when the earlier decision can no longer be reconstructed. Choose the evidence for the decision that actually remains.

## Related articles

- [Delayed feedback and local history](01-Delayed-feedback-and-local-history.md) explains why an absent reference leaves submission uncertain.
- [Consistent snapshots and replay](../../03-Engine/02-Coordination-and-failure-models/04-Consistent-snapshots-and-replay.md) examines a gap during capture.
- [Delivery by a deadline](../../03-Engine/01-Authority-and-work-lifetime/05-Delivery-by-a-deadline.md) asks what a set of receipts can establish about a reporting period.
