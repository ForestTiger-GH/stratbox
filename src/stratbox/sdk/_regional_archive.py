"""Import reviewed regional CSV collections as dated evidence without creating originals."""
from __future__ import annotations

import csv
from datetime import date
from hashlib import sha256
from io import StringIO
import os
from pathlib import Path
import re
import stat

from stratbox.actions.products.regional_mart.catalog import BANK, SECTOR
from stratbox.actions.products.regional_mart.offices import validate_archive
from stratbox.domains.fns.common.mappings import KINDS, MEASURE_ORDER
from stratbox.domains.fns.common.semantics import COUNTER_ALIASES
from stratbox.shared.data.space.refs import FileRef

from ._space_intake import Incoming, _stamp

_SCHEMA = 'regional-archive.v1'
_TAGS = {'OFFICES': BANK, 'OFFICES-REG': SECTOR, '1-YUR': 'fns.1yur', 'SME-REG': 'fns.sme'}
_COLLECTIONS = {
    'organizations/legal-entity-population': 'fns.1yur',
    'organizations/sme-register-population': 'fns.sme',
    'banking/service-network/bank-regional-offices': BANK,
    'banking/service-network/territorial-offices': SECTOR,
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
    seen = set()
    for row in source:
        if (len(row) != len(names) or not row[1].strip()
                or row[0] and not re.fullmatch('[0-9]{2,3}', row[0])
                or any(token and not re.fullmatch('[0-9]{1,18}', token) for token in row[2:])):
            raise ValueError(f'Invalid FNS regional archive row {source.line_num}.')
        # A historical code may be shared by a composite and one of its members.
        key = row[0], row[1]
        if key in seen:
            raise ValueError(f'Duplicate regional archive row {source.line_num}.')
        seen.add(key)
    if not seen:
        raise ValueError('Empty regional archive table.')
    return len(seen)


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
                elif year and not issue and re.fullmatch(year + '-[0-9]{2}-[0-9]{2}', name):
                    yield from _members(path, allowed, checkpoint, year=year, issue=name)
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


def _sources(space, folder, auto):
    targets = set(_TAGS.values())
    if not auto:
        yield folder, targets
    yield folder / 'regional-archive', targets
    for part, target in _COLLECTIONS.items():
        yield folder / 'flakes' / part, {target}
        if not auto:
            yield folder / part, {target}
    routes = {}
    for target in targets:
        prefix = space.routes.resolve(target).prefix
        routes.setdefault(prefix, set()).add(target)
    for prefix, members in routes.items():
        for role in ('originals', 'records'):
            yield folder / role / prefix, members


def _import(space, folder, checkpoint, *, auto):
    space._check()
    if space.mode == 'rebuild':
        if auto:
            return ()
        raise ValueError('A pinned rebuild cannot admit new regional observations.')
    existing = {}
    for ref in space.store.list('records'):
        if ref.metadata.get('schema') == _SCHEMA:
            existing[ref.metadata['target'], date.fromisoformat(ref.metadata['source_date'])] = ref
    # Validate the entire selection before publishing even its first member.
    pending, total = {}, 0
    for path, allowed in _sources(space, folder, auto):
        for target, day, item in _members(path, allowed, checkpoint):
            checkpoint()
            total += item.size
            if total > _MAX_BATCH or len(pending) >= 10000:
                raise ValueError('Regional archive exceeds its batch limit.')
            key = target, day
            data = item.bytes(limit=_MAX_FILE)
            digest = sha256(data).hexdigest()
            if ((key in pending and pending[key][1] != digest)
                    or (key in existing and existing[key].sha256 != digest)):
                raise ValueError(f'Conflicting regional archive deliveries for {target} on {day}.')
            if key in pending:
                continue
            if key in existing:
                space.store.verify(existing[key])
                count = existing[key].metadata['row_count']
            else:
                try:
                    count = (validate_archive(target, day, data) if target in (SECTOR, BANK)
                             else _fns(target, day, data))
                except (ValueError, csv.Error) as exc:
                    raise ValueError(f'Invalid regional archive {item.path.name}: {exc}') from exc
            pending[key] = item, digest, count
    result = []
    for key in sorted(pending):
        checkpoint()
        if key in existing:
            result.append(existing[key])
            continue
        target, day = key
        item, digest, count = pending[key]
        data = item.bytes(limit=_MAX_FILE)
        if sha256(data).hexdigest() != digest:
            raise ValueError(f'Regional file changed during import: {item.path.name}.')
        result.extend(space.capture(target, day, data, role='records', filename=item.path.name, metadata={
            'schema': _SCHEMA, 'source_date': day.isoformat(), 'date_basis': 'archive',
            'source_name': item.path.name, 'source_sha256': digest, 'row_count': count,
            'table': 'regional-archive',
        }))
    return tuple(result)


def import_archive(space, folder, *, checkpoint=lambda: None) -> tuple[FileRef, ...]:
    """Accept an explicit flat directory, a collection by year, or a full corpus root."""
    root = Path(os.path.abspath(folder))
    if not root.is_dir():
        raise NotADirectoryError(root)
    if root.is_symlink() or root.resolve() != root:
        raise ValueError('A regional archive requires a direct directory.')
    return _import(space, root, checkpoint, auto=False)


def auto_import(space, *, checkpoint=lambda: None) -> tuple[FileRef, ...]:
    """Limit automatic discovery to declared collection roots, never the entire workspace."""
    return _import(space, space.root, checkpoint, auto=True)
