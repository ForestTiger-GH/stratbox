# Portable value schemas and semantic identity

The implemented value contract separates semantic models, canonical encoding,
streaming identity and trusted replay. Its scope covers neutral analytical values
and explicitly admitted domain types. Physical access and runtime resource
ownership remain separate responsibilities.

The portable value epoch is `stratbox.value/2`; the exact identity algorithm is
`stratbox.value.sha256/2`. Stored values from another epoch require a deliberate
cutover and qualification of their inputs.

Contents:

1. Semantic owners and type declarations — model identity and registry direction.
2. Exact canonical representation — precision and bounded hashing.
3. Replay and extension admission — schema validation and trusted constructors.
4. Material semantics — carrier equivalence and physical verification.
5. Build identity — code, rules and scientific resources.

## 1. Semantic owners and type declarations

Material carriers, attribution, acquisition evidence, physical decoding evidence,
datasets, time series, products, history and processing have focused owners in
`stratbox.shared.data`. The former broad values module has no compatibility
facade. Models depend on low-level canonical rules rather than the aggregate
portable registry.

Each portable class declares a literal `__semantic_type_id__`. Moving its Python
module preserves semantic identity when the token, schema and fields remain the
same. The registry maps the semantic token and schema to a trusted frozen class;
its reverse index detects a class registered under conflicting tokens. A subclass
requires its own explicit token. Runtime-only dataclasses can participate in a
build-local work identity but remain outside portable replay.

## 2. Exact canonical representation

Canonical encoding produces an envelope with `schema` and `value`. Dataclass
nodes contain `type`, a per-type `schema`, and exact `fields`. Mapping keys and
unordered sets have deterministic ordering. Tuples retain ordering and member
multiplicity. Bytes remain exact. Decimal representation preserves exponent and
precision; binary floating values preserve IEEE bits, including negative zero
and NaN payloads. Decimal infinities are admitted explicitly; Decimal NaNs remain
outside the value contract.

NumPy arrays preserve dtype, shape and exact C-order content; strided arrays use
bounded iteration for hashing. NumPy scalars retain their dtype. DataFrames
preserve axes, category declarations, dtypes, missing scalars and row values.
Object cells retain individual NumPy scalar types, dtype units and exact bytes,
including extended precision. Narrow floating columns are read through their borrowed
column arrays so extracting a float32 cell cannot widen it or quiet a signaling
NaN. Unsupported array and DataFrame dtypes raise an explicit error.
Temporal values preserve named zones and subsecond precision where supported by
their source type. These adapters import optional libraries only when handling
those concrete values.

The streaming SHA-256 implementation hashes the same canonical JSON byte stream
as the full tree encoder. It bounds depth and node count, rejects cycles and
streams large binary values without constructing a complete hexadecimal copy.
Computed identities belong to the immutable value or the runtime's bounded owned
value descriptor; there is no process-global object-identity cache.

## 3. Replay and extension admission

The standard registry is an explicit immutable composition. It includes neutral
models and diagnostic occurrences. Domain owners supply trusted classes through
an explicit extension mapping or `TypeRegistry`; their semantic tokens are
validated before replay. Imported artifact bytes cannot select Python imports or
execute serialized callables. Pickle is outside this contract.

Replay validates the envelope epoch, type token, type schema and field set before
constructing an admitted record. Derived fields are recomputed by the trusted
constructor and checked against the encoded value. Unknown types, mutable class
extensions, conflicting entries and session-local staging descriptors fail with
bounded codec errors. History views additionally undergo ledger validation.

SORS owns its domain continuation codec under `stratbox.sors.value/2`. Its
explicit type vocabulary uses the same literal semantic tokens and per-type
schema numbers. A dedicated interval-closure record snapshots the admitted
numerical state; the mutable publication ledger remains in this domain codec,
outside the neutral immutable registry. NumPy arrays retain exact C-order bytes,
endianness, dtype and shape. The decoder rejects the former unversioned SORS
envelope and Python class-name record discriminators. Its scalar and axis
adapters share the exact scientific rules above.

A valid reference describes the claimed exact object. It does not establish that
the object exists or that a provider is available. Those checks occur at physical
access under the current execution binding.

## 4. Material semantics

`resolve_material_semantics` recognizes a finite grammar of typed wrappers:
attributed materials, conversion results, retained HTTP representations and
supported physical decoding evidence. Its result borrows one carrier and retains
its exact byte identity, attribution, qualified source uses and acquisition
evidence. Wrapper traversal is bounded, detects cycles and checks conflicting
claims and decoded identities. Unknown object properties are never traversed.

The same resolver serves source ports, physical command adapters and runtime
readers. A workbook backed by memory, staging or immutable storage therefore has
one source contract. Asserted labels retain their original qualification; the
resolver cannot manufacture trusted provenance. Independent source uses can
share physical work while retaining distinct logical relations.

Reusable semantic work also binds the exact selected qualification snapshot.
Equal bytes with different source, certificate or typed producer authority have
different work keys. Declared neutral physical handlers receive neutral
qualification ports; acceptance reattaches each logical consumer's own evidence.
Qualified methods retain full material/request attribution in their keys.
Mutable ambient source-state proof queries prevent semantic reuse until a
stable read revision is available. Occurrence IDs remain outside deterministic
work identity and cannot be used as result data by a shareable handler.

The physical reader still verifies staging session ownership, confirmed immutable
retention, provider scope and the actual bytes. Resolving a descriptor performs
no I/O and grants no effect or provider authority.

Runtime accepted-use records have their own logical identity. The exact
producer reference selects provenance even when another accepted use has equal
content. `core.materials` owns qualified carrier access and attribution;
`core.execution.acceptance` commits uses; `core.execution.values` owns retained
physical descriptors. Pure copying and isolation live in
`shared.data.codecs.isolation` and carry no execution authority. A stored
descriptor can avoid repeating a verified immutable traversal while its owner
remains live; it cannot make an unknown object or mutable generation trusted.
Bare scalar controls, including admitted decimal, temporal and optional numeric
scalars, never select earlier provenance merely because their payloads match.
Explicit graph references retain the deliberately selected scalar occurrence.
Container traversal applies this rule to scalar leaves while preserving exact
typed scientific members.

For provenance-bearing graph containers, acceptance retains exact member-to-use
links from existing sealed identities. A detached member can inherit the source
and certificate evidence of one unambiguous committed producer. Its filtered
view keeps the parent accepted-use ID for lifetime accounting, while acquisition
and inspection authority remain properties of the complete accepted output.
Equal members from different producing uses stay ambiguous even when a durable
evidence lookup returns true. Construction visits at most 10,000 distinct graph
nodes per output; the registry retains at most 100,000 component-to-use links
and evicts them only with an unpinned parent record. Outputs without source or
certificate provenance skip this index, and scientific payload fields remain
opaque. These runtime links add no journal records or payload serialization.

## 5. Build identity

Build identity includes Python code, scientific rule files and all packaged
resource bytes, including binary workbooks. Reference manifests are parsed by
the reference contract and their declared digest and size are checked against
those actual bytes. A changed scientific resource or code path changes the build
identity. Navigation-only documentation outside resource packages does not.
