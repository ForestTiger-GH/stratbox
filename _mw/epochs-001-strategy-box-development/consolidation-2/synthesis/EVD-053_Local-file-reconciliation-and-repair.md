# Which file operation can settle a missing answer?

Work 06 for the SDK user deciding whether to inspect an earlier write, supply missing bytes or request a new delivery. Read coverage/SRC-211 at B, keys and lines below. 64.4 identifies 26.1229.1437. The claims concern the selected local provider with the original profile, usable evidence and sufficient authority. They come from static control flow and data contracts. The cases at 18–29 are authored expectations. No program, provider or test was run.

## 1. Three different forms of staging

Start with 48.7,23 and 68.12–29,57–63. Opening a profile binds a held anchor, journal, effect ledger and local files with the configured root and any other permitted locations at 15.56–78. In the live session, 67.237–246,421 and 61.332–339 lead to the effect owner. A stopped service can answer from its cache only. At 35.99–125 binding changes matter even for a confirmed entry. Never infer absence of an external act from a missing lookup.

For the earlier 138 comparison, keep the direct, potentially truncating raw writer separate from the present staged write in 13.210–250. At 13.121–208 a root is optional for the standalone adapter. When set, relative names resolve against it. Extra allowed locations apply to absolute coordinates. Named writes have further component and reserved-name checks. These are local path and cooperation conditions. Host identity and permission are separate. At 13.263–284,318–340,594–601 a successful empty directory scan gives an empty name list. A missing path and a file used as a directory now meet the underlying scan error. Traversal instead returns no rows for an absent or ordinary file root and a row even for an empty directory. A list of files can omit directories. Treat the typed metadata, attempted operation and error together.

| Owner | Lifetime and proof | Limit |
| --- | --- | --- |
| Session values, 58.37–60,104–167 and 57.16–86 | A unique session directory, marker and held lock. Reclamation counts scanned entries including skipped ones, inspects immediate candidates and tries the lock. | A short scan can leave work. A marker is a bounded structural check inside the controlled area. Closing a registry and confirming actual removal differ. |
| File provider, 13.31–118,210–239,350–380,613–617 and 36.16–61 | A temporary file beside the target. Flush, synchronize and close. Create by link, or under the directory guard recheck the expected local revision before replacement. The guard preserves its anchor after release. | Cleanup on ordinary context exit differs from the abandoned-session scan. The best-effort branch lacks the revision check. Directory sync is skipped on Windows. The lock binds participating writers only. |
| Other staged protocol, 56.84–155 | Optional admitted operation, accounting, tentative receipt before commit and separate inspection. | This helper has its own outcome vocabulary. Follow 5 and 8 for artifact commands. |

## 2. Establish what an answer can settle

In 0–2,30,38.171–186 and 10.71–149 the command declares effects. An eligible fresh or rejected occurrence is claimed before its external action. A repeated confirmed occurrence returns the known receipt to the handler. An unknown can enter its specific reconciliation callback. The code at 35.153–199,277–297 keeps the grant for this reconciliation distinct. A typed mutation rejection can establish rejection. Other action exceptions leave uncertainty. Failure to save a response can also return uncertainty. Reopen the authoritative state before choosing the next action.

At 11.538–598 a durable begin on a compatible unknown or confirmed occurrence grants no fresh mutation. A new claim obtains its own token. A changed update to a pending claim needs the matching revision and token, compatible intent and the same basis. An actual update increments the revision. The confirmed branch checks equality apart from the token and revision and returns the original. A local token cannot fence an unrelated writer at another service.

At 33.39–115,138–169,172–233 check all supplied ID and kind aliases, binding and applicable preconditions. Wrapper inspection is bounded. An eighth unwrap without reaching the terminal branch exhausts the loop. Agreement in 138.11 means agreement after normalization. For instance, accepted and stored are both positive. Accepted and unknown conflict. The first supplied label can become the acknowledgement level. A lookup needs positive evidence subject to the special typed references. A negative lookup cannot reject the original action. Dataset snapshots have their own provider and payload comparisons. For products use the provider binding at 46.52–73 and EVD-052. There is no general test here imposing every dataset field on every product acknowledgement.

At 1.7–29,5.204–230,34.8–53 and 42.175–201 the submitted occurrence supplies a lookup key. The stored storage-write intent governs. With an admitted observation the handler can settle a pending receipt. Without sufficient evidence it can return an indeterminate assessment despite command success. A changed target leaves the earlier confirmation intact. A request to retry missing content here meets the explicit-repair error after observation. This path supplies no missing file. The result reader at 16.424–450 looks up the receipt again and can still fail the current file or archive checks.

## 3. Reconcile or recreate immutable content

In 5.65–156 the ordinary key uses storage.write, scope, location and byte identity. The location includes the destination directory and digest. A different directory changes the obligation. At 3,31.68–74 and 51.297–342 a validated 304 after the second retained-content check can reuse a previous body, still followed by commit for the requested destination. A failed validation can lead to one unconditional retry. Compare 18.43–71 and 24.126–203.

For a new write, 32.24–45,75–99,69.90–162,8.18–21,37.10–46 and 13.97–118 check the actual stream and target. The procedure admits a private copy, commits the content and reads the destination again. A greater length, short write or wrong digest cannot pass by length metadata. The provider can also recognize an identical pre-existing object.

Distinguish these branches against the same B inputs.

| Initial evidence | Next call and observed condition | Consequence |
| --- | --- | --- |
| Unknown claim | Reconcile, exact retained bytes observed in scope | Positive evidence can settle the old claim. No new retention. |
| Unknown claim | Repeat commit, exact bytes already observed | The handler can settle without another physical creation. |
| Unknown claim | Repeat commit, file missing | Only on the qualified path below can this attempt creation under the same claim. |
| Unknown claim | Repeat commit, different or unreadable content | The missing-file callback does not run on a mismatch or ordinary read error. |
| Confirmed claim | Repeat ordinary commit, no positive retained observation | The handler cannot return a usable reference. The old confirmation stands. |
| Confirmed claim | Commit independent exact material under a fresh repair ID | The key uses storage.repair, the original physical key and repair ID. The effect kind remains storage.write. Exact existing bytes can also suffice. |

At 8.39–50 only FileNotFoundError reaches the optional replay. At 5.123–141 replay requires a retained basis and a qualifying provider. The access wrapper in 50.53–54,597–607,626–642 and 55.25–68 checks the local class, immutable offer and stage_content. At 65.39–62,205–216 a reconciliation grant covers this method, the matching scope, content address, parent, occurrence and identity. The handler reads the original basis and copies the present exact input. A typed rejection in replay cannot turn the earlier unknown into a known rejection. The named stage has no equivalent grant. Compare 20.138–173 with 23.254–278.

At 5.78–92 a repair needs a nonempty string of at most 1,024 characters and a confirmed matching original intent. The handler does not require the file to be absent as a precondition. A repair ID is stable per repair, including a return after losing the answer. A later loss after that repair was confirmed needs another authorized occurrence. The earlier confirmed receipt remains. Compare 18.74–92. Use a readable independent source. A reference to the missing object cannot supply the bytes.

At 5.46–62,143–156 and 9.44–67,93–114 the first physical witness survives. Returned metadata, lineage and source uses follow the current logical input. A partial current assessment wins. Otherwise missing or incomplete original assessment can still constrain the result. A compact confirmed receipt and a new issue description alone cannot prove analytical completeness.

## 4. Change an ordinary name

In 2.13–55 and 5.158–202 delivery uses the copy intent and delivery ID, defaulting to the run ID when omitted. Retain the entire intent. At 9.62–67 this includes a compact ancestor if supplied or selected. At 8.31–36 and 32.76–97 the ancestor is separately verified. A new copy in 8.93–105 opens the primary material. With a surviving ancestor after a stage expires, 23.217–251 shows the precise alternative. Pass the retained reference **as material** in a new delivery. The earlier unknown can remain unknown. The equal create-only branch at 8.67–80 may end before a fresh copy. This does not bypass earlier ancestor qualification.

At 8.52–130 a create-only copy can accept a matching existing file. A replacement needs the expected old ByteIdentity, observed revision and conditional commit. The provider at 13.78–88 compares the actual revision under the guard. On return, target verification precedes separate recording of the replacement at 13.480–505. Thus a crash after replacement can leave exact new bytes with no transition record. At 8.132–165 and 33.152–166 current bytes can settle a create-only copy. For a replacement, a matching prior confirmed proof or an eligible provider record is needed as well. A move or deletion also checks source absence and applicable prerequisites. See 13.507–583 and 23.316–357. A later loss of the name is a new availability question.

Compare 18.113–157. In one history the old conditional action has an unknown receipt and no proof despite current equality. In another the old action is confirmed and the expected old bytes have returned. Reusing the earlier ID cannot perform a second transition. A newly authorized occurrence needs a new delivery ID and the actual expected precondition. A new ID cannot prove which earlier writer acted.

Correct 138.33 at 4.126,44–46,66 and 6.13–32. A vocabulary entry for publication_id does not make it the current release argument. Preparing the accepted edition uses transition_id and expected_token among its inputs. Publication consumes the resulting intent. Materializing the manifest uses delivery_id, policy and the byte limit. Distinguish the catalog slot from this physical mirror.

## 5. Capacity to record an answer

Use 11.58–65,102–110,139–167,252–278,600–657 and 53.15–42,87–135. The per-receipt ceiling is bound to the ledger. Unknown bodies stay hot. If the hot bodies occupy H bytes, U of them in u unknown entries, and the per-receipt ceiling is M, the effective charge is H − U + uM. The count includes hot terminal bodies. A growing count or charge above its corresponding limit can independently refuse a write. At constant limits and with admissible sizes an enrichment of an unknown keeps its charge and settlement cannot increase it. Archiving terminal bodies releases their actual hot bytes and slots. Their identities persist. The separate first logical basis has distinct size, total, decoding, chunk and disk checks. Its usage cannot be subtracted from the hot allowance to infer free disk space.

With the class defaults, three unknown entries reserve a combined effective 48 MiB regardless of their actual body lengths. A single hot terminal body of positive size excludes a fourth such claim under 64 MiB even with ample room under 10,000 entries. The tighter examples at 19.54–66 and 27.87–96 separate settlement from new work. Cache pressure, encoding, administrative admission and physical capacity remain independent.

At 11.346–438,450–523 export needs at least the database, index and manifest, with the referenced cold bodies and explicit size and count limits. The final destination appears after checks via rename. A limit failure is distinct from failure to remove temporary data. Restoring verifies dependencies and closes the namespace to new and rejected claims. Existing uncertain observations can still be resolved within their authority. See 19.137–226,243–274 and EVD-051 for the separate whole-profile boundary. A ledger checkpoint need not contain the file at the end of the name, the original journal or all later acts.

Use §§2–4 for the caller's choice of command. Send the capacity question to a separate analysis of what can be guaranteed from bounded replies. Recheck if the grant, provider, physical evidence, command definition or ownership boundary changes.
