"""Checked local operations shared by a space owner and its receipt projections."""
from __future__ import annotations

from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import stat
from tempfile import NamedTemporaryFile

from stratbox.core.storage.filestore.local import LocalFileStore, _sync_directory
from stratbox.shared.data.space.layout import relative_path as _relative
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.identity import ByteIdentity


def _guard(path: Path) -> Path:
    for part in (path, *path.parents):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise PermissionError("Data-space paths cannot traverse links or reparse points")
    return path


def _version(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


@contextmanager
def _open_source(source):
    if isinstance(source, bytes):
        with BytesIO(source) as stream:
            yield stream, len(source)
        return
    if not isinstance(source, Path) or not source.is_absolute() or ".." in source.parts:
        raise ValueError("A publication requires bytes or an explicit absolute path")
    initial = _guard(source).lstat()
    if not stat.S_ISREG(initial.st_mode):
        raise ValueError("Expected a regular source file")
    with source.open("rb") as stream:
        if _version(os.fstat(stream.fileno())) != _version(initial):
            raise OSError("Source changed during open")
        yield stream, initial.st_size
        if not (_version(os.fstat(stream.fileno())) == _version(initial) == _version(_guard(source).lstat())):
            raise OSError("Source changed during publication")


def _copy(source, output) -> ByteIdentity:
    digest, size = sha256(), 0
    with _open_source(source) as (stream, expected):
        while chunk := stream.read(min(1024 * 1024, expected + 1 - size)):
            size += len(chunk)
            if size > expected or output.write(chunk) != len(chunk):
                raise OSError("Unexpected publication length")
            digest.update(chunk)
        if size != expected:
            raise OSError("Incomplete publication")
    return ByteIdentity(digest.hexdigest(), size)


class _SpaceFiles(LocalFileStore):
    """The space has one writer. Keep its update guard in the private control directory."""

    def guard_directory(self, path: str):
        self.checked_file_path(path)
        return super().guard_directory(str(_guard(self.checked_file_path(".stratbox"))))


class LocalTree:
    """Qualified local roots only. The profile owns all managed destinations."""

    def __init__(self, root, *, create=False):
        root = Path(root).expanduser().absolute()
        if ".." in root.parts:
            raise ValueError("Data space root contains '..'")
        self.root = _guard(root)
        if create:
            root.mkdir(parents=True, exist_ok=True)
        if not root.is_dir():
            raise FileNotFoundError(root)
        self._files = _SpaceFiles(str(_guard(root)))

    def checked(self, relative_path: str) -> Path:
        # A technical address is portable for explicit transfer. It is not a
        # statistical stage or a public top-level directory in a managed space.
        name = _relative(relative_path)
        if name.split("/", 1)[0] == "technical":
            name = ".stratbox/" + name
        return _guard(self._files.checked_file_path(name))

    def directory(self, relative_path: str) -> Path:
        path = self.checked(relative_path)
        path.mkdir(parents=True, exist_ok=True)
        return self.checked(relative_path)

    def _read_document(self, location: str, limit: int) -> bytes:
        with _open_source(self.checked(location)) as (stream, size):
            if size > limit:
                raise ValueError("Data-space document exceeds its bound")
            data = stream.read(size + 1)
            if len(data) != size:
                raise ValueError("Incomplete data-space document")
            return data

    def _document(self, location: str, data: bytes):
        path = self.checked(location)
        if not self._files.create_if_absent(str(path), data):
            if self._read_document(location, len(data)) != data:
                raise ValueError("Conflicting data-space document")

    def _object(self, digest: str) -> Path:
        return self.checked(f".stratbox/objects/{digest[:2]}/{digest}")

    def _retain(self, source: bytes | Path, expected: str | None) -> ByteIdentity:
        """One pass over an incoming file. Visible copies never share the retained inode."""
        directory = self.directory(".stratbox/transactions")
        tmp = NamedTemporaryFile(dir=directory, prefix="copy-", delete=False)
        try:
            with tmp:
                identity = _copy(source, tmp)
                if expected is not None and expected != identity.sha256:
                    raise ValueError("Unexpected member content")
                tmp.flush()
                os.fsync(tmp.fileno())
            directory = self.directory(f".stratbox/objects/{identity.sha256[:2]}")
            obj = self._object(identity.sha256)
            try:
                os.link(tmp.name, obj)
                _sync_directory(directory)
            except FileExistsError:
                if self._files.inspect_file(str(obj)).identity != identity:
                    raise ValueError("Retained object identity conflict")
            return identity
        finally:
            Path(tmp.name).unlink(missing_ok=True)

    def _verify_member(self, ref: FileRef, location=None) -> Path:
        path = self.checked(location or ref.relative_path)
        if self._files.inspect_file(str(path)).identity != ByteIdentity(ref.sha256, ref.size):
            raise ValueError(f"Data-space member changed: {ref.relative_path}")
        return path

    def _materialize(self, ref: FileRef, location=None) -> Path:
        path = self.checked(location or ref.relative_path)
        if not path.exists():
            with self._files.stage_write(str(path)) as stage:
                actual = _copy(self._object(ref.sha256), stage.stream)
                if actual != ByteIdentity(ref.sha256, ref.size):
                    raise ValueError("Retained object identity conflict")
                stage.commit("immutable", None)
        return self._verify_member(ref, location)
