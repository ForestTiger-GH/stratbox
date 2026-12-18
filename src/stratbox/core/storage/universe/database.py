"""One local SQLite owner, with immutable integrated snapshots and exact row evidence."""

from __future__ import annotations

from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re
import sqlite3

from stratbox.core.storage.schema import claim_sqlite_schema, validate_sqlite_schema

from .registry import digest, encode, publish_once

_BASE = "universe/economy"
_DATABASE = _BASE + "/database/economy.sqlite3"
_SCHEMA = (
    """CREATE TABLE integration_snapshot (
        snapshot_id TEXT PRIMARY KEY, basis TEXT NOT NULL, manifest TEXT NOT NULL
    ) WITHOUT ROWID""",
    """CREATE TABLE source_observation (
        snapshot_id TEXT, path TEXT, ordinal INTEGER, source TEXT, sha256 TEXT,
        observation TEXT, restriction TEXT,
        PRIMARY KEY (snapshot_id, path, ordinal)
    ) WITHOUT ROWID""",
    """CREATE TABLE entity_mapping (
        snapshot_id TEXT, namespace TEXT, subject TEXT, valid_from TEXT, valid_to TEXT, entity TEXT,
        PRIMARY KEY (snapshot_id, namespace, subject, valid_from)
    ) WITHOUT ROWID""",
    """CREATE TABLE measure_definition (
        snapshot_id TEXT, source TEXT, metric TEXT, measure TEXT, unit TEXT, measure_kind TEXT, scale TEXT,
        PRIMARY KEY (snapshot_id, source, metric)
    ) WITHOUT ROWID""",
    """CREATE TABLE fact_version (
        snapshot_id TEXT, fact_id TEXT, entity TEXT, measure TEXT, unit TEXT, measure_kind TEXT,
        scale TEXT, period_kind TEXT, period_start TEXT, period_end TEXT,
        perimeter TEXT, dimensions TEXT, value TEXT,
        PRIMARY KEY (snapshot_id, fact_id, value)
    ) WITHOUT ROWID""",
    """CREATE TABLE fact_evidence (
        snapshot_id TEXT, fact_id TEXT, value TEXT, path TEXT, ordinal INTEGER,
        PRIMARY KEY (snapshot_id, fact_id, value, path, ordinal),
        FOREIGN KEY (snapshot_id, fact_id, value) REFERENCES fact_version,
        FOREIGN KEY (snapshot_id, path, ordinal) REFERENCES source_observation
    ) WITHOUT ROWID""",
)

# Only these closed projections can be requested by consumers.
_READS = {
    "observations": """SELECT * FROM source_observation WHERE snapshot_id=? ORDER BY path, ordinal""",
    "evidence": """SELECT e.fact_id, e.value, o.* FROM fact_evidence e JOIN source_observation o
                   USING (snapshot_id,path,ordinal) WHERE snapshot_id=? AND fact_id=?
                   ORDER BY path, ordinal""",
    "facts": """SELECT f.* FROM fact_version f WHERE snapshot_id=? AND NOT EXISTS (
                 SELECT 1 FROM fact_version g WHERE g.snapshot_id=f.snapshot_id
                 AND g.fact_id=f.fact_id AND g.value!=f.value)
                 ORDER BY f.fact_id""",
    "conflicts": """SELECT f.* FROM fact_version f WHERE snapshot_id=? AND EXISTS (
                 SELECT 1 FROM fact_version g WHERE g.snapshot_id=f.snapshot_id
                 AND g.fact_id=f.fact_id AND g.value!=f.value)
                 ORDER BY f.fact_id,f.value""",
}
_CONTENT = (
    ("entity_mapping", "namespace,subject,valid_from"),
    ("measure_definition", "source,metric"),
    ("source_observation", "path,ordinal"),
    ("fact_version", "fact_id,value"),
    ("fact_evidence", "fact_id,value,path,ordinal"),
)


@dataclass(frozen=True, slots=True)
class IntegrationSnapshot:
    snapshot_id: str
    input_snapshot_id: str
    manifest_path: str
    rows: int
    facts: int
    unmapped: int
    conflicts: int
    content_sha256: str

    def to_dict(self):
        return asdict(self)


def _fingerprint(db, key):
    # This digest covers the selected versions, not the changing SQLite file.
    state = sha256()
    for table, order in _CONTENT:
        state.update(table.encode())
        for row in db.execute(f"SELECT * FROM {table} WHERE snapshot_id=? ORDER BY {order}", (key,)):
            state.update(encode(list(row)) + b"\n")
    return state.hexdigest()


def _identify(basis):
    return "s" + digest(basis)[:32]


def _snapshot(db, key, basis):
    count, unresolved = db.execute(
        "SELECT count(*), count(nullif(restriction,'')) FROM source_observation WHERE snapshot_id=?",
        (key,)).fetchone()
    unique, conflicts = db.execute(
        "SELECT count(CASE WHEN n=1 THEN 1 END), count(CASE WHEN n>1 THEN 1 END) "
        "FROM (SELECT count(*) n FROM fact_version WHERE snapshot_id=? GROUP BY fact_id)", (key,)
    ).fetchone()
    return IntegrationSnapshot(key, basis["input_snapshot_id"], f"{_BASE}/snapshots/{key}/manifest.json",
                               count, unique, unresolved, conflicts, _fingerprint(db, key))


def _verified(db, key):
    if not isinstance(key, str) or not re.fullmatch("s[a-f0-9]{32}", key):
        raise ValueError("universe.snapshot_invalid")
    entry = db.execute("SELECT basis,manifest FROM integration_snapshot WHERE snapshot_id=?", (key,)).fetchone()
    if entry is None:
        raise FileNotFoundError("universe.snapshot_missing")
    basis = json.loads(entry["basis"])
    actual = _snapshot(db, key, basis)
    if _identify(basis) != key or encode(actual.to_dict()).decode() != entry["manifest"]:
        raise ValueError("universe.snapshot_changed")
    return actual, basis


@contextmanager
def _connect(store, *, write=False):
    store.ensure_open()
    if write:
        store.directory(f"{_BASE}/database")
    path = store.checked(_DATABASE)
    for name in (_DATABASE, _DATABASE + "-wal", _DATABASE + "-shm", _DATABASE + "-journal"):
        item = store.checked(name)
        if item.exists() and (not item.is_file() or item.stat().st_nlink != 1):
            raise ValueError("universe.database_path_invalid")
    if not write and not path.exists():
        raise FileNotFoundError("universe.database_missing")
    owner = "universe/economy/1/" + store.space_id
    validate_sqlite_schema(path, owner)
    uri = path.as_uri() + ("?mode=rwc" if write else "?mode=ro")
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            if write:
                claim_sqlite_schema(db, owner)
                if db.execute("SELECT 1 FROM sqlite_master WHERE name='integration_snapshot'").fetchone() is None:
                    for statement in _SCHEMA:
                        db.execute(statement)
            db.row_factory = sqlite3.Row
            yield db


def _insert(db, key, review, observations):
    db.executemany("INSERT INTO entity_mapping VALUES (?,?,?,?,?,?)",
                   ((key, namespace, subject, str(start), str(end), entity)
                    for (namespace, subject), history in review.entities.items()
                    for start, end, entity in history))
    db.executemany("INSERT INTO measure_definition VALUES (?,?,?,?,?,?,?)",
                   ((key, source, metric, *definition)
                    for (source, metric), definition in review.measures.items()))
    # The path column is the immutable catalog address used in both row keys.
    for ref, ordinal, row in observations:
        target = ref.metadata["target"]
        restriction = row.get("projection_restriction")
        if restriction:
            fact = None
        else:
            fact, restriction = review.project(target, row)
        db.execute("INSERT INTO source_observation VALUES (?,?,?,?,?,?,?)",
                   (key, ref.key, ordinal, target, ref.sha256, encode(row).decode(), restriction))
        if fact:
            db.execute("INSERT INTO fact_version VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?) "
                       "ON CONFLICT(snapshot_id,fact_id,value) DO NOTHING", (key, *fact))
            db.execute("INSERT INTO fact_evidence VALUES (?,?,?,?,?)",
                       (key, fact[0], fact[-1], ref.key, ordinal))


def integrate(store, basis, review, observations, *, strict):
    """Retry after interruption publishes the same previously committed manifest."""
    key = _identify(basis)
    with _connect(store, write=True) as db:
        if db.execute("SELECT 1 FROM integration_snapshot WHERE snapshot_id=?", (key,)).fetchone():
            snapshot, previous = _verified(db, key)
            if encode(previous) != encode(basis):
                raise ValueError("universe.basis_mismatch")
        else:
            _insert(db, key, review, observations)
            snapshot = _snapshot(db, key, basis)
            if not snapshot.rows:
                raise ValueError("universe.no_observations")
            db.execute("INSERT INTO integration_snapshot VALUES (?,?,?)",
                       (key, encode(basis).decode(), encode(snapshot.to_dict()).decode()))
        store.ensure_open()
        if strict and (snapshot.unmapped or snapshot.conflicts):
            raise ValueError("universe.unresolved_inputs")
    manifest = {"basis": basis, **snapshot.to_dict()}
    publish_once(store, f"{_BASE}/snapshots/{key}", "manifest.json", manifest)
    return snapshot


def _published(db, store, key):
    snapshot, basis = _verified(db, key)
    expected = encode({"basis": basis, **snapshot.to_dict()})
    path = store.checked(snapshot.manifest_path)
    if path.stat().st_size != len(expected) or path.read_bytes() != expected:
        raise ValueError("universe.manifest_changed")
    return snapshot, basis


def snapshot(store, key):
    with _connect(store) as db:
        result, _ = _published(db, store, key)
        return result


def records(store, key, projection, *parameters):
    """Verify once in the same read transaction, then stream a fixed projection."""
    with _connect(store) as db:
        _, basis = _published(db, store, key)
        paths = basis.get("record_paths", {})
        for record in db.execute(_READS[projection], (key, *parameters)):
            result = dict(record)
            if "path" in result:
                result["key"] = result["path"]
                result["path"] = paths.get(result["key"], result["key"])
            for column in ("observation", "dimensions"):
                if column in result:
                    result[column] = json.loads(result[column])
            yield result
