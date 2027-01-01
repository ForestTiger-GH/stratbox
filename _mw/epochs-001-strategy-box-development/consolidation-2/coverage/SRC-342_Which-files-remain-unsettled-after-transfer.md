# Which files remain unsettled after a transfer?

Work 05 and 06 under DEC-392 at 8254cbe6. For a direct library user with a durable attempt and an authorized recipient contract, use sources/SRC-049, SRC-341 and the entire T401 and T402. Distinguish source selection, payload, admission, receipt, current visibility and later use. The restart tests describe controlled expectations. No transfer or external observation performed.

## 1. Which scope is read-only?

P1694.45, P1678.13–65,327–331 and P1745.1–55. TransferReader uses the catalog reader and inherits TransferAccess. That class includes offers, access to the plan, reconciliation, resumption and cleanup. Read-only applies to the source space. P1748.19–46 protects a separate journal and temporary area from overlap. P1754.146–208 and P460.49–116 open operational state with an archive and SQLite metadata. Opening it can do local work even to load an attempt. Do not promise zero changes to its directory.

P1749.207–279,385–476 and P1740.55–117,210–276,300 onward. Resolve names and member keys, scope and exact run or query, produce ordered portable entries, freeze proof root, names, completeness, count and bytes. A partial selection remains partial after complete delivery. The host can consume a bounded temporary offer, including some borrowed results. P1741.74–111 excludes the leased selection mode from a durable plan. A completed read of every chunk is a check on staged bytes. Keep it separate from a positive receipt. The default lifetime is 3,600 seconds including preparation, positive through 86,400. Account for ZIP framing and unexpected staged members in the temporary space budget.

## 2. What is the unit?

P1741.36–121, P1754.18–115 and P1870.14–89. Bind exact space, journal, attempt, recipient scope, target, level and whether the recipient commits an atomic batch. Validate the destination protocol, supported levels and actual operations. A plan persists before sending. Save its attempt ID and journal. Changing the recipient, target or requested level cannot issue a fresh grant at the same occurrence. Ordinal, space and attempt identify the effect. Compare the entire intent, including the resource, plan and coverage. Up to 128 characters from ASCII letters, digits, dot, underscore and hyphen for the persisted attempt. Maximum manifest 32 MiB. Source and payload coverage separately require 1–10,000 names and at most 16 GiB, subject to tighter caller and material limits.

For three ordered members a,b,c supplied individually, there are three conditions, effects and single-payload coverages. In atomic files mode one condition for the batch, member None, covers three ordered triples of portable name, digest and byte count. A ZIP carries one payload selection.zip and one condition either for that name or for the atomic batch. Conditions are obtained before the saved plan. A matching last byte count alone cannot identify any of these obligations.

## 3. What can settle a write?

P1741.124–284 and P1870.92–170. Require an active exact grant and recheck the prior token immediately before the recipient call. Authorization and final atomic comparison remain the recipient's responsibility. The synchronous payload grants one pass per name and ends with the callback. Require full consumption, exact evidence type, intent and recipient scope. Compare status exactly to the requested accepted, delivered or stored, full coverage, size, acknowledgement and evidence fields. For stored the immediate path also checks the separate lookup document against the returned evidence including acknowledgement identity. A lost direct result can later be settled by a qualifying lookup alone. The procedure depends on the recipient actually verifying its stored bytes.

P454.39,118–134,172–233, P455.71–145, P456.8–53, P460.538–600,628–658. Begin the durable unknown claim before the effect. A direct proven non-write via MutationRejected can produce rejection. Other uncertain calls can leave unknown. A failed or negative lookup cannot prove rejection. Compare the exact transfer on both paths despite the generic list of positive outcomes. Confirmed rows resist conflicting updates. Archive terminal bodies while retaining their identity. P1753.7–50 reports optional bounded notifications. Absence, delay, failure or detachment of the observer cannot undo settlement. A repeated report can concern the same effect.

## 4. Which command could send again?

P1741.237–338 with P1754.117–143. Walk the plan in order. A confirmed prefix can coexist with rejection or uncertainty. Remaining begins with the first unsettled payload, including one the recipient might already have. The level on a partial result describes only the confirmed prefix. Effect IDs on the result include a visited unsettled occurrence. A saved confirmation can be reused without a new lookup. Reconciliation of one ordinal may consult the recipient for an unknown claim and update the journal. A missing occurrence raises. No staging or recipient send on that route.

Resumption first walks earlier occurrences. An unresolved lookup stops that walk. A missing occurrence or a rejection can lead to reopening the original run snapshot, query or exact keys, verifying the selection, restaging the package, checking its digest and invoking the ordinary send path. Already confirmed effects are reused, unknown ones require reconciliation. A different offer ID is possible. A plan is insufficient if durable source members have disappeared and more writes are needed. Recheck authority before this operation even on a TransferReader. Preserve the journal and its archive. A new attempt ID can duplicate a delivery.

P1726.427–521 and P1750.108–227 use delivered for a specialized shared publication route with further checks of actual files and the release. Preserve Stratbox How 06/05 and SRC-310. A prior confirmed transfer cannot establish that the current set is visible or a reader saw it.

## 5. Counterchecks from the other side

| Test positions | Discriminating observation |
| --- | --- |
| T401.11–95 | Wrong journal, changed token, timeout, foreign lookup and recovery. With one of three confirmed and the second uncertain, settle ordinal 1 before another write. The replacement offer has a different identity. |
| 98–139 | Same ZIP name can cover another set. Another attempt can write again. A receipt without consumption and a free-form positive reply are insufficient. |
| 140–186 | Race at member three preserves two confirmations. One batch instead carries a single prior condition and all three payloads. |
| 187–215 | Inadequate level rejected before journal creation. Wrong level, size, digest or inconsistent lookup identifier withhold storage confirmation. An exact recovered answer can resolve the earlier uncertainty. |
| 217–252 | Temporary and journal paths cannot overlap. Changed target or modified plan blocks the unbound recovery before recipient inquiry. |
| 255–285 | A delayed observer can read committed status outside the writer gate. Callback failure does not invalidate the receipt. |
| 287–319 | Invalid ZIP size, framing overhead and an extra staged file are separate failure cases. |
| T402.18–107 | Three interruption cases. The synthetic recipient records the body and identity before losing the response. A later fourth file is excluded. On one file and ZIP, no restaging. With three files, first lookup at ordinal 1 and a new send only at 2. Repeating the settled plan expects no more writes. The interruption before the recipient recorded its identity is outside that witness. |

T401 contains twelve named tests and T402 one parameterized test. A case definition cannot certify an arbitrary provider's actual persistence, atomicity or return after a crash. Recheck on changes to visibility, plan reconstruction, admission, evidence level, recipient behavior or storage lifetime.
