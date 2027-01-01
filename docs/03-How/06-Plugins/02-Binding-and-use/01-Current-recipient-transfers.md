# Recovering an interrupted recipient transfer

**To check one uncertain write, use `reconcile_transfer`. To continue an authorized delivery, use `resume_transfer`.** The second call can send files, even from a data space opened with `DataSpace.read_only`. That setting protects the source space.

This guide covers a direct Python transfer in Stratbox `26.1229.1437` at `9340d34e` with an original operational journal and a trusted recipient implementing `stratbox.transfer.TransferDestination`. For a managed shared release use [the publication report](../../01-Stratbox/06-Edition-and-delivery/05-Current-shared-publication.md#3-locate-a-lost-reply). For a product delivery ID use [the product delivery inquiry](../../01-Stratbox/06-Edition-and-delivery/02-Current-product-delivery.md#1-what-was-recorded).

## Contents

1. Decide which operation is allowed.
2. Recover the exact plan and unit of delivery.
3. Check one write without sending a payload.
4. Understand what the recipient must establish.
5. Resume the original selection when authorized.
6. Verify the result and retain the evidence.

## 1. Which operation is allowed?

Suppose a table, its definitions and a correction notice are due, in that order. The sender saw a confirmation for the table and lost the reply for the definitions. The notice might still need its first send.

| Permission and task | Operation | Possible effects |
| --- | --- | --- |
| Inspect the saved terms | `space.transfer_plan` | Opens and validates the operational journal and checks the recipient interface. No payload reconstruction or recipient send. |
| Establish the recorded outcome of one position | `space.reconcile_transfer` | Can call the recipient's lookup and update or archive evidence in the journal. No payload send. |
| Finish the delivery | `space.resume_transfer` | Can look up, reconstruct, stage and send. Recheck permission for the outstanding work first. |

All three assume access to the original journal. Opening operational state can change local storage. If you have permission only to inspect a supplied report, stay with that report and ask the responsible operator for any missing evidence.

A temporary [file offer](../../01-Stratbox/06-Edition-and-delivery/03-Current-register-panel-and-file-offers.md#4-finish-reading-a-file-offer) can show that the sender finished reading bytes. A plan records intended work. Neither one proves a write at the destination.

## 2. What was supposed to arrive?

Use the original space, journal directory, attempt ID, recipient and intended target. The journal and its archive must survive separately from disposable staging and the data space. A local file with the same name or another recipient advertising the same features cannot identify the original request.

Given an authorized open `space`, the original `recipient`, `journal`, `attempt_id` and independently known `target`, inspect the saved terms.

```python
plan = space.transfer_plan(
    recipient, journal=journal, attempt_id=attempt_id, target=target
)
print(plan.mode, plan.atomic_batch, plan.level, plan.completeness)
print(len(plan.members), len(plan.names), len(plan.conditions))
for intent, names in plan.intents():
    print(intent.ordinal, len(names), intent.size, intent.level)
```

Match the ordered `plan.members` to the expected source selection. Compare the payload names, sizes and digests in `plan.payloads` and the recipient scope, target, preconditions and package identity with the original terms. A partial selection can be transferred completely. Verify what was due separately.

| Three source members | Payload names | Conditions to reconcile |
| --- | --- | --- |
| Individual files | Three file names | Ordinals 0, 1 and 2, one per payload |
| Atomic batch of files | Three file names | Only ordinal 0, covering all three |
| One ZIP | `selection.zip` | Only ordinal 0, covering the archive |

For an atomic batch the recipient checks one condition for the batch. For an individual payload it checks the named member. A ZIP receipt cannot show that the recipient extracted, published or read each item inside it.

If the plan is missing, changed or belongs to a different journal, preserve the available evidence. Stop the automated recovery of that attempt. Reconstructing a list from today's folder cannot establish the earlier terms or the fate of a previous write.

## 3. Did the definitions arrive?

For the **individual files** example verify that ordinal 1 really identifies the definitions. Use its saved occurrence. The default ordinal is 0 and would check the table instead.

```python
proof = space.reconcile_transfer(
    recipient, journal=journal, attempt_id=attempt_id,
    ordinal=1, plan=plan, target=target
)
print(proof.status, proof.effect_id, proof.finding)
if proof.status == "confirmed":
    print(proof.value["status"], proof.value["read_back"])
```

- **Confirmed.** Compare the effect ID and full intent with the chosen position. Read the actual level in the returned evidence. A previously confirmed occurrence can be returned without a fresh inquiry. Check current availability separately if needed.
- **Unknown.** The recipient can already have the bytes. A failed lookup, a negative search or conflicting details leave the question open. Keep the same attempt and avoid a repeat write.
- **Rejected.** The prior operation recorded a refusal. Check the original condition and current authority before any new effort. This says nothing about successful earlier members.
- **Unknown transfer occurrence.** This exception means the requested occurrence was unavailable in the journal. Confirm the plan, ordinal and completeness of the retained history. A lost history cannot demonstrate that the recipient received nothing.

A lookup on the definitions cannot deliver the notice. In a three-file atomic batch there is no separate inquiry on the definitions.

## 4. What evidence counts?

Check the exact requested level. The default is `accepted`. The two other labels are `delivered` and `stored`. The recipient must support the requested one. The reply must match it exactly. A different label fails this comparison even when it sounds stronger. Establish what the recipient actually promises for that level.

The recipient receives a specific `TransferIntent` and a temporary `TransferPayload`. It must enforce authorization and the final prior-state check at the change itself. A competing write can occur after the sender's preliminary check. `MutationRejected` is reserved for a proven non-write. A timeout after a possible change requires inquiry.

For direct confirmation, consume every granted stream to the end during the call. Check `HandoffEvidence` against the entire intent, including the attempt, ordinal, scope, target and package. Compare total bytes and `coverage_digest` over the ordered triples of portable name, actual SHA-256 and size. A matching total cannot detect exchanged names. For `stored`, the immediate reply also needs a matching separate lookup including the same acknowledgement ID. A later exact lookup can settle an earlier lost reply. The recipient is responsible for actually checking stored bytes.

## 5. What can resumption send?

Use `space.resume_transfer(recipient, journal=journal, plan=plan)` only when continuation is permitted and the original history is intact. It starts at the beginning of the plan. Earlier confirmations can be reused.

| History when resumption starts | Consequence for the three individual files |
| --- | --- |
| Table confirmed, definitions still unknown after lookup | Stops at the definitions. The notice waits. |
| Table confirmed, lookup confirms the definitions, no claim yet for the notice | Can reopen the original selection and send the notice. |
| Table and definitions confirmed, notice rejected | Can attempt the notice again under its saved condition. An unchanged refusal can recur. |
| All three confirmed | Can return the existing confirmations without staging files. |

Restaging uses the original source keys, run snapshot or pinned query. It must reproduce the selection and package identities. A fourth file added to the folder later is outside the plan. If the required sources have disappeared, a receipt inquiry can still succeed while continuation requiring reconstruction fails. A new offer can have a different offer ID. A **new attempt ID** can cause another delivery of the same bytes.

## 6. What remains outstanding?

On the returned handoff result, compare `attempt_id`, `status`, `confirmed`, `remaining`, `confirmed_level`, `effect_ids` and `finding` against the saved plan. A result can say `unknown` with the table in `confirmed` and the definitions and notice in `remaining`. The two remaining names have different histories. The level applies to the confirmed prefix. The list of visited effect IDs can include the unsettled one.

Preserve the journal, archived receipts, plan and earlier observations through the required review period. Optional observer messages can arrive late, repeat or disappear. They cannot substitute for those records. If the task requires a coherent published edition, current access or evidence that a person reviewed it, obtain that evidence separately.
