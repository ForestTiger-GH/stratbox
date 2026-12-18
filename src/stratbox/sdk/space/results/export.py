"""Read-only selection and lifetime-bounded ZIP delivery of published space members."""

from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
from dataclasses import dataclass
from io import BytesIO
from itertools import islice
import json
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
    # A regional directory represents one specific release, never a mixture
    # of the full, partial and separately requested profiles.
    regional = role == 'wiki' and prefix == 'regional-mart'
    members = tuple(ref for ref in space.store.list(role=role, prefix=prefix)
                    if not ref.relative_path.startswith('.')
                    and base in _published(ref.relative_path).parents
                    and (not regional or PurePosixPath(ref.relative_path).parent == base)
                    and space.store.is_current(ref))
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
        checked.append(actual)
    return archive_entries(checked, base)


def archive_entries(refs, base=None):
    """Use the same member paths for a frozen collection report and its later ZIP."""
    checked = [(_published(ref.relative_path), ref) for ref in refs]
    if not checked:
        return ()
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


def _collection_entries(entries, report):
    """Keep the original ZIP names even when a later layout migration changed public paths."""
    doc = json.loads(report)
    delivered = {row['source_id']: row for row in doc['sources'] if row['status'] == 'processed'}
    if len(entries) != doc['processed'] or set(delivered) != {item.source.metadata['target'] for item in entries}:
        raise ValueError('The selected files differ from the CBR collection report.')
    frozen = []
    for entry in entries:
        row = delivered[entry.source.metadata['target']]
        if entry.identity != ByteIdentity(row['sha256'], row['bytes']):
            raise ValueError('The selected workbook differs from the CBR collection report.')
        frozen.append(ArchiveEntry(entry.source, row['member_name'], entry.identity))
    return tuple(sorted(frozen, key=lambda entry: entry.name))


def _regional(space, selection, include_coverage):
    from stratbox.sdk.space.contracts import SpaceResult
    from stratbox.sdk.space.results.receipts import reopen
    from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES

    if isinstance(selection, SpaceResult):
        if selection.store is not space.store:
            raise ValueError('Reopen the regional run in the current data space before exporting.')
        run = reopen(space, 'regional_mart', selection.run_id, preview=True)
        if run.outcome not in {'partial', 'succeeded'}:
            raise ValueError('The selected run has no confirmed regional edition.')
        refs = run.product_refs
    elif isinstance(selection, str):
        refs = folder(space, selection).members
    elif isinstance(selection, Folder):
        if selection.space_id != space.store.space_id:
            raise ValueError('Selection belongs to a different space.')
        base = _published(selection.path)
        refs = selection.members
        if any(_published(ref.relative_path).parent != base for ref in refs):
            raise ValueError('The requested member lies outside the folder.')
    else:
        refs = selection
    books = tuple(r for r in refs if r.member in BOOK_NAMES.values())
    if (len(books) != 3 or {r.member for r in books} != set(BOOK_NAMES.values())
            or len({(r.prefix, r.build) for r in refs}) != 1):
        raise ValueError('Select one complete set of three regional workbooks.')
    first = books[0]
    edition = tuple(r for r in space.store.list('wiki', first.prefix)
                    if r.prefix == first.prefix and r.build == first.build)
    if len(set(refs)) != len(refs) or not set(refs) <= set(edition) or not space.store.check_members(edition):
        raise ValueError('Unverified regional edition.')
    if first.prefix.split('/')[-1].removesuffix('-partial') in {'ru-core', 'ru-macro'}:
        from stratbox.actions.products.regional_mart.periods.publication import check_edition
        check_edition(space.store, edition)
    extra = None
    if include_coverage:
        coverage = next((r for r in edition if r.member == 'coverage.json'), None)
        if coverage is None:
            raise ValueError('This edition has no coverage report.')
        extra = ArchiveEntry(coverage, coverage.member, ByteIdentity(coverage.sha256, coverage.size))
    return books, extra


@contextmanager
def export_zip(space, selection, *, recursive=True, compression='deflated', include_coverage=False,
               max_members=10_000, max_bytes=16 * 1024**3, max_output_bytes=16 * 1024**3,
               checkpoint=lambda: None, progress=None):
    """Offer a verified download until context exit. No file is added to the catalog."""
    if type(recursive) is not bool:
        raise ValueError('recursive must be a boolean.')
    limits = ArchiveWriteLimits(members=max_members, input_bytes=max_bytes)
    checkpoint()
    from stratbox.sdk.space.contracts import SpaceResult
    report = extra = None
    if type(include_coverage) is not bool:
        raise ValueError('include_coverage must be a boolean.')
    # A full frozen folder, an exact edition and a run are equivalent.
    # An explicit subset of visible books still uses the normal selector.
    regional = ((isinstance(selection, SpaceResult) and selection.manifest['task']['name'] == 'regional_mart')
                or (isinstance(selection, str) and selection.split('/')[:2] == ['wiki', 'regional-mart'])
                or (isinstance(selection, Folder) and len(selection.members) >= 3
                    and selection.path.split('/')[:2] == ['wiki', 'regional-mart'])
                or (isinstance(selection, (tuple, list)) and len(selection) >= 3
                    and all(isinstance(r, FileRef) and r.role == 'wiki'
                            and r.prefix.startswith('regional-mart/') for r in selection)))
    if regional:
        selection, extra = _regional(space, selection, include_coverage)
        recursive = True
    elif include_coverage:
        raise ValueError('Select a regional run or its directory for the coverage report.')
    task = selection.manifest['task']['name'] if isinstance(selection, SpaceResult) else None
    if task in {'dbf_csv', 'cbr_originals'}:
        label, name = (('DBF', 'dbf_collection_report.json') if task == 'dbf_csv'
                       else ('CBR', 'collection_report.json'))
        if selection.store is not space.store:
            raise ValueError(f'Reopen the {label} run in the current data space before exporting.')
        run = space.open_result(task, selection.run_id)
        selection = run.readable_refs if task == 'dbf_csv' else run.original_refs
        if run.outcome not in {'partial', 'succeeded'} or not selection:
            raise ValueError(f'The selected {label} run has no confirmed export.')
        paths = [p for p in run.reports() if p.name == name]
        if len(paths) != 1 or paths[0].stat().st_size > 64 * 1024**2:
            raise ValueError(f'The verified {label} collection report is unavailable.')
        record, = (r for r in run.manifest['artifacts'] if r['role'] == 'report' and r['name'] == name)
        report = paths[0].read_bytes()
        if ByteIdentity.of(report) != ByteIdentity(record['sha256'], record['size']):
            raise ValueError(f'The {label} collection report changed during export.')
    entries = _selection(space, selection, recursive, limits.members)
    if task == 'cbr_originals':
        entries = _collection_entries(entries, report)
    if extra is not None:
        entries = (*entries, extra)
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
