# Runtime and source responsibility

The standard layer defines what a command means, which values it consumes and produces, and how commands compose into operations, scenarios and cascades. Domain specifications supply publisher knowledge. The core supplies transport, decoding, calculation mechanisms, resource scheduling, storage, journal facts and notification delivery.

Applications own UI, schedules, deployment, credentials and destination configuration. They submit the same prepared plan through the SDK. Optional providers implement neutral contracts and are selected independently of source identity.

A successful computation, accepted output, confirmed write and channel delivery are different facts. Runtime contracts preserve each distinction through composition and recovery.

The action layer owns request/intent semantics and validated plan structure.
`shared.errors` owns error meaning and safe occurrence contracts. Execution owns
actual provider/resource binding, phase-specific admission and factual outcomes.
The SDK exposes one coherent catalog selection and the same preparation path to
all callers. [The contract LDD](../ldd/action-contracts-and-admission.md) specifies
these seams without assigning application authority to discovery metadata.
