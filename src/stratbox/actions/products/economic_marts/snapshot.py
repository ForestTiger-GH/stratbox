"""Manifest for selected immutable records. No file discovery or provider access here."""
from __future__ import annotations

from datetime import date
from hashlib import sha256
import json
from pathlib import PurePosixPath
import re
import zlib

from stratbox.domains.cbr.common.workbooks import BOOKS
from stratbox.domains.minfin.common import national_display as fiscal
from stratbox.domains.fns.methods.products.requirements import SERIES
from stratbox.domains.rosstat.common.national_display import INDICATORS, TARGET
from stratbox.domains.rosstat.common.population.compact import identify
from stratbox.domains.rosstat.common.population.records import COLUMNS, SCHEMAS, rows as population_rows
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.reference.geography import registry_digest

from ..regional_mart.contracts import ROLES
from ..regional_mart.periods.catalog import (
    INDUSTRY, POPULATION, OPENING, sheets_for, targets_for,
)

NATIVE = 'source-observations.v1'
WIDE = 'regional-archive.v1'
GROUP = 'statistical_csv'
TARGETS = frozenset((*targets_for(sheets_for()), TARGET, *fiscal.TARGETS))


def payload(item):
    """Restore at most one CSV. Snapshot identity always uses the uncompressed digest."""
    data = item['data']
    if type(data) is not bytes or not 0 < len(data) <= 256 * 1024**2:
        raise ValueError('Invalid records payload')
    if 'zlib_size' not in item:
        return data
    size = item['zlib_size']
    if type(size) is not int or not 0 < size <= 256 * 1024**2:
        raise ValueError('Invalid uncompressed table size')
    decoder = zlib.decompressobj()
    try:
        body = decoder.decompress(data, size + 1)
    except zlib.error as exc:
        raise ValueError('Damaged compressed table') from exc
    if len(body) != size or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError('Incomplete table or trailing data')
    return body


def catalogue(tables):
    if any(item['target'] in fiscal.TARGETS for item in tables):
        return INDICATORS + fiscal.INDICATORS
    return INDICATORS


def _day(target, issue):
    if target in fiscal.TARGETS or (target in BOOKS and BOOKS[target].rolling):
        if issue != 'rolling':
            raise ValueError('A current publication has no historical issue date.')
        return None
    if target in (TARGET, INDUSTRY):
        issue += '-01'
    if target == POPULATION:
        issue += '-01-01'
    day = date.fromisoformat(issue)
    if day.isoformat() != issue:
        raise ValueError('Non-canonical issue identifier.')
    return day


def validate(records):
    as_of = date.fromisoformat(records['as_of'])
    through = date.fromisoformat(records['through'])
    if (through < OPENING.replace(day=1) or through >= as_of.replace(day=1) or through.replace(day=1) != through
            or not records['tables']):
        raise ValueError('Use closed observation months and a nonempty records manifest.')
    paths, members, index, revisions = set(), set(), [], {}
    for item in records['tables']:
        target, issue, schema = item['target'], item['issue'], item['schema']
        name, data = item['path'], payload(item)
        path = PurePosixPath(name)
        if (target not in TARGETS or path.is_absolute() or path.as_posix() != name
                or any(p.startswith('.') or ':' in p or chr(92) in p for p in path.parts)
                or path.suffix.casefold() != '.csv' or name.casefold() in paths
                or type(data) is not bytes or not 0 < len(data) <= 256 * 1024**2
                or sha256(data).hexdigest() != item['sha256']):
            raise ValueError(f'Invalid records member or digest: {name}')
        permitted = {fiscal.SCHEMA} if target in fiscal.TARGETS else {NATIVE}
        if target in SERIES:
            permitted.add(WIDE)
        if target == POPULATION:
            permitted = {SCHEMAS['regions']}
            channel, year, role = identify(path.name)
            if data.partition(b'\n')[0].rstrip(b'\r') != ','.join(COLUMNS['regions']).encode():
                raise ValueError(f'population.rebuild_required: {name}. Expected the compact regional schema.')
            tuple(population_rows(data, 'regions', channel, issue, source_hash=item.get('source_sha256') or None))
            if role != 'regions' or year != issue:
                raise ValueError('Select one current regional population table for its issue year.')
        member, group = '', ''
        if schema == GROUP and (target in BOOKS or target in SERIES):
            descriptor = item['descriptor']
            group = item['group_identity']
            if (fingerprint(descriptor) != group or descriptor['target'] != target
                    or descriptor['issue'] != issue or descriptor['sha256'] != item['sha256']
                    or descriptor['edition'] != item['source_sha256'] or descriptor['selection_id'] != 'full'):
                raise ValueError(f'Unverified statistical table: {name}')
            if target in BOOKS:
                member = descriptor['table'].removeprefix('apk.')
                if member not in BOOKS[target].roles or descriptor['kind'] not in ('native', 'derived'):
                    raise ValueError('Unbound bank worksheet.')
                if descriptor['kind'] == 'derived' and not descriptor['table'].startswith('apk.'):
                    raise ValueError('The regional books accept only the selected agriculture calculation.')
            elif descriptor['kind'] != 'native':
                raise ValueError('Expected native register records.')
            permitted.add(GROUP)
        key = target, issue
        edition = schema, item.get('source_sha256', '')
        if (schema not in permitted or (target, issue, member) in members
                or revisions.setdefault(key, edition) != edition):
            raise ValueError(f'Unqualified schema or competing releases: {name}')
        day = _day(target, issue)
        available = date.fromisoformat(item['available_on'])
        if available > as_of or day and day > available:
            raise ValueError(f'Publication outside the approved cut: {name}')
        carrier = item.get('source_sha256', '')
        if carrier and not re.fullmatch('[0-9a-f]{64}', carrier):
            raise ValueError('Invalid source edition digest.')
        index.append((target, issue, schema, name, item['sha256'], carrier, available.isoformat(), group))
        paths.add(name.casefold())
        members.add((target, issue, member))
    scope = dict(version=1, through=str(through), as_of=str(as_of), tables=sorted(index),
                 geography=registry_digest(), national=[vars(s) for s in catalogue(records['tables'])],
                 regional={role: [dict(vars(s), rule=s.rule.value) for s in sheets_for(role=role)] for role in ROLES})
    return sha256(json.dumps(scope, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def horizon(records):
    from calendar import monthrange
    point = date.fromisoformat(records['through'])
    return point.replace(day=monthrange(point.year, point.month)[1])


def pack(records):
    """Keep row descriptors opaque to the graph's reference search, even across many dated groups."""
    from stratbox.shared.data.codecs.canonical import canonical_tree
    metadata, bodies = [], []
    for item in records['tables']:
        header = {k: v for k, v in item.items() if k != 'data'}
        metadata.append(json.dumps(canonical_tree(header, max_nodes=500_000),
                                   ensure_ascii=False, separators=(',', ':')).encode())
        bodies.append(item['data'])
    return dict(as_of=records['as_of'], through=records['through'],
                manifest=tuple(metadata), payloads=tuple(bodies))


def unpack(records):
    from stratbox.shared.data.codecs.portable import restore_tree
    if 'tables' in records:
        return records
    tables = []
    for encoded, data in zip(records['manifest'], records['payloads'], strict=True):
        if type(encoded) is not bytes or len(encoded) > 16 * 1024**2:
            raise ValueError('Invalid record descriptor.')
        header = restore_tree(json.loads(encoded), max_nodes=500_000)
        tables.append(dict(header, data=data))
    return dict(as_of=records['as_of'], through=records['through'], tables=tuple(tables))
