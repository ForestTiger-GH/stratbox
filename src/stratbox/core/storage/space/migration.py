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
    source_path: str | None = None


def _reserve_spelling(store, location, directories):
    """Check existing and planned path components with the catalog's case rule."""
    store.checked(location)
    parent = store.root
    for part in PurePosixPath(location).parts:
        if parent not in directories:
            names = {}
            try:
                for entry in parent.iterdir():
                    key = entry.name.casefold()
                    if names.setdefault(key, entry.name) != entry.name:
                        names[key] = None  # Two existing spellings already collide.
            except FileNotFoundError:
                pass
            directories[parent] = names
        if directories[parent].setdefault(part.casefold(), part) != part:
            raise FileExistsError(f"Case-insensitive path conflict: {location}")
        parent = parent / part


def _check(store, ref, mapped, current, directories):
    expected = ByteIdentity(ref.sha256, ref.size)
    # The retained object is the recovery source, even for an old revision.
    store._verify_member(ref, f".stratbox/objects/{ref.sha256[:2]}/{ref.sha256}")
    if store.is_current(ref):
        store._inspect_view(ref.relative_path, expected, None)
    if current:
        _reserve_spelling(store, mapped.relative_path, directories)
        row = store._db.execute("SELECT active FROM publication_views WHERE alias=?",
                                (mapped.relative_path.casefold(),)).fetchone()
        previous = None
        if row:
            owner = store.member(row["active"])
            if (owner.prefix != ref.prefix or owner.relative_path != mapped.relative_path
                    or owner.metadata.get("issue") != ref.metadata.get("issue")):
                raise FileExistsError("Another publication owns this address.")
            previous = ByteIdentity(owner.sha256, owner.size)
        store._inspect_view(mapped.relative_path, expected, previous)


def _publisher_heads(store, changes):
    """Rolling carriers keep one live revision *per publisher filename*."""
    candidates = {ref.key: replace(ref, display_name=name)
                  for ref, name in changes if ref.role == "originals"}
    if not candidates:
        return set()
    for ref in store.list("originals"):
        if ref.key != ref.relative_path and store.is_current(ref):
            candidates[ref.key] = ref
    order = store.delivery_order(candidates.values())
    heads = {}
    for ref in candidates.values():
        coordinate = ref.prefix, ref.relative_path
        rank = order.get(ref.key, 0), ref.revision, ref.key
        heads[coordinate] = max(rank, heads.get(coordinate, rank))
    return {entry[-1] for entry in heads.values()}


def pending_migration(store):
    """List the durable intent even after display names have switched."""
    rows = store._db.execute("SELECT path FROM migrated_paths ORDER BY path").fetchall()
    return tuple(store.member(row["path"]) for row in rows)


def _check_pending(store, ref, directories):
    store._verify_member(ref, f".stratbox/objects/{ref.sha256[:2]}/{ref.sha256}")
    row = store._db.execute(
        "SELECT v.pending, old.sha256, old.size FROM publication_views v "
        "LEFT JOIN members old ON old.path=v.active WHERE v.location=? AND (v.pending=? OR v.active=?)",
        (ref.relative_path, ref.key, ref.key)).fetchone()
    if row is None:
        return  # Historical revision, with no public target.
    _reserve_spelling(store, ref.relative_path, directories)
    previous = ByteIdentity(row["sha256"], row["size"]) if row["sha256"] else None
    actual = store._inspect_view(ref.relative_path, ByteIdentity(ref.sha256, ref.size), previous)
    if actual is None and not row["pending"]:
        raise ValueError(f"Unverified migration target: {ref.relative_path}")


def verify_migration(store, *, preview=False):
    """Check all pending targets before replay can change any one of them."""
    members = pending_migration(store)
    if not members:
        return ()
    bad = store.check_receipts(members)
    directories, changes = {}, []
    for ref in members:
        state, reason = "pending", "Interrupted move recorded in the catalog."
        try:
            if ref.key in bad:
                raise ValueError("Unverified migration receipt.")
            _check_pending(store, ref, directories)
        except (ValueError, OSError) as exc:
            if not preview:
                raise
            state, reason = "conflict", str(exc)
        previous = store._previous_alias(ref)
        source = previous.relative_path if previous and store.is_current(previous) else ref.key
        changes.append(LayoutChange(ref.key, ref.relative_path, state, reason, source))
    return tuple(changes)


def resume_migration(store, *, apply):
    """Review or finish the recorded plan before computing any new aliases."""
    with store._mutex:
        store.ensure_open()
        changes = verify_migration(store, preview=not apply)
        if changes and apply:
            store.recover()
        return changes


def migrate(store, changes, *, apply):
    """Validate the entire move before recording a single durable intent."""
    with store._mutex:
        store.ensure_open()
        if pending := resume_migration(store, apply=apply):
            return pending
        directories = {}
        changes = tuple(changes)
        originals = _publisher_heads(store, changes)
        groups = {}
        views = []
        aliases = set()
        names = []
        old_names = []
        live = []
        for ref, display in changes:
            ref = store._require(ref)
            if ref.key != ref.relative_path:
                if ref.role != "wiki" or store._previous_alias(ref) is not None:
                    raise ValueError("Only a legacy product alias can be shortened.")
                old_names.append((ref.key, ref.display_name))
            mapped = replace(ref, display_name=display)
            group = (ref.role, ref.prefix)
            if ref.role == "originals":
                active = ref.key in originals
                if active:
                    live.append(mapped)
            else:
                if group not in groups:
                    groups[group] = {r.key for r in store._current_group(*group)}
                active = ref.key in groups[group]
            state, reason = ("project" if active else "archive"), ""
            try:
                _check(store, ref, mapped, active, directories)
                if active:
                    alias = mapped.relative_path.casefold()
                    if alias in aliases:
                        raise FileExistsError("Duplicate public name.")
                    aliases.add(alias)
            except (OSError, ValueError) as error:
                state, reason = "conflict", str(error)
            views.append(LayoutChange(ref.key, mapped.relative_path, state, reason, ref.relative_path))
            names.append((display, ref.key))
        if apply and names:
            blocked = [item for item in views if item.state == "conflict"]
            if blocked:
                raise FileExistsError(f"Layout conflict at {blocked[0].key}: {blocked[0].reason}")
            with store._db:
                store._db.executemany("INSERT INTO previous_aliases VALUES (?,?)", old_names)
                store._db.executemany("UPDATE members SET display_name=? WHERE path=?", names)
                store._db.executemany("INSERT INTO migrated_paths VALUES (?)", ((key,) for _, key in names))
                store._plan_views(live)
                for role, prefix in groups:
                    store._plan_current(role, prefix)
            store._sync_views()
            finish_migration(store)
        return tuple(views)


def finish_migration(store):
    """Retire only verified old names after the catalog switch, including on reopen."""
    members = pending_migration(store)
    if not members:
        return
    parents = set()
    for ref in members:
        if store.probe(ref) != "ready":
            raise ValueError(f"Unverified migration target: {ref.relative_path}")
    for ref in members:
        previous = store._previous_alias(ref)
        # Existing projections are retired by the same durable publication
        # plan. Do not remove a later user file recreated at the old alias.
        if previous is None:
            store._retire_migrated(ref.key, ByteIdentity(ref.sha256, ref.size))
        old = PurePosixPath(previous.relative_path if previous else ref.key)
        limit = 2 if ref.role == "wiki" else 5
        parents.update(p for p in old.parents if len(p.parts) > limit)
    for folder in sorted(parents, key=lambda p: len(p.parts), reverse=True):
        try:
            store.checked(folder.as_posix()).rmdir()
        except OSError:
            pass  # Only empty historical directories are disposable.
    with store._db:
        store._db.execute("DELETE FROM migrated_paths")
