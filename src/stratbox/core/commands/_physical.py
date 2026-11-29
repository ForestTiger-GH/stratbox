"""Small adapters shared by bounded physical encoders."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO

from stratbox.shared.data.physical import ConvertedMaterial
from stratbox.shared.data.materials.attribution import IdentifiedMaterial
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.products import EncodedProduct
from stratbox.shared.identity import ByteIdentity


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


class LimitedStream:
    """Seekable sink limit, applied before each allocation or physical write."""

    def __init__(self, stream, limit, budget=None):
        if type(limit) is not int or limit < 0:
            raise StratboxValueError("material.output_limit_invalid")
        self.stream, self.limit, self.budget = stream, limit, budget

    def write(self, data):
        end = self.stream.tell() + len(data)
        if end > self.limit:
            raise StratboxValueError("material.output_limit")
        if self.budget is not None:
            self.budget.check("output_bytes", end)
        written = self.stream.write(data)
        if written != len(data):
            raise StratboxValueError("material.short_write")
        return written

    def __getattr__(self, name):
        return getattr(self.stream, name)


class _RepresentationWriter:
    def __init__(self, stream, properties, *, staged=None, limit, budget):
        self.stream = LimitedStream(stream, limit, budget)
        self.properties, self.staged, self.sealed = properties, staged, None

    def seal(self, **properties):
        if self.sealed is not None:
            raise StratboxValueError("material.already_sealed")
        self.properties.update(properties)
        if self.staged is not None:
            self.sealed = self.staged.seal(**properties)
        else:
            self.sealed = Material(self.stream.getvalue(), **self.properties)
        return self.sealed


@contextmanager
def representation_writer(context, *, placement, max_bytes, **properties):
    budget = getattr(context, "budget", None)
    if placement == "staged":
        stage = getattr(context, "stage", None)
        if not callable(stage):
            raise StratboxValueError("material.staging_context_required")
        with stage(**properties) as builder:
            yield _RepresentationWriter(builder.stream, properties, staged=builder,
                                        limit=max_bytes, budget=budget)
    elif placement == "buffered":
        with BytesIO() as stream:
            yield _RepresentationWriter(stream, properties, limit=max_bytes, budget=budget)
    else:
        raise StratboxValueError("material.placement_invalid")
