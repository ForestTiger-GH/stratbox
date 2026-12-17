"""Read-only selection and lifetime-bounded ZIP delivery of published space members."""

from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass
from io import BytesIO
from itertools import islice
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from stratbox.core.formats.archives.members import ArchiveError, safe_member_name
from stratbox.core.formats.archives.store import ArchiveEntry, ArchiveWriteLimits, encode_zip
from stratbox.shared.data.space.layout import DATA_ROLES, relative_path
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.identity import ByteIdentity


def _published(path: str) -> PurePosixPath:
    if not safe_member_name(relative_path(path)):
        raise ValueError('A canonical space-relative path is required.')
    parts = PurePosixPath(path).parts
    if parts[0] not in DATA_ROLES or any(part.startswith('.') for part in parts):
        raise ValueError('Only published source and product files may be selected.')
    return PurePosixPath(path)


@dataclass(frozen=True, slots=True)
class Folder:
    """Frozen visible membership. Use the complete relative paths as selection IDs."""

    space_id: str
    path: str
    members: tuple[FileRef, ...]

    @property
    def size(self) -> int:
        return sum(ref.size for ref in self.members)

    def select(self, member_ids) -> Folder:
        if isinstance(member_ids, (str, bytes)):
            raise ValueError('Supply a collection of relative member paths.')
        allowed = {ref.relative_path: ref for ref in self.members}
        chosen = []
        for key in member_ids:
            if not isinstance(key, str) or key not in allowed:
                raise ValueError('Duplicate or unavailable member in this selection.')
            chosen.append(allowed.pop(key))
        if not chosen:
            raise ValueError('Select at least one member.')
        return Folder(self.space_id, self.path, tuple(chosen))


@dataclass(frozen=True, slots=True)
class Download:
    """The host must finish reading path before the export context exits."""

    path: Path
    sha256: str
    size: int
    members: tuple[str, ...]
    sources: tuple[FileRef, ...]


def folder(space, path: str) -> Folder:
    """Freeze the currently visible files under a folder from the catalog."""
    base = _published(path)
    role = base.parts[0]
    # Restrict the catalog query to a source collection or product before
    # applying the complete revision, build and optional member directory.
    prefix = '/'.join(base.parts[1:(2 if role == 'wiki' else 5)]) or None
    members = tuple(ref for ref in space.store.list(role=role, prefix=prefix)
                    if base in _published(ref.relative_path).parents and space.store.is_current(ref))
    return Folder(space.store.space_id, path, members)


def _selection(space, selection, recursive, limit):
    if isinstance(selection, str):
        selection = folder(space, selection)
    if isinstance(selection, Folder):
        if selection.space_id != space.store.space_id:
            raise ValueError('Selection belongs to a different space.')
        base = _published(selection.path)
        refs = (ref for ref in selection.members
                if recursive or _published(ref.relative_path).parent == base)
    else:
        if not recursive:
            raise ValueError('A shallow export requires a folder.')
        base = None
        refs = iter(selection)
    selected = tuple(islice(refs, limit + 1))
    if not selected or len(selected) > limit:
        raise ArchiveError('archive.selection_invalid')
    checked = []
    for requested in selected:
        if not isinstance(requested, FileRef) or requested.space_id != space.store.space_id:
            raise ValueError('Expected a published file from the active space.')
        path = _published(requested.relative_path)
        if base is not None and base not in path.parents:
            raise ValueError('The requested member lies outside the folder.')
        actual = space.store.member(requested.key)
        if actual != requested:
            raise ValueError('The saved selection differs from the published member.')
        checked.append((path, actual))
    if base is None:
        base = checked[0][0].parent
        for path, _ in checked:
            while base not in path.parents:
                base = base.parent
    # An explicit selection can include earlier revisions of a public name.
    # Only those collisions need issue, slot and revision directories in the ZIP.
    counts = Counter(path.as_posix().casefold() for path, _ in checked)
    entries = []
    for path, ref in checked:
        name = path.relative_to(base)
        if counts[path.as_posix().casefold()] > 1:
            scope = (part for part in PurePosixPath(ref.prefix).parts[4:] if part != 'rolling')
            version = (ref.revision, ref.build) if ref.build else (ref.revision,)
            name = name.parent.joinpath(*scope, *version, name.name)
        entries.append(ArchiveEntry(ref, name.as_posix(), ByteIdentity(ref.sha256, ref.size)))
    return tuple(sorted(entries, key=lambda entry: entry.name))


@contextmanager
def export_zip(space, selection, *, recursive=True, compression='deflated',
               max_members=10_000, max_bytes=16 * 1024**3, max_output_bytes=16 * 1024**3,
               checkpoint=lambda: None, progress=None):
    """Offer a verified download until context exit. No file is added to the catalog."""
    if type(recursive) is not bool:
        raise ValueError('recursive must be a boolean.')
    limits = ArchiveWriteLimits(members=max_members, input_bytes=max_bytes)
    checkpoint()
    from ._space_results import SpaceResult
    report = None
    if isinstance(selection, SpaceResult) and selection.manifest['task']['name'] == 'dbf_csv':
        if selection.store is not space.store:
            raise ValueError('Reopen the DBF run in the current data space before exporting.')
        run = space.open_result('dbf_csv', selection.run_id)
        if run.outcome not in {'partial', 'succeeded'} or not run.readable_refs:
            raise ValueError('The selected DBF run has no confirmed export.')
        name = 'dbf_collection_report.json'
        paths = [p for p in run.reports() if p.name == name]
        if len(paths) != 1 or paths[0].stat().st_size > 64 * 1024**2:
            raise ValueError('The verified DBF collection report is unavailable.')
        record, = (r for r in run.manifest['artifacts'] if r['role'] == 'report' and r['name'] == name)
        report = paths[0].read_bytes()
        if ByteIdentity.of(report) != ByteIdentity(record['sha256'], record['size']):
            raise ValueError('The DBF collection report changed during export.')
        selection = run.readable_refs
    entries = _selection(space, selection, recursive, limits.members)
    if report is not None:
        entries = (*entries, ArchiveEntry(None, name, ByteIdentity.of(report)))

    def open_member(ref):
        return BytesIO(report) if ref is None else space.store.open_stream(ref)

    with TemporaryDirectory(prefix='stratbox-download-') as scratch:
        path = Path(scratch) / 'selection.zip'
        with path.open('x+b') as sink:
            evidence = encode_zip(entries, sink,
                open_member=open_member, compression=compression,
                limits=limits, max_output_bytes=max_output_bytes, checkpoint=checkpoint, progress=progress)
        yield Download(path, evidence.identity.sha256, evidence.identity.size,
                       tuple(entry.name for entry in entries), tuple(entry.source for entry in entries if entry.source is not None))
