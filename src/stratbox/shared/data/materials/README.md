# Material semantics

Material carriers describe immutable bytes in memory, a session staging area or
an immutable provider. Attribution records keep logical source and issue claims
separate from those carriers. Acquisition evidence and named material effect
contracts describe facts without performing I/O.

`resolve_material_semantics` is the common bounded wrapper grammar for source
ports, physical decoders and readers. It preserves qualified source uses and
checks decoding identities. Physical readers own provider availability, session
leases, confirmed retention and byte verification.
