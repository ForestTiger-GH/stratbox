"""Explicit assembly of the standard catalog and static domain records."""
from __future__ import annotations

from stratbox.shared.build import implementation_identity


def default_catalog():
    from stratbox.actions.catalog import standard_action_catalog
    return standard_action_catalog()


def default_domains():
    from stratbox.actions.catalog.domains import load_domains
    return load_domains()


def payload_codecs(snapshot):
    """Resolve only explicit trusted catalog methods, before execution starts."""
    from stratbox.core.storage.evidence.value_codecs import BoundPayloadCodec,PayloadCodecs
    return PayloadCodecs(BoundPayloadCodec(spec.codec_id,spec.schema,spec.identity,
        spec.native_type_ids,spec.encoder.resolve(),spec.decoder.resolve())
        for domain in snapshot.domains.domains.values() for spec in domain.payload_codecs)
