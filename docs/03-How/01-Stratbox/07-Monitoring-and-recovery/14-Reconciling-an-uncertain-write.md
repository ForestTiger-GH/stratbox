# Reconciling an uncertain write

**Before repeating a save, check what the first writer could still do.** A destination that is empty now may have held a completed delivery or may still receive it.

**Target Stratbox procedure.** For local and connected analytical changes, including retention, replacement, coordinated release, transfer and notification across a change of provider.

## Contents

1. Identify the exact change.
2. Check the destination and unit of commitment.
3. Recover the attempt history.
4. Decide whether repetition is safe.
5. Separate repair and additional delivery.

## 1. Which representation should survive?

**A1 · Name the effect.** Under [OF-01](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#1-which-value-will-be-saved) distinguish calculation, saving an original, retaining a derived table, adding an edition, replacement, transfer, notice and deletion. Mark each required, permitted under specified conditions or forbidden. A destination can entail a disclosed save. A request returning fewer fields leaves the required save in force. Creating a copy supplies no replacement or deletion right.

For [OF-02](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#1-which-value-will-be-saved) bind each change to its source occurrence, processing stage, qualified content, representation and revision. A row at 1,250 thousand dated 10 November can support an authorised comparison at 1.25 million labelled November close. Saving the native row and returning the comparison cannot fulfil an order to save the comparison itself. Keep both references distinct.

## 2. What may change here?

**A2 · Verify the actual prior state at commitment.** Under [OF-03](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#2-what-is-allowed-to-change) match actor, object, destination, audience, time, allowed occupant and replacement terms. For create-only work require the destination to enforce absence at the actual change. A review of an empty directory yesterday cannot protect a file placed today. Stop for another decision on redirection, changed occupant or permission. Decline an unsupported protection.

For [OF-04](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#2-what-is-allowed-to-change) distinguish an individual write, a set of confirmed members, a [coordinated edition](../06-Edition-and-delivery/08-Replacing-an-economic-book-set.md) and receipt by a named party. If all members must become visible together, establish that capability before changing any. Confirmed individual writes can coexist with an incomplete set.

## 3. Did the intended act occur?

**A3 · Preserve an inquiry route.** For [OF-05](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#3-what-happened-after-the-reply-was-lost) before dispatch identify the intention, attempt, inquiry term, deciding party and evidence the caller can retain. Mark any attempt that may have left the caller. Distinguish unsent preparation, rejection, confirmed effect, established absence and unresolved outcome. A failed return cannot retract a confirmed change. The same bytes today may come from another order.

## 4. Can a second writer act?

**A4 · Check every protected consequence.** Under [OF-06](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#3-what-happened-after-the-reply-was-lost) recheck current need, permission, prior condition and remaining allowance. Include inner retries and every earlier provider. For each consequence establish at least one protection.

1. Account for the full interval when any earlier attempt could have committed. Establish no earlier effect and no remaining ability to produce it.
2. Establish one enforceable decision across all competing attempts preventing an additional effect in either order of arrival.

A negative history through 10:02 and an effective exclusion from 10:05 leave 10:04 open. Obtain evidence covering the gap and both boundaries. A ban on new starts may leave a running writer. Apply [the provider inquiry](../../06-Plugins/03-Replacement-and-cleanup/01-Settling-an-uncertain-effect.md) separately to placement, fees and notices. A common rule allowing one placement can still permit two charges. Without sufficient protection hold the repeat.

## 5. Which remedy is authorised?

**A5 · Reconcile the original act first.** For [OF-07](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#4-what-would-another-action-add) identify whether recovery only inspects, records a finding, restores material or issues a new change. Require authority for each write and protect later authorised work. State any limit from expired evidence.

For [OF-08](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#4-what-would-another-action-add) distinguish redelivery of an existing intention from a deliberate additional delivery or correction. Record the new purpose, relation, rights and effects. A new label cannot clear an old conflict. A permitted deliberate second delivery can proceed after a confirmed first. Preserve both outcomes and any [usable calculation](../05-Execution-and-evidence/19-Withdrawing-work-and-recovering-partial-results.md) independently.

**FIXED.** A repeat requires protection for every possible duplicate consequence through the full period of interaction.

**BOUNDED_OPEN.** Use complete exclusion or a shared enforceable decision where available. Delay the former writer and change only the charging rule.
