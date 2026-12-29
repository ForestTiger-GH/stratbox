# Runtime and source responsibility

The standard layer defines what a command means, which values it consumes and produces, and how commands compose into operations, scenarios and cascades. Domain specifications supply publisher knowledge. The core supplies transport, decoding, calculation mechanisms, resource scheduling, storage, journal facts and notification delivery.

Applications own UI, schedules, deployment, credentials and destination configuration. They submit the same prepared plan through the SDK. Optional providers implement neutral contracts and are selected independently of source identity.

For a planned shared deployment, the [host and client responsibilities under PD-SB-HOST-2026-10-12-01](../what/strategy-box/host-deployment-commitment.md)
place shared execution and state on the host. A local DataSpace continues to
own its own files and task receipts today.

A successful computation, accepted output, confirmed write and channel delivery are different facts. Runtime contracts preserve each distinction through composition and recovery.

The action layer owns request/intent semantics and validated plan structure.
`shared.errors` owns error meaning and safe occurrence contracts. Runtime owns
technical adapter selection and cleanup. Execution records actual provider and
resource binding and owns phase-specific admission and factual outcomes.
The SDK exposes one coherent catalog selection and the same preparation path to
all callers. [The contract LDD](../ldd/action-contracts-and-admission.md) specifies
these seams without assigning application authority to discovery metadata.

## Contents

1. Functional owners — locate the code responsible for a state change.
2. Follow a task — trace the evidence for a file change, an index update or a notification.

## 1. Functional owners in the local core

| Mechanism | Responsibility |
| --- | --- |
| `core.execution.service` | Composes one owner set and delegates the public session lifecycle. |
| `core.execution.coordinator` | Serializes admitted state transitions, cancellation and terminal outcomes. Captures bounded observations for a progress query. |
| `actions.model.activity`, `core.execution.activity`, `core.execution.estimation` | Model declares phase and unit pairs. Execution checks each report and computes a provisional schedule from a detached snapshot. |
| `core.execution.admission`, `scheduling`, `runner`, `graph` | Bind work, allocate the sole worker pool, invoke methods and expand finite graphs. |
| `core.execution.values`, `acceptance` | Retain physical values and prepare logical output uses for the canonical acceptance protocol. |
| `core.materials`, `core.storage.streams` | Qualify readable carriers and perform bounded physical byte access. |
| `core.storage.evidence` | Owns one ledger, object store, writer fence, capacity book and storage recovery path. Commits canonical outputs and their compact facts atomically. |
| `core.effects`, `core.runtime.access` | Own receipts, durable claims and scoped provider operations bound to the exact live intent. |
| `core.processing`, `core.publication` | Assess required work and publish retained outputs. |
| `core.materials.maintenance` | Plans and applies conditional operations on named files through scoped storage access. |
| `core.runtime.maintenance` | Evaluates pressure, previews retirement blockers and coordinates maintenance of a persistent operating profile. |
| `core.observability` | Publishes ordinary facts and offers committed facts to the bounded optional observer queue. |
| `core.runtime.source_projection` | Connects the Source State store to Journal, Evidence and capacity reconciliation. |
| `core.storage.source_state.projection` | Resolves committed records and applies a bounded page to the source index before acknowledging coverage. |
| `core.notifications` | Consumes confirmed journal coverage and owns subscription cursors, dispatch intents and delivery state. |
| `core.notifications.snapshot` | Reads one captured subscription database, including consumed positions and pending intents. |
| `core.recovery` | Verifies the backup and the final merged state across owners before transferring the writer. |
| `core.runtime.configuration`, `core.runtime.activation` | Record configured roles, materialize technical choices on demand and own the resulting adapter lifetime. |
| `core.runtime.profiles` | Own persistent operating resources. The SDK composes this profile with its ordinary facade. |

These owners share the coordinator's agreed transition state through narrow
ports. Functional command modules are adapters to those owners. Domain methods
continue to own publisher interpretation and scientific rules.

## 2. Follow a task across owners

**Change a retained file.** The command adapter calls the material maintenance
plan and checks its prerequisites. The bound provider performs the permitted
operation. The effect receipt records its physical outcome. For disk pressure
or evidence retention, use profile maintenance and review its blockers first.

**Find an accepted result.** The ledger commits the output group and event
together. The projection advances separately. Compare the source index's
applied sequence with the journal tail before interpreting a missing result.
[State and evidence](state-and-evidence.md) explains the recovery order.

**Notify a consumer.** A subscription selects a verified journal interval.
Notification state commits both the intent and its cursor. Transport
confirmation and removal of the pending intent are separate transitions.
An observer callback has no role in this chain. See the
[notification procedure](../current-how/action-notifications.md).
