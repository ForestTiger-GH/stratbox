# The effective request behind a visible summary

**The case open for inspection and the operation ready to start can be different selections.** Even a current summary of the right operation can omit the input that decides what happens next. To judge a control, identify which object it reads and which distinctions survive in the view.

The examples use a hypothetical analytical workspace. They give a way to test an interface description. They do not measure how often a person makes a mistake.

## Contents

1. Separate inspection of a past case from preparation of a new request.
2. Recover three different outcomes behind one short description.
3. Decide when a shorter view is sufficient.
4. Explain a missing notice without assuming deletion.
5. Compare the records available to two readers.

## 1. Two selections in one window

An analyst prepares a request to check a data directory. Before starting it, the analyst opens yesterday's report history. The inspector now shows a case with its logs and files. Suppose the inspector reads the selected case, while Run reads the selected operation and the form as it stands at submission.

| Situation | Inspected case | Prepared operation | What Run asks for if the request is valid |
| --- | --- | --- | --- |
| A | Yesterday's report | Check the directory | A new directory check |
| B | Yesterday's report | Retrieve report history | A new history inquiry |
| C | A failed import | Check the directory | A new directory check |

The same case appears in A and B. The operation differs. The same operation appears in A and C. The inspected case differs. A log filter tied to the inspector can answer a question about yesterday's failure without saying anything about the next request.

A replay control could instead be bound to the exact earlier operation and its retained inputs. That would be a different relationship. Restoring the most recently edited form is weaker. The analyst might have saved an edit and abandoned it before starting anything. Evidence of a previous execution needs the inputs associated with that occurrence.

## 2. A fresh preview with three possible outcomes

Consider one history operation with a destination called North and two issue dates. The short view shows a step count, the first two comma-separated fragments and a mark when more text follows. The form puts destination first, then a list of dates, then the remaining options. All three examples therefore show the same text.

> 1 step · Destination North · Issues 31 March …

Suppose each field is individually valid, the second issue is 30 June and no folder of originals was selected. A saved index supplies a local list of publications. A forced refresh requires an external inquiry. This illustrative operation refuses the combination of the two.

| Saved index | Forced refresh | Effective request at construction |
| --- | --- | --- |
| Absent | Off | Ordinary update. New retrieval is possible. |
| Present | Off | Use the saved index offline. |
| Present | On | Refuse incompatible options before issuing the analytical request. |

The summary can have been recomputed correctly after every edit. Splitting a list at the same separator used between fields loses the end of the list and both decisive options. Displaying all step names would still show one history operation. A local case could exist even for the refusal. Preparing a valid offline request in turn cannot prove that the local index contains both issues or that any result has been produced.

## 3. Sufficiency for a decision

Hold the view fixed and vary everything it leaves open. If the answer changes, identify the smallest extra fact that separates the cases. For the example above, a reader asking only which destination was selected already has the answer. A reader who must avoid an external inquiry needs the effective access rule. A reader who must obtain an offline result also needs compatible options and available inputs.

A standing permission can allow either successful mode. The choice of mode alone would then leave the user's authorization unchanged. The refusal remains a different outcome. If a separate check has already excluded invalid combinations, a compact view identifying the subject and the permitted choice can suffice for that narrower decision. Showing every raw setting costs attention and may reveal information the reader has no right to see.

Conversely, an apparently complete preview can become stale. A changed form, input or permission between inspection and submission can defeat a decision that relied on it. Check the effective terms at the relevant act. When investigating a past act, use the terms captured for that occurrence. The current contents of the same form can answer a different question.

## 4. A notice that disappears without deletion

A user remembers a notice linked to the earlier case. Suppose a history keeps all events but the screen first takes the latest 100 events across cases, then filters those events for notices. Assume each later ordinary run produces exactly four newer events, none a notice. The four events are case start, step start, step completion and case completion.

| Later ordinary runs | Newer events | Position of the old notice, newest first | Visible after the two operations? |
| ---: | ---: | ---: | --- |
| 24 | 96 | 97 | Yes, if otherwise eligible. |
| 25 | 100 | 101 | No. |
| 26 | 104 | 105 | No. |

With n such runs and a window of c events the notice fits precisely when 4n is less than c. A filter that selected eligible notices **before** limiting their number would keep the only notice in all three cases. It might need to inspect a longer history. Additional events, unequal run lengths or another ordering change the threshold.

A notice that a recurring check was enabled is evidence about an earlier action. Keeping that notice cannot show that the setting is active after a restart or that a check ran when due. Losing it from the view cannot show the opposite.

## 5. Two readers with different omissions

Suppose an authorized program requests just the earlier case. Its export includes identifiers and outcomes of the first ten linked events for that case. Put the old notice among those ten. Follow it with the 25 later runs from other cases, then add a new background notice without a case link.

- The program can recover the old notice identifier. The recent screen cannot show it under the rule above.
- The person can see the new background notice. It cannot appear in the export of linked events, even if the program requests every case.

Neither view contains the other. Increasing the recent window could recover the first item. It cannot create a case link for the second. A separate authorized inquiry about background events might be useful. If a record never retained the request inputs, more pages of that record cannot recover them.

For the analyst who started with yesterday's case, the next useful comparison depends on the question. Check the case identity for its logs, the prepared operation and effective options before a new launch, and the historical request and outcome when explaining an earlier effect. The same short case title can be accurate in all three places.

## Related reading

[Check a changed selection](01-Selection-and-preview-scope.md) · [Interpret delayed feedback](../02-Feedback-and-error-recovery/01-Delayed-feedback-and-local-history.md) · [Check a bounded view](../02-Feedback-and-error-recovery/02-Coverage-of-a-bounded-view.md)
