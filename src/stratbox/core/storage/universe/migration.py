"""One-way, verified reprojection of a legacy economic snapshot."""
from __future__ import annotations

from hashlib import sha256
import json
import re

from .database import _connect, _CONTENT, _identify, _BASE, _migration_projection
from .registry import encode, publish_once


def inspect(store, key, checkpoint=None):
    """Verify version 1 without installing tables or trusting the external manifest."""
    if not isinstance(key, str) or not re.fullmatch("s[a-f0-9]{32}", key):
        raise ValueError("universe.snapshot_invalid")
    with _connect(store) as db:
        row = db.execute("SELECT basis,manifest FROM integration_snapshot WHERE snapshot_id=?", (key,)).fetchone()
        if row is None:
            raise FileNotFoundError("universe.snapshot_missing")
        basis = json.loads(row["basis"])
        if basis.get("engine") != "universe/economy/1" or _identify(basis) != key:
            raise ValueError("universe.legacy_basis_invalid")
        state = sha256()
        for table, order in _CONTENT[:5]:
            state.update(table.encode())
            for i, item in enumerate(db.execute(
                    f"SELECT * FROM {table} WHERE snapshot_id=? ORDER BY {order}", (key,))):
                if checkpoint is not None and not i % 256:
                    checkpoint()
                state.update(encode(list(item)) + b"\n")
        count, unresolved = db.execute(
            "SELECT count(*), count(nullif(restriction,'')) FROM source_observation WHERE snapshot_id=?",
            (key,)).fetchone()
        facts, conflicts = db.execute(
            "SELECT count(CASE WHEN n=1 THEN 1 END), count(CASE WHEN n>1 THEN 1 END) "
            "FROM (SELECT count(*) n FROM fact_version WHERE snapshot_id=? GROUP BY fact_id)", (key,)
        ).fetchone()
        manifest = dict(snapshot_id=key, input_snapshot_id=basis["input_snapshot_id"],
                        manifest_path=f"{_BASE}/snapshots/{key}/manifest.json", rows=count,
                        facts=facts, conflicts=conflicts, unmapped=unresolved, content_sha256=state.hexdigest())
        if encode(manifest).decode() != row["manifest"]:
            raise ValueError("universe.snapshot_changed")
        path = store.checked(manifest["manifest_path"])
        expected = encode({"basis": basis, **manifest})
        if path.stat().st_size != len(expected) or path.read_bytes() != expected:
            raise ValueError("universe.manifest_changed")
        return basis, {**manifest, "projection": _migration_projection(db, key, checkpoint)}


def record(store, previous, result):
    publish_once(store, f"{_BASE}/migrations/{previous['snapshot_id']}", result.snapshot_id + ".json",
                 {"previous": previous, "current": result.to_dict()})
