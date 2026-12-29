# Restored choices and effective settings

**A restored value tells us what the client recovered under its reading rules.** The same value might have come from an explicit instruction, a temporary adjustment, an inherited default or an automatic change made while opening a task. Even a faithful read of the saved text can leave the user's intention and the accepted operation uncertain.

Suppose a desktop client reopens in a monthly view with a selected destination and a report style. Which parts should a reader expect to persist, and which ones establish what happened last time? The examples below compare plausible policies and failure histories. Their answers depend on the purpose of each control.

## Contents

1. Separate a startup instruction from the last working view.
2. Follow a change from validation to a later save.
3. Examine six interleavings of two edits.
4. Distinguish missing, damaged and ambiguously interpreted input.
5. Compare available defaults and a missing profile.
6. Limit a reset and recover the evidence of a past operation.

## 1. One field, several intentions

An analyst explicitly chooses Summary as the startup mode, then opens Detail to inspect a large result. Both actions successfully save the same mode field. At exit it holds Detail. A second analyst makes only the direct change to Detail. The final field agrees. Only the first history contains a contrary instruction for future starts.

If the question is “where did I leave off?”, the most recent view can be exactly right. For “which mode did I choose for every new case?”, the earlier choice has disappeared. More frequent saves of the same field would make that loss more reliable. A record distinguishing the two kinds of action could support either reading.

| Observation | Two possible explanations | Evidence that distinguishes them |
| --- | --- | --- |
| The interface is dark | A fixed personal choice or an instruction to follow the environment | The stored rule and the applicable environment, or a controlled change of environment |
| An inspector is marked open | An opening was requested or its motion completed | The actual visible state after the change, including available space |
| The parameters tab is selected | A deliberate tab change or a task directing attention to a problem | The initiating event and the previous preference |
| The form contains August | The client collected a draft or an accepted operation used August | The accepted terms and the relation between the draft and the submission |
| A recent destination is listed | A location was remembered or a product was delivered there | Evidence of delivery to the resolved object |

Even a stored rule with a stable purpose can yield different appearances each day. Frequency of change alone cannot identify a preference. Remembering a layout across devices need not imply transferring drafts, local destinations or permissions.

## 2. Validation, assignment and durable state

Consider a client that validates an edit, assigns it in memory and requests a complete save of settings and window state. Start with a retained month of July. Compare four histories for a change to August.

| Event | In memory after the attempt | What can be concluded about storage |
| --- | --- | --- |
| Rejection before assignment | July | July remains, assuming no other writer |
| Assignment, then refusal before opening the destination | August | July remains under the same assumption |
| Assignment and an interrupted write | August while that state survives | Depends on the storage guarantee. Even an unreadable record is possible during direct overwrite |
| Confirmed replacement under a defined persistence guarantee | August | August within the scope and lifetime of that guarantee |

After the second history the user changes only the window width. That save succeeds and includes the whole in-memory state. A later fresh read now returns August. The first save still failed. Neither the restored month nor the last successful save proves when the person chose August, which action persisted it or whether they intended the failed edit to survive.

Conversely, an acknowledgement lost after a successful replacement and an interruption before replacement can both leave the client without confirmation. A fresh read can settle the present value. If another writer could have supplied the same value, identifying the earlier effect takes a record tied to that attempt. Seeing a control updated immediately is weaker still. A displayed change can precede both assignment to persistent state and the physical change it requests.

## 3. Two writers and a joint constraint

Assume a pair of options initially (0, 0). Writer A enables the first, writer B the second. Each reads once and later replaces the entire pair indivisibly, using its own earlier reading for the untouched field. Each read sees the last completed write. No other change occurs. Use a and b for reads and A and B for replacements. Choosing the two event positions for the first writer gives six orders.

| Order | Final pair | Result if replacement requires the version read |
| --- | --- | --- |
| a A b B | (1, 1) | Both succeed |
| b B a A | (1, 1) | Both succeed |
| a b A B | (0, 1) | B is stale, leaving (1, 0) |
| b a A B | (0, 1) | B is stale, leaving (1, 0) |
| a b B A | (1, 0) | A is stale, leaving (0, 1) |
| b a B A | (1, 0) | A is stale, leaving (0, 1) |

In four orders both writers read the original pair. The last writer silently loses the other's edit under unconditional replacement. The last column assumes the version changes with each successful write and comparison and replacement form one indivisible act. A check performed earlier, followed by an unguarded write, could still allow both to pass. The six cases give possibilities, with no assumption that the orders occur equally often.

If the fields are independent, updating only the edited field preserves both changes in all six histories. A shared version check can instead require someone to reconsider an unrelated edit. Now suppose at most one option may be enabled. Field-wise combination gives the forbidden (1, 1) in all six. Even the version check permits that state in the **two serial orders**. To preserve exclusion, the decision about the combined state must hold when the change takes effect. An alternative is an explicit choice of one mode. That would be inappropriate for genuinely independent switches.

This race requires two writers. Loss of the startup instruction in §1 needs only one.

## 4. Absence, damage and collisions

Consider a reader that writes defaults for a missing record, reports unreadable text, substitutes defaults for an unusable section and converts individual values to the types it expects. These rules allow several different outcomes.

- A missing record can yield a fresh default. A record with broken syntax can fail before any default is applied. An empty list presented after a failed history read is compatible with prior work still existing.
- A window section of the wrong kind can yield default dimensions. A valid section with a width spelled in letters can instead fail during numeric conversion. A converted negative width can still be unsuitable for display.
- Under a rule treating every nonempty string as true, the text “false” turns the option on. A genuine Boolean false turns it off. A visible closed drawer could result in either case if startup never applies the saved value.

A subtler loss arises from **normalization**, turning several spellings into one identifier. Imagine that short name x becomes scenario.atomic.x while an already qualified name stays unchanged. Two saved drafts use those names for July and August respectively. A reader that assigns in sequence and keeps the last value restores only August. Reversing the input order leaves July. A third record with August alone produces the same view as the first.

The original can survive that read. A later complete save of only the recovered fields can erase the second spelling and its value. A fallback that consults an older collection only when the new one is absent can similarly ignore earlier entries when the new collection is present but empty. To distinguish these histories a reader would need the earlier material and the rule in force. Even that material might leave the intended winner open.

## 5. Competing defaults and a missing profile

First assume a workspace recommends style A, a personal default recommends B, both are eligible and no stronger constraint or explicit selection applies. Giving the workspace priority yields A. Applying personal choices after workspace defaults with replacement yields B. If both supplied A, either rule would produce A. That common example cannot decide precedence. A forced constraint, an explicit choice and a remembered last use are additional cases. Their priority needs its own justification.

Now suppose the person selected A and the next session cannot supply it. Two approaches can be reasonable under different promises.

| Situation | Temporary substitution with notice | Leave the effective choice open |
| --- | --- | --- |
| Informal table concerned only with values and units | A permitted substitute can preserve the requested meaning and let the task continue | Waiting allows the reader to decide whether appearance also matters |
| Two outputs require one exact profile and suppression marks | Equal values alone cannot establish compliance | Preserves the unresolved requirement pending a valid choice |
| Unattended operation | Needs applicable authority covering this substitute and use | Delay may be necessary if no such authority exists |

The cost of waiting and the consequence of a wrong substitution differ across these cases. A warning can explain a permitted fallback. It cannot grant permission. A profile still present but supporting only one of two required formats presents a third problem. Offering two profiles also differs from allowing independent choices for two outputs. Only the latter allows arbitrary combinations if no cross-output constraint applies.

To explain a resulting output, separate the requested choice, eligible alternatives, effective choice, reason for any change, applicable version and observed output. A profile name alone cannot establish identical rendering. Restoring eligibility tomorrow has no effect on yesterday's delivered document.

## 6. A narrow reset and the accepted request

Suppose the intended reset concerns presentation preferences alone. Determine which choices are affected, which unsent drafts must survive, which records establish prior acceptance and whether another writer can change the same material. Clearing the entire record is safe for that purpose only if everything lost is within the permitted reset or independently preserved as required. A complete copy for diagnosis can also expose information beyond the permitted audience. Retain only what the recovery and applicable permissions justify.

If damaged input cannot be separated from the only copy of a draft, a new view with defaults can restore readability while the fate of the draft remains open. Calling the reset complete would overstate what was recovered. If a valid retained draft survives, confirm that it still means the same thing before using it again.

For example, the relative name Review may resolve inside both the old and new workspaces. If the person meant “Review within whichever workspace is active”, the changed destination can be correct. If the instruction meant “the directory I inspected”, the same text can now direct work elsewhere. An old absolute destination can instead be correctly refused in the new workspace. A newly computed default can happen to look exactly like a deliberate new choice.

Finally, a form may save its values before submission. A reset of presentation, a new draft and a past request therefore have distinct answers. Recover the actual accepted inputs and delivery evidence from the party responsible for the earlier operation. If that evidence has gone, a restored form can still help prepare a fresh request while the earlier effect remains unresolved.

## Related reading

[Identify the effective request](02-Effective-request-and-visible-summary.md) · [Interpret delayed feedback](../02-Feedback-and-error-recovery/01-Delayed-feedback-and-local-history.md) · [Compare the scope of accepted work](../../03-Engine/01-Authority-and-work-lifetime/02-Scope-of-an-accepted-request.md)
