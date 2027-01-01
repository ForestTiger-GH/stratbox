# Matching late results to requests

An analyst returns to a chat with six completed checks. Three found changes. The history shows when each check started and when each result came back, but the result lines have lost their request names. **The third result can be identified with certainty. The sixth can belong to any of three checks, even though only one check remained unfinished.**

This is a deduction from an invented, complete record in the order kept by the executor. The order in which a desktop displays messages can give a different answer. The example also asks how much evidence a reader needs to recover before going offline.

## Contents

1. Follow two checks through a change of chat.
2. Recover the possible owners of six results.
3. Count the histories and identify the requests that can occupy one position.
4. Choose the smallest batch of inquiries.
5. Check what fails when the record changes.

## 1. Two checks in the same chat

A watch starts check A on a table of loan balances. In the same chat an analyst starts check B on a table of new loans. Each compares a different publication with its own previous edition. Both report progress. The analyst switches to a forecast chat. Two results arrive for the lending chat, first **Changed**, then **Unchanged**.

If A finished first, the balance table changed. If B finished first, the new lending table changed. Either may have finished first. Returning both messages to the lending chat gets the subject area right. Attaching the first to the latest request gives a wrong answer in the first history. Attaching it to the oldest gives a wrong answer in the second.

Suppose a reviewer tests the latest-request rule against an accurate log in the first history. The rule picks B in error. If the reviewer then removes A from the active list because the log says A finished, the rule gets the second answer right. A client relying on its own first choice removes B and gets **both** wrong. The review supplied a fact the client lacked.

A running indicator can tell the reader that the watch is active when the observation is fresh. It cannot say which table changed or how recent its contents are. A reliable record tying either result to its request would settle the pair, provided there is exactly one result per check.

## 2. Six results in one history

Assume a reader has the following evidence for six separate requests in one chat.

- Each has a named start and exactly one distinct final report. The reports have lost their names but retain their positions and findings. No report is missing or repeated.
- Any started request can finish next until it has finished once. A later request cannot finish before it starts. There are no other timing restrictions.
- The order of starts and reports is reliable. The findings alone give no clue about the request. Each of the six tables could have changed.

The starts in the second column have occurred since the preceding report. The fourth column includes **every** check started so far, including finished ones.

| Report | New starts | Finding | Started so far | Possible owner |
| ---: | --- | --- | --- | --- |
| 1 | A, B | Changed | A, B | A or B |
| 2 | None | Unchanged | A, B | A or B |
| 3 | C | Changed | A, B, C | C |
| 4 | D, E | Changed | A, B, C, D, E | D or E |
| 5 | F | Unchanged | A, B, C, D, E, F | D, E or F |
| 6 | None | Unchanged | A, B, C, D, E, F | D, E or F |

The first two reports use up A and B in some order. The third must be C. Neither of the last two reports identifies its owner, yet **F found no change**. F started after the fourth report and both later reports say Unchanged. Resolving the status of F costs less evidence than identifying the sixth report.

The last three owners, in order, could be DEF, DFE, EDF or EFD. Each sequence fits either AB or BA at the start, with C fixed in between. That gives eight complete histories. In each, exactly one request remains just before report 6. Which one remains depends on the earlier choices.

## 3. Recovering a result from the order

Number the reports starting at one. Write *m(i)* for the number of requests that have started before report *i*. In a complete history with as many reports as requests, use the following checks.

**Is the account possible?** If *m(i)* is smaller than *i* anywhere, there are more reports by then than requests that could have supplied them. Stop there and check the evidence. Otherwise, at report *i*, the earlier reports have used exactly *i* − 1 of the started requests. There are *m(i)* − *i* + 1 choices left. The next starts are fixed by the record. Any choice from the remaining requests leaves the same count for the next step. This proves that each choice extends to a complete history.

**How many histories?** Multiply the successive counts. For the six reports the product is 2 × 1 × 1 × 2 × 2 × 1 = 8. This counts possibilities. It gives no probability for any particular order.

**Which names can occupy a position?** Draw a boundary after every report for which *m(i)* equals *i*. By then every request started so far has been used. In the example the boundaries follow reports 2, 3 and 6. This divides the reports into three groups of sizes two, one and three.

For any report, take all requests started since the preceding boundary and before that report. Use the beginning of the history for the first group. These are exactly the possible owners.

- No earlier request remains after a boundary. No later request has started.
- To see why every candidate works, set it aside as soon as it starts. At each earlier report in the same group there are at least two choices because the group has yet to reach its boundary. Use another request. Assign the reserved one to the report in question, then finish the history with any available choices.

Counts without names can locate the boundaries. If B and C start before the first two reports and A starts before the third, the counts remain 2, 2, 3. This time report 3 belongs to A.

## 4. How many records to ask for before disconnecting?

Suppose the reader can send one batch of inquiries. Each inquiry names one report position and receives its exact request identity from the responsible service. The aim is to identify **every** report, whatever the answers turn out to be. Assume equal cost and reliable answers that reveal nothing else.

Ask about reports 1, 4 and 5. The first answer settles the other member of the A, B pair. C is already known. The two remaining answers identify two members of D, E, F and leave just one for report 6. Three inquiries suffice.

**Why two cannot guarantee success.** Leaving both 1 and 2 unchecked allows their owners to trade places. In the last group, leaving any two unchecked allows at least one pair of histories to agree everywhere else. For example, if only report 5 is checked there, the answer F leaves both DFE and EFD possible.

The general rule is to **check all but one report in each group**. For *n* reports in *g* groups this costs *n* − *g* inquiries. Each group uses precisely the requests that started within it, so the omitted answer follows by elimination.

To prove necessity, suppose a group contains two unchecked positions. Work up to the earlier one. At least two requests are available because the group does not end there. Choose one and reserve the other for the later position. Each intervening report still has at least two choices, so the reserved request can wait. Now swap the owners of the two unchecked positions. Both had already started at the earlier position. Every other answer stays the same. The batch cannot distinguish these two histories. This argument needs only one such pair of histories for each choice of unchecked positions. Some other swaps can be impossible, as F at position 4 illustrates.

If questions can be chosen **after** seeing answers, ask about 5 first. An answer of D or E settles the whole last group because 4 cannot be F. One more inquiry about 1 then finishes the job. An answer of F still leaves the order of D and E open. A shorter exchange is possible on some returns. It cannot be promised by choosing two positions in advance.

## 5. When the display is weaker than the record

A starts, B starts, B finishes, then A finishes. Suppose the message about B starting reaches the screen only after the first result. Reading the screen in arrival order puts A alone before the first report. The counts pass the test and the attribution is wrong. If both final reports arrive before the second start, the counts instead contradict the assumptions.

A missing report and a duplicate can also cancel in the total. An unseen request, a reopened run, or a status possible for only some requests changes the sets of feasible histories. Restricting the list to a reader's permitted subset need not preserve a complete group. Seek a trustworthy account within the permitted scope or leave the association unresolved.

A direct confirmation of the request and its result can remove the need for inference. Verifying one association still leaves separate questions about the issue inspected, the qualification attached to it and whether a later correction has superseded the comparison.

## Related reading

- [Delayed feedback and local history](01-Delayed-feedback-and-local-history.md) tests whether an identified reply still applies after the reader returns.
- [Scope of an accepted request](../../03-Engine/01-Authority-and-work-lifetime/02-Scope-of-an-accepted-request.md) distinguishes repeated options from the same authorized act.
- [Attribution of acknowledgements](../../06-Plugins/02-Provider-guarantees-and-limits/05-Attribution-of-acknowledgements.md) examines other restrictions on possible owners and what a reply establishes about a transfer.
