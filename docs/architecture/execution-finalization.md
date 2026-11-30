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

`core.execution.acceptance` prepares a private candidate with exact input-use
provenance. Mandatory output-fact append precedes publication to the in-process
accepted-use registry. Each output fact is its own durable commitment: a later
append failure leaves that earlier fact in history while the unsuccessful
logical result exposes no candidate outputs. Failed or cancelled report values
use their explicit diagnostic-output contract and establish no new successful
source authority.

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
