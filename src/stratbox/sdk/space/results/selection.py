"""One immutable, verified payload selection for files and temporary archives."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import islice
import json
from pathlib import PurePosixPath

from stratbox.core.formats.archives.members import ArchiveError, safe_member_name
from stratbox.core.formats.archives.store import ArchiveEntry, validate_output_names
from stratbox.shared.data.space.layout import DATA_ROLES, relative_path
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.data.space.transfer import MAX_BYTES, MAX_MEMBERS
from stratbox.shared.identity import ByteIdentity, canonical_manifest_bytes

AUX_LIMIT = 64 * 1024**2


def _digest(value):
    return sha256(canonical_manifest_bytes(value)).hexdigest()


def _bounded(values, limit):
    items = tuple(islice(values, limit + 1))
    if not items or len(items) > limit:
        raise ArchiveError('archive.selection_invalid')
    return items


def _check_limits(members, size):
    if (type(members) is not int or not 1 <= members <= MAX_MEMBERS
            or type(size) is not int or not 1 <= size <= MAX_BYTES):
        raise ArchiveError('archive.selection_invalid')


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


def folder(space, path: str) -> Folder:
    """Freeze the currently visible files under a folder from the catalog."""
    base = _published(path)
    role = base.parts[0]
    # Restrict the catalog query to a source collection or product before
    # applying the complete revision, build and optional member directory.
    end = 2 if role == 'wiki' else 4 if role in ('originals', 'readables') else 5
    prefix = '/'.join(base.parts[1:end]) or None
    # A regional directory represents one specific release, never a mixture
    # of the full, partial and separately requested profiles.
    regional = role == 'wiki' and prefix == 'regional-mart'
    members = tuple(ref for ref in space.store.list(role=role, prefix=prefix)
                    if not ref.relative_path.startswith('.')
                    and base in _published(ref.relative_path).parents
                    and (not regional or PurePosixPath(ref.relative_path).parent == base)
                    and space.store.is_current(ref))
    return Folder(space.store.space_id, path, members)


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
    if (len(doc['sources']) != doc['expected'] or len(delivered) != doc['processed']
            or len(entries) != doc['processed'] or set(delivered) != {item.source.metadata['target'] for item in entries}):
        raise ValueError('The selected files differ from the CBR collection report.')
    frozen = []
    for entry in entries:
        row = delivered[entry.source.metadata['target']]
        if entry.identity != ByteIdentity(row['sha256'], row['bytes']):
            raise ValueError('The selected workbook differs from the CBR collection report.')
        frozen.append(ArchiveEntry(entry.source, row['member_name'], entry.identity))
    return tuple(sorted(frozen, key=lambda entry: entry.name))


def _regional(space, refs, include_coverage):
    from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES

    books = tuple(r for r in refs if r.member in BOOK_NAMES.values())
    if (len(books) != 3 or {r.member for r in books} != set(BOOK_NAMES.values())
            or len({(r.prefix, r.build) for r in refs}) != 1):
        raise ValueError('Select one complete set of three regional workbooks.')
    first = books[0]
    edition = tuple(r for r in space.store.list('wiki', first.prefix)
                    if r.prefix == first.prefix and r.build == first.build)
    if len(set(refs)) != len(refs) or not set(refs) <= set(edition) or not space.store.check_members(edition):
        raise ValueError('Unverified regional edition.')
    from stratbox.actions.products.regional_mart.contracts import PERIOD_PROFILES
    if first.prefix.split('/')[-1].removesuffix('-partial') in PERIOD_PROFILES:
        from stratbox.actions.products.regional_mart.periods.publication import check_edition
        check_edition(space.store, edition)
    extra = None
    if include_coverage:
        coverage = next((r for r in edition if r.member == 'coverage.json'), None)
        if coverage is None:
            raise ValueError('This edition has no coverage report.')
        extra = ArchiveEntry(coverage, coverage.member, ByteIdentity(coverage.sha256, coverage.size))
    return books, extra



@dataclass(frozen=True, slots=True)
class _Request:
    """A pin, never a delayed folder listing or a mutable result object."""
    mode: str
    members: tuple[FileRef, ...] = ()
    base: str | None = None
    run: tuple[str, str, str] | None = None
    goal: str | None = None
    coverage: bool = False
    query: tuple[str, str, tuple[str, ...] | None, str] | None = None
    borrowed: tuple = ()


@dataclass(frozen=True, slots=True)
class FrozenSelection:
    """Revalidate the original evidence on every use. The digest confers no authority."""
    space_id: str
    mode: str
    proof_root: str
    entries: tuple[ArchiveEntry, ...]
    completeness: str
    naming_policy: str
    digest: str
    _request: _Request

    @property
    def members(self):
        return tuple(entry.name for entry in self.entries)

    @property
    def sources(self):
        return tuple(entry.source for entry in self.entries if isinstance(entry.source, FileRef))

    @property
    def size(self):
        return sum(entry.identity.size for entry in self.entries)


def _pin(space, item):
    if isinstance(item, str):
        ref = space.store.member(relative_path(item))
        if ref.key != item:
            raise ValueError('An exact selection requires immutable keys.')
        return ref
    if not isinstance(item, FileRef) or item.space_id != space.store.space_id:
        raise ValueError('Expected a published file from the active space.')
    return item


def _request(space, selection, mode, recursive, goal, include_coverage, query, columns, filename, limit):
    from stratbox.sdk.space.contracts import SpaceResult
    if type(recursive) is not bool or type(include_coverage) is not bool:
        raise ValueError('recursive and include_coverage must be booleans.')
    from .membership import MemberSet
    from .leases import NamedResult
    if isinstance(selection, NamedResult):
        if selection.store is not space.store:
            raise ValueError('Reopen the run in the current data space before exporting.')
        if goal is not None:
            selection, goal = selection.selection((goal, 'group')), None
        else:
            selection = selection._base
    if isinstance(selection, MemberSet):
        if (mode is not None or not recursive or include_coverage or goal is not None
                or any(item is not None for item in (query, columns, filename))
                or len(selection.refs) + len(selection.borrowed) > limit):
            raise ValueError('A named file group cannot be amended.')
        refs = tuple(_pin(space, item) for item in selection.refs)
        return _Request('leased' if selection.borrowed else 'group', refs, borrowed=selection.borrowed)
    if mode not in (None, 'exact', 'tree', 'folder', 'edition', 'replay', 'query', 'group'):
        raise ValueError('Unknown transfer selection mode.')
    if isinstance(selection, FrozenSelection):
        if (space.store.space_id != selection.space_id or mode not in (None, selection.mode)
                or goal is not None or not recursive or include_coverage
                or any(item is not None for item in (query, columns, filename))):
            raise ValueError('A pinned selection cannot be amended or moved.')
        return selection._request
    if goal is not None and (not isinstance(selection, SpaceResult) or not isinstance(goal, str)
                             or not goal or mode not in (None, 'exact')):
        raise ValueError('A goal requires an exact run selection.')
    if mode == 'query':
        from stratbox.shared.data.space.universe import SliceQuery
        if not recursive or include_coverage or not isinstance(selection, str):
            raise ValueError('A query requires an exact snapshot ID.')
        if isinstance(columns, (str, bytes)):
            raise ValueError('Expected a list of column names.')
        columns = _bounded(columns, 1024) if columns is not None else None
        name = relative_path('query.csv' if filename is None else filename)
        if '/' in name or name.startswith('.') or not name.endswith('.csv'):
            raise ValueError('Expected a portable CSV filename.')
        specification = canonical_manifest_bytes(SliceQuery.parse(query).to_dict()).decode()
        return _Request(mode, query=(selection, specification, columns, name))
    if any(item is not None for item in (query, columns, filename)):
        raise ValueError('Query options require query mode.')
    if isinstance(selection, SpaceResult):
        if (selection.store is not space.store or not recursive or mode == 'folder'):
            raise ValueError('Reopen the run in the current data space before exporting.')
        task = selection.manifest['task']['name']
        if mode is None:
            mode = 'edition' if task == 'regional_mart' and goal is None else 'exact'
        return _Request(mode, run=(task, selection.run_id, selection.snapshot_id),
                        goal=goal, coverage=include_coverage)
    if isinstance(selection, str) and mode != 'exact':
        selection = folder(space, selection)
    if isinstance(selection, Folder):
        if selection.space_id != space.store.space_id:
            raise ValueError('Selection belongs to a different space.')
        base = _published(selection.path)
        refs = _bounded((ref for ref in selection.members
                         if recursive or _published(ref.relative_path).parent == base), limit)
        if mode is None:
            mode = ('edition' if base.parts[:2] == ('wiki', 'regional-mart')
                    and len(refs) >= 3 else 'folder')
        return _Request(mode, refs, str(base), coverage=include_coverage)
    if not recursive or mode == 'folder':
        raise ValueError('A shallow export requires a folder.')
    items = (selection,) if isinstance(selection, (FileRef, str)) else selection
    refs = tuple(_pin(space, item) for item in _bounded(items, limit))
    if mode is None:
        mode = ('edition' if len(refs) >= 3 and all(
            r.role == 'wiki' and r.prefix.startswith('regional-mart/') for r in refs) else 'exact')
    return _Request(mode, refs, coverage=include_coverage)


def _report(run, name):
    paths = [path for path in run.reports() if path.name == name]
    if len(paths) != 1:
        raise ValueError('The verified collection report is unavailable.')
    record, = (r for r in run.manifest['artifacts'] if r['role'] == 'report' and r['name'] == name)
    if record['size'] > AUX_LIMIT:
        raise ValueError('Collection report exceeds the transfer limit.')
    with paths[0].open('rb') as stream:
        raw = stream.read(record['size'] + 1)
    if ByteIdentity.of(raw) != ByteIdentity(record['sha256'], record['size']):
        raise ValueError('The collection report changed during transfer.')
    return raw


def _check_dbf(refs, report):
    from stratbox.sdk.space.intake.dbf import _source_coverage
    doc = json.loads(report)
    _source_coverage(doc, [(day, form) for day, forms in doc['forms'].items() for form in forms])
    rows = [(day, form) for day, forms in doc['forms'].items() for form in forms
            if form['status'] == 'processed']
    expected = {}
    for day, form in rows:
        asset = 'form-' + form['form_code']
        for item in form['files']:
            member = 'tables/' + item['csv_file'].removeprefix('tables/')
            key = day, asset, member
            if (key in expected or form['report_date'] != day
                    or item['preservation_evidence'] != item['csv_file'] + '.preservation.json'):
                raise ValueError('Conflicting DBF report inventory.')
            expected[key] = (item['csv_sha256'], item['csv_bytes'], form['source']['sha256'])
            expected[day, asset, member + '.preservation.json'] = (
                item['evidence_sha256'], None, form['source']['sha256'])
    if (len(rows) != doc['processed_publications'] or len(expected) != len(refs)
            or len(expected) != 2 * doc.get('exported_dbf_members', doc['selected_dbf_members'])):
        raise ValueError('Incomplete DBF report inventory.')
    for ref in refs:
        metadata = ref.metadata
        identity = expected.pop((metadata['issue'], metadata['asset_id'], ref.member), None)
        if (not identity or identity[0] != ref.sha256 or identity[1] not in (None, ref.size)
                or identity[2] != metadata['source_sha256']):
            raise ValueError('The DBF report differs from the selected edition.')


def _replay(space, refs, limit):
    from stratbox.sdk.space.acquisition.dbf import _pairs
    from stratbox.shared.data.codecs.identity import fingerprint
    groups, closed = set(), []
    for ref in refs:
        if ref.role != 'technical' or ref.metadata.get('schema') != 'dbf-csv.v1':
            raise ValueError('Replay requires a supported technical edition.')
        group = ref.prefix, ref.revision, ref.build
        if group in groups:
            continue
        groups.add(group)
        edition = space.store.edition_members(ref)
        if len(edition) + len(closed) > limit:
            raise ArchiveError('archive.selection_invalid')
        expected = ref.metadata.get('dbf_inventory')
        if expected and expected != fingerprint({member.member: member.sha256 for member in edition}):
            raise ValueError('The technical edition inventory changed.')
        for csv, companion in _pairs(edition):
            if companion.size > AUX_LIMIT:
                raise ValueError('The preservation evidence exceeds its limit.')
            try:
                evidence = json.loads(space.store.read(companion, fallback=True))
                scope = evidence['encoding']['scope']
                context = evidence['source_context']
                native = dict(context['metadata']['value']['mapping'])
                ancestor = native.get('parent') or evidence['source']['sha256']
                if (ancestor != csv.metadata['source_sha256']
                        or evidence['csv']['sha256'] != csv.sha256 or evidence['csv']['size'] != csv.size
                        or scope['issue_id'] != csv.metadata['issue']
                        or scope['asset_id'] != csv.metadata['asset_id']
                        or scope['source_id'] != context['source_id']):
                    raise ValueError('The preservation evidence differs from the selected CSV.')
            except (TypeError, KeyError) as error:
                raise ValueError('Invalid DBF preservation evidence.') from error
        closed.extend(edition)
    return tuple(closed)


def _collect(space, request, limit):
    from stratbox.sdk.space.results.receipts import reopen
    refs, report, attachment, status = request.members, None, None, 'complete'
    mode, task = request.mode, None
    if request.run:
        task, run_id, snapshot = request.run
        run = reopen(space, task, run_id, preview=True)
        if run.snapshot_id != snapshot or run.outcome not in ('partial', 'succeeded'):
            raise ValueError('The selected run has no confirmed export.')
        if run.manifest.get('value_proof') and not run.selection:
            raise ValueError('Select file members or a snapshot ID with mode="query".')
        if run.outcome == 'partial':
            status = 'partial'
        if mode == 'replay' and task in ('dbf_csv', 'cbr_originals'):
            refs = run.technical_refs if task == 'dbf_csv' else run.original_refs
            name = 'dbf_collection_report.json' if task == 'dbf_csv' else 'collection_report.json'
            report = _report(run, name)
            attachment = ArchiveEntry(None, name, ByteIdentity.of(report))
            if task == 'dbf_csv':
                _check_dbf(refs, report)
        elif mode == 'edition':
            refs = run.product_refs or run.primary()
        else:
            primary = tuple(run.primary(goal=request.goal))
            if not primary or any(not isinstance(ref, FileRef) for ref in primary):
                raise ValueError('Select exact file members or a snapshot ID with mode="query".')
            refs = tuple(dict.fromkeys(primary))
    refs = () if not refs and mode == 'leased' else _bounded(refs, limit)
    if len({ref.key for ref in refs}) != len(refs):
        raise ArchiveError('archive.selection_invalid')
    base = _published(request.base) if request.base else None
    if base and any(base not in _published(ref.relative_path).parents for ref in refs):
        raise ValueError('The requested member lies outside the folder.')
    for ref in refs:
        space.store.inspect_member(ref)
    if mode == 'edition' and all(
            ref.role == 'wiki' and ref.prefix.startswith('regional-mart/') for ref in refs):
        refs, attachment = _regional(space, refs, request.coverage)
        base = None
    elif request.coverage:
        raise ValueError('Select a complete regional edition for its coverage report.')
    elif mode == 'edition':
        if not space.store.check_members(refs):
            raise ValueError('Select one complete, verified edition.')
    elif mode == 'replay' and task != 'cbr_originals':
        closed = _replay(space, refs, limit)
        if report is not None and set(refs) != set(closed):
            raise ValueError('Incomplete DBF replay inventory.')
        refs = closed
    if mode == 'tree':
        # The full space path is a storage coordinate, unlike a compact ZIP name.
        # Reject case collisions before any recipient mutation.
        entries = tuple(ArchiveEntry(ref, _published(ref.relative_path).as_posix(),
                                     ByteIdentity(ref.sha256, ref.size)) for ref in refs)
    else:
        entries = archive_entries(refs, base)
    if mode in ('group', 'leased'):
        from .membership import complete
        entries = complete(space, request, entries, limit)
    if request.run and request.mode == "exact":
        by_key = {entry.source.key: entry for entry in entries}
        entries = tuple(by_key[ref.key] for ref in refs)
    if report is not None and task == 'cbr_originals':
        entries = _collection_entries(entries, report)
    if attachment is not None:
        entries = (*entries, attachment)
    return entries, report, status


def resolve_selection(space, selection, *, mode=None, goal=None, recursive=True, include_coverage=False,
                      query=None, columns=None, filename=None, max_members=MAX_MEMBERS, max_bytes=MAX_BYTES,
                      checkpoint=lambda: None):
    """Return frozen pins plus a bounded report or generated CSV for this invocation only."""
    _check_limits(max_members, max_bytes)
    checkpoint()
    request = _request(space, selection, mode, recursive, goal, include_coverage,
                       query, columns, filename, max_members)
    if request.mode == 'query':
        snapshot, specification, columns, name = request.query
        export_query = getattr(space, '_export_query', None) or space.universe.export_query
        auxiliary = export_query(snapshot, json.loads(specification), columns=columns,
                                 max_bytes=min(AUX_LIMIT, max_bytes))
        entries = (ArchiveEntry(None, name, ByteIdentity.of(auxiliary)),)
        status = 'complete'
    else:
        entries, auxiliary, status = _collect(space, request, max_members)
    if len(entries) > max_members or sum(item.identity.size for item in entries) > max_bytes:
        raise ArchiveError('archive.selection_invalid')
    names = tuple(relative_path(entry.name) for entry in entries)
    if any(part.startswith('.') for name in names for part in name.split('/')):
        raise ArchiveError('archive.unsafe_member')
    validate_output_names(names)
    refs = tuple(item.source for item in entries if isinstance(item.source, FileRef))
    if refs and space.store.check_receipts(refs):
        raise ValueError('Unverified transfer edition.')
    for ref in refs:
        checkpoint()
        if space.store.probe(ref) not in ('ready', 'restorable'):
            raise ValueError('An exact member is missing or changed.')
    space_id = space.store.space_id
    proof = _digest([space_id, request.mode, request.run, request.goal, request.coverage,
                     request.base, request.query, [ref.key for ref in refs]])
    naming = 'portable-relative'
    identity = _digest([proof, naming, status, [
        (index, item.source.key if item.source else None, item.name, item.identity.sha256, item.identity.size)
        for index, item in enumerate(entries)]])
    frozen = FrozenSelection(space_id, request.mode, proof, entries, status, naming, identity, request)
    if isinstance(selection, FrozenSelection) and selection != frozen:
        raise ValueError('The frozen transfer selection changed.')
    return frozen, auxiliary


def freeze(space, selection, **options):
    return resolve_selection(space, selection, **options)[0]
