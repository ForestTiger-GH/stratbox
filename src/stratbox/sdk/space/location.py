"""An external data directory and a separate, scope-specific local writer."""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from contextlib import contextmanager
from threading import RLock

from stratbox.shared.data.space.layout import DATA_ROLES, check_members
from .results.shared_directory import (
    observed, visible,
    DirectoryReceiver, Publication, PublicationError, diagnostic, digest,
)
from .results.shared_index import describe, listing, preview, read_release, restore, seal
from .results.transfer_journal import TransferJournal


@dataclass(frozen=True)
class HostRoot:
    """An existing host directory which may also hold unrelated user files."""
    path: Path

    def __post_init__(self):
        if not str(self.path).strip() or not Path(self.path).is_absolute():
            raise ValueError("directory.absolute_root_required")
        root = Path(self.path).resolve(strict=True)
        if not root.is_dir():
            raise NotADirectoryError("directory.host_unavailable")
        object.__setattr__(self, "path", root)

    def __str__(self):
        return str(self.path)


def _allowed_roles(roles):
    if isinstance(roles, (str, bytes, dict)):
        raise ValueError("directory.invalid_roles")
    try:
        allowed = frozenset(roles)
    except TypeError:
        raise ValueError("directory.invalid_roles") from None
    if not allowed or not allowed.issubset(DATA_ROLES):
        raise ValueError("directory.invalid_roles")
    return allowed


def _complete_editions(store, refs):
    """Check all public companions once per edition. Never widen a selection."""
    keys = {ref.key for ref in refs}
    checked = set()
    for ref in refs:
        if ref.key in checked:
            continue
        for member in store.edition_members(ref):
            if member.relative_path.startswith(".stratbox/"):
                # Private product evidence stays local even in a full release.
                if store.probe(member) not in ("ready", "restorable"):
                    raise ValueError("directory.invalid_evidence")
            elif member.key not in keys:
                return False
            checked.add(member.key)
    return True


class SharedRoot:
    """Revalidate the selected resource on each use.

    connect() returns a context manager for a rooted adapter with a stable
    opaque scope_id, check_root, stat, listdir, open_read, ensure_parent and
    write_new. write_new is forbidden to overwrite a competing object.

    publication="manual" requires an explicit publish call. "never" also
    forbids that call. roles limits both paths. intake=False skips automatic
    restoration on open. partial="sources" allows unsealed source groups
    from partial runs, while "never" keeps every partial result local.
    """

    def __init__(self, connect, *, state, conflict="version", emit=None,
                 publication="auto", roles=None, intake=True, partial="sources"):
        if conflict not in ("stop", "version"):
            raise ValueError("directory.invalid_conflict_policy")
        if publication not in ("auto", "manual", "never"):
            raise ValueError("directory.invalid_publication_policy")
        if partial not in ("sources", "never"):
            raise ValueError("directory.invalid_partial_policy")
        if type(intake) is not bool:
            raise ValueError("directory.invalid_intake_policy")
        self._roles = _allowed_roles(DATA_ROLES if roles is None else roles)
        self._publication, self._intake, self._partial = publication, intake, partial
        self.connect, self.conflict, self.emit = connect, conflict, emit
        self.last = None
        self.imported = 0
        self._publishing = RLock()
        self.state = Path(state).expanduser().resolve()
        with self.connect() as directory:
            self.identity = self._identity(directory)
        self.cache = self.state / self.identity / "data"
        self.journal = self.state / self.identity / "journal"

    @property
    def publication(self):
        return self._publication

    @property
    def roles(self):
        return self._roles

    @property
    def intake(self):
        return self._intake

    @property
    def partial(self):
        return self._partial

    @staticmethod
    def _identity(directory):
        if not isinstance(directory.scope_id, str) or not directory.scope_id.strip():
            raise ValueError("directory.invalid_scope")
        return digest(["scope-v1", directory.scope_id])

    def __str__(self):
        return "shared/" + self.identity[:12]

    def _check(self, directory):
        if self.identity != self._identity(directory):
            raise ValueError("directory.scope_changed")
        directory.check_root()

    def prepare(self):
        with self.connect() as directory:
            self._check(directory)
        if self.cache.resolve() != self.cache or self.journal.resolve() != self.journal:
            raise ValueError("directory.invalid_state")
        self.cache.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.imported = 0
        return self.cache

    def refresh(self, space):
        if space.root != self.cache:
            raise ValueError("directory.foreign_cache")
        with self.connect() as directory:
            self._check(directory)
            self.imported = restore(space, directory)
            return self.imported

    def releases(self):
        with self.connect() as directory:
            self._check(directory)
            return tuple(listing(directory))

    def inventory(self, release):
        with self.connect() as directory:
            self._check(directory)
            return read_release(directory, release)

    def candidates(self, folder):
        """Show unmanaged files only. A matching name is never an admission."""
        folder = visible(folder)
        if folder.split("/")[0] not in DATA_ROLES:
            raise ValueError("directory.invalid_folder")
        with self.connect() as directory:
            self._check(directory)
            claimed = {i["path"] for name in listing(directory)
                       for group in read_release(directory, name)["groups"] for i in group["members"]}
            result = []
            for name in directory.listdir(folder):
                if "/" in name or name.startswith("."):
                    continue
                path = visible(folder + "/" + name)
                if path in claimed:
                    continue
                info = directory.stat(path)
                if info and info.is_file and not info.is_symlink:
                    result.append((path, info.size, "needs_review"))
            return tuple(sorted(result))

    @contextmanager
    def review_originals(self, space, target, paths, *, issues=None, asset_id=None):
        """Use space.import_originals(plan) inside this context after approval."""
        paths = tuple(paths)
        names = [visible(p).split("/")[-1] for p in paths]
        if (space.root != self.cache or not names or len(names) > 1024
                or any(not p.startswith("originals/") for p in paths)):
            raise ValueError("directory.invalid_selection")
        check_members(names)
        with TemporaryDirectory(prefix="stratbox-review-") as tmp:
            with self.connect() as directory:
                self._check(directory)
                for path, name in zip(paths, names):
                    with (Path(tmp) / name).open("xb") as out:
                        observed(directory, path, 256 * 1024**2, out)
            yield space.plan_import(target, Path(tmp).resolve(), issues=issues, asset_id=asset_id)

    def reports(self):
        """Local attempt summaries, restricted to this scope."""
        if self.journal.resolve() != self.journal:
            raise ValueError("directory.invalid_state")
        for path in self.journal.glob("*.json"):
            if len(path.stem) == 64 and not path.is_symlink():
                doc = json.loads(path.read_bytes())
                if doc.get("attempt") == path.stem:
                    yield Publication(**doc)

    def _record(self, report):
        self.last = report
        self.journal.mkdir(mode=0o700, parents=True, exist_ok=True)
        with NamedTemporaryFile("w", dir=self.journal, delete=False) as out:
            json.dump(vars(report), out)
        os.replace(out.name, self.journal / (report.attempt + ".json"))

    def publish(self, space, result, *, roles=None, primary=False):
        """Publish the exact selection. Callers may only narrow the root's roles."""
        if self.publication == "never":
            raise PermissionError("directory.publication_forbidden")
        if type(primary) is not bool:
            raise ValueError("directory.invalid_primary")
        wanted = self.roles if roles is None else _allowed_roles(roles)
        if not wanted <= self.roles:
            raise PermissionError("directory.roles_forbidden")
        if result.outcome == "partial" and self.partial == "never":
            raise PermissionError("directory.partial_forbidden")
        with self._publishing:
            return self._select(space, result, wanted, primary, automatic=False)

    def _after_run(self, space, result):
        if self.publication == "auto" and result.outcome in ("succeeded", "partial"):
            # Staging takes the space gate on a worker. Completion must run
            # outside that gate and serialize only the publication itself.
            with self._publishing:
                return self._select(space, result, self.roles, False, automatic=True)

    def _select(self, space, result, wanted, primary, *, automatic):
        if result.store is not space.store or result.outcome not in ("succeeded", "partial"):
            raise ValueError("directory.unconfirmed_run")
        self.last = None
        selected = result.primary() if primary else result.selection
        refs = tuple(r for r in selected if getattr(r, "role", None) in wanted
                     and not r.relative_path.startswith(".stratbox/")
                     and (result.outcome == "succeeded" or r.role != "wiki"))
        if result.outcome == "partial" and self.partial == "never":
            reason = "directory.partial_forbidden"
        elif not refs:
            reason = "directory.no_public_files"
        elif not _complete_editions(space.store, refs):
            reason = "directory.incomplete_edition"
        else:
            return self._publish(space, result, refs)
        if not automatic:
            raise ValueError(reason)
        # This is a local decision, without a transfer attempt or a remote
        # side effect. Keep the successful computation available to its caller.
        self.last = Publication(result.run_id, "", "skipped", len(refs), 0, 0, 0, 0,
                                "selection", 0, 0, {"code": reason})
        return self.last

    def _publish(self, space, result, refs):
        check_members([visible(r.relative_path) for r in refs])
        if result.outcome == "succeeded":
            preview(space, refs)
        frozen = space.freeze(refs, mode="tree")
        attempt = digest([space.space_id, self.identity, self.conflict, frozen.digest])
        receiver = None
        confirmed, step, status, uncertain = 0, "root", "failed", 0

        def record(details):
            written = len(receiver.writes) if receiver else 0
            routes = receiver.routes if receiver else {}
            report = Publication(result.run_id, attempt, status, len(refs), confirmed,
                written, max(0, confirmed - written), sum(k != v for k, v in routes.items()),
                step, receiver.ordinal if receiver else 0, uncertain, details)
            self._record(report)
            return report

        try:
            with self.connect() as directory:
                self._check(directory)
                receiver = DirectoryReceiver(directory, refs, self.conflict, self.emit)
                step = "capabilities"
                if callable(getattr(directory, "check_writer", None)):
                    directory.check_writer()
                step = "journal"
                db = TransferJournal(space.root, self.journal, create=True)
                previous = db.load_plan(space.space_id, attempt, required=False)
                if previous is not None:
                    handoff = space.resume_transfer(receiver, journal=self.journal,
                                                    plan=previous, lifetime=86400)
                else:
                    with space.export_files(frozen, lifetime=86400) as lease:
                        plan = lease.plan_send(receiver, target="space", journal=self.journal,
                                               level="delivered", attempt_id=attempt)
                        handoff = lease.send(receiver, plan=plan, journal=self.journal)
                confirmed = len(handoff.confirmed)
                step = receiver.step
                if handoff.status != "confirmed":
                    status = handoff.status
                    uncertain = int(status == "unknown")
                    raise PublicationError(record(receiver.failure or {"error": "directory.reconcile"}))
                # Journal receipts describe an earlier point in time. Recheck
                # every previously confirmed file before advertising a release.
                step = "verify_prior"
                for index, name in enumerate(handoff.confirmed, 1):
                    if name not in receiver.verified:
                        receiver.ordinal = index
                        path, state = receiver.resolve(name)
                        if state != "same":
                            raise ValueError("directory.remote_changed")
                        receiver.routes[name] = path
                        receiver.verified.add(name)
                step = "seal"
                if result.outcome == "succeeded":
                    seal(directory, describe(space, refs, receiver.routes))
                status = "confirmed" if result.outcome == "succeeded" else "partial"
                step = "complete"
            return record({})
        except PublicationError:
            raise
        except Exception as exc:
            if receiver is not None:
                confirmed = len(receiver.verified)
                if step not in ("seal", "verify_prior") and receiver.step != "plan":
                    step = receiver.step
            if step == "seal":
                status = "unpublished"
            else:
                status = "failed"
            raise PublicationError(record(diagnostic(exc))) from None
