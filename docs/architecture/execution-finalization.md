# Output acceptance and execution completion

A named output becomes available only after its actual type, source context and semantic predicates pass. Composite output guards preserve additional result promises before downstream consumption. Required checks and effect obligations determine enclosing completion; a useful output does not prove that its whole scenario completed.

Terminal outcomes preserve failed, cancelled, partial and unknown work. An unconfirmed external mutation stays unknown until evidence reconciles it. Cancellation stops future admission and requests cooperative interruption; it does not undo confirmed writes.

`RunResult.close()` releases result ownership. A result that remains open counts against the service retention budget. Journal facts distinguish output acceptance, command completion, effect confirmation and run completion.

Final plan seals include output guards, logical acceptance, required checks and
effect/completion obligations. Recipes preserve authored restrictions when they
select a graph variant. Typed diagnostic occurrences retain their scope and
causes through finalization; an output or effect failure cannot be reduced to
an unrelated string code. Binding and intent identities connect those facts to
the actual selected execution.

Canonical admission precedes physical work. A run retains finite control-fact
capacity until its terminal publication, and each dynamic instance reserves
its own admission publication before exposing its graph slice. Every logical
command reserves the minimum known output rows, service facts and direct
dependency edges before a handler starts, a shared producer gains a consumer,
or a completed result is reused. These reservations share the canonical
owner's capacity across runs. The actual acceptance transaction upgrades the
lease to the full output envelope and pending projection charge; terminal or
aborted work releases unused headroom.

Under ordinary capacity pressure, a bounded exact existing-effect selection
can retain access to settlement capacity. Every effect invocation then checks
the retained kind, resource and intent again before proceeding. Such a reduced
lease allows an existing obligation to settle while preventing a new claim.
Failure to publish a new accepted value afterwards preserves the independently
durable effect outcome. Required facts remain subject to finite owner limits.

`core.execution.acceptance` prepares a private candidate with exact input-use
provenance. A bounded worker validates every selected port, seals its value and
stages portable payload objects under a preparation lease. The immutable member
records retain the actual producer policy, method and target identities, direct
input-use bindings, source qualifications and certificate evidence.

One command publishes one ordered atomic acceptance group. A single ledger
transaction records every member, required root, direct dependency and compact
`acceptance.committed` event. Failure before that transaction publishes no member
prefix. A previous independently committed command remains historical evidence
when a later group fails. Explicit partial completion commits exactly the ports
admitted by its declared outcome contract. Failed or cancelled diagnostic ports
use an `output.reported` group and establish no successful data authority.

The coordinator reserves acceptance under its state lock and exposes the
`committing` state while storage completes outside that lock. Cancellation before
reservation prevents acceptance; cancellation afterwards stops remaining work
and preserves the committed group. An interrupted commit reply is resolved by
the same commit identifier and exact member/context digest. An unresolved result
remains unknown. Runtime accepted-use publication and optional observation follow
the verified commitment.

Structural scope groups refer to existing accepted uses. Their binding trees
retain mapping keys, sequence order and selected output fields without copying
child payloads or granting child producer authority again. Rich proof objects
and growing graph metadata are resolved explicitly from immutable references;
the event envelope stays bounded.

The coordinator reserves terminal publication before writing its final fact.
Cancellation can be acknowledged while the run still accepts a transition;
after terminal publication is reserved, cancellation returns false. Mandatory
journal I/O, provider calls, user guards and optional observers execute outside
the coordinator's state lock. Effect resource finalizers run before receipt
settlement, preserving the actual confirmed, rejected or unknown outcome.

Result objects hold detached outcome metadata and one release capability. Their
public views expose no mutable service, run or task object; narrow callbacks
connect them to compacted runtime state. Structural expansion adds newly
retained values to the enclosing owner incrementally; earlier successful member
outputs and explicitly reported member outcomes survive child cleanup until the
enclosing result releases them.

`RunResult.accepted_uses` maps public output names to their exact
`AcceptedUseRef` values. `accepted_use(name)` selects an unambiguous single use;
these metadata references survive `close()`. Historical verification requires an
exact reference and, for a selected component, its value identity. Equal content
alone never establishes a historical producing occurrence. A retained HTTP
representation carries its acquisition reference as
`RetainedRepresentation.evidence_use` when it must support conditional requests
after a runtime restart.

A successful historical authority check becomes an exact direct dependency of
every accepted output produced from that physical generation. Consumers that
already joined the generation inherit the same proof references. Consulting
the ledger closes that generation to later joins and excludes it from completed
work caching, including when the lookup denies authority. This keeps retirement
or a previously absent commitment from becoming a stale cached answer. Selected
immutable runtime input proofs retain ordinary physical sharing.
