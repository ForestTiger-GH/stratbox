# Runtime and source responsibility

The standard layer defines what a command means, which values it consumes and produces, and how commands compose into operations, scenarios and cascades. Domain specifications supply publisher knowledge. The core supplies transport, decoding, calculation mechanisms, resource scheduling, storage, journal facts and notification delivery.

Applications own UI, schedules, deployment, credentials and destination configuration. They submit the same prepared plan through the SDK. Optional providers implement neutral contracts and are selected independently of source identity.

A successful computation, accepted output, confirmed write and channel delivery are different facts. Runtime contracts preserve each distinction through composition and recovery.

The action layer owns request/intent semantics and validated plan structure.
`shared.errors` owns error meaning and safe occurrence contracts. Runtime owns
technical adapter selection and cleanup. Execution records actual provider and
resource binding and owns phase-specific admission and factual outcomes.
The SDK exposes one coherent catalog selection and the same preparation path to
all callers. [The contract LDD](../ldd/action-contracts-and-admission.md) specifies
these seams without assigning application authority to discovery metadata.

## Functional owners in the local core

| Mechanism | Responsibility |
| --- | --- |
| `core.execution.service` | Composes one owner set and delegates the public session lifecycle. |
| `core.execution.coordinator` | Serializes admitted state transitions, cancellation and terminal outcomes. |
| `core.execution.admission`, `scheduling`, `runner`, `graph` | Bind work, allocate the sole worker pool, invoke methods and expand finite graphs. |
| `core.execution.values`, `acceptance` | Retain physical values and prepare logical output uses for the canonical acceptance protocol. |
| `core.materials`, `core.storage.streams` | Qualify readable carriers and perform bounded physical byte access. |
| `core.storage.evidence` | Owns one ledger, object store, writer fence, capacity book and storage recovery path. Commits canonical outputs and their compact facts atomically. |
| `core.effects`, `core.runtime.access` | Own receipts, durable claims and scoped provider operations bound to the exact live intent. |
| `core.processing`, `core.publication`, `core.maintenance` | Assess required work, publish retained outputs and apply explicit conditional file plans. |
| `core.observability` | Publishes ordinary facts, offers committed facts to optional observers and projects canonical events into Source State. |
| `core.notifications` | Consumes confirmed journal coverage and owns subscription cursors, dispatch intents and delivery state. |
| `core.recovery` | Coordinates and verifies cross-owner checkpoints and writer transfer. |
| `core.runtime.configuration`, `core.runtime.activation` | Record configured roles, materialize technical choices on demand and own the resulting adapter lifetime. |
| `core.runtime.profiles` | Own persistent operating resources; the SDK composes this profile with its ordinary facade. |

These owners share the coordinator's agreed transition state through narrow
ports. Functional command modules are adapters to those owners. Domain methods
continue to own publisher interpretation and scientific rules.
