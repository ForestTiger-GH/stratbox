# Where can the run remain when a warning disappears?

## Work 05 · A history inquiry

SYN-144 §1 and DEC-136 at 8c506a0f1cf33ed0b9464d5230c47db19719ff66. Reopen Desktop How 04/01 §5 at e5d17889cce51d8cd5e90b47c2090b302598ef69 for an authorized reader returning to the same local environment. DEC-123,125 distinguish the shutdown hint, step event and analytical file. A skipped row is already possible in the guide. It leaves a practical gap. Can a file still show up, can an allowed history export find its run and when could the next save remove the evidence of a decoding problem?

Follow the five lists into reconstruction, the argument list of the reconciliation call and the next writer. In reverse start at the drawer, event and file identities, execution client and the bounded history projection. Include the missing ID, a colliding ID and another valid case to distinguish failure of a row from failure of a list. No migration promise. Assume a successful startup, comparable timestamps, permitted local inspection, no competing writes and a unique stable case ID unless varied. No file damage, authorization, cause, action in the GUI or installed behavior is asserted about a real reader.

## Work 06 · From the saved warning to the next save

Use V 152986be30a2e0afdf4ad2732f2b3705bcb81e36 and the same src/stratbox_windows package as W 4348d8f3, tree 61dd6881f43856ed5645aa0489ee505fa82afffc. Recompare the 18 inputs by blob and text. A = application, Q = presentation/qt_desktop, M = Q/shell/main_window.py, H = A/history/persistence.py 8afd212a93a8172b64503119d8e471746d8c2f65. The passages below give the supporting cuts. Use synthesis/EVD-002 for the separate core evidence, 007 and 008 for incumbent UI and event observations, 034 and 036 for the session and step. No tests or GUI execution.

### Which row qualifies?

runtime/bootstrap.py 114–151 supplies the five stores to H 41–54, then only cases, artifacts, workspace and client to H 71–120. H 122–131 and 145–193 convert a failed list read or wrong outer type to an empty list. A bad row in a valid list can be skipped without stopping the following row. A/cases/models.py 55–71,138–184 and A/execution/models.py 32–58,61–84,100–110 supply separate decoders. Use the same warning C with an interrupted step and an otherwise well-formed view of analytical run R.

| Saved execution in C | Local consequence | Possible inquiry about R during this pass |
| --- | --- | --- |
| Valid view, phase interrupted | C qualifies even though its status is warning | With client and workspace the exact reference is tried. A matching finished answer can replace the view. |
| Valid view, phase finished | C survives | No check for this warning. The interrupted step alone does not qualify it. |
| Absent, null or a list | C survives without a view | No check. A running case instead qualifies but cannot supply R and becomes a warning. |
| Object with missing or different schema | Construction raises and C is skipped | No C to examine, even for an otherwise eligible case. |
| Correct schema, missing required nested run ID or missing artifacts list | Construction also fails | A matching schema alone establishes little. |

A/cases/store.py 10–26 replaces by decoded ID and sorts the surviving values by creation time. A missing case ID can be generated during decoding. It does not repair other records. For duplicate nonempty IDs the last **decodable** row wins even if recorded earlier. Take two warnings with the same ID and runs R and S, in that order. Change just the last schema from supported to unsupported. The store can change from S to R. This input challenge does not attribute repeated IDs to the normal emitter.

### Which independent route remains?

A/artifacts/models.py 25–78,84–118 and A/artifacts/store.py 19–40. An artifact with a full delivery contains a separate nested ExecutionRef. It needs no surviving case view. A non-object delivery can leave a plain path, and a malformed object can cause that row to be skipped. A/events/models.py 28–45,59–114, A/assignments/models.py 22–35,74–106 and A/logs/models.py 23–33,63–91 carry local associations. None supplies the projection to H. An event's artifact IDs can lead to another record. An assignment, operation label, log path or case ID cannot substitute for the five-field reference.

A/scenarios/runner.py 60–76,180–232 and H 85–120. Reconciliation can add a missing file record to a case with a matching finished result. No corresponding iteration starts at a file to supply a case. With C skipped, keep its event and the file with the same case ID. Q/shell/right_drawer.py 21–26,68–70,100–120 and Q/panels/artifacts_panel.py 13–17,38–69 can still show the file in the all-artifacts view. M 128–141 returns early on a missing case. A different case filter can persist. The file opening at M 222–240 selects by path. Multiple records may match. adapters/stratbox/execution.py 57–69,233–255,284–310,338–386 checks the reference against its own result, path and contents on the analytical route. It does not repopulate the case store. A new client's cases mapping starts empty.

A/scenarios/history_export.py 12–52 c28c1d045b810199af66c7a03418084ba062cd2d intersects stored cases and the supplied permitted set, pages those cases, then selects events and deliveries by that page. Allow only C with offset zero. With C absent the count, event and file lists are all empty or zero regardless of the limit. With C present without a view the same event and delivery can appear while the execution field is null. The exported artifact omits its execution reference. With a duplicate ID the case can name S while the artifact actually refers to R. Independent records must agree before the reader attributes this file to a run.

### Which evidence may disappear?

M 19–30,42–73,75–105 and 298–313 distinguish refresh from a history save. M 258–270,281–306 and 336–352 include paths to a save from a background change, a recognized assignment selection or an ordinary close after the busy guard. H 56–69 and 133–143 serializes the stores into five individual replacements, starting with cases. No reread of omitted rows. With C skipped, the old object can still be in the original file just after decoding. After even the first successful replacement it can be absent while the earlier event, artifact, log and assignment files still exist. A changed artifact role, a separate local ID or loss of the analytical evidence needs its own inquiry.

Transfer to 15 for preserving an authorized copy before an action, separating the three saved shapes, matching both histories, interpreting the missing export and stopping before a new request. Keep the existing authority and managed-entry limits. Return here for changed input, identity, decoder, stored links, selection, client, save order or a contrary example.
