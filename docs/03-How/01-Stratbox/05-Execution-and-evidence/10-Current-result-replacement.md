# Which accepted result should I use now?

**A confirmed change records a relationship. A fresh check can still find two competing replacements.** If the reply was lost, start with [the original change](#3-did-the-observation-commit). To inspect an existing result without changing anything, go to [the currentness check](#4-what-replaces-this-particular-result).

This guide covers the local Python SDK in Stratbox 26.1229.1437 at `9340d34e`. It assumes an authorised open `StrategyBox` called `box` on the original evidence store. The calls illustrate the inspected contracts. The numbers are invented. The route concerns accepted scientific datasets. For a published product, [read its edition separately](../06-Edition-and-delivery/01-Current-product-editions.md#5-is-that-edition-usable-now).

## Contents

1. Identify the old and proposed results.
2. Check the proposal without recording it.
3. Record the change or recover its confirmation.
4. Find the current result for the chosen use.
5. Check the original decision and its dependants.

## 1. Do I have the right two references?

For a successful call with a single accepted dataset on the named port, take `old = old_result.accepted_use("dataset")`. Obtain `new` from the proposed result the same way. If the session has ended, [locate the original accepted use](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#1-find-the-original-result). Keep all three parts of each reference together, the stream, accepted value ID and value identity. Two accepted calculations can both give 100 and have equal value identities.

Check `box.evidence.accepted(old)` and the corresponding record for `new`. Use the source and issue bound to the results. A retained file alone cannot supply either reference. A proposal requires different occurrences in the same store. Acceptance order is immaterial. A stale result accepted later can have a valid replacement that was accepted earlier.

| Check | Reason to stop |
| --- | --- |
| Scientific scope | Different source, issue, type of dataset, period, metric, quantity, unit, scale, frequency, basis, subject, dimensions, perimeter, definition, methodology or reference. Missing required coordinates also matter. |
| Rows | An empty dataset, more than 100,000 rows, conflicting aliases or duplicate positions. Row order can change. An extra coordinate can change the comparison even if every value agrees. |
| Work and selection | A different producing action, output port, target, selection or incompatible processing or request controls. |
| Evidence | Missing retained content or qualification proof for either occurrence, an already replaced candidate or a candidate dependent on the very result it would replace. |

A changed value at the same position is possible. An identical value with a new method still needs examination. The store checks trusted evidence of validity or the required scientific derivation and applicability claims. A successful command, a copied claim or a scientific label alone cannot establish this.

## 2. Can I prepare the change?

Only for a supported replacement with the required authority, prepare the observation.

```python
change = box.evidence.result_supersession(old, new)
```

This read leaves the relationship unrecorded. Check `change.previous_evidence == old`, `change.evidence == change.replacement == new` and the exact `change.scope`. Keep the complete observation, including its time and `change_id`, for the authorised request.

By default the observation uses the later of the two acceptance times. An explicit `observed_at` must carry a time zone and cannot precede either acceptance. Changing just that time can leave the same change ID on a different observation. Keep the original unchanged through recovery.

The default `max_scan` is 10,000 and `max_bytes` is 4 MiB. The permitted maxima are 100,000 and 1 GiB. Reading rows from both results, restoring payloads and following evidence all consume allowances. A table of 15,000 distinct rows already exceeds the default scan allowance at the row check alone. A larger allowance can permit inspection but cannot turn incompatible questions into a valid proposal. On refusal, examine the diagnostic and the two records. Stop if authority, scope or proof remains uncertain.

## 3. Did the observation commit?

The following call **can change the store**. Use it only to submit an authorised observation or reconcile that same request after an uncertain reply.

```python
with box.invoke("command.lifecycle.observe_change",
                inputs={"change": change}) as reply:
    if reply.outcome == "succeeded":
        record = reply.output("change")
        receipt = reply.output("receipt")
        print(record.change == change, record.sequence,
              receipt.status, receipt.effect_id)
    else:
        print(reply.outcome, reply.diagnostic_codes, reply.effect_ids)
```

Check for an exact match and a `confirmed` receipt. Keep the effect ID. A candidate can lose qualification between preparation and submission. A fresh submission checks again. A refusal with no confirmed observation leaves no basis here for announcing a replacement.

For a lost reply, first look for the exact change in the original store. This inspection is read-only.

```python
from dataclasses import replace
from stratbox.shared.data.lifecycle import ChangeQuery

query = ChangeQuery(change.subject_key, cut=box.evidence.knowledge_cut(),
                    max_bytes=4 * 1024**2)
for _ in range(20):
    page = box.evidence.changes(query)
    for row in page.records:
        if row.change.change_id == change.change_id:
            print(row.sequence, row.change == change)
    if page.complete:
        break
    query = replace(query, cursor=page.cursor)
else:
    print("Inspection incomplete")
```

The example stops after twenty pages. A match proves that exact observation was recorded by this cut. A different body at the same ID is a conflict. An incomplete read or absence at a cut cannot establish that an attempt in progress will never commit. If still authorised, use the identical request above for reconciliation. The local route can recognise the original effect and recover its confirmation. Keep an unresolved outcome open if confirmation is still missing. A new time, different store or edited candidate changes the evidence for recovery.

## 4. What replaces this particular result?

For a read without a proposal, use the exact source scope from the accepted evidence. For an existing change use its verified `change.scope`. Here `source_id` is the exact source identifier, and `old` is the selected occurrence.

```python
from datetime import datetime, timezone
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.qualifications import ScopeRef

scope = ScopeRef("source", source_id)
cut = box.evidence.knowledge_cut()
request = CurrentnessRequest(old, scope, cut, datetime.now(timezone.utc),
                             policy="latest")
answer = box.evidence.currentness(request)
print(answer.status, answer.complete, answer.successor,
      answer.reasons, answer.scanned, answer.bytes_used)
```

Use a full assessment. A qualification-only check cannot supply the replacement. Only a complete `latest` answer of `superseded` can carry the exact successor. Keep the original reference with the answer. Read the indicated occurrence separately if you need its contents. A change inquiry for one key can miss competition through another key.

| Answer | Next decision |
| --- | --- |
| `current` | Check the selected occurrence against the intended task. It may still need a separate [reuse assessment](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#3-does-this-output-meet-the-new-request). |
| `superseded` | Use the returned reference for the next assessment. A chain from A through B to C can return C directly. |
| `stale` | Reassess the inputs. A dependent calculation can have this status with no replacement of its own. |
| `disputed` or `invalidated` | Inspect the competing changes or adverse qualification. Withhold a unique replacement. |
| `unknown` or incomplete | Inspect the reason. A stale cut, unproved scope or time, missing index, retired authority or an exhausted allowance requires a different remedy in each case. |

For `canonical_tail_advanced`, take a new cut and evaluation time and repeat the whole latest inquiry. A cut from another stream or an obsolete generation or retention boundary can be rejected outright. Preserve earlier answers with their own cut. A missing incoming index prevents a complete competition check. Never fill in a reference from the last row displayed.

Suppose B and C both replaced A. If both qualify, a full check can report a dispute even at B. If C is known stale while B qualifies, A can point to B. C still needs its own path to B. If C remains unresolved, do not assume B wins. Two observations of the same A to B relationship still describe one candidate.

## 5. What happened to the earlier calculation?

For historical use, make a separate request with `policy="pinned"` at a valid cut. A complete `historical` answer refers to the selected occurrence. It carries no successor. This check alone cannot establish what an earlier analyst knew. A retired occurrence can have a provable replacement while its pinned use is unavailable. An adverse qualification can also prevent reliance.

For the recorded change use the same open store and a valid cut that includes its sequence. The following example permits one affected occurrence per page so that the distinction is visible.

```python
from dataclasses import replace
from stratbox.shared.data.lifecycle import ImpactRequest

walk = ImpactRequest(change.change_id, box.evidence.knowledge_cut(),
                     max_nodes=1, max_edges=100)
for _ in range(20):
    part = box.evidence.impact(walk)
    for member in part.affected:
        print(member.depth, member.category, member.accepted_use)
    if part.complete:
        break
    if not part.cursor or part.cursor == walk.cursor:
        print("Incomplete", part.reason)
        break
    walk = replace(walk, cursor=part.cursor)
else:
    print("Inspection incomplete")
```

Suppose the store has a live result A as the only input to one dependent calculation. The first page can give A as affected at depth zero and the second the dependent as potentially affected at depth one. The recorded replacement is B. That fact alone does not make B a dependent. Inspect each dependent separately before relying on it.

A read error leaves the inquiry incomplete. Keep the cut and parameters fixed while paging. Depth, frontier, visited or continuation limits can end a partial walk without a cursor. For insufficient capacity start a separate inquiry with an authorised allowance. A complete walk covers the recorded live dependencies visible at that cut. It cannot certify every external copy or show that a corrected report reached its readers.
