"""Single-writer data-space catalog with crash-recoverable publication intents."""
from __future__ import annotations

from contextlib import ExitStack, contextmanager
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from threading import RLock
from typing import Mapping
from uuid import uuid4

from stratbox.core.storage.ownership_lock import held_anchor
from stratbox.shared.data.space.layout import (
    DATA_ROLES, LAYOUT_VERSION, SpaceLayout, check_members, coordinate, relative_path,
)
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.identity import canonical_manifest_bytes

from .deliveries import delivery_order, ensure_delivery_index, record_delivery
from .files import _open_source
from .migration import finish_migration, migrate
from .projections import PublicationTree


_SCHEMA = """
CREATE TABLE owner (space_id TEXT PRIMARY KEY, version INTEGER NOT NULL);
CREATE TABLE editions (
  id INTEGER PRIMARY KEY,
  intent TEXT UNIQUE NOT NULL, role TEXT NOT NULL, prefix TEXT NOT NULL,
  source TEXT NOT NULL, revision INTEGER NOT NULL, build INTEGER NOT NULL,
  basis TEXT NOT NULL, metadata TEXT NOT NULL, parent_path TEXT,
  state TEXT NOT NULL CHECK(state IN ('pending', 'confirmed', 'projected')),
  UNIQUE(role, prefix, revision, build)
);
CREATE INDEX source_revisions ON editions(prefix, source, revision);
CREATE INDEX prefix_revisions ON editions(prefix, revision);
CREATE INDEX pending ON editions(state, id) WHERE state != 'projected';
CREATE TABLE members (
  path TEXT PRIMARY KEY, edition INTEGER NOT NULL REFERENCES editions(id),
  member TEXT NOT NULL, sha256 TEXT NOT NULL, size INTEGER NOT NULL, display_name TEXT
);
CREATE INDEX edition_members ON members(edition);
CREATE TABLE sightings (
  id INTEGER PRIMARY KEY, edition INTEGER NOT NULL REFERENCES editions(id),
  prefix TEXT NOT NULL, equivalence TEXT NOT NULL, metadata TEXT NOT NULL
);
CREATE INDEX latest_sighting ON sightings(prefix, id);
CREATE INDEX source_sightings ON sightings(edition, id);
CREATE TABLE snapshots (id TEXT PRIMARY KEY, manifest BLOB NOT NULL);
"""

_SELECT = """SELECT e.*, m.member, m.sha256, m.size, m.path, m.display_name
             FROM editions e JOIN members m ON m.edition = e.id"""


def _digest(item) -> str:
    return sha256(canonical_manifest_bytes(item)).hexdigest()


def _version(role, revision, build):
    if role == "wiki":
        return "", f"e{build:06d}"
    return f"r{revision:06d}", ("" if role == "originals" else f"b{build:06d}")


class SpaceStore(PublicationTree):
    """SQLite owns acceptance, receipts and snapshots are portable projections.

    A writer holds one local lock for its lifetime. Each publication reserves an
    immutable set of paths before placing any visible members. Readers consult
    confirmed memberships only. A reopened owner finishes pending reservations
    from private content-addressed bytes, including incomplete projections.
    """

    def __init__(self, root, *, create=False, input_directories=(), hosted=False):
        super().__init__(root, create=create)
        self._mutex = RLock()
        self._stack = ExitStack()
        self._closed = False
        marker = self.checked(".stratbox/space.json")
        if not marker.exists():
            if not create:
                raise FileNotFoundError(marker)
            # Only pre-staged source directories are eligible for first opening.
            # Existing catalogs and derived outputs require an explicit import.
            if (not set(input_directories) <= {"originals", "regional-archive"}
                    or any(p.name not in input_directories or p.is_symlink() or not p.is_dir()
                           or p.resolve() != p for p in self.root.iterdir()
                           if not hosted or p.name in {".stratbox", "_registry", "originals", "records",
                                                       "readables", "universe", "wiki", "regional-archive"})):
                raise ValueError("Initialize an empty root or import its files explicitly")
        self.directory(".stratbox")
        try:
            try:
                self._stack.enter_context(held_anchor(self.checked(".stratbox/space.lock")))
            except BlockingIOError as exc:
                raise BlockingIOError(
                    f"Data root is busy: {self.root}. Finish active tasks and downloads, then call "
                    "workspace.close() in the owning notebook or close that session. Keep space.lock in place."
                ) from exc
            self._open(marker)
            ensure_delivery_index(self._db)
            self._open_views()
            self.recover()
        except BaseException:
            self.close()
            raise

    def _open(self, marker):
        path = self.checked(".stratbox/catalog.sqlite3")
        for suffix in ("-journal", "-wal", "-shm"):
            self.checked(f".stratbox/catalog.sqlite3{suffix}")
        existing = marker.exists()
        if existing and not path.is_file():
            raise ValueError("Missing space catalog")
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._stack.callback(self._db.close)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys=ON")
        self._db.execute("PRAGMA synchronous=FULL")
        if not existing:
            self.space_id = uuid4().hex
            self._db.executescript(_SCHEMA)
            with self._db:
                self._db.execute("INSERT INTO owner VALUES (?,?)", (self.space_id, LAYOUT_VERSION))
            self._document(".stratbox/space.json", canonical_manifest_bytes({
                "space_id": self.space_id, "version": LAYOUT_VERSION,
            }))
        else:
            doc = json.loads(self._read_document(".stratbox/space.json", 4096))
            row = self._db.execute("SELECT space_id, version FROM owner").fetchone()
            if (not row or row["version"] != LAYOUT_VERSION or doc.get("version") != LAYOUT_VERSION
                    or doc.get("space_id") != row["space_id"]):
                raise ValueError("Space catalog identity mismatch")
            self.space_id = row["space_id"]

    def close(self):
        with self._mutex:
            self._closed = True
            self._stack.close()

    def ensure_open(self):
        with self._mutex:
            if self._closed:
                raise ValueError("The data space is closed")

    def directory(self, relative_path: str) -> Path:
        with self._mutex:
            self.ensure_open()
            return super().directory(relative_path)

    def create_document(self, location: str, data: bytes):
        """Publish one immutable registry or model descriptor within this lease."""
        with self._mutex:
            self.ensure_open()
            if (not location.startswith(("_registry/", "universe/"))
                    or location.startswith("_registry/catalog/")):
                raise ValueError("Not a registry or model descriptor")
            self._document(location, data)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def incoming(self, prefix: str, *, issue: str | None = None, create=True) -> Path:
        """Return the guarded originals collection or its canonical issue directory."""
        self.ensure_open()
        location = SpaceLayout.incoming(prefix, issue=issue)
        return self.directory(location) if create else self.checked(location)

    def _ref(self, row) -> FileRef:
        revision, build = _version(row["role"], row["revision"], row["build"])
        ref = FileRef(self.space_id, row["role"], row["prefix"], revision, build, row["member"],
                      row["sha256"], row["size"], row["basis"], json.loads(row["metadata"]), row["parent_path"], row["display_name"])
        if ref.key != row["path"]:
            raise ValueError("Member and catalog paths differ")
        return ref

    def list(self, role=None, prefix=None) -> tuple[FileRef, ...]:
        """List confirmed members in publication order, optionally under a coordinate."""
        where = ["e.state != 'pending'"]
        params = []
        if role is not None:
            if role not in DATA_ROLES:
                raise ValueError("Unknown publication role")
            where.append("e.role=?")
            params.append(role)
        if prefix is not None:
            coordinate(prefix)
            where.append("(e.prefix=? OR e.prefix GLOB ?)")
            params.extend((prefix, prefix + "/*"))
        query = _SELECT + " WHERE " + " AND ".join(where) + " ORDER BY e.id,m.path"
        with self._mutex:
            self.ensure_open()
            return tuple(self._ref(row) for row in self._db.execute(query, params))

    def member(self, relative_path: str) -> FileRef:
        with self._mutex:
            self.ensure_open()
            row = self._db.execute(_SELECT + " WHERE m.path=? AND e.state!='pending'", (relative_path,)).fetchone()
            if row is None:
                row = self._db.execute(_SELECT + " JOIN publication_views v ON v.active=m.path "
                                       "WHERE v.location=? AND e.state!='pending'", (relative_path,)).fetchone()
            if row is None:
                raise KeyError(relative_path)
            return self._ref(row)

    def _previous_alias(self, ref):
        row = self._db.execute("SELECT display_name FROM previous_aliases WHERE path=?", (ref.key,)).fetchone()
        return replace(ref, display_name=row["display_name"]) if row else None

    def _require(self, ref: FileRef):
        if not isinstance(ref, FileRef) or ref.space_id != self.space_id:
            raise ValueError("Unconfirmed data-space reference")
        current = self.member(ref.key)
        if (current != ref and replace(current, display_name=None) != ref
                and self._previous_alias(current) != ref):
            raise ValueError("Unconfirmed data-space reference")
        return current

    def path(self, ref: FileRef) -> Path:
        with self._mutex:
            ref = self._require(ref)
            if ref.key == ref.relative_path:
                return self._verify_member(ref)
            return self._materialize(ref) if self.is_current(ref) else self._historical_path(ref)

    def verify(self, ref: FileRef) -> bool:
        self.path(ref)
        return True

    def _same_member(self, ref, item):
        # Migrated aliases are presentation only. A receipt issued before
        # migration still authenticates precisely the same original key.
        if ref.to_dict() == item:
            return True
        old = self._previous_alias(ref) if "key" in item else replace(ref, display_name=None)
        return old is not None and old.to_dict() == item

    def inspect_member(self, ref: FileRef) -> FileRef:
        """Authenticate a pinned key including its original, recorded display spelling."""
        with self._mutex:
            if not isinstance(ref, FileRef) or ref.space_id != self.space_id:
                raise ValueError("Unconfirmed data-space reference")
            current = self.member(ref.key)
            if current != ref and not self._same_member(current, ref.to_dict()):
                raise ValueError("Unconfirmed data-space reference")
            return current

    def edition_members(self, ref: FileRef) -> tuple[FileRef, ...]:
        """Resolve the entire cohort without materializing its members."""
        with self._mutex:
            current = self.inspect_member(ref)
            rows = self._db.execute(_SELECT + " WHERE m.edition=(SELECT edition FROM members WHERE path=?) "
                                    "AND e.state='projected' ORDER BY m.path", (current.key,)).fetchall()
            group = tuple(self._ref(row) for row in rows)
            if not self.check_members(group):
                raise ValueError("Unverified data-space edition")
            return group

    def check_members(self, refs) -> bool:
        """Check a complete edition against the catalog and its original receipt."""
        with self._mutex:
            self.ensure_open()
            refs = tuple(refs)
            if not refs:
                return False
            rows = self._db.execute(_SELECT + " WHERE e.id=(SELECT edition FROM members WHERE path=?) "
                                    "AND e.state='projected' ORDER BY m.path", (refs[0].key,)).fetchall()
            if len(rows) != len(refs):
                return False
            expected = {ref.key: ref for ref in refs}
            if len(expected) != len(rows) or any(expected.get(row["path"]) != self._ref(row) for row in rows):
                return False
            number = rows[0]["id"]
            try:
                doc = json.loads(self._read_document(
                    f"_registry/catalog/receipts/{number // 1000:06d}/{number:09d}.json", 64 * 1024**2))
                return (doc["space_id"] == self.space_id and doc["sequence"] == number
                        and doc["intent"] == rows[0]["intent"] and doc["version"] == LAYOUT_VERSION
                        and len(doc["members"]) == len(rows) and all(
                            self._same_member(expected[row["path"]], item)
                            for row, item in zip(rows, doc["members"])))
            except (OSError, ValueError, TypeError, KeyError):
                return False

    def check_receipts(self, refs):
        """Return keys belonging to incomplete or unverifiable edition receipts."""
        with self._mutex:
            self.ensure_open()
            seen, bad = set(), set()
            for ref in refs:
                if ref.key in seen:
                    continue
                rows = self._db.execute(_SELECT + " WHERE m.edition=(SELECT edition FROM members WHERE path=?)",
                                        (ref.key,)).fetchall()
                group = tuple(self._ref(row) for row in rows)
                seen.update(item.key for item in group)
                if not self.check_members(group):
                    bad.update(item.key for item in group)
            return bad

    def inspect_identity(self, location: str):
        """Read a stable, regular local file without adopting it."""
        with self._mutex:
            self.ensure_open()
            return self._files.inspect_file(str(self.checked(location))).identity

    def probe(self, ref: FileRef) -> str:
        """Check exact bytes without creating a view or repairing a missing file.

        A historical reference is ready if its retained object is intact. A
        changed public file is a conflict, even with an intact retained copy.
        """
        with self._mutex:
            ref = self._require(ref)
            visible = self.is_current(ref)
            if visible:
                try:
                    self._verify_member(ref)
                except FileNotFoundError:
                    pass
                except (OSError, ValueError):
                    return "conflict"
                else:
                    return "ready"
            try:
                self._verify_member(ref, f".stratbox/objects/{ref.sha256[:2]}/{ref.sha256}")
            except FileNotFoundError:
                return "missing"
            except (OSError, ValueError):
                return "conflict"
            return "restorable" if visible else "ready"

    @contextmanager
    def open_stream(self, ref: FileRef, *, fallback=False):
        """Stream a registered stable file. Consumers must hash the data they use."""
        ref = self._require(ref)
        path = self.checked(ref.relative_path)
        if not self.is_current(ref) or ((fallback or ref.key != ref.relative_path) and not path.exists()):
            path = self._object(ref.sha256)
        with _open_source(path) as (stream, size):
            if size != ref.size:
                raise ValueError(f"Data-space member changed: {ref.relative_path}")
            yield stream

    def read(self, ref: FileRef, *, fallback=False) -> bytes:
        with self.open_stream(ref, fallback=fallback) as stream:
            data = stream.read(ref.size + 1)
        if len(data) != ref.size or sha256(data).hexdigest() != ref.sha256:
            raise ValueError(f"Data-space member changed: {ref.relative_path}")
        return data

    def restore(self, ref: FileRef) -> Path:
        """Repair a missing named copy without replacing any conflicting bytes."""
        with self._mutex:
            ref = self._require(ref)
            return self._materialize(ref) if self.is_current(ref) else self._historical_path(ref)

    def commit_record_group(self, prefix, member, data, *, metadata, basis, expected_generation):
        """Compare and publish under the existing single-writer lock. Retry by exact intent."""
        with self._mutex:
            self.ensure_open()
            current = self._current_group('records', prefix)
            if current:
                prior, = current
                if prior.basis == basis:
                    if prior.metadata['group_identity'] != metadata['group_identity']:
                        raise ValueError('records.intent_conflict')
                    # Finish an interrupted acknowledgement without reserving another revision.
                    number, = self._db.execute('SELECT edition FROM members WHERE path=?', (prior.key,)).fetchone()
                    return self._finish(number)[0]
            if (current[0].key if current else '') != expected_generation:
                raise ValueError('records.stale_generation')
            if current and self.probe(current[0]) != 'ready':
                raise ValueError('records.prior_generation_unverified')
            if current:
                previous = current[0].metadata
                if (previous['denominator_identity'] != metadata['denominator_identity']
                        or previous['coverage_complete'] and not metadata['coverage_complete']
                        or not set(previous['controls']) <= set(metadata['controls'])):
                    raise ValueError('records.coverage_regression')
            # The first verified local commit is a conservative availability bound.
            # Importing an old file cannot backdate this receipt.
            from datetime import datetime, timezone
            metadata = dict(metadata, known_at=datetime.now(timezone.utc).isoformat())
            result, = self.publish('records', prefix, {member: data}, metadata=metadata, basis=basis)
            return result

    def publish(self, role: str, prefix: str, files: Mapping[str, bytes | Path], *,
                metadata: Mapping, basis: str, parent: FileRef | None = None,
                display: Mapping[str, str] | None = None) -> tuple[FileRef, ...]:
        """Place one complete group. No caller-supplied path can address an older version."""
        if role not in DATA_ROLES or not isinstance(basis, str) or not basis:
            raise ValueError("A publication requires a role and an immutable basis")
        coordinate(prefix)
        files = dict(files)
        check_members(files)
        if display is not None:
            display = dict(display)
            if set(display) != set(files) or role not in {"readables", "wiki"}:
                raise ValueError("Expected one public name per member.")
            check_members(display.values())
        if not isinstance(metadata, Mapping):
            raise ValueError("Expected publication metadata")
        encoded = canonical_manifest_bytes(metadata)
        metadata = json.loads(encoded)
        source = metadata.get("source_sha256")
        if source is not None and (not isinstance(source, str) or
                len(source) != 64 or any(c not in "0123456789abcdef" for c in source)):
            raise ValueError("Invalid source identity")
        # Member hashes already live in the membership table. Repeating the
        # whole input map on each FileRef would be quadratic for large archives.
        expected = metadata.pop("member_sha256", {})
        encoded = canonical_manifest_bytes(metadata)
        if not isinstance(expected, dict) or set(expected) - files.keys():
            raise ValueError("Unexpected member identity")
        with self._mutex:
            self.ensure_open()
            if parent is not None:
                self._require(parent)
                if parent.prefix != prefix or role == "wiki" or parent.role == "wiki":
                    raise ValueError("A representation can only inherit its own source revision")
            members = {}
            for name in sorted(files):
                required = expected.get(name)
                if name in expected and not isinstance(required, str):
                    raise ValueError("Invalid expected member identity")
                if (role == "originals" and source is not None and not name.startswith("members/")
                        and (len(files) == 1 or name.startswith("source."))):
                    if required is not None and required != source:
                        raise ValueError("Original and member identities differ")
                    required = source
                identity = self._retain(files[name], required)
                members[name] = [identity.sha256, identity.size]
            carrier = None
            if role == "originals":
                anchors = [key for key in members if key.startswith("source.") and "/" not in key]
                if len(anchors) > 1:
                    raise ValueError("An original revision has exactly one carrier name")
                carrier = anchors[0] if anchors else None
            if source is None and parent is None:
                if carrier is not None:
                    source = members[carrier][0]
                elif role == "originals" and len(members) == 1:
                    source = next(iter(members.values()))[0]
                else:
                    source = _digest(members)
            # Rolling endpoints share a directory even across distinct issues.
            # A byte-identical release still needs a distinct exact issue key.
            issue = metadata.get("issue", metadata.get("issue_id"))
            if source is not None and "/rolling/" in prefix and issue:
                source = _digest({"source": source, "issue": issue})
            if parent is not None:
                row = self._db.execute("SELECT source FROM editions e JOIN members m ON m.edition=e.id "
                                       "WHERE m.path=?", (parent.key,)).fetchone()
                if (source is not None and row["source"] != source
                        and not (parent.role == "readables" and parent.metadata.get("source_sha256") == source)
                        and ("original_names" not in parent.metadata or row["source"] != _digest(
                            {"source": source, "names": parent.metadata["original_names"]}))):
                    raise ValueError("Source identity contradicts parent")
                source = row["source"]
            existing = {}
            if role == "originals":
                source = self._named_source(prefix, source, metadata.get("original_names"))
                existing, previous = self._accepted_originals(prefix, source, members)
                if len(existing) == len(members):
                    with self._db:
                        self._plan_views(existing.values())
                        self._observe(previous, prefix, metadata, carrier)
                        if carrier is not None:
                            self._plan_sources(prefix)
                    self._sync_views()
                    return tuple(existing[name] for name in sorted(existing))
            added = {name: data for name, data in members.items() if name not in existing}
            key = {"role": role, "prefix": prefix, "members": added, "source": source,
                   "basis": None if role == "originals" else basis,
                   "parent": parent.key if parent else None}
            intent = _digest(key)
            edition = self._db.execute("SELECT id FROM editions WHERE intent=?", (intent,)).fetchone()
            direct = role in ("readables", "records") and parent is None
            if edition is not None:
                refs = self._finish(edition["id"])
                if role != "originals":
                    with self._db:
                        if direct:
                            self._observe(edition["id"], prefix, metadata, None)
                        if role == "wiki":
                            self._plan_current(role, prefix)
                        else:
                            self._plan_sources(prefix)
                    self._sync_views()
                return refs
            with self._db:
                number = self._reserve(key, intent, basis, encoded.decode(), display)
                if role == "originals":
                    rows = self._db.execute(_SELECT + " WHERE e.id=?", (number,)).fetchall()
                    self._plan_views([*existing.values(), *map(self._ref, rows)])
                if role == "originals" or direct:
                    self._observe(number, prefix, metadata, carrier)
                if role == "wiki":
                    self._plan_current(role, prefix)
                elif role != "originals" or carrier is not None:
                    self._plan_sources(prefix)
            refs = self._finish(number)
            if not existing:
                return refs
            # A request returning members from multiple immutable receipts pins
            # the full selection without modifying any earlier receipt.
            existing.update((ref.member, ref) for ref in refs)
            return tuple(existing[name] for name in sorted(existing))

    def _plan_sources(self, prefix):
        for role in ("readables", "records"):
            self._plan_current(role, prefix)

    def _current_group(self, role, prefix):
        """One confirmed or newly reserved edition, ordered by true delivery."""
        return tuple(self._ref(row) for row in self._db.execute(_SELECT + """
            WHERE e.id=(SELECT id FROM editions b WHERE role=? AND prefix=?
                ORDER BY COALESCE((SELECT MAX(d.id) FROM deliveries d
                    WHERE d.prefix=b.prefix AND d.source=b.source),0) DESC,
                    revision DESC, build DESC LIMIT 1)""", (role, prefix)))

    def _plan_current(self, role, prefix):
        refs = self._current_group(role, prefix)
        if refs and refs[0].relative_path != refs[0].key:
            self._plan_views(refs)
            self._plan_retirements(role, prefix, refs[0].metadata.get("issue"),
                                   {ref.relative_path for ref in refs})

    def _named_source(self, prefix, source, names):
        """Do not lose a different publisher filename when its bytes are already retained."""
        if names:
            rows = self._db.execute(_SELECT + " WHERE e.role='originals' AND e.prefix=? AND e.source=?",
                                    (prefix, source))
            for row in rows:
                if row["member"] in names:
                    ref = self._ref(row)
                    if ref.key == ref.relative_path or Path(ref.relative_path).name != names[ref.member]:
                        return _digest({"source": source, "names": names})
        return source

    def _accepted_originals(self, prefix, source, requested):
        """Reuse only matching names and identities under this physical publication.

        A carrier and its exact extracted members may be requested separately,
        in either order. The public source revision is fixed by the source
        identity. Each group of newly requested names gets its own receipt.
        """
        query = _SELECT + " WHERE e.role='originals' AND e.prefix=? AND e.source=?"
        rows = self._db.execute(query, (prefix, source)).fetchall()
        if not rows:
            return {}, None
        names = {row["member"] for row in rows} | requested.keys()
        check_members(names)
        if sum(name.startswith("source.") and "/" not in name for name in names) > 1:
            raise ValueError("An original revision has exactly one carrier name")
        pending = {row["id"] for row in rows if row["state"] != "projected"}
        for number in sorted(pending):
            self._finish(number)
        existing = {}
        last = 0
        for row in rows:
            name = row["member"]
            if name in requested:
                if [row["sha256"], row["size"]] != requested[name]:
                    raise ValueError("Conflicting original member identity")
                ref = self._ref(row)
                if ref.relative_path == ref.key:
                    self._verify_member(ref)
                existing[name] = ref
                last = max(last, row["id"])
        return existing, last

    def _observe(self, number, prefix, metadata, carrier):
        # A grouped delivery can include a carrier from an older receipt and
        # new extracted files. An extraction alone is not a carrier delivery.
        if carrier is not None:
            revision, = self._db.execute("SELECT revision FROM editions WHERE id=?", (number,)).fetchone()
            folder = SpaceLayout.edition("originals", prefix, *_version("originals", revision, 0))
            carrier = f"{folder}/{carrier}"
        observation = {"edition": number, "observation": {
            name: value for name, value in metadata.items()
            if name not in {"received_at", "run_id"}
        }}
        if carrier is None:
            observation["carrier"] = None
        key = _digest(observation)
        latest = self._db.execute("SELECT equivalence FROM sightings WHERE prefix=? ORDER BY id DESC LIMIT 1",
                                  (prefix,)).fetchone()
        if latest is None or latest["equivalence"] != key:
            sighting = self._db.execute(
                "INSERT INTO sightings(edition,prefix,equivalence,metadata) VALUES (?,?,?,?)",
                (number, prefix, key, canonical_manifest_bytes(metadata).decode())).lastrowid
            record_delivery(self._db, number, sighting, carrier)

    def delivery_order(self, refs) -> dict[str, int]:
        """Last confirmed delivery sequence by path, across source roles.

        A carrier ranks by actual carrier deliveries. Readables and records
        inherit the latest delivery of their source bytes, including direct
        inputs. Subset extraction and rebuilds do not advance precedence.
        """
        with self._mutex:
            self.ensure_open()
            return delivery_order(self._db, self.space_id, refs)

    def occurrences(self, ref: FileRef) -> tuple[dict, ...]:
        """Chronological delivery evidence, including reappearances."""
        with self._mutex:
            ref = self._require(ref)
            if ref.role == "originals" and ref.member.startswith("source.") and "/" not in ref.member:
                rows = self._db.execute(
                    "SELECT s.id, s.metadata FROM deliveries d JOIN sightings s ON s.id=d.sighting "
                    "JOIN editions e ON e.id=d.edition WHERE d.carrier=? AND e.state!='pending' "
                    "ORDER BY s.id", (ref.key,))
            else:
                rows = self._db.execute(
                    "SELECT s.id, s.metadata FROM sightings s JOIN members m ON m.edition=s.edition "
                    "WHERE m.path=? ORDER BY s.id", (ref.key,))
            return tuple({"sequence": row["id"], "metadata": json.loads(row["metadata"])} for row in rows)

    def _reserve(self, key, intent, basis, metadata, display):
        role, prefix, source = key["role"], key["prefix"], key["source"]
        revision = 0
        if role != "wiki":
            revision = self._db.execute(
                "SELECT revision FROM editions WHERE prefix=? AND source=? AND role!='wiki' LIMIT 1",
                (prefix, source)).fetchone()
            if revision is None:
                revision = self._db.execute("SELECT COALESCE(MAX(revision),0)+1 FROM editions WHERE prefix=?",
                                            (prefix,)).fetchone()[0]
            else:
                revision = revision[0]
        # For originals the internal counter starts at zero and sequences
        # disjoint receipts only. Source files never acquire a build segment.
        build = self._db.execute(
            "SELECT COALESCE(MAX(build)+1,?) FROM editions WHERE role=? AND prefix=? AND revision=?",
            (0 if role == "originals" else 1, role, prefix, revision)).fetchone()[0]
        directory = SpaceLayout.edition(role, prefix, *_version(role, revision, build))
        # A projected address lives in SQLite only. Validate its visible group in _plan_views.
        field = {"originals": "original_names", "records": "record_names"}.get(role)
        projected = display is not None or (field and field in json.loads(metadata))
        if not projected and role == "originals" and build > 0:
            for member in key["members"]:
                if self.checked(f"{directory}/{member}").exists():
                    raise FileExistsError(f"Refusing an occupied original member: {member}")
        elif not projected and self.checked(directory).exists():
            raise FileExistsError(f"Refusing an occupied publication directory: {directory}")
        number = self._db.execute(
            "INSERT INTO editions (intent, role, prefix, source, revision, build, basis, metadata, "
            "parent_path, state) VALUES (?,?,?,?,?,?,?,?,?,'pending')",
            (intent, role, prefix, source, revision, build, basis, metadata, key["parent"])).lastrowid
        for member, (digest, size) in key["members"].items():
            path = relative_path(f"{directory}/{member}")
            self._db.execute("INSERT INTO members(path,edition,member,sha256,size,display_name) VALUES (?,?,?,?,?,?)",
                             (path, number, member, digest, size, display[member] if display else None))
        return number

    def _finish(self, number) -> tuple[FileRef, ...]:
        rows = self._db.execute(_SELECT + " WHERE e.id=? ORDER BY m.path", (number,)).fetchall()
        refs = tuple(map(self._ref, rows))
        state = rows[0]["state"]
        if state == "pending":
            self._sync_views()
            for ref in refs:
                if ref.relative_path == ref.key:
                    self._materialize(ref)
            with self._db:
                self._db.execute("UPDATE editions SET state='confirmed' WHERE id=?", (number,))
        else:
            for ref in refs:
                if ref.key == ref.relative_path:
                    self._verify_member(ref)
        if state != "projected":
            # SQLite is authoritative. A failed projection is retried at reopen.
            receipt = {"version": LAYOUT_VERSION, "space_id": self.space_id,
                       "sequence": number, "intent": rows[0]["intent"],
                       "members": [ref.to_dict() for ref in refs]}
            self._document(f"_registry/catalog/receipts/{number // 1000:06d}/{number:09d}.json",
                           canonical_manifest_bytes(receipt))
            with self._db:
                self._db.execute("UPDATE editions SET state='projected' WHERE id=?", (number,))
        return refs

    def migrate_layout(self, names, *, apply=False):
        """Review or apply aliases for versioned or opaque public paths."""
        if type(apply) is not bool:
            raise ValueError("Expected apply=True or apply=False.")
        return migrate(self, names, apply=apply)

    def recover(self):
        """Finish interrupted groups. No scan or adoption of unregistered named files."""
        with self._mutex:
            self.ensure_open()
            self._sync_views()
            rows = self._db.execute("SELECT id FROM editions WHERE state!='projected' ORDER BY id").fetchall()
            for row in rows:
                self._finish(row["id"])
            finish_migration(self)

    def record_heads(self, scope):
        """Read the latest attempted and latest accepted immutable record snapshots."""
        with self._mutex:
            self.ensure_open()
            exists = self._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='record_heads'")
            if not exists.fetchone():
                return '', ''
            row = self._db.execute("SELECT candidate, accepted FROM record_heads WHERE scope=?",
                                   (scope,)).fetchone()
            return tuple(row) if row is not None else ('', '')

    def publish_record_snapshot(self, scope, refs, *, metadata, expected_candidate, complete):
        """Commit both pointers in one transaction. Orphan snapshots never change visibility."""
        with self._mutex:
            self.ensure_open()
            if type(complete) is not bool or not scope or not refs or any(r.role != 'records' for r in refs):
                raise ValueError('records.invalid_release')
            candidate, accepted = self.record_heads(scope)
            identity = self.snapshot(refs, metadata=dict(metadata, complete=complete, scope=scope))
            if identity == candidate:
                return identity
            if candidate != expected_candidate:
                raise ValueError('records.stale_generation')
            with self._db:
                self._db.execute('CREATE TABLE IF NOT EXISTS record_heads (scope TEXT PRIMARY KEY, '
                                 'candidate TEXT NOT NULL, accepted TEXT NOT NULL)')
                self._db.execute('INSERT OR REPLACE INTO record_heads VALUES (?, ?, ?)',
                                 (scope, identity, identity if complete else accepted))
            return identity

    def snapshot(self, refs, *, metadata: Mapping) -> str:
        """Freeze an ordered set of confirmed inputs together with its selection evidence."""
        with self._mutex:
            self.ensure_open()
            members = {}
            for ref in refs:
                self.verify(ref)
                members[ref.key] = ref.to_dict()
            if not isinstance(metadata, Mapping):
                raise ValueError("Expected snapshot metadata")
            data = canonical_manifest_bytes({"version": LAYOUT_VERSION, "space_id": self.space_id,
                                             "metadata": metadata, "members": list(members.values())})
            snapshot_id = sha256(data).hexdigest()
            self._document(self._snapshot_path(snapshot_id), data)
            with self._db:
                self._db.execute("INSERT OR IGNORE INTO snapshots VALUES (?,?)", (snapshot_id, data))
            return snapshot_id

    @staticmethod
    def _snapshot_path(snapshot_id):
        return f"_registry/catalog/snapshots/{snapshot_id[:2]}/{snapshot_id}.json"

    def snapshot_info(self, snapshot_id: str) -> dict:
        with self._mutex:
            self.ensure_open()
            row = self._db.execute("SELECT manifest FROM snapshots WHERE id=?", (snapshot_id,)).fetchone()
            if row is None:
                raise KeyError(snapshot_id)
            data = self._read_document(self._snapshot_path(snapshot_id), len(row["manifest"]))
            if sha256(data).hexdigest() != snapshot_id or data != row["manifest"]:
                raise ValueError("Snapshot identity mismatch")
            result = json.loads(data)
            if result["space_id"] != self.space_id or result["version"] != LAYOUT_VERSION:
                raise ValueError("Foreign or incompatible snapshot")
            return result

    def inspect_snapshot(self, snapshot_id: str) -> tuple[FileRef, ...]:
        """Resolve the authenticated inventory without reading or repairing member files."""
        with self._mutex:
            refs = []
            for item in self.snapshot_info(snapshot_id)["members"]:
                ref = self.member(item.get("key", item["relative_path"]))
                if not self._same_member(ref, item):
                    raise ValueError("Snapshot member mismatch")
                refs.append(ref)
            return tuple(refs)

    def load_snapshot(self, snapshot_id: str) -> tuple[FileRef, ...]:
        with self._mutex:
            refs = self.inspect_snapshot(snapshot_id)
            for ref in refs:
                self.verify(ref)
            return refs


def open_idle_catalog(path):
    """Open only an existing idle inventory. Caller holds the ownership anchor."""
    return sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1',
                           uri=True, check_same_thread=False)
