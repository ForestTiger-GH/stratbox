"""One qualified reader for buffered, staged and retained material carriers."""
from __future__ import annotations
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.data.materials.carriers import Material, ImmutableMaterialRef, StagedMaterialRef
from stratbox.shared.data.products import EncodedProduct
from stratbox.core.storage.streams import open_provider, scan_identity
from stratbox.core.materials.references import provider_scope, same_physical_reference


def stable_material_charset(charset):
    """Recognize admitted built-in text codecs without invoking the codec registry."""
    if charset is None:
        return True
    return type(charset) is str and len(charset) <= 32 and charset.lower().replace('_', '-') in {
        '', 'ascii', 'latin-1', 'latin1', 'iso-8859-1', 'utf-8', 'utf8', 'utf-8-sig',
        'utf-16', 'utf-16-be', 'utf-16-le', 'utf-32', 'utf-32-be', 'utf-32-le',
    }


def physical_material(value):
    from stratbox.shared.data.materials.attribution import resolve_material_semantics
    return resolve_material_semantics(value).carrier

def material_properties(value):
    from stratbox.shared.data.materials.attribution import resolve_material_semantics
    semantics = resolve_material_semantics(value)
    return {"source_id": semantics.source_id, "metadata": dict(semantics.metadata),
            "lineage": semantics.carrier.lineage, "source_uses": semantics.source_uses}

@contextmanager
def open_material(value, context):
    opener = getattr(context, "open_material", None)
    if callable(opener):
        with opener(value) as stream:
            yield stream
    else:
        material = physical_material(value)
        if not isinstance(material, (Material, EncodedProduct)):
            raise StratboxValueError("material.reader_context_required")
        with BytesIO(material.data) as stream:
            yield stream

def bounded_material_bytes(value, context, *, max_bytes):
    """Explicit bounded materialization for formats requiring a complete buffer."""
    material = physical_material(value)
    if type(max_bytes) is not int or max_bytes < 1 or material.identity.size > max_bytes:
        raise StratboxValueError("material.materialization_limit")
    budget = getattr(context, "budget", None)
    if isinstance(material, (Material, EncodedProduct)):
        if budget is not None:
            budget.charge("decoded_bytes", material.identity.size)
        return material.data
    chunks, length, digest = [], 0, sha256()
    with open_material(value, context) as stream:
        while True:
            context.checkpoint()
            chunk = stream.read(min(65536, max_bytes - length + 1))
            if not chunk:
                break
            length += len(chunk)
            if length > max_bytes:
                raise StratboxValueError("material.materialization_limit")
            if budget is not None:
                budget.charge("decoded_bytes", len(chunk))
            digest.update(chunk)
            chunks.append(chunk)
    if ByteIdentity(digest.hexdigest(), length) != material.identity:
        raise StratboxValueError("material.identity_mismatch")
    return b"".join(chunks)

@contextmanager
def open_verified_material(value, context):
    value = physical_material(value)
    if isinstance(value, (Material, EncodedProduct)):
        with BytesIO(value.data) as stream:
            yield stream
    elif isinstance(value, bytes):
        with BytesIO(value) as stream:
            yield stream
    elif isinstance(value, StagedMaterialRef):
        with context.open_staged(value) as stream:
            yield stream
    elif isinstance(value, ImmutableMaterialRef):
        store = context.provider("filestore")
        if value.guarantee != "immutable_content" or not getattr(store, "immutable_content", False):
            raise StratboxValueError("storage.immutable_provider_required")
        if not value.provider_scope or value.provider_scope != provider_scope(store, value.location):
            raise StratboxValueError("storage.provider_scope_conflict")
        known = context.lookup_effect(value.effect_id) if value.effect_id else None
        if known is None or known.status != "confirmed" or not same_physical_reference(known.value, value):
            raise StratboxValueError("storage.confirmed_retention_required")
        with open_provider(store, value.location) as stream:
            if not stream.seekable():
                raise StratboxValueError("storage.seekable_reader_required")
            actual = scan_identity(stream, limit=value.identity.size, checkpoint=context.checkpoint)
            if actual != value.identity:
                raise StratboxValueError("storage.identity_mismatch")
            stream.seek(0)
            yield stream
    else:
        raise StratboxTypeError("material.readable_carrier_required")
