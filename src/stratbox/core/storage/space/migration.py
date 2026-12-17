"""Explicit, restartable switch from versioned physical paths to current views."""
from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import PurePosixPath

from stratbox.shared.identity import ByteIdentity


@dataclass(frozen=True)
class LayoutChange:
    key: str
    relative_path: str
    state: str
    reason: str = ""


def _check(store, ref, current):
    expected = ByteIdentity(ref.sha256, ref.size)
    # The retained object is the recovery source, even for an old revision.
    store._verify_member(ref, f".stratbox/objects/{ref.sha256[:2]}/{ref.sha256}")
    store._inspect_view(ref.key, expected, None)
    if current:
        row = store._db.execute("SELECT active FROM publication_views WHERE alias=?",
                                (ref.relative_path.casefold(),)).fetchone()
        previous = None
        if row:
            owner = store.member(row["active"])
            if (owner.prefix != ref.prefix or owner.relative_path != ref.relative_path
                    or owner.metadata.get("issue") != ref.metadata.get("issue")):
                raise FileExistsError("Another publication owns this address.")
            previous = ByteIdentity(owner.sha256, owner.size)
        store._inspect_view(ref.relative_path, expected, previous)


def migrate(store, changes, *, apply):
    """Validate the entire move before recording a single durable intent."""
    with store._mutex:
        store.ensure_open()
        groups = {}
        views = []
        aliases = set()
        names = []
        for ref, display in changes:
            ref = store._require(ref)
            if ref.display_name is not None or ref.key != ref.relative_path:
                raise ValueError("Only unprojected catalog members can be migrated.")
            mapped = replace(ref, display_name=display)
            group = (ref.role, ref.prefix)
            if group not in groups:
                groups[group] = {r.key for r in store._current_group(*group)}
            active = ref.key in groups[group]
            state, reason = ("project" if active else "archive"), ""
            try:
                _check(store, mapped, active)
                if active:
                    alias = mapped.relative_path.casefold()
                    if alias in aliases:
                        raise FileExistsError("Duplicate public name.")
                    aliases.add(alias)
            except (OSError, ValueError) as error:
                state, reason = "conflict", str(error)
            views.append(LayoutChange(ref.key, mapped.relative_path, state, reason))
            names.append((display, ref.key))
        if apply and names:
            blocked = [item for item in views if item.state == "conflict"]
            if blocked:
                raise FileExistsError(f"Layout conflict at {blocked[0].key}: {blocked[0].reason}")
            with store._db:
                store._db.executemany("UPDATE members SET display_name=? WHERE path=?", names)
                store._db.executemany("INSERT INTO migrated_paths VALUES (?)", ((key,) for _, key in names))
                for role, prefix in groups:
                    store._plan_current(role, prefix)
            store._sync_views()
            finish_migration(store)
        return tuple(views)


def finish_migration(store):
    """Retire only verified old names after the catalog switch, including on reopen."""
    rows = store._db.execute(
        "SELECT t.path, m.sha256, m.size, e.role FROM migrated_paths t JOIN members m ON m.path=t.path "
        "JOIN editions e ON e.id=m.edition").fetchall()
    if not rows:
        return
    parents = set()
    for row in rows:
        path = row["path"]
        store._retire(path, ByteIdentity(row["sha256"], row["size"]))
        old = PurePosixPath(path)
        # Keep collection roots, unrelated files, and user-owned directories.
        limit = 5 if row["role"] == "readables" else 2
        parents.update(p for p in old.parents if len(p.parts) > limit)
    for folder in sorted(parents, key=lambda p: len(p.parts), reverse=True):
        try:
            store.checked(folder.as_posix()).rmdir()
        except OSError:
            pass  # Only empty historical directories are disposable.
    with store._db:
        store._db.execute("DELETE FROM migrated_paths")
