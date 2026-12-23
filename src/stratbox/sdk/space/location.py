"""An external data directory and a separate, scope-specific local writer."""
from __future__ import annotations

from copy import copy
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from contextlib import contextmanager
from threading import RLock

from stratbox.shared.data.space.layout import DATA_ROLES, check_members
from .coordination import wait_for_owner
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
    check: object = field(default=None, repr=False)
    identity: tuple = field(init=False, repr=False)

    def __post_init__(self):
        if not str(self.path).strip() or not Path(self.path).is_absolute():
            raise ValueError("directory.absolute_root_required")
        root = Path(self.path).resolve(strict=True)
        if not root.is_dir():
            raise NotADirectoryError("directory.host_unavailable")
        if root == root.parent or root != Path(self.path) or self.check is not None and not callable(self.check):
            raise ValueError("directory.invalid_grant")
        object.__setattr__(self, "path", root)
        info = root.stat()
        object.__setattr__(self, "identity", (info.st_dev, info.st_ino))

    def revalidate(self):
        if self.check is not None and self.check() is not True:
            raise PermissionError("directory.grant_revoked")
        info = self.path.stat()
        if (self.path.resolve(strict=True) != self.path or not self.path.is_dir()
                or (info.st_dev, info.st_ino) != self.identity):
            raise PermissionError("directory.host_changed")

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
                 publication="auto", roles=None, intake=True, partial="sources", state_guard=None):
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
        self.published_paths = ()
        self.imported = 0
        self._publishing = RLock()
        self._state_guard = state_guard
        if state_guard is not None:
            state_guard()
        self.state = Path(state).expanduser().resolve()
        if state_guard is not None and self.state != Path(state):
            raise ValueError("directory.invalid_state")
        with self.connect() as directory:
            self.identity = self._identity(directory)
        self._task = None
        self.require_primary = False
        self._claims = None
        self._scope = self.state / self.identity
        self.cache = self._scope / "data"
        self.journal = self._scope / "journal"
        self.check_state()

    def check_state(self):
        """Revalidate a guarded workspace before opening locks, journals or cached data."""
        if self._state_guard is not None:
            self._state_guard()
            items = (self.cache, self.journal, self.cache.parent / "task.lock", self._scope / "publication.lock")
            try:
                if any(not item.is_relative_to(self.state) or item.resolve() != item for item in items):
                    raise ValueError
            except (OSError, ValueError, RuntimeError):
                from stratbox.sdk.launch_settings import LaunchError
                raise LaunchError("STATE_CHANGED", "Проверьте рабочий каталог, блокировки и журнал.") from None
        return self._state_guard is not None

    def for_task(self, task, *, require_primary=False):
        """Keep separate local writers while preserving the remote scope and rights."""
        from stratbox.sdk.analytical.catalog import TASKS

        if type(task) is not str or task not in TASKS:
            raise ValueError("directory.invalid_task")
        if self._task == task and self.require_primary == require_primary:
            return self
        bound = copy(self)
        bound._task = task
        bound.require_primary = require_primary
        bound._claims = None
        work = self._scope / "tasks" / task
        bound.cache, bound.journal = work / "data", work / "journal"
        bound.last, bound.imported = None, 0
        bound.published_paths = ()
        bound._publishing = RLock()
        return bound

    @contextmanager
    def _guarded_owner(self, lock):
        self.check_state()
        with lock:
            self.check_state()
            yield

    def acquire_task(self, timeout=3600):
        """Hold across review, execution, optional replay and resource close."""
        self.check_state()
        lock = wait_for_owner(self.cache.parent / "task.lock", timeout=timeout)
        return self._guarded_owner(lock) if self._state_guard is not None else lock

    def _publication_lock(self, timeout=3600):
        # Only coordinates processes sharing private state. Remote conditional
        # creation remains mandatory even while the local owner holds this lock.
        self.check_state()
        lock = wait_for_owner(self._scope / "publication.lock", timeout=timeout, label="publication")
        return self._guarded_owner(lock) if self._state_guard is not None else lock

    @staticmethod
    def _check_writer(directory):
        if not all(callable(getattr(directory, key, None)) for key in ("ensure_parent", "write_new")):
            raise PermissionError("directory.write_unavailable")
        if callable(getattr(directory, "check_writer", None)):
            if directory.check_writer() is False:
                raise PermissionError("directory.write_unavailable")

    def check_access(self, *, write=False):
        """Check scope and granted capabilities without writing a probe file."""
        if type(write) is not bool:
            raise TypeError("directory.invalid_access_request")
        if write and self.publication == "never":
            raise PermissionError("directory.publication_forbidden")
        with self.connect() as directory:
            self._check(directory)
            if not all(callable(getattr(directory, name, None)) for name in ("stat", "listdir", "open_read")):
                raise PermissionError("directory.read_unavailable")
            if write:
                self._check_writer(directory)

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
        self.check_state()
        if self.identity != self._identity(directory):
            raise ValueError("directory.scope_changed")
        if directory.check_root() is False:
            raise PermissionError("directory.read_unavailable")

    def prepare(self):
        with self.connect() as directory:
            self._check(directory)
        if self.cache.resolve() != self.cache or self.journal.resolve() != self.journal:
            raise ValueError("directory.invalid_state")
        self.cache.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.check_state()
        self.imported = 0
        return self.cache

    def refresh(self, space):
        if space.root != self.cache:
            raise ValueError("directory.foreign_cache")
        # Only the release list needs the local publication fence. A reader
        # then restores that immutable selection without blocking another task.
        self._claims = None
        releases = self.releases()
        self.imported = 0
        if releases:
            collections = None
            if self._task is not None:
                from .intake.task_sources import source_collections
                collections = source_collections(space, self._task)
            with self.connect() as directory:
                self._check(directory)
                self.imported = restore(space, directory, releases=releases, collections=collections)
        return self.imported

    def releases(self):
        with self._publication_lock(), self.connect() as directory:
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
            info = directory.stat(folder)
            if info is None:
                return ()
            if not info.is_dir or info.is_symlink:
                raise ValueError("directory.invalid_folder")
            names = tuple(listing(directory))
            if self._claims is None or self._claims[0] != names:
                paths = frozenset(i["path"] for name in names
                                  for group in read_release(directory, name)["groups"] for i in group["members"])
                self._claims = names, paths
            claimed = self._claims[1]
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

    def inspect_original(self, path):
        """Read a single explicitly requested candidate without importing it."""
        folder, _, _ = visible(path).rpartition("/")
        if (not self.intake or not path.startswith("originals/")
                or path not in {name for name, *_ in self.candidates(folder)}):
            raise ValueError("directory.invalid_selection")
        with self.connect() as directory:
            self._check(directory)
            actual = observed(directory, path, 256 * 1024**2)
            return actual.size, actual.sha256

    @contextmanager
    def review_originals(self, space, target, paths, *, issues=None, asset_id=None, expected=None):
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
                        actual = observed(directory, path, 256 * 1024**2, out)
                        if expected is not None and expected.get(path) != (actual.size, actual.sha256):
                            raise ValueError("directory.manual_input_changed")
            yield space.plan_import(target, Path(tmp).resolve(), issues=issues, asset_id=asset_id)

    def reports(self):
        """Local attempt summaries, restricted to this scope."""
        self.check_state()
        if self.journal.resolve() != self.journal:
            raise ValueError("directory.invalid_state")
        for path in self.journal.glob("*.json"):
            if len(path.stem) == 64 and not path.is_symlink():
                doc = json.loads(path.read_bytes())
                if doc.get("attempt") == path.stem:
                    yield Publication(**doc)

    def _record(self, report):
        self.check_state()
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
        self.published_paths = ()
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
            required = ()
            if self.require_primary and result.outcome == "succeeded":
                required = self._required(space, result, refs)
            return self._publish(space, result, refs, required)
        if not automatic:
            raise ValueError(reason)
        # This is a local decision, without a transfer attempt or a remote
        # side effect. Keep the successful computation available to its caller.
        self.last = Publication(result.run_id, "", "skipped", len(refs), 0, 0, 0, 0,
                                "selection", 0, 0, {"code": reason})
        return self.last

    def _required(self, space, result, refs):
        """Constrain the receipt's goal assignments to the selected task and edition."""
        from stratbox.sdk.analytical.catalog import TASKS
        role = TASKS[self._task].output
        if (result.manifest["task"]["name"] != self._task
                or result.manifest["outcome"].get("coverage") not in ("complete", "not_applicable")):
            raise ValueError("directory.unconfirmed_goal")
        required = tuple(result.primary())
        admitted = {(r.key, r.relative_path, r.sha256, r.size) for r in refs}
        if (not required or any(r.role != role or
                (r.key, r.relative_path, r.sha256, r.size) not in admitted for r in required)):
            raise ValueError("directory.missing_primary")
        from stratbox.actions.products.regional_mart.contracts import PERIOD_PROFILES
        if self._task == "regional_mart" and required[0].prefix.split("/")[-1] in PERIOD_PROFILES:
            from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES
            from stratbox.actions.products.regional_mart.periods.publication import check_edition
            products = result.product_refs
            index = check_edition(space.store, products)
            books = set(BOOK_NAMES.values())
            required = tuple(r for r in required if r.member in books)
            if (len(required) != len(books) or {r.member for r in required} != books
                    or index["outcome"]["execution"] != "succeeded"
                    or index["input_snapshot"] != result.manifest.get("input_snapshot")):
                raise ValueError("directory.incomplete_edition")
        return required

    def _publish(self, space, result, refs, required=()):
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
            with self._publication_lock(), self.connect() as directory:
                self._check(directory)
                receiver = DirectoryReceiver(directory, refs, self.conflict, self.emit)
                step = "capabilities"
                self._check_writer(directory)
                step = "journal"
                db = TransferJournal(space.root, self.journal, create=True)
                plan = db.load_plan(space.space_id, attempt, required=False)
                if plan is not None:
                    handoff = space.resume_transfer(receiver, journal=self.journal,
                                                    plan=plan, lifetime=86400)
                else:
                    with space.export_files(frozen, lifetime=86400) as lease:
                        plan = lease.plan_send(receiver, target="space", journal=self.journal,
                                               level="delivered", attempt_id=attempt)
                        handoff = lease.send(receiver, plan=plan, journal=self.journal)
                # A concurrent creator proved a non-write. Reopen the original
                # one-pass offer with the same journal and inspect the winner
                # before accepting matching bytes or creating a version.
                collisions = set()
                while (handoff.status == "rejected" and receiver.collision is not None
                       and receiver.collision not in collisions):
                    self._check(directory)
                    if directory.stat(receiver.collision) is None:
                        break
                    collisions.add(receiver.collision)
                    receiver.collision = receiver.failure = None
                    self._check_writer(directory)
                    handoff = space.resume_transfer(receiver, journal=self.journal,
                                                    plan=plan, lifetime=86400)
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
                if (receiver.verified != set(receiver.ids) or set(receiver.routes) != receiver.verified
                        or len(set(receiver.routes.values())) != len(refs)):
                    raise ValueError("directory.incomplete_confirmation")
                details = {}
                step = "seal"
                if result.outcome == "succeeded":
                    self._check(directory)
                    self._check_writer(directory)
                    release = seal(directory, describe(space, refs, receiver.routes))
                    if self.require_primary:
                        details = {"release": release,
                                   "primaries": [receiver.routes[r.relative_path] for r in required],
                                   "routes": dict(receiver.routes)}
                status = "confirmed" if result.outcome == "succeeded" else "partial"
                self.published_paths = tuple(sorted(receiver.routes.values()))
                step = "complete"
            return record(details)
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
