# Choosing the next review question

A reviewer can get two answers on a phone before losing contact. The first says that the proposed delivery contains a workbook alone. Is it worth asking whether the author selected “include originals in the archive”?

**A choice that has no effect on this delivery can waste the last question.** In the example below, choosing the second question after seeing the first answer settles eight of sixteen cases. Any two questions chosen in advance settle four. A change of proposal between answers can invalidate even a complete set of replies.

This is an exercise in deciding what follows from limited evidence. The two conditions are fictional. Passing them gives no authority to approve a forecast, send a file or claim that anyone received it.

## Contents

1. Specify the delivery and the two reasons to hold it.
2. Count the decisions possible with two questions chosen in advance.
3. Choose the next question after the first reply.
4. Test two accurate replies about different proposals.
5. Distinguish an irrelevant answer from a missing one.

## 1. Two reasons to hold a delivery

An analyst proposes sending a regional table to one recipient. Both parties know the issue, expected regions and measures. A workbook can travel alone or in an archive. Only the archive can include the original source files. This recipient may receive the workbook but may never receive those originals. A known gap in the regions is always marked. Some recipients accept such a table and others require complete coverage.

Use four yes or no questions, recording yes as 1 and no as 0.

| Question | Meaning of 1 | Meaning of 0 |
| --- | --- | --- |
| A · Is this an archive? | Archive | Workbook alone |
| S · Did the author select originals for an archive? | Include them if using an archive | Omit them |
| G · Is there a confirmed gap? | At least one required region missing | Complete coverage established |
| R · Does this recipient require complete coverage? | Requires all regions | Accepts a marked gap |

The author can leave S selected when switching to a workbook. The choice remains available for a later archive. In this example the proposal fixes the intended contents exactly. A question about files actually packed or delivered would require different evidence.

Hold when **A and S are both 1**, or when **G and R are both 1**. Otherwise the proposal passes these two checks. Each pair has three ways to avoid a hold. Across the sixteen combinations, nine pass and seven require a hold. Count each combination once to compare strategies. The counts give no frequencies for real users.

Assume the reviewer can ask for each fact separately, receive a reliable answer for the same proposal and use it throughout this review. A question retrieves one of the four facts. The reviewer may stop as soon as every combination consistent with the replies has the same outcome. If both outcomes remain possible, the finding is **unresolved**. That is a reason to wait even though the reviewer has established no violation.

## 2. Two questions chosen in advance

Ask A and S. An archive with originals settles the matter immediately, whatever the coverage. That accounts for four combinations of G and R. Each of the other three replies about packaging still allows a gap and a strict recipient, or a complete table. Twelve combinations stay unresolved.

Instead ask A and G. A workbook with complete coverage passes for all four settings of S and R. In every other case, at least one of the unseen answers can turn a pass into a hold. Again twelve stay unresolved, but the four findings now all favour a pass.

These are the only two kinds of pair. Exchanging the two conditions or the two questions within a condition preserves the counting argument. If the task is to find definite reasons to hold, the two strategies already differ despite the equal number of answers.

With three fixed questions one whole condition is visible. Suppose the reviewer knows A, S and G. Four combinations fail on packaging. Of the twelve left, six have complete coverage and pass. The other six require R. Omitting any other question gives the same totals.

## 3. Let the first answer determine the second question

Ask A. On a workbook, ask G. On an archive, ask S. The next useful evidence differs even though the first answer alone never settles the decision.

| First two replies | Combinations | Finding or next step |
| --- | ---: | --- |
| Workbook, complete | 4 | Pass |
| Workbook, gap | 4 | Ask R. Two pass and two require a hold. |
| Archive, originals selected | 4 | Hold |
| Archive, originals omitted | 4 | Ask G. Two pass. For the other two ask R. |

With three answers the hard pair left over is an archive without originals and a confirmed gap. One recipient will accept it and the other will refuse. No detail about the size of the archive can substitute for the recipient's condition.

| Maximum answers | Fixed questions, cases settled | Adaptive questions, passes | Adaptive questions, holds | Adaptive questions, unresolved |
| ---: | ---: | ---: | ---: | ---: |
| 0 or 1 | 0 | 0 | 0 | 16 |
| 2 | 4 | 4 | 4 | 8 |
| 3 | 10 | 8 | 6 | 2 |
| 4 | 16 | 9 | 7 | 0 |

Could another order do better? By symmetry take A first. After A = 0 the remaining condition is the conjunction of G and R. One further question can settle at most half of those eight cases. Two suffice for all eight. After A = 1 a hold follows from S alone or from G and R together. Only S = 1 can settle the outcome in one more answer, for four cases at most.

Allow two more answers after A = 1. Asking S next leaves both G and R relevant when S = 0. Asking G next leaves both S and R relevant when G = 1. Asking R has the symmetric difficulty. In either kind of branch four combinations remain before the last question. For two of them the other unseen answer still decides the result. Hence at least two cases remain open after three answers. The table attains both bounds.

## 4. A false pass after a change of recipient

The reviewer reads the packaging terms, loses contact and returns to a case with the same headline. The analyst has replaced the proposal. The phone now obtains the gap and recipient conditions for the replacement.

| Proposal | A, S | G, R | Result |
| --- | --- | --- | --- |
| Earlier workbook for a strict recipient | 0, 0 | 1, 1 | Hold for incomplete coverage |
| Later archive for a recipient who accepts gaps | 1, 1 | 1, 0 | Hold for originals |
| Earlier packaging combined with later coverage terms | 0, 0 | 1, 0 | Apparent pass |

Neither proposal passed. To count this error, pair any of the seven failing combinations with any of the seven, allowing repetition. A false pass needs an earlier proposal that fails only on coverage and a later one that fails only on packaging. Each has three possibilities. Nine of the 49 ordered pairs mislead in this direction. Even four correct individual answers can describe a proposal nobody made.

Evidence tied to one unchanged proposal, recipient and rule avoids this mixture. A historical answer can still be correct after a change. For a current action, establish which proposal is live and which permissions apply when the action takes effect. If a changed term could reverse the finding, recover the evidence for the relevant version before relying on it.

## 5. When the evidence is unavailable

A missing region in a small preview could reflect filtering. It cannot alone establish G. A territorial total can belong to a different table from a list by institution even when the two sit beside each other and carry the same date. Identify the table and promised population before judging a gap. A detached row may have lost the very information that the filename supplied.

Suppose S is withheld. For a workbook the two checks can still be decided from coverage and the recipient's terms. For an archive with complete coverage, S alone distinguishes a pass from a hold. Losing permission to inspect S leaves that finding open. A confirmed gap for a strict recipient would independently settle a hold even then.

An authorized reviewer might instead receive a reliable statement that the proposed package contains no originals. That can settle the first condition without revealing S. A finding about both conditions may suffice for someone entitled only to the conclusion. It cannot satisfy a separate duty to inspect the underlying choices personally. After an interruption the decisive question is which task, proposal and recipient that statement covers.

## Related reading

- [Grouping inquiries across a connection](../../03-Engine/03-Execution-placement/05-Grouping-inquiries-across-a-connection.md) compares the cost of obtaining every decision.
- [Resuming a decision](02-Resuming-a-decision.md) distinguishes a historical finding from a current act.
- [Consistent snapshots and replay](../../03-Engine/02-Coordination-and-failure-models/04-Consistent-snapshots-and-replay.md) examines which observations can belong together.
- [Compact records and table identity](../../01-Stratbox/07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md) explains what must survive when a table leaves its folder.
