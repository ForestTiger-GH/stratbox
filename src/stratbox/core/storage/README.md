# Storage owners

Storage separates exact byte retention from semantic dataset ingestion.
[Filestore providers](filestore/) implement file access and conditional mutation;
[dataset providers](datasets/) ingest and query typed observations.

The standard artifact commands retain encoded materials under immutable content
identities. Dataset commands accept actual datasets. Publication pointers,
maintenance and uncertain write acknowledgements use explicit effectful actions
through the execution service.

[State & Evidence](evidence/) owns the canonical ledger, immutable objects,
capacity, checkpoints and the compact fact stream. Its store composes narrow
entrances for execution, history, evidence reads and subject-specific operations.
[Normalized source state](source_state/) derives
one compact result per accepted use and distinct source-link rows, with
transactional checkpoints and explicit count, byte and scan budgets.

Bounded byte and staging primitives support these operations. Domain methods
prepare data or presentation content; storage providers own the external write.

See [storage and publication limits](../../../../docs_old/2.0/current-how/local-filestore-missingness-and-publication-limits.md)
and [dataset retention](../../../../docs_old/2.0/current-how/logical-dataset-snapshots.md).
