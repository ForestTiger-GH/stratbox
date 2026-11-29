# Semantic values and portable codecs

Canonical encoding and streaming identity use authored semantic type tokens.
Models can compute an identity without importing the portable type registry.
The explicit immutable registry admits trusted frozen classes for replay and
rejects unknown types, schema epochs and session carriers.

Use the canonical encoder for a typed value tree, the portable decoder for
validated replay and the streaming identity function for exact content hashing.
Domain codecs extend the registry with explicit type objects and stable tokens;
artifact contents never choose imports.
