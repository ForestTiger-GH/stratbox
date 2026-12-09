"""Bounded raw byte transfer through qualified provider streams."""
from __future__ import annotations
from contextlib import contextmanager
from hashlib import sha256
from stratbox.shared.identity import ByteIdentity
from stratbox.shared.errors import StratboxValueError
from stratbox.core.storage.filestore.ports import QualifiedFileScope, file_reader_method


def scan_identity(stream, *, limit=None, checkpoint=lambda: None, budget=None,
                  resource=None, chunk_size=1024 * 1024):
    digest, size = sha256(), 0
    while True:
        checkpoint()
        chunk = stream.read(chunk_size if limit is None else min(chunk_size, max(1, limit - size + 1)))
        if not chunk:
            break
        size += len(chunk)
        if limit is not None and size > limit:
            raise StratboxValueError("storage.read_limit")
        if budget is not None and resource:
            budget.charge(resource, len(chunk))
        digest.update(chunk)
    return ByteIdentity(digest.hexdigest(), size)

def copy_stream(source, destination, *, limit=None, expected=None,
                checkpoint=lambda: None, budget=None, resource=None):
    digest, size = sha256(), 0
    while True:
        checkpoint()
        chunk = source.read(1024 * 1024 if limit is None else min(1024 * 1024, max(1, limit - size + 1)))
        if not chunk:
            break
        size += len(chunk)
        if limit is not None and size > limit:
            raise StratboxValueError("storage.read_limit")
        if budget is not None and resource:
            budget.charge(resource, len(chunk))
        written = destination.write(chunk)
        if written != len(chunk):
            raise StratboxValueError("storage.short_write")
        digest.update(chunk)
    identity = ByteIdentity(digest.hexdigest(), size)
    if expected is not None and expected != identity:
        raise StratboxValueError("storage.identity_mismatch")
    return identity

@contextmanager
def open_provider(store, location):
    reader = "open_read" if isinstance(store, QualifiedFileScope) else file_reader_method(store)
    if reader == "open_read":
        with store.open_read(str(location)) as stream:
            yield stream
        return
    if reader is None:
        raise StratboxValueError("storage.streaming_read_required")
    # Trusted technical callers may still pass an adapter directly.
    with store.open(str(location), "rb") as stream:
        yield stream
