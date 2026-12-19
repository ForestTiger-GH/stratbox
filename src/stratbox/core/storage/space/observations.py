"""Reconstructible pointers to verified owner-journal observations.

Publication and acquisition use separate transactions. No row in this auxiliary
index confers authority over the provider or substitutes for a storage receipt.
"""
from hashlib import sha256
import json

from stratbox.shared.identity import canonical_manifest_bytes


def installed(store):
    with store._mutex:
        store.ensure_open()
        return store._db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='source_observations'"
        ).fetchone() is not None


def install(store):
    with store._mutex, store._db:
        store.ensure_open()
        store._db.execute("""
            CREATE TABLE IF NOT EXISTS source_observations (
                member TEXT PRIMARY KEY REFERENCES members(path),
                digest TEXT NOT NULL, pointer BLOB NOT NULL
            )
        """)


def _matches(ref, doc):
    return (isinstance(doc, dict) and doc.get('version') == 1
            and doc.get('space') == ref.space_id and doc.get('member') == ref.key
            and doc.get('sha256') == ref.sha256 and doc.get('size') == ref.size
            and doc.get('target') == ref.metadata.get('target')
            and doc.get('issue') == ref.metadata.get('issue')
            and doc.get('slot') == ref.metadata.get('slot'))


def lookup(store, ref):
    """Read without creating or migrating anything. A stale pointer is a cache miss."""
    with store._mutex:
        if not installed(store):
            return None
        row = store._db.execute(
            'SELECT digest, pointer FROM source_observations WHERE member=? AND length(pointer)<=65536',
            (ref.key,)).fetchone()
        if row is None:
            return None
        digest, raw = row
        if not isinstance(raw, bytes) or sha256(raw).hexdigest() != digest:
            return None
        try:
            doc = json.loads(raw)
        except (ValueError, RecursionError):
            return None
        return (digest, doc) if _matches(ref, doc) else None


def record(store, ref, doc):
    """Point to an already published original. Earlier proofs remain in the journal."""
    raw = canonical_manifest_bytes(doc)
    if ref.role != 'originals' or not _matches(ref, doc) or len(raw) > 65536:
        raise ValueError('Invalid acquisition observation.')
    digest = sha256(raw).hexdigest()
    with store._mutex:
        if store.member(ref.key) != ref:
            raise ValueError('Unconfirmed original.')
        install(store)
        with store._db:
            store._db.execute("""
                INSERT INTO source_observations(member, digest, pointer) VALUES (?,?,?)
                ON CONFLICT(member) DO UPDATE SET digest = excluded.digest, pointer = excluded.pointer
            """, (ref.key, digest, raw))
    return digest
