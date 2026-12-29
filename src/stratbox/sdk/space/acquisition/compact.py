"""Portable statistical profiles, with provenance retained only for an admitted edition."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import re
import stat

from stratbox.actions.preparation.selection import service
from stratbox.actions.preparation.sharing import Entrance
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.layout import relative_path
from stratbox.shared.data.space.occurrences import partition

LIMIT = 128 * 1024**2


@dataclass(frozen=True)
class Detached:
    path: str
    issue: str
    stamp: tuple


def _stamp(root, relative):
    current = root
    for part in relative_path(relative).split('/'):
        current = current / part
        state = current.lstat()
        if stat.S_ISLNK(state.st_mode):
            raise ValueError('records.unsafe_path')
    if not stat.S_ISREG(state.st_mode) or not 0 < state.st_size <= LIMIT:
        raise ValueError('records.invalid_size')
    return state.st_dev, state.st_ino, state.st_size, state.st_mtime_ns, state.st_ctime_ns


def _detached(space, demand, route):
    owner = service(space._catalog, demand.series)
    prefix = 'records/' + route.prefix
    issue = demand.issue
    if demand.codec == 'group':
        name = owner.filename(demand.series, issue, demand.table)
    elif issue != 'rolling':
        name = owner.filename(demand.series, issue)
    else:
        folder = space.root / prefix
        if any((space.root / '/'.join(prefix.split('/')[:i])).is_symlink()
               for i in range(1, len(prefix.split('/')) + 1)):
            raise ValueError('records.unsafe_path')
        if not folder.is_dir():
            return None
        found = []
        for index, file in enumerate(folder.iterdir()):
            if index >= 10000:
                raise ValueError('space.inventory_limit')
            if file.suffix != '.csv':
                continue
            match = owner.recognize(str(file))
            if match and match[0] == demand.series:
                found.append((match[1], file.name))
        if not found:
            return None
        if len(found) > 1:
            raise ValueError('records.explicit_edition_required')
        issue, name = found[0]
    relative = prefix + '/' + name
    try:
        stamp = _stamp(space.root, relative)
    except FileNotFoundError:
        return None
    ref = Detached(relative, issue, stamp)
    return Entrance('records', fingerprint((demand.partition, relative, stamp)), ref,
                    stamp[2], pending=('verify_detached_table',))


def local(space, access, request, demand, route, position, pin, eligible):
    prefix = '/'.join((route.prefix, partition(route, demand.issue), route.slot))
    refs = (space.store.inspect_member(pin),) if pin is not None else access.inventory(prefix, position)
    day = demand.issue
    candidates = []
    for ref in reversed(refs):
        meta = ref.metadata
        if (ref.role != position or ref.prefix != prefix or meta.get('target') != demand.series
                or meta.get('asset_id') != route.asset_id
                or day != 'rolling' and meta.get('issue') != day
                or not eligible(meta, request.known_at)):
            continue
        if position == 'records':
            if demand.codec in ('delivery', 'statement'):
                from .records import record_eligible
                if ref.member != 'observations/part-0001.csv' or not record_eligible(
                        space, ref, demand.series, anchored=demand.codec == 'statement'):
                    continue
            elif ref.member != demand.table + '/part-0001.csv':
                continue
            if demand.codec == 'matrix' and meta.get('writer') != 'compact_matrix':
                continue
            if demand.codec == 'group':
                from stratbox.domains.russia.rosstat.common.population.records import table_metadata
                table_metadata(ref)
            digest = meta.get('source_sha256')
        else:
            if not ref.member.startswith('source.'):
                continue
            digest = ref.sha256
        if not demand.edition or digest == demand.edition:
            candidates.append((ref, digest))
    if candidates:
        if pin is None and len({(r.metadata.get('issue'), h or r.sha256) for r, h in candidates}) > 1:
            return Entrance(position, rejection='revision_conflict')
        ref = candidates[0][0]
        if space.store.probe(ref) not in ('ready', 'restorable'):
            return Entrance(position, rejection='unusable')
        return Entrance(position, fingerprint((demand.partition, ref.key, ref.sha256)),
                        ref, ref.size, pending=('verify_bytes',))
    if (position == 'records' and demand.codec not in ('delivery', 'statement') and not refs and not demand.edition and pin is None
            and request.known_at is None):
        found = _detached(space, demand, route)
        if found:
            return found
    return Entrance(position, rejection='missing')


def open_table(space, demand, ref):
    owner = service(space._catalog, demand.series)
    if demand.codec in ('delivery', 'statement'):
        from .records import records_dataset
        if ref.size > LIMIT:
            raise ValueError('records.invalid_size')
        return dict(dataset=records_dataset(space, ref), source_hash=ref.metadata['source_sha256'],
                    issue=ref.metadata['issue'])
    if isinstance(ref, Detached):
        if _stamp(space.root, ref.path) != ref.stamp:
            raise ValueError('space.binding_changed')
        with (space.root / ref.path).open('rb') as stream:
            data = stream.read(LIMIT + 1)
        if _stamp(space.root, ref.path) != ref.stamp or len(data) != ref.stamp[2]:
            raise ValueError('space.binding_changed')
        issue, digest = ref.issue, None
    else:
        data = space.read(ref)
        issue = ref.metadata['issue']
        digest = ref.metadata.get('source_sha256')
        if (len(data) > LIMIT or sha256(data).hexdigest() != ref.sha256
                or demand.codec == 'matrix' and ref.metadata.get('table_sha256') != ref.sha256):
            raise ValueError('records.pin_mismatch')
    if demand.codec == 'group':
        return dict(tables={demand.table: data}, issue=issue, source_hash=digest)
    return dict(dataset=owner.decode(demand.series, data, issue=issue),
                issue=issue, source_hash=digest)


def project(space, demand, goal, parent):
    owner = service(space._catalog, demand.series)
    if demand.codec == 'group':
        if demand.table not in parent['tables']:
            failure = parent['metadata'].get('role_failures', {}).get(demand.table, 'missing')
            raise ValueError('records.table_rejected.' + failure)
        data = parent['tables'][demand.table]
        dataset = owner.decode(demand.series, data, issue=demand.issue, table=demand.table)
        if demand.regions:
            wanted = set(demand.regions)
            dataset = tuple(row for row in dataset if row['region'] in wanted)
            if {r['region'] for r in dataset} != wanted:
                raise ValueError('records.region_missing')
        return dict(dataset=dataset, table=demand.table, data=data,
                    source_hash=parent.get('source_hash'), issue=demand.issue,
                    metadata=parent.get('metadata'), assessment=parent.get('assessment'))
    dataset = parent['dataset']
    if dataset.source_id != demand.series:
        raise ValueError('records.source_mismatch')
    if demand.codec in ('delivery', 'statement'):
        dataset = owner.select(dataset, metrics=goal.select or (), periods=demand.periods, regions=demand.regions)
    elif goal.select or demand.periods:
        dataset = owner.select(dataset, metrics=goal.select or (), periods=demand.periods)
    return dict(dataset=dataset, issue=parent['issue'], source_hash=parent.get('source_hash'))


def retain_group(space, demand, projections):
    from .population import retain_tables
    return retain_tables(space, demand.series, demand.issue,
                         {r['table']: r['data'] for r in projections},
                         source_hash=projections[0]['source_hash'], metadata=projections[0].get('metadata'))


def retain(space, demand, ref, item):
    if ref is not None and not isinstance(ref, Detached) and ref.role == 'records':
        return (ref,)
    if demand.codec == 'group':
        return retain_group(space, demand, [item])
    if demand.codec in ('delivery', 'statement'):
        from .writer import write_records
        route = space.routes.resolve(demand.series, purpose='originals')
        return write_records(space, space.capture, route, item['issue'], item['dataset'],
                             source_sha256=item['source_hash'])
    owner = service(space._catalog, demand.series)
    data = owner.encode(item['dataset'])
    issue = item['issue']
    if not re.fullmatch(r'(?:\d{4}-\d{2}-\d{2}|CAP-\d{8}T\d{6}Z)', issue or ''):
        issue = datetime.now(timezone.utc).strftime('CAP-%Y%m%dT%H%M%SZ')
    if len(data) > LIMIT or owner.encode(owner.decode(demand.series, data, issue=issue)) != data:
        raise ValueError('records.inverse_failed')
    meta = dict(table=demand.table, writer='compact_matrix', schema='statistical.matrix',
                table_sha256=sha256(data).hexdigest(), native_issue=item['issue'],
                source_kind='publication' if item.get('source_hash') else 'detached')
    if item.get('source_hash'):
        meta['source_sha256'] = item['source_hash']
    return space.capture(demand.series, issue, data, role='records',
                         filename=owner.filename(demand.series, issue), metadata=meta)
