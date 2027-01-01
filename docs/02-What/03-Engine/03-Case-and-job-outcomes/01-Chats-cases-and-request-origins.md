# Chats, cases and request origins

An analyst can leave a watch running, compare two editions in the same chat and open another chat for an unrelated forecast. The next update must still identify the request it answers. The selected window, last message and chat title are all inadequate evidence.

**Target definition CO-1.** Proposed terms for application work under [EA-03](../01-Execution-profiles/01-Application-work-and-host-authority.md). Every application task has an identifiable chat from admission. A dedicated monitoring chat and a chat mixing monitoring with ordinary work are equally valid. An assistant is optional.

## Contents

1. Identify the conversation and the case.
2. Locate the start of application work.
3. Preserve the subject through composition and links.
4. Distinguish replies after a switch.

## 1. Conversations and purposes

**CO-01 · Working context.** Within an authorized workspace the user can create, identify and return to a chat with an audience, entries, actions and results. The chat can consist entirely of direct tool use. The user can keep an ongoing subject together, dedicate a chat to one purpose or pursue distinct purposes in parallel. Work in a different chat can continue under its own limits.

**CO-02 · Case and request.** A case groups work for a purpose, such as explaining a change in a quarterly figure. A request asks for a particular action within a purpose. A chat may contain several cases. The user can distinguish the case being inspected from the origin and purpose of the next request. Each accepted request has one recorded origin even if the case is discussed elsewhere.

## 2. First entry

**CO-03 · Work boundary.** Require the application origin as soon as the authority takes responsibility for new work. Apply the same rule to a visible control, a file entry, an incoming request, a connected notebook, a service or an unattended occurrence. A direct [independent calculation](../../01-Stratbox/03-Operation-contracts/01-Analytical-requests-and-result-scope.md) remains outside that boundary.

| User action | Origin requirement |
| --- | --- |
| Sign in, inspect an existing authorized answer, filter the current view or edit an unsent local draft | No new work origin required. Existing rights still apply. |
| Ask for a preview that obtains a source, computes a new answer or changes shared work | Identify the application chat at admission even for a transient result. |
| Open a file to submit work from outside the application | Resolve an authorized existing chat or establish a new one before acceptance. |
| Order a watch with no change observed yet | Retain its origin before the first check. Account for each later occurrence. |

**CO-04 · Creation uncertainty.** A user can choose an existing context or create one with the intended audience. Establishing a chat alone cannot accept the calculation. When creation may already have succeeded, resolve the intended conversation before taking the dependent request. Keep an unresolved submission distinguishable from a new draft.

## 3. Work within work

**CO-05 · Internal steps.** Work serving only an accepted parent retains its connection to that request and its origin. Separately ordered work has a distinct request, even if it shares a read or output. A single physical operation serving several requests must preserve the separate permitted uses of each under [the conditions for sharing work](../../01-Stratbox/04-Data-identity-and-reuse/14-Sharing-and-reusing-analytical-work.md).

**CO-06 · Continuation and links.** A link, copied procedure, saved view or permitted partial summary can help a participant resume a subject. Identify the source, scope and omissions. A new chat inherits no prior mandate, selected files, unsent draft, recipient list, assistant activation or confirmation. Establish any new entitlement under [AX-05](../02-Participant-authority/03-Access-to-results-and-shared-evidence.md).

## 4. Competing actions

**CO-07 · Concurrent edits.** A title change preserves the origin. Two conflicting changes based on the same earlier title cannot both receive an unqualified final confirmation. Expose the conflict or an explicitly agreed resolution to the eligible authors. A title change alone is insufficient reason to reject an unrelated calculation. Changes to audience or a reviewed term can affect it.

**CO-08 · Attributable updates.** A participant can identify the accepted subject of progress, a question, a result or a stop request despite a view change or a concurrent task. If the evidence cannot identify the subject, expose the ambiguity and withhold the dependent act. Keep references to earlier attempts when new ones start.

For example, two checks in the same chat both report “complete” while another chat is open. One found a correction. Unless the correction is attributable to a particular check, even a complete list of messages leaves the analyst unable to say which check found it. A later [move of a watch](02-Watch-transfer-and-chat-closure.md) adds a separate audience question.

For a Windows example, [follow the amounts, calculation and chart in the same conversation](../../04-Desktop/03-Result-and-draft-visibility/17-Analytical-answers-in-a-chat.md).
