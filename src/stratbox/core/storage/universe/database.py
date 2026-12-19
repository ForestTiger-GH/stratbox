"""One local SQLite owner, with immutable integrated snapshots and exact row evidence."""

from __future__ import annotations

from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import re
import sqlite3

from stratbox.core.storage.schema import claim_sqlite_schema, validate_sqlite_schema

from stratbox.shared.data.space.universe import UniversePin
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

_EXTENSIONS = (
    """CREATE TABLE integration_audit (
        snapshot_id TEXT PRIMARY KEY, admission TEXT NOT NULL
    ) WITHOUT ROWID""",
    """CREATE TABLE coverage_gap (
        snapshot_id TEXT, ordinal INTEGER, detail TEXT NOT NULL,
        PRIMARY KEY (snapshot_id, ordinal)
    ) WITHOUT ROWID""",
    """CREATE TABLE derivation_header (
        snapshot_id TEXT PRIMARY KEY, parent_id TEXT NOT NULL, parent_hash TEXT NOT NULL,
        method TEXT NOT NULL, parameters TEXT NOT NULL, proof TEXT NOT NULL,
        FOREIGN KEY (parent_id) REFERENCES integration_snapshot
    ) WITHOUT ROWID""",
    """CREATE TABLE derived_value (
        snapshot_id TEXT, fact_id TEXT, entity TEXT NOT NULL, measure TEXT NOT NULL,
        period TEXT NOT NULL, perimeter TEXT NOT NULL, value TEXT NOT NULL, terms TEXT NOT NULL,
        PRIMARY KEY (snapshot_id, fact_id),
        FOREIGN KEY (snapshot_id) REFERENCES derivation_header
    ) WITHOUT ROWID""",
    """CREATE TABLE derived_input (
        snapshot_id TEXT, fact_id TEXT, parent_id TEXT, parent_fact TEXT, parent_value TEXT,
        PRIMARY KEY (snapshot_id, fact_id, parent_id, parent_fact),
        FOREIGN KEY (snapshot_id, fact_id) REFERENCES derived_value,
        FOREIGN KEY (parent_id, parent_fact, parent_value) REFERENCES fact_version
    ) WITHOUT ROWID""",
    "CREATE INDEX evidence_by_source ON fact_evidence (snapshot_id,path,ordinal)",
    "CREATE INDEX measured_entity ON fact_version (snapshot_id,entity,measure,period_start,period_end)",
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
    ("integration_audit", "snapshot_id"),
    ("coverage_gap", "ordinal"),
    ("derivation_header", "snapshot_id"),
    ("derived_value", "fact_id"),
    ("derived_input", "fact_id,parent_id,parent_fact"),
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
    space_id: str
    basis_sha256: str
    kind: str
    scope: str
    gaps: int
    coverage: str

    @property
    def pin(self):
        return UniversePin(self.space_id, self.snapshot_id, self.content_sha256,
                           self.basis_sha256, self.kind, self.scope)

    def to_dict(self):
        return asdict(self)


def _fingerprint(db, key, checkpoint=None):
    # This digest covers the selected versions, not the changing SQLite file.
    state = sha256()
    for table, order in _CONTENT:
        state.update(table.encode())
        rows = db.execute(f"SELECT * FROM {table} WHERE snapshot_id=? ORDER BY {order}", (key,))
        for i, row in enumerate(rows):
            if checkpoint is not None and not i % 256:
                checkpoint()
            state.update(encode(list(row)) + b"\n")
    return state.hexdigest()


def _identify(basis):
    return "s" + digest(basis)[:32]


def _snapshot(db, key, basis, checkpoint=None):
    count, unresolved = db.execute(
        "SELECT count(*), count(nullif(restriction,'')) FROM source_observation WHERE snapshot_id=?",
        (key,)).fetchone()
    unique, conflicts = db.execute(
        "SELECT count(CASE WHEN n=1 THEN 1 END), count(CASE WHEN n>1 THEN 1 END) "
        "FROM (SELECT count(*) n FROM fact_version WHERE snapshot_id=? GROUP BY fact_id)", (key,)
    ).fetchone()
    gaps = db.execute("SELECT COUNT(*) FROM coverage_gap WHERE snapshot_id=?", (key,)).fetchone()[0]
    if basis["kind"] == "derivation":
        count = unique = db.execute("SELECT COUNT(*) FROM derived_value WHERE snapshot_id=?", (key,)).fetchone()[0]
    limited = unresolved or conflicts or gaps or basis.get("incomplete_inputs") or basis.get("partial")
    return IntegrationSnapshot(key, basis["input_snapshot_id"], f"{_BASE}/snapshots/{key}/manifest.json",
                               count, unique, unresolved, conflicts, _fingerprint(db, key, checkpoint), basis["space_id"],
                               digest(basis), basis["kind"], basis["scope"], gaps, "partial" if limited else "complete")


def _verified(db, key, checkpoint=None):
    if not isinstance(key, str) or not re.fullmatch("s[a-f0-9]{32}", key):
        raise ValueError("universe.snapshot_invalid")
    entry = db.execute("SELECT basis,manifest FROM integration_snapshot WHERE snapshot_id=?", (key,)).fetchone()
    if entry is None:
        raise FileNotFoundError("universe.snapshot_missing")
    basis = json.loads(entry["basis"])
    if basis.get("engine") != "universe/economy/2":
        raise ValueError("universe.snapshot_migration_required")
    actual = _snapshot(db, key, basis, checkpoint)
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
                if db.execute("SELECT 1 FROM sqlite_master WHERE name='integration_audit'").fetchone() is None:
                    for statement in _EXTENSIONS:
                        db.execute(statement)
            db.row_factory = sqlite3.Row
            yield db


def _insert(db, key, review, observations):
    db.execute("INSERT INTO integration_audit VALUES (?,?)", (key, encode(observations.audit).decode()))
    db.executemany("INSERT INTO entity_mapping VALUES (?,?,?,?,?,?)",
                   ((key, namespace, subject, str(start), str(end), entity)
                    for (namespace, subject), history in review.entities.items()
                    for start, end, entity in history))
    db.executemany("INSERT INTO measure_definition VALUES (?,?,?,?,?,?,?)",
                   ((key, source, metric, *definition)
                    for (source, metric), definition in review.measures.items()))
    # The path column is the immutable catalog address used in both row keys.
    for ref, ordinal, row, restriction in observations:
        target = ref.metadata["target"]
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


def _gaps(db, key, expected, checkpoint):
    for ordinal, item in enumerate(expected, 1):
        if not ordinal % 128:
            checkpoint()
        if not item or set(item) - {"entity", "measure", "period_start", "period_end", "period_kind", "perimeter"}:
            raise ValueError("universe.expected_invalid")
        clause = " AND ".join(name + "=?" for name in item)
        value = db.execute("SELECT 1 FROM fact_version f WHERE snapshot_id=? AND " + clause +
                           " AND NOT EXISTS (SELECT 1 FROM fact_version g WHERE g.snapshot_id=f.snapshot_id "
                           "AND g.fact_id=f.fact_id AND g.value!=f.value) LIMIT 1", (key, *item.values())).fetchone()
        if value is None:
            db.execute("INSERT INTO coverage_gap VALUES (?,?,?)",
                       (key, ordinal, encode({**item, "reason": "expected_fact_missing"}).decode()))


def _check_manifest(store, snapshot, basis, *, repair):
    entry = {"basis": basis, **snapshot.to_dict()}
    expected = encode(entry)
    path = store.checked(snapshot.manifest_path)
    if not path.exists() and repair:
        publish_once(store, f"{_BASE}/snapshots/{snapshot.snapshot_id}", "manifest.json", entry)
    if path.stat().st_size != len(expected) or path.read_bytes() != expected:
        raise ValueError("universe.manifest_changed")


def lookup(store, basis, admit, checkpoint=None):
    """Only verified committed state may repair an interrupted manifest."""
    key = _identify(basis)
    manifest = store.checked(f"{_BASE}/snapshots/{key}/manifest.json")
    if store.checked(_DATABASE).exists() and store.checked(_DATABASE).stat().st_size:
        with _connect(store) as db:
            if db.execute("SELECT 1 FROM integration_snapshot WHERE snapshot_id=?", (key,)).fetchone():
                result, saved = _verified(db, key, checkpoint)
                if encode(saved) != encode(basis):
                    raise ValueError("universe.basis_mismatch")
                admit(db, result)
                _check_manifest(store, result, saved, repair=True)
                return result
    if manifest.exists():
        raise ValueError("universe.orphan_manifest")
    return None


def commit(store, basis, insert, admit, checkpoint=None):
    """Check the same basis on writer admission and publish after the SQL transaction."""
    key = _identify(basis)
    with _connect(store, write=True) as db:
        if db.execute("SELECT 1 FROM integration_snapshot WHERE snapshot_id=?", (key,)).fetchone():
            result, previous = _verified(db, key, checkpoint)
            if encode(previous) != encode(basis):
                raise ValueError("universe.basis_mismatch")
        else:
            if store.checked(f"{_BASE}/snapshots/{key}/manifest.json").exists():
                raise ValueError("universe.orphan_manifest")
            insert(db, key)
            result = _snapshot(db, key, basis, checkpoint)
            if not result.rows:
                raise ValueError("universe.no_observations")
            db.execute("INSERT INTO integration_snapshot VALUES (?,?,?)",
                       (key, encode(basis).decode(), encode(result.to_dict()).decode()))
        store.ensure_open()
        admit(db, result)
    _check_manifest(store, result, basis, repair=True)
    return result


def _migration_projection(db, key, checkpoint=None):
    """Compare by contributor and economic coordinate across a change of fact identity."""
    state = sha256()
    rows = db.execute("""
        SELECT s.path,s.ordinal,s.source,s.sha256,s.observation,s.restriction,
               f.entity,f.measure,f.unit,f.measure_kind,f.scale,f.period_kind,f.period_start,f.period_end,
               f.perimeter,f.dimensions,f.value
        FROM source_observation s LEFT JOIN fact_evidence e
          ON (s.snapshot_id,s.path,s.ordinal)=(e.snapshot_id,e.path,e.ordinal)
        LEFT JOIN fact_version f ON (e.snapshot_id,e.fact_id,e.value)=(f.snapshot_id,f.fact_id,f.value)
        WHERE s.snapshot_id=? ORDER BY s.path,s.ordinal""", (key,))
    for i, row in enumerate(rows):
        if checkpoint is not None and not i % 256:
            checkpoint()
        fields = dict(row)
        if fields["dimensions"]:
            dimensions = json.loads(fields["dimensions"])
            dimensions.pop("_qualification", None)
            fields["dimensions"] = dimensions
        state.update(encode(fields) + b"\n")
    return state.hexdigest()


def _verify_migration(db, result, previous, checkpoint=None):
    if (any(getattr(result, name) != previous[name] for name in ("rows", "facts", "unmapped", "conflicts"))
            or _migration_projection(db, result.snapshot_id, checkpoint) != previous["projection"]):
        raise ValueError("universe.migration_projection_changed")


def integration_policy(budget, strict, min_facts, previous=None):
    def admit(db, result):
        row = db.execute("SELECT admission FROM integration_audit WHERE snapshot_id=?",
                         (result.snapshot_id,)).fetchone()
        if row is None:
            raise ValueError("universe.audit_missing")
        audit = json.loads(row[0])
        if audit["rows"] != result.rows:
            raise ValueError("universe.stage_changed")
        budget.admit(result, audit, strict, min_facts)
        if previous is not None:
            _verify_migration(db, result, previous, budget.check)
    return admit


def integrate(store, basis, review, observations, *, strict, min_facts=0):
    """Consume only a completed bounded stage, never a domain iterator."""
    def insert(db, key):
        _insert(db, key, review, observations)
        _gaps(db, key, basis["expected"], observations.budget.check)

    admit = integration_policy(observations.budget, strict, min_facts, basis.get("migration"))
    return commit(store, basis, insert, admit, observations.budget.check)


def _published(db, store, key, checkpoint=None):
    snapshot, basis = _verified(db, key, checkpoint)
    _check_manifest(store, snapshot, basis, repair=False)
    if basis["kind"] == "derivation":
        parent, info = _verified(db, basis["parent_id"], checkpoint)
        if parent.kind != "integration" or parent.content_sha256 != basis["parent_hash"]:
            raise ValueError("universe.parent_changed")
        _check_manifest(store, parent, info, repair=False)
    return snapshot, basis


def snapshot(store, key):
    with _connect(store) as db:
        result, _ = _published(db, store, key)
        return result


def records(store, key, projection, *parameters):
    """Verify once in the same read transaction, then stream a fixed projection."""
    with _connect(store) as db:
        result_snapshot, basis = _published(db, store, key)
        if result_snapshot.kind == "derivation":
            if projection == "facts":
                for row in db.execute("SELECT fact_id,terms FROM derived_value WHERE snapshot_id=? ORDER BY fact_id",
                                      (key,)):
                    yield {**json.loads(row["terms"]), "snapshot_id": key, "fact_id": row["fact_id"],
                           "status": "derived"}
            elif projection == "evidence":
                for row in db.execute("SELECT * FROM derived_input WHERE snapshot_id=? AND fact_id=? "
                                      "ORDER BY parent_id,parent_fact", (key, *parameters)):
                    yield dict(row)
            return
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
