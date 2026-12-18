"""Import reviewed regional CSV collections as dated evidence without creating originals."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from io import StringIO
import os
from pathlib import Path
import re
import stat

from stratbox.actions.products.regional_mart.periods.catalog import sheets_for, targets_for
from stratbox.domains.fns.methods.validation.sme import require_consistent
from stratbox.domains.fns.common.mappings import KINDS, MEASURE_ORDER
from stratbox.domains.fns.common.semantics import COUNTER_ALIASES
from stratbox.shared.data.space.refs import FileRef
from stratbox.shared.reference.geography import resolve_region

from stratbox.sdk.analytical.regional.inputs import _in_calendar
from stratbox.sdk.space.intake.recognition import Incoming, _stamp

_SCHEMA = 'regional-archive.v1'
_TAGS = {'1-YUR': 'fns.1yur', 'SME-REG': 'fns.sme'}
_COLLECTIONS = {
    'organizations/legal-entity-population': 'fns.1yur',
    'organizations/sme-register-population': 'fns.sme',
}
_MAX_FILE = 16 * 1024**2
_MAX_BATCH = 512 * 1024**2
_LEGAL_FIELDS = {f'le_{measure}__{kind}' for measure in MEASURE_ORDER for kind in KINDS.values()}
_SME_FIELDS = {alias for _, alias in COUNTER_ALIASES}


def _fns(target, day, data):
    sme = target == 'fns.sme'
    if day.day != (10 if sme else 1) and not (sme and day == date(2016, 8, 1)):
        raise ValueError('Invalid FNS archive reference date.')
    source = csv.reader(StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    names = next(source, [])
    fields = _SME_FIELDS if sme else _LEGAL_FIELDS
    required = 'total' if sme else 'le_not_ceased__all'
    if (names[:2] != ['region_code', 'region_name'] or required not in names[2:]
            or len(set(names)) != len(names) or not set(names[2:]) <= fields):
        raise ValueError('Invalid FNS regional archive columns.')
    seen, warnings = set(), set()
    for row in source:
        if (len(row) != len(names) or not row[1].strip()
                or row[0] and not re.fullmatch('[0-9]{2,3}', row[0])
                or any(token and not re.fullmatch('[0-9]{1,18}', token) for token in row[2:])):
            raise ValueError(f'Invalid FNS regional archive row {source.line_num}.')
        if sme:
            data_row = dict(zip(names, row))
            require_consistent({key: int(data_row[alias]) for key, alias in COUNTER_ALIASES if data_row.get(alias)})
        # A historical code may be shared by a composite and one of its members.
        key = row[0], row[1]
        if key in seen:
            raise ValueError(f'Duplicate regional archive row {source.line_num}.')
        seen.add(key)
        if row[0] in ('29', '72'):
            match = resolve_region(row[1], source=target, code=row[0], as_of=day)
            if not match.row_id:
                warnings.add(f'{match.status}: {target} {day} {row[0]}')
    if not seen:
        raise ValueError('Empty regional archive table.')
    return len(seen), tuple(sorted(warnings))


def _members(directory, allowed, checkpoint, *, year=None, issue=None):
    """Visit direct files, year folders and optional dated delivery leaves. Ignore links."""
    if directory.is_symlink() or not directory.is_dir() or directory.resolve() != directory:
        return
    with os.scandir(directory) as entries:
        for index, entry in enumerate(entries):
            if index >= 10000:
                raise ValueError('Regional archive directory exceeds its entry limit.')
            if index % 128 == 0:
                checkpoint()
            name = entry.name
            if name.startswith(('.', '~$')) or entry.is_symlink():
                continue
            path = Path(entry.path)
            if entry.is_dir(follow_symlinks=False):
                if not year and re.fullmatch('[0-9]{4}', name):
                    yield from _members(path, allowed, checkpoint, year=name)
                elif not issue and re.fullmatch((year or '[0-9]{4}') + '-[0-9]{2}-[0-9]{2}', name):
                    yield from _members(path, allowed, checkpoint, year=name[:4], issue=name)
                continue
            stem, separator, tag = name.upper().removesuffix('.CSV').rpartition('_')
            if not name.lower().endswith('.csv') or not separator or tag not in _TAGS:
                continue
            info = entry.stat(follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode):
                continue
            target = _TAGS[tag]
            if target not in allowed:
                raise ValueError(f'Misplaced regional archive delivery: {name}.')
            if not re.fullmatch('[0-9]{4}-[0-9]{2}-[0-9]{2}', stem):
                raise ValueError(f'Invalid regional archive filename: {name}.')
            day = date.fromisoformat(stem)
            if year and year != stem[:4] or issue and issue != stem:
                raise ValueError(f'Regional archive date disagrees with folder: {name}.')
            yield target, day, Incoming(path, stem, info.st_size, _stamp(info))


@dataclass(frozen=True)
class ArchiveEntry:
    """A read-only, scoped archive decision, including unresolved FNS perimeter codes."""

    target: str
    issue: str
    path: Path
    sha256: str
    row_count: int
    warnings: tuple[str, ...]
    action: str


def _sources(space, folder, targets, auto):
    """Enumerate known roots only. Never descend through unrelated collections."""
    if not auto:
        collection = 'fns.' + folder.name
        yield folder, {collection} if collection in targets else targets
    yield folder / 'regional-archive', targets
    for part, target in _COLLECTIONS.items():
        if target not in targets:
            continue
        yield folder / 'flakes' / part, {target}
        if not auto:
            yield folder / part, {target}
            yield folder / target.split('.')[1], {target}
    for target in sorted(targets):
        prefix = space.routes.resolve(target).prefix
        for role in ('originals', 'records', 'data/records'):
            yield folder / role / prefix, {target}


def _plan(space, folder, checkpoint, *, auto, targets, cutoff):
    space._check()
    if space.mode == 'rebuild':
        if auto and folder is None:
            return ()
        raise ValueError('A pinned rebuild cannot admit new regional observations.')
    roots = [(space.root, True)] if auto else []
    if folder is not None:
        root = Path(os.path.abspath(folder))
        if not root.is_dir():
            raise NotADirectoryError(root)
        if root.is_symlink() or root.resolve() != root:
            raise ValueError('A regional archive requires a direct directory.')
        # Scan the explicit choice first, including if it aliases an automatic root.
        roots.insert(0, (root, False))
    selected = set(targets).intersection(_TAGS.values())
    existing = {}
    for target in sorted(selected):
        for ref in space.inventory(target, role='records'):
            if ref.metadata.get('schema') == _SCHEMA:
                existing[target, date.fromisoformat(ref.metadata['source_date'])] = ref
    pending, total, visited = {}, 0, set()
    for root, automatic in roots:
        checked = []
        for path, allowed in _sources(space, root, selected, automatic):
            checked.append(path.relative_to(root).as_posix())
            if path in visited:
                continue
            visited.add(path)
            for target, day, item in _members(path, allowed, checkpoint):
                if cutoff is not None and not _in_calendar(target, day.isoformat(), cutoff):
                    continue
                checkpoint()
                total += item.size
                if total > _MAX_BATCH or len(pending) >= 10000:
                    raise ValueError('Regional archive exceeds its batch limit.')
                key = target, day
                data = item.bytes(limit=_MAX_FILE)
                digest = sha256(data).hexdigest()
                ref = existing.get(key)
                if ((key in pending and pending[key][0].sha256 != digest)
                        or (ref and ref.sha256 != digest)):
                    raise ValueError(f'Conflicting regional archive deliveries for {target} on {day}.')
                if key in pending:
                    continue
                state = space.store.probe(ref) if ref else 'missing'
                if state == 'conflict':
                    raise ValueError(f'Conflicting retained delivery for {target} on {day}.')
                try:
                    count, warnings = _fns(target, day, data)
                except (ValueError, csv.Error) as exc:
                    raise ValueError(f'Invalid regional archive {item.path.name}: {exc}') from exc
                action = {'restorable': 'restore', 'missing': 'admit'}.get(state, 'reuse')
                entry = ArchiveEntry(target, day.isoformat(), item.path, digest, count, warnings, action)
                pending[key] = entry, item, ref
        if not automatic and not pending:
            raise ValueError('No supported regional CSV for selected dates. Checked: ' + ', '.join(checked))
    return tuple(pending[key] for key in sorted(pending))


def preview_archive(space, folder, *, auto=False, targets, cutoff=None, checkpoint=lambda: None):
    """Validate all chosen deliveries without admitting, restoring or opening an online session."""
    return tuple(row[0] for row in _plan(space, folder, checkpoint, auto=auto, targets=targets, cutoff=cutoff))


def _import(space, folder, checkpoint, *, auto, targets, cutoff=None):
    pending = _plan(space, folder, checkpoint, auto=auto, targets=targets, cutoff=cutoff)
    result = []
    for entry, item, ref in pending:
        checkpoint()
        if entry.action != 'admit':
            if entry.action == 'restore':
                space.store.restore(ref)
            result.append(ref)
            continue
        data = item.bytes(limit=_MAX_FILE)
        if sha256(data).hexdigest() != entry.sha256:
            raise ValueError(f'Regional file changed during import: {item.path.name}.')
        result.extend(space.capture(entry.target, entry.issue, data, role='records', filename=item.path.name, metadata={
            'schema': _SCHEMA, 'source_date': entry.issue, 'date_basis': 'archive',
            'source_name': item.path.name, 'source_sha256': entry.sha256, 'row_count': entry.row_count,
            'table': 'regional-archive',
        }))
    return tuple(result)


def import_archive(space, folder, *, profile='ru-macro', preview=False, checkpoint=lambda: None):
    """Accept an explicit flat directory, a collection by year, or a full corpus root."""
    if folder is None:
        raise ValueError('A regional archive directory is required.')
    targets = targets_for(sheets_for(profile))
    if preview:
        return preview_archive(space, folder, targets=targets, checkpoint=checkpoint)
    return _import(space, folder, checkpoint, auto=False, targets=targets)


def auto_import(space, *, folder=None, targets=None, cutoff=None, checkpoint=lambda: None) -> tuple[FileRef, ...]:
    """Plan all roots together, so conflicting external and local deliveries fail before writing."""
    if targets is None:
        targets = targets_for(sheets_for('ru-macro'))
    return _import(space, folder, checkpoint, auto=True, targets=targets, cutoff=cutoff)
