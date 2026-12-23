"""Bounded archive inventory and selected member streams."""

from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from contextlib import contextmanager
from dataclasses import dataclass
from io import BytesIO
from pathlib import PurePosixPath, PureWindowsPath
from stat import S_IFDIR, S_IFMT, S_IFREG
from struct import unpack_from
from typing import BinaryIO, Callable, ContextManager, Iterator, Mapping, Protocol
from unicodedata import normalize
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo


from stratbox.core.limits import BudgetError, BudgetMeter
from stratbox.core.storage.bytes import OutputBuffer


class ArchiveError(StratboxValueError):
    pass


@dataclass(frozen=True, slots=True)
class ArchiveLimits:
    members: int = 250
    unpacked_bytes: int = 100_000_000
    member_bytes: int = 32_000_000
    packed_bytes: int = 32_000_000
    metadata_bytes: int = 16 * 1024 * 1024

    def __post_init__(self) -> None:
        if (
            any(type(value) is not int or value < 1 for value in (
                self.members, self.unpacked_bytes, self.member_bytes, self.packed_bytes,
                self.metadata_bytes))
        ):
            raise ValueError("Archive limits must be positive")


@dataclass(frozen=True, slots=True)
class ArchiveMember:
    name: str
    size: int
    directory: bool = False
    regular: bool = True
    encrypted: bool = False
    compressed_size: int | None = None
    compression: str | None = None


class ArchiveContents(Protocol):
    def members(self) -> tuple[ArchiveMember, ...]: ...
    def open(self, name: str) -> ContextManager[BinaryIO]: ...


class ArchiveReader(Protocol):
    def open(self, stream: BinaryIO, *, limits: ArchiveLimits) -> ContextManager[ArchiveContents]: ...


def safe_member_name(name: str) -> bool:
    path = name.replace("\\", "/").rstrip("/")
    return (
        0 < len(path) <= 512
        and "\\" not in name
        and not path.startswith("/")
        and ":" not in path
        and not PureWindowsPath(path).drive
        and not PurePosixPath(path).is_absolute()
        and not any(part in {"", ".", ".."} for part in path.split("/"))
        and not any(ord(char) < 32 or ord(char) == 127 for char in path)
    )


def validate_members(members: tuple[ArchiveMember, ...], limits: ArchiveLimits, *, selected_only: bool = False) -> None:
    if (
        len(members) > limits.members
        or any(type(member.size) is not int or member.size < 0 for member in members)
        or not selected_only and (sum(member.size for member in members) > limits.unpacked_bytes
            or any(member.size > limits.member_bytes for member in members))
    ):
        raise ArchiveError("archive.size_limit")
    names = [
        normalize("NFC", member.name.replace("\\", "/").rstrip("/")).casefold()
        for member in members
    ]
    if len(set(names)) != len(names) or any(
        not safe_member_name(member.name) or member.encrypted or not member.regular
        for member in members
    ):
        raise ArchiveError("archive.unsafe_member")
    files = {name for name, member in zip(names, members) if not member.directory}
    if any("/".join(name.split("/")[:index]) in files
           for name in names for index in range(1, len(name.split("/")))):
        raise ArchiveError("archive.file_parent_conflict")


def zip_members(archive: ZipFile) -> tuple[ArchiveMember, ...]:
    return tuple(
        ArchiveMember(
            info.orig_filename,
            info.file_size,
            info.is_dir(),
            S_IFMT(info.external_attr >> 16) in {0, S_IFREG, S_IFDIR},
            bool(info.flag_bits & 1),
            info.compress_size,
            str(info.compress_type),
        )
        for info in archive.infolist()
    )


def _read_at(stream, offset, size):
    stream.seek(offset)
    chunks, remaining = [], size
    while remaining:
        chunk = stream.read(min(65536, remaining))
        if not chunk:
            raise ArchiveError("archive.invalid_zip")
        if len(chunk) > remaining:
            raise ArchiveError("archive.reader_contract_invalid")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def admit_zip_directory(stream: BinaryIO, size: int, limits: ArchiveLimits) -> None:
    """Reject oversized metadata before ZipFile allocates its central directory."""
    if not 0 < size <= limits.packed_bytes:
        raise ArchiveError("archive.size_limit")
    tail_size = min(size, 65535 + 22)
    tail = _read_at(stream, size - tail_size, tail_size)
    position = tail.rfind(b"PK\x05\x06")
    if position < 0 or position + 22 > len(tail):
        raise ArchiveError("archive.invalid_zip")
    _, disk, directory_disk, disk_entries, entries, directory_size, directory_offset, comment_size = unpack_from("<4s4H2LH", tail, position)
    if position + 22 + comment_size != len(tail) or disk or directory_disk:
        raise ArchiveError("archive.multivolume_or_invalid_zip")
    absolute_end = size - tail_size + position
    locator = _read_at(stream, absolute_end - 20, 20) if absolute_end >= 20 else b""
    needs_zip64 = max(disk_entries, entries) == 0xFFFF or max(directory_size, directory_offset) == 0xFFFFFFFF
    if needs_zip64 or locator.startswith(b"PK\x06\x07"):
        if absolute_end < 20:
            raise ArchiveError("archive.invalid_zip64")
        signature, disk_number, record_offset, disks = unpack_from("<4sLQL", locator)
        if signature != b"PK\x06\x07" or disk_number or disks != 1 or record_offset + 56 > absolute_end - 20:
            raise ArchiveError("archive.invalid_zip64")
        record = _read_at(stream, record_offset, 56)
        if record[:4] != b"PK\x06\x06":
            raise ArchiveError("archive.invalid_zip64")
        record_size = unpack_from("<Q", record, 4)[0]
        disk, directory_disk, disk_entries, entries, directory_size, directory_offset = unpack_from("<2L4Q", record, 16)
        if disk or directory_disk or record_size < 44 or record_size + 12 > limits.metadata_bytes:
            raise ArchiveError("archive.multivolume_or_invalid_zip")
        if record_offset + record_size + 12 != absolute_end - 20:
            raise ArchiveError("archive.invalid_zip64")
        absolute_end = record_offset
    if disk_entries != entries or entries > limits.members or directory_size > limits.metadata_bytes:
        raise ArchiveError("archive.inventory_limit")
    if directory_offset + directory_size != absolute_end:
        raise ArchiveError("archive.directory_geometry_invalid")
    stream.seek(0)


@contextmanager
def open_zip(
    data: bytes, limits: ArchiveLimits = ArchiveLimits(), *,
    budget: BudgetMeter | None = None, depth: int = 1, selected_only: bool = False,
) -> Iterator[ZipFile]:
    with open_zip_stream(BytesIO(data), len(data), limits, budget=budget, depth=depth,
                         selected_only=selected_only) as archive:
        yield archive


@contextmanager
def open_zip_stream(
    stream: BinaryIO, size: int, limits: ArchiveLimits = ArchiveLimits(), *,
    budget: BudgetMeter | None = None, depth: int = 1, selected_only: bool = False,
) -> Iterator[ZipFile]:
    if not 1 <= depth <= 4:
        raise ArchiveError("archive.depth_limit")
    if budget is not None:
        budget.check("archive_depth", depth)
    if not 0 < size <= limits.packed_bytes:
        raise ArchiveError("archive.size_limit")
    try:
        admit_zip_directory(stream, size, limits)
        with ZipFile(stream) as archive:
            members = zip_members(archive)
            validate_members(members, limits, selected_only=selected_only)
            if budget is not None:
                budget.charge("objects", len(members))
            yield archive
    except BudgetError:
        raise
    except (BadZipFile, EOFError, NotImplementedError, RuntimeError) as error:
        raise ArchiveError("archive.invalid_zip") from error


class _RarContents:
    def __init__(self, archive, *, stored_method=None):
        self.archive = archive
        self.stored_method = stored_method

    def members(self) -> tuple[ArchiveMember, ...]:
        return tuple(
            ArchiveMember(
                info.filename,
                info.file_size,
                info.is_dir(),
                (info.is_file() or info.is_dir())
                and not info.is_symlink()
                and getattr(info, "file_redir", None) is None,
                info.needs_password(),
                getattr(info, "compress_size", None),
                str(getattr(info, "compress_type", "unknown")),
            )
            for info in self.archive.infolist()
        )

    def open(self, name: str):
        if self.stored_method is not None and self.archive.getinfo(name).compress_type != self.stored_method:
            raise ArchiveError("archive.rar_extractor_unavailable")
        return self.archive.open(name)


@dataclass(frozen=True, slots=True)
class RarArchiveReader:
    """Optional rarfile adapter. Compressed members require a supported system extractor."""

    support: str = "auto"

    def __post_init__(self):
        if self.support not in {"auto", "stored", "unavailable"}:
            raise ValueError("Invalid archive reader capability.")

    def verify_compressed_support(self) -> None:
        """Read and verify a compressed RAR5 member using the installed adapter."""
        from base64 import b64decode
        from hashlib import sha256

        from ._rar_probe import COMPRESSED_RAR5, EXPECTED_SHA256

        limits = ArchiveLimits(members=1, unpacked_bytes=2048, member_bytes=2048,
                               packed_bytes=132, metadata_bytes=132)
        with self.open(BytesIO(b64decode(COMPRESSED_RAR5)), limits=limits) as archive:
            members = archive.members()
            validate_members(members, limits)
            if len(members) != 1 or members[0].name != "stest1.txt":
                raise ArchiveError("archive.invalid_rar")
            payload = _read_member(archive.open, members[0])
        if sha256(payload).hexdigest() != EXPECTED_SHA256:
            raise ArchiveError("archive.invalid_rar")

    @contextmanager
    def open(self, stream: BinaryIO, *, limits: ArchiveLimits = ArchiveLimits()):
        from stratbox.core.runtime.dependencies import require_extra

        if self.support == "unavailable":
            raise ArchiveError("archive.rar_provider_missing")
        rarfile = require_extra("rarfile", "rar")
        count, metadata_size = 0, 0
        def inspect(info):
            nonlocal count, metadata_size
            count += int(info.is_file() or info.is_dir())
            metadata_size += getattr(info, "header_size", 0)
            if count > limits.members or metadata_size > limits.metadata_bytes:
                raise ArchiveError("archive.inventory_limit")
        try:
            stream.seek(0)
            with rarfile.RarFile(stream, info_callback=inspect, errors="strict") as archive:
                yield _RarContents(archive, stored_method=rarfile.RAR_M0 if self.support == 'stored' else None)
        except rarfile.RarCannotExec as error:
            raise ArchiveError("archive.rar_extractor_unavailable") from error
        except (rarfile.Error, OSError, EOFError) as error:
            raise ArchiveError("archive.invalid_rar") from error


def _read_member(
    open_member, member: ArchiveMember, budget: BudgetMeter | None = None,
    checkpoint: Callable[[], None] | None = None,
) -> bytes:
    data = bytearray()
    with open_member(member.name) as stream:
        while True:
            if checkpoint is not None:
                checkpoint()
            if budget is not None:
                budget.checkpoint()
            chunk = stream.read(min(65536, member.size - len(data) + 1))
            if not chunk:
                break
            if budget is not None:
                budget.charge("decoded_bytes", len(chunk))
            data.extend(chunk)
            if len(data) > member.size:
                raise ArchiveError("archive.member_size_mismatch")
    if len(data) != member.size:
        raise ArchiveError("archive.member_size_mismatch")
    return bytes(data)


def _selected_members(
    members: tuple[ArchiveMember, ...],
    select: Callable[[tuple[str, ...]], tuple[str, ...]],
) -> tuple[ArchiveMember, ...]:
    available = {member.name: member for member in members if not member.directory}
    selected = select(tuple(available))
    if len(set(selected)) != len(selected) or any(
        name not in available for name in selected
    ):
        raise ArchiveError("archive.selection_invalid")
    return tuple(available[name] for name in selected)


def extract_members(
    data: bytes,
    *,
    select: Callable[[tuple[str, ...]], tuple[str, ...]],
    limits: ArchiveLimits = ArchiveLimits(),
    rar_reader: ArchiveReader | None = None,
    budget: BudgetMeter | None = None,
    depth: int = 1,
    checkpoint: Callable[[], None] | None = None,
) -> dict[str, bytes]:
    if not 1 <= depth <= 4:
        raise ArchiveError("archive.depth_limit")
    if budget is not None:
        budget.check("archive_depth", depth)
    if len(data) > limits.packed_bytes:
        raise ArchiveError("archive.size_limit")
    if data.startswith(b"Rar!"):
        if rar_reader is None:
            raise ArchiveError("archive.rar_provider_missing")
        with rar_reader.open(BytesIO(data), limits=limits) as contents:
            members = contents.members()
            validate_members(members, limits)
            if budget is not None:
                budget.charge("objects", len(members))
            return {
                member.name: _read_member(contents.open, member, budget, checkpoint)
                for member in _selected_members(members, select)
            }
    if not data.startswith(b"PK"):
        raise ArchiveError("archive.format_unsupported")
    with open_zip(data, limits, budget=budget, depth=depth) as archive:
        return {
            member.name: _read_member(archive.open, member, budget, checkpoint)
            for member in _selected_members(zip_members(archive), select)
        }


def zip_bytes(
    files: Mapping[str, bytes], *, limits: ArchiveLimits = ArchiveLimits(),
    budget: BudgetMeter | None = None,
) -> bytes:
    validate_members(
        tuple(ArchiveMember(name, len(data)) for name, data in files.items()), limits
    )
    buffer = OutputBuffer(budget, limit=limits.packed_bytes)
    try:
        with ZipFile(buffer, "w") as archive:
            for name, data in files.items():
                info = ZipInfo(name)
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data)
    except ValueError:
        raise ArchiveError("archive.size_limit") from None
    return buffer.getvalue()
