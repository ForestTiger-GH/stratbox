"""Current publisher and record files backed by durable, version-specific catalog keys."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.identity import ByteIdentity

from .files import LocalTree, _copy, _version
from .migration import verify_migration


class PublicationTree(LocalTree):
    """Maintain a single current file per public address and keep old bytes private."""

    def _open_views(self):
        # Extend the same index to records without rewriting earlier original receipts.
        if self._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='original_views'").fetchone():
            self._db.execute("ALTER TABLE original_views RENAME TO publication_views")
        if "display_name" not in {row["name"] for row in self._db.execute("PRAGMA table_info(members)")}:
            self._db.execute("ALTER TABLE members ADD COLUMN display_name TEXT")
        self._db.executescript("""
            CREATE TABLE IF NOT EXISTS retiring_views (
                location TEXT PRIMARY KEY REFERENCES publication_views(location)
            );
            CREATE TABLE IF NOT EXISTS migrated_paths (
                path TEXT PRIMARY KEY REFERENCES members(path)
            );
            CREATE TABLE IF NOT EXISTS previous_aliases (
                path TEXT PRIMARY KEY REFERENCES members(path), display_name TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS publication_views (
                alias TEXT PRIMARY KEY, location TEXT UNIQUE NOT NULL, slot TEXT NOT NULL,
                active TEXT REFERENCES members(path), pending TEXT REFERENCES members(path),
                stamp TEXT
            );
            CREATE INDEX IF NOT EXISTS active_views ON publication_views(active);
            CREATE INDEX IF NOT EXISTS pending_views ON publication_views(pending) WHERE pending IS NOT NULL;
        """)

    def is_current(self, ref: FileRef) -> bool:
        with self._mutex:
            self.ensure_open()
            return ref.key == ref.relative_path or self._db.execute(
                "SELECT 1 FROM publication_views WHERE location=? AND active=?",
                (ref.relative_path, ref.key)).fetchone() is not None

    def is_projection(self, path: Path, stamp) -> bool:
        """Skip managed copies, but notice a manual replacement at the same name."""
        location = path.relative_to(self.root).as_posix()
        if location.startswith(".stratbox/technical/"):
            location = location.removeprefix(".stratbox/")
        with self._mutex:
            self.ensure_open()
            row = self._db.execute(
                "SELECT v.stamp, m.sha256, m.size FROM publication_views v "
                "JOIN members m ON m.path=v.active WHERE v.location=?", (location,)).fetchone()
            if row is None:
                return False
            if row["stamp"] == json.dumps(stamp):
                return True
            return self._files.inspect_file(str(self.checked(location))).identity == ByteIdentity(
                row["sha256"], row["size"])

    def _inspect_view(self, location, expected, previous):
        path = self.checked(location)
        if not path.exists():
            return None
        actual = self._files.inspect_file(str(path))
        if actual.identity not in (expected, previous):
            raise FileExistsError(f"Unregistered or changed file: {location}")
        return actual

    def _record_rank(self, key):
        # Include the delivery being reserved in this transaction. Rebuilding
        # an older source cannot displace a more recently delivered source.
        return tuple(self._db.execute(
            "SELECT COALESCE((SELECT MAX(d.id) FROM deliveries d "
            "WHERE d.prefix=e.prefix AND d.source=e.source),0), e.revision, e.build "
            "FROM members m JOIN editions e ON e.id=m.edition WHERE m.path=?", (key,)).fetchone())

    def _plan_views(self, refs):
        """Reserve the whole group inside the edition transaction, before visible writes."""
        seen = set()
        for ref in refs:
            location = ref.relative_path
            if ref.key == location:
                continue
            alias = location.casefold()
            slot = ref.prefix.rsplit("/", 1)[-1]
            row = self._db.execute(
                "SELECT v.*, m.sha256, m.size, m.member, e.metadata, e.prefix FROM publication_views v "
                "LEFT JOIN members m ON m.path=v.active LEFT JOIN editions e ON e.id=m.edition "
                "WHERE v.alias=?", (alias,)).fetchone()
            if alias in seen or (row and (row["location"] != location or row["slot"] != slot)):
                raise FileExistsError(f"Conflicting publication filename: {location}")
            if row and row["pending"] and row["pending"] != ref.key:
                raise ValueError(f"Recover pending file first: {location}")
            seen.add(alias)
            if row and row["active"]:
                old = json.loads(row["metadata"])
                if ref.role == 'originals' and ref.prefix.split('/')[:4] != row['prefix'].split('/')[:4]:
                    raise FileExistsError(f"Different source collections share a filename: {location}")
                if ref.role in {"readables", "technical", "wiki"}:
                    if ref.prefix != row["prefix"] or old.get("issue") != ref.metadata.get("issue"):
                        raise FileExistsError(f"Different editions share a filename: {location}")
                elif ref.role == "records":
                    if (ref.prefix != row["prefix"] or ref.member != row["member"]
                            or old.get("issue") != ref.metadata.get("issue")):
                        raise FileExistsError(f"Different records share a filename: {location}")
                    if self._record_rank(ref.key) < self._record_rank(row["active"]):
                        continue
                elif ((old.get("naming_method") or ref.metadata.get("naming_method"))
                      and old.get("issue") != ref.metadata.get("issue")):
                    raise FileExistsError(f"Naming would combine different issues: {location}. "
                                          "Use a more precise method or the original filename.")
                if not row["pending"] and row["active"] == ref.key:
                    path = self.checked(location)
                    if path.exists() and row["stamp"] == json.dumps(_version(path.lstat())):
                        continue
            previous = ByteIdentity(row["sha256"], row["size"]) if row and row["active"] else None
            self._inspect_view(location, ByteIdentity(ref.sha256, ref.size), previous)
            self._db.execute(
                "INSERT INTO publication_views(alias,location,slot,pending) VALUES(?,?,?,?) "
                "ON CONFLICT(alias) DO UPDATE SET pending=excluded.pending",
                (alias, location, slot, ref.key))

    def _plan_retirements(self, role, prefix, issue, keep):
        """A reduced edition withdraws only its own previous, unmodified members."""
        rows = self._db.execute(
            "SELECT v.location, m.sha256, m.size, e.metadata FROM editions e JOIN members m ON m.edition=e.id "
            "JOIN publication_views v ON v.active=m.path WHERE e.role=? AND e.prefix=?",
            (role, prefix))
        for row in rows:
            location = row["location"]
            if location.startswith(".stratbox/editions/"):
                continue  # Verification material belongs to this immutable edition.
            if location not in keep and json.loads(row["metadata"]).get("issue") == issue:
                self._inspect_view(location, ByteIdentity(row["sha256"], row["size"]), None)
                self._db.execute("INSERT OR IGNORE INTO retiring_views VALUES (?)", (location,))

    def _retire(self, location, identity):
        actual = self._inspect_view(location, identity, None)
        if actual and not self._files.remove_expected(actual):
            raise FileExistsError(f"File changed before retirement: {location}")

    def _retire_migrated(self, location, identity):
        # The new copy and retained object are verified. Preserve edits to
        # the superseded name for manual review, even across a crash.
        try:
            self._retire(location, identity)
        except FileExistsError:
            if self.inspect_identity(location) == identity:
                raise
            return False
        return True

    def _sync_views(self):
        """Replay a durable plan. A crash after replacement leaves an adoptable exact copy."""
        verify_migration(self)
        rows = self._db.execute(
            "SELECT v.location, p.sha256, p.size, a.sha256 AS old_sha, a.size AS old_size "
            "FROM publication_views v JOIN members p ON p.path=v.pending "
            "LEFT JOIN members a ON a.path=v.active WHERE v.pending IS NOT NULL").fetchall()
        # Each product is one replaceable set. A locked workbook must not
        # leave the other workbooks at a different edition. A hard crash,
        # in contrast, leaves durable pending rows for replay on reopen.
        pending = self._db.execute(
            "SELECT DISTINCT e.id, e.role, e.state FROM publication_views v "
            "JOIN members m ON m.path=v.pending JOIN editions e ON e.id=m.edition").fetchall() if rows else []
        undo = []
        try:
            self._apply_views(rows, undo)
        except Exception:
            if (len(pending) == 1 and pending[0]["role"] in {"wiki", "records"}
                    and pending[0]["state"] == "pending"):
                self._rollback_product(pending[0]["id"], undo)
            raise

    def _rollback_product(self, edition, undo):
        # Restore from retained bytes only if we still own the public copy.
        # If rollback itself fails, leave the durable plan for recovery.
        for location, written, previous in reversed(undo):
            if previous is None:
                self._retire(location, written)
                continue
            actual = self._inspect_view(location, written, previous)
            if actual is not None and actual.identity == previous:
                continue
            with self._files.stage_write(str(self.checked(location))) as stage:
                if _copy(self._object(previous.sha256), stage.stream) != previous:
                    raise ValueError("Retained object identity conflict")
                if not stage.commit("replace_expected_revision" if actual else "immutable",
                                    actual.revision if actual else None):
                    raise FileExistsError(f"File changed during rollback: {location}")
            self._inspect_view(location, previous, None)
        with self._db:
            self._db.execute("DELETE FROM retiring_views WHERE location IN "
                             "(SELECT v.location FROM publication_views v JOIN members m ON v.active=m.path "
                             "JOIN editions e ON e.id=m.edition WHERE e.role=(SELECT role FROM editions WHERE id=?) "
                             "AND e.prefix=(SELECT prefix FROM editions WHERE id=?))", (edition, edition))
            self._db.execute("UPDATE publication_views SET pending=NULL WHERE pending IN "
                             "(SELECT path FROM members WHERE edition=?)", (edition,))
            self._db.execute("DELETE FROM publication_views WHERE active IS NULL AND pending IS NULL")
            self._db.execute("DELETE FROM deliveries WHERE edition=?", (edition,))
            self._db.execute("DELETE FROM sightings WHERE edition=?", (edition,))
            self._db.execute("DELETE FROM members WHERE edition=?", (edition,))
            self._db.execute("DELETE FROM editions WHERE id=? AND state='pending'", (edition,))

    def _apply_views(self, rows, undo):
        stamps = []
        for row in rows:
            location = row["location"]
            identity = ByteIdentity(row["sha256"], row["size"])
            previous = ByteIdentity(row["old_sha"], row["old_size"]) if row["old_sha"] else None
            actual = self._inspect_view(location, identity, previous)
            path = self.checked(location)
            if actual is None or actual.identity != identity:
                with self._files.stage_write(str(path)) as stage:
                    if _copy(self._object(row["sha256"]), stage.stream) != identity:
                        raise ValueError("Retained object identity conflict")
                    if actual is None:
                        committed = stage.commit("immutable", None)
                    else:
                        committed = stage.commit("replace_expected_revision", actual.revision)
                if not committed:
                    raise FileExistsError(f"File changed during publication: {location}")
                undo.append((location, identity, previous))
                actual = self._files.inspect_file(str(path))
            elif previous is not None and previous != identity:
                undo.append((location, identity, previous))
            stamp = _version(self.checked(location).lstat())
            if actual.identity != identity or actual.revision != self._files.current_revision(str(path)):
                raise ValueError(f"File changed during publication: {location}")
            stamps.append((json.dumps(stamp), location))
        retired = self._db.execute(
            "SELECT t.location, m.sha256, m.size, p.path AS migrating FROM retiring_views t "
            "JOIN publication_views v ON v.location=t.location JOIN members m ON m.path=v.active "
            "LEFT JOIN migrated_paths p ON p.path=v.active").fetchall()
        for row in retired:
            old = ByteIdentity(row["sha256"], row["size"])
            if row["migrating"]:
                if not self._retire_migrated(row["location"], old):
                    continue
            else:
                self._retire(row["location"], old)
            undo.append((row["location"], None, old))
        if stamps or retired:
            # Switch the catalog as one set only after every replacement and
            # withdrawal. Recovery can replay all preceding filesystem steps.
            with self._db:
                self._db.execute("DELETE FROM retiring_views")
                self._db.executemany("DELETE FROM publication_views WHERE location=?",
                                     ((row["location"],) for row in retired))
                self._db.executemany("UPDATE publication_views SET active=pending, pending=NULL, stamp=? "
                                     "WHERE location=?", stamps)

    def _historical_path(self, ref):
        # A pinned historical revision must never overwrite the live publisher file.
        digest = sha256(ref.key.encode("utf-8")).hexdigest()
        location = f".stratbox/history/{digest}/{Path(ref.relative_path).name}"
        return self._materialize(ref, location)
