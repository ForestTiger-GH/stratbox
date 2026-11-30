"""Exact immutable references, provider scope and confirmed retention checks."""
from dataclasses import replace
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.storage.streams import open_provider, scan_identity


def read_bytes(store, location, limit):
    if type(limit) is not int or limit < 0:
        raise ExecutionFailure("storage.read_limit_invalid")
    chunks, size = [], 0
    with open_provider(store, location) as stream:
        while True:
            chunk = stream.read(min(65536, limit - size + 1))
            if not chunk:
                break
            size += len(chunk)
            if size > limit:
                raise ExecutionFailure("storage.read_limit")
            chunks.append(chunk)
    return b"".join(chunks)

def read_identity(store, location, identity, *, checkpoint=lambda: None):
    with open_provider(store, location) as stream:
        return scan_identity(stream, limit=identity.size, checkpoint=checkpoint)

def same_physical_reference(left, right):
    if not isinstance(left, ImmutableMaterialRef) or not isinstance(right, ImmutableMaterialRef):
        return False
    return all(getattr(left, name) == getattr(right, name) for name in (
        "location", "identity", "provider_id", "guarantee", "effect_id", "provider_scope", "accepted_value_id"))

def compact_reference(reference):
    return replace(reference, lineage=(), source_uses=(), metadata={})


def evidence_reference(value):
    """Keep qualified immutable provenance with bounded, credential-free metadata."""
    from stratbox.shared.data.materials.acquisition import FetchEvidence, ReadEvidence
    from stratbox.shared.data.datasets.models import SnapshotRef
    from urllib.parse import urlsplit
    if not isinstance(value, ImmutableMaterialRef):
        return value if isinstance(value, SnapshotRef) else None
    admitted = {'source_id', 'issue_id', 'asset_id', 'filename', 'member', 'media_type', 'charset', 'format'}
    metadata = {key: item for key, item in value.metadata.items()
        if key in admitted and (item is None or isinstance(item, (str, int, bool)))}
    lineage = []
    for item in value.lineage[-2:]:
        if isinstance(item, FetchEvidence):
            headers = {str(key).lower(): header for key, header in item.headers.items()
                if str(key).lower() in {'content-type', 'etag', 'last-modified', 'vary'}
                and isinstance(header, str) and len(header) <= 8192 and not any(ord(c) < 32 for c in header)}
            parts = urlsplit(item.effective_locator or '')
            safe = 'https://' + parts.hostname + '/' if parts.scheme == 'https' and parts.hostname else None
            lineage.append(replace(item, headers=headers, effective_locator=safe))
        elif isinstance(item, ReadEvidence):
            lineage.append(item)
    return replace(value, metadata=metadata, lineage=tuple(lineage))

def confirmed_reference(reference, context):
    if not isinstance(reference, ImmutableMaterialRef) or not reference.effect_id:
        raise ExecutionFailure("storage.confirmed_retention_required")
    known = context.lookup_effect(reference.effect_id)
    if known is None or known.status != "confirmed" or not same_physical_reference(reference, known.value):
        raise ExecutionFailure("storage.confirmed_retention_required")
    store = context.provider("filestore")
    if not getattr(store, "immutable_content", False) or reference.provider_scope != provider_scope(store, reference.location):
        raise ExecutionFailure("storage.immutable_provider_required")
    if read_identity(store, reference.location, reference.identity, checkpoint=context.checkpoint) != reference.identity:
        raise ExecutionFailure("storage.identity_mismatch")
    return known.value

def provider_scope(provider, destination):
    scope = getattr(provider, "storage_scope", None)
    location = scope(str(destination)) if callable(scope) else getattr(provider, "scope_id", None)
    if location is None:
        root = getattr(provider, "directory", getattr(provider, "_root", None))
        location = str(root) if root is not None else str(getattr(provider, "provider_id", type(provider).__module__ + ":" + type(provider).__qualname__))
    return fingerprint((str(getattr(provider, "provider_id", type(provider).__qualname__)), str(location)))
