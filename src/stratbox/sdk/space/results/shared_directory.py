"""Publish full data-space paths using the normal transfer journal.

The directory adapter owns resource mapping and conditional creation. It
never receives a local catalog file or a path from another provider.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import PurePosixPath
import re

from stratbox.core.storage.filestore import MutationRejected
from stratbox.shared.data.space.layout import relative_path
from stratbox.shared.data.space.transfer import HandoffEvidence, coverage_digest
from stratbox.shared.identity import ByteIdentity, canonical_manifest_bytes


def digest(value):
    return sha256(canonical_manifest_bytes(value)).hexdigest()


def visible(name):
    parts = relative_path(name).split("/")
    if any(p.startswith(".") or not p.isprintable() for p in parts):
        raise ValueError("directory.invalid_path")
    return name


def versioned(name, checksum):
    file = PurePosixPath(name)
    return visible(str(file.with_name(file.stem + "--" + checksum[:12] + file.suffix)))


def diagnostic(exc):
    """No exception strings, raw addresses, backend details or user names."""
    info = {"error": "directory.failure"}
    seen = set()
    for _ in range(8):
        if exc is None or id(exc) in seen:
            break
        seen.add(id(exc))
        for key in ("errno", "ntstatus", "original_errno"):
            number = getattr(exc, key, None)
            if isinstance(number, int):
                info.setdefault(key, number if key == "errno" else f"0x{number & 0xffffffff:08X}")
        for key in ("code", "operation"):
            value = getattr(exc, key, None)
            if isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9_.]{0,62}", value):
                info.setdefault(key, value)
        if "code" not in info and exc.args and isinstance(exc.args[0], str):
            if re.fullmatch(r"(?:storage|directory)\.[a-z_]{1,55}", exc.args[0]):
                info["code"] = exc.args[0]
        if "type" not in info:
            name = type(exc).__name__
            info["type"] = name if name.isidentifier() and len(name) < 60 else "Error"
        exc = exc.__cause__ or exc.__context__
    return info


@dataclass(frozen=True)
class Publication:
    run_id: str
    attempt: str
    status: str
    total: int
    confirmed: int
    written: int
    matched: int
    versions: int
    step: str
    ordinal: int
    uncertain: int
    details: dict

    @property
    def remaining(self):
        return self.total - self.confirmed

    @property
    def pending(self):
        return max(0, self.remaining - int(self.ordinal > self.confirmed))


class PublicationError(RuntimeError):
    def __init__(self, report):
        self.report = report
        super().__init__(f"directory.{report.status} · {report.step} · "
                         f"{report.confirmed}/{report.total} · {report.details}")


def observed(directory, name, size, sink=None):
    """Read to EOF with a strict limit. A midstream error is never absence."""
    checksum = sha256()
    count = 0
    with directory.open_read(visible(name)) as stream:
        while chunk := stream.read(1024 * 1024):
            count += len(chunk)
            if count > size:
                raise ValueError("directory.size_changed")
            checksum.update(chunk)
            if sink is not None:
                sink.write(chunk)
    return ByteIdentity(checksum.hexdigest(), count)


class DirectoryReceiver:
    atomic_batch = False
    # Evidence is an observed byte match. Do not promise permanent custody.
    supported_levels = frozenset({"delivered"})

    def __init__(self, directory, refs, conflict, emit):
        self.directory, self.emit = directory, emit
        self.ids = {r.relative_path: ByteIdentity(r.sha256, r.size) for r in refs}
        self.scope_id = digest(("directory-v1", directory.scope_id, conflict))
        self.conflict = conflict
        self.step, self.ordinal, self.failure = "plan", 0, {}
        self.writes, self.verified, self.tried = set(), set(), set()
        self.routes = {}
        self.collision = None

    def precondition(self, target, member):
        # A stable conditional request: accept matching bytes or create a missing
        # object, never replace one. Evaluate under the actual write grant.
        if target != "space" or member not in self.ids:
            raise ValueError("directory.unbound")
        return digest([self.scope_id, target, member, self.ids[member].sha256])

    def _inspect(self, path, identity):
        self.step = "stat_file"
        info = self.directory.stat(visible(path))
        if info is None:
            return "absent"
        if not info.is_file or info.is_symlink:
            raise MutationRejected("directory.not_file")
        if info.size is not None and info.size != identity.size:
            return "different"
        self.step = "read_existing"
        return "same" if observed(self.directory, path, max(identity.size, info.size or 0)) == identity else "different"

    def resolve(self, name):
        identity = self.ids[name]
        path = name
        state = self._inspect(path, identity)
        if state == "different":
            if self.conflict != "version":
                self.step = "conflict"
                raise MutationRejected("directory.conflict")
            path = versioned(name, identity.sha256)
            if path.casefold() in {key.casefold() for key in self.ids}:
                raise MutationRejected("directory.name_collision")
            state = self._inspect(path, identity)
            if state == "different":
                self.step = "version_conflict"
                raise MutationRejected("directory.conflict")
        return path, state

    def _confirm(self, intent, path):
        name = intent.member
        identity = self.ids[name]
        proof = coverage_digest(((name, identity.sha256, identity.size),))
        if proof != intent.coverage_digest or intent.size != identity.size:
            raise ValueError("directory.intent_changed")
        self.routes[name] = path
        self.verified.add(name)
        self.step = "verified"
        count = len(self.verified)
        if self.emit and (count == 1 or count % 10 == 0 or count == len(self.ids)):
            self.emit(count, len(self.ids))
        return HandoffEvidence(intent, digest([intent.effect_id, path, proof]), "delivered",
                               proof, identity.size)

    def send(self, intent, payload):
        name = intent.member
        self.ordinal = intent.ordinal + 1
        try:
            if intent.expected_token != self.precondition(intent.target, name):
                raise MutationRejected("directory.intent_changed")
            path, state = self.resolve(name)
            if state == "same":
                for _ in payload.chunks(name):
                    pass
            else:
                self.step = "check_parent"
                parent = self.directory.stat(path.rpartition("/")[0])
                if parent is not None and (not parent.is_dir or parent.is_symlink):
                    raise MutationRejected("directory.not_directory")
                self.step = "mkdir"
                if parent is None:
                    self.directory.ensure_parent(path)
                self.step = "create"
                self.tried.add(name)
                try:
                    self.directory.write_new(path, payload.chunks(name))
                    self.writes.add(name)
                except PermissionError as exc:
                    self.failure = diagnostic(exc)
                    raise MutationRejected("directory.access_denied") from None
                except FileExistsError:
                    # Only a proven create collision may request a fresh
                    # one-pass offer. Uncertain writes remain lookup-only.
                    self.tried.discard(name)
                    self.collision = path
                    raise MutationRejected("directory.concurrent_creation") from None
                self.step = "verify_write"
                if observed(self.directory, path, self.ids[name].size) != self.ids[name]:
                    raise OSError("directory.verification_failed")
            return self._confirm(intent, path)
        except Exception as exc:
            self.failure = self.failure or diagnostic(exc)
            if name not in self.tried and not isinstance(exc, MutationRejected):
                raise MutationRejected("directory.before_write") from None
            raise

    def lookup(self, intent):
        self.ordinal = intent.ordinal + 1
        try:
            if intent.expected_token != self.precondition(intent.target, intent.member):
                raise ValueError("directory.intent_changed")
            path, state = self.resolve(intent.member)
            if state == "same":
                return self._confirm(intent, path)
            self.step = "reconcile"
            return None
        except Exception as exc:
            self.failure = diagnostic(exc)
            raise
