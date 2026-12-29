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

The local backend passes the command method's raw return to Runner. Runner
checks its shape, outcome and findings, accounts for its outputs and seals a
private physical `InvocationCompletion`. From that completion,
`core.execution.acceptance` prepares a separate candidate for each logical
consumer with its exact input-use provenance. A bounded worker validates every
selected port, seals its value and stages portable payload objects under a
preparation lease. The immutable member records retain the actual producer
policy, method and target identities, direct input-use bindings, source
qualifications and certificate evidence.

The selected outputs of a validated candidate form one ordered atomic group.
The canonical SQLite owner records every member, required root, direct
dependency and compact fact in a single transaction. Failure before commit
leaves no published member prefix. A previous independently committed command
remains historical evidence when a later group fails. Explicit partial
completion commits exactly the ports admitted by its declared outcome contract.
A group containing only diagnostic outputs reported for an unsuccessful outcome
uses `output.reported` and carries no successful data authority.

The coordinator records the physical outcome when it observes the worker's
settled response. The logical task enters `awaiting_acceptance` until it can
prepare its candidate, then enters `accepting` for validation, diagnostics and
selection of the permitted output ports.
The coordinator reserves `committing` for the exact group under the execution
condition before performing storage I/O outside it. A validated empty result
can finish directly from `accepting`.

The coordinator rechecks the relevant reservation and demand after unlocked
I/O. Cancellation before commit reservation excludes the private success outputs.
Diagnostic ports explicitly permitted for `cancelled` can still form a reserved
reporting group. Cancellation after reservation stops remaining demand and lets
the reserved group settle. `core.storage.evidence.acceptance` handles the commit
and exact resolution for both commands and structural groups. After an interrupted
reply it uses the original commit identifier and exact members and context to
determine the outcome. The coordinator offers the confirmed fact to
`FactPublisher.observe_committed`; the transaction has already placed it in
Journal for durable consumers. A definite refusal leaves the group's outputs unavailable.
An unresolved commitment or physical outcome yields `unknown`. After commitment
is confirmed and the reservation is verified, accepted-use references and the
terminal task outcome become visible together. A subsequent cleanup or journal
failure leaves that confirmed task outcome intact and can affect the run's
still-open finalization.

Structural scope groups refer to existing accepted uses. A structural task's
successful outcome becomes terminal after its output references are resolved,
its retained values are secured and any required structural fact is confirmed.
If the journal definitively refuses that fact, an already established `unknown`
is preserved and an otherwise known candidate fails. An unresolved commitment
yields `unknown`. In both cases the structural outputs stay unavailable and
earlier accepted member uses remain intact. If a journal
failure prevents normal assessment of an expanded structure, the coordinator
waits for its registered branch to settle. It preserves `unknown` when the
registered state establishes uncertainty in a required member or in the
selected output's dependencies. Otherwise the structure is blocked. Binding
trees retain mapping keys, sequence order and selected output fields without
copying child payloads or granting child producer authority again. Rich proof
objects and growing graph metadata resolve through immutable references,
keeping the event envelope bounded.

Cancellation stops further expansion and lets the registered branch settle.
Uncertainty in its required work takes precedence over cancellation. A
structural result whose output group has already been reserved can settle
under that reservation. Releasing worker references, leases and other working
state after settlement preserves the recorded task outcome and any confirmed
uses.

After the registered tasks are terminal and outstanding work has settled, the
coordinator enters `finishing` before scope and run completion publication.
Cancellation returns false while finishing, and a snapshot still reports
`done=False`. Finalization selects the result subject to output retention,
mandatory publication and effect obligations. It preserves any unresolved
commitment or effect uncertainty when another finalization error occurs. The
run's final outcome and result become available in one transition to
`finished`. Mandatory journal I/O, provider calls, user guards and optional
observers execute outside the execution condition. Effect resource finalizers
run before receipt settlement to preserve the actual effect outcome.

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
