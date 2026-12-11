"""Exact immutable references, provider scope and confirmed retention checks."""
from collections.abc import Mapping
from dataclasses import replace
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.materials.effects import NamedEffectIntent
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.core.storage.filestore.ports import QualifiedFileScope, implemented_file_method
from stratbox.core.storage.streams import open_provider, scan_identity


def material_location(value):
    if isinstance(value, Mapping):
        return value.get('location', value.get('path', value.get('locator')))
    return getattr(value, 'location', getattr(value, 'locator', getattr(value, 'path', value)))


def require_file_read(store, operation):
    """Require an optional operation for a selected command branch."""
    if not store.supports_read(operation):
        raise ExecutionFailure("provider.capability_missing", context={"subject": f"filestore.{operation}"})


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


def retained_logical_reference(receipt, context, *, max_bytes):
    """Hydrate and verify the retention owner's original logical reference."""
    if receipt.retention_basis is None:
        return receipt.value
    basis = context.read_retention_basis(receipt.effect_id, max_bytes=max_bytes)
    return replace(receipt.value, **basis)

def compact_reference(reference):
    return replace(reference, lineage=(), source_uses=(), metadata={}, assessment=None)


def named_copy_intent(store, destination, identity, *, ancestor=None, expected=None, policy='create_only'):
    ancestor = compact_reference(ancestor) if ancestor is not None else None
    return NamedEffectIntent('copy', provider_scope(store, destination), destination, identity,
        source=ancestor.location if ancestor is not None else None,
        expected_source=identity, expected_destination=expected, policy=policy,
        retained_ancestor=ancestor, source_provider_scope=ancestor.provider_scope if ancestor is not None else None)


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

def require_retained_reference(reference, context, store, *, scope=None):
    """Check the exact retained reference before opening or copying its bytes."""
    if reference.guarantee != "immutable_content" or not getattr(store, "immutable_content", False):
        raise StratboxValueError("storage.immutable_provider_required")
    if scope is None:
        scope = provider_scope(store, reference.location)
    if not reference.provider_scope or reference.provider_scope != scope:
        raise StratboxValueError("storage.provider_scope_conflict")
    known = context.lookup_effect(reference.effect_id) if reference.effect_id else None
    if known is None or known.status != "confirmed" or not same_physical_reference(reference, known.value):
        raise StratboxValueError("storage.confirmed_retention_required")
    return known.value


def confirmed_reference(reference, context):
    if not isinstance(reference, ImmutableMaterialRef):
        raise ExecutionFailure("storage.confirmed_retention_required")
    store = context.provider("filestore")
    known = require_retained_reference(reference, context, store)
    if read_identity(store, reference.location, reference.identity, checkpoint=context.checkpoint) != reference.identity:
        raise ExecutionFailure("storage.identity_mismatch")
    return known

def provider_scope_id(provider) -> str:
    return str(getattr(provider, "provider_id", type(provider).__qualname__))


def provider_scope_coordinate(provider, destination, *, has_storage_scope=None) -> tuple[str, str]:
    if has_storage_scope is None:
        has_storage_scope = implemented_file_method(provider, "storage_scope")
    location = provider.storage_scope(str(destination)) if has_storage_scope else getattr(provider, "scope_id", None)
    if location is None:
        root = getattr(provider, "directory", getattr(provider, "_root", None))
        location = str(root) if root is not None else str(getattr(provider, "provider_id", type(provider).__module__ + ":" + type(provider).__qualname__))
    return provider_scope_id(provider), str(location)


def provider_scope(provider, destination):
    if isinstance(provider, QualifiedFileScope):
        return provider.storage_scope(destination)
    return fingerprint(provider_scope_coordinate(provider, destination))
