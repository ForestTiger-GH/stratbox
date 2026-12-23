"""Workbook discovery and physical qualification without managed retention."""
from stratbox.domains.cbr.common.workbooks import BOOKS


def catalog():
    """Enumerate registered roles independently of observed publisher editions."""
    from stratbox.domains.cbr.common.service import alignment_scope, calculated_tables, profiles

    def describe(spec):
        scope, restriction = alignment_scope(spec.series)
        return dict(code=spec.code, series=spec.series, stem=spec.stem, layout=spec.layout,
                    tables=spec.roles, calculated=calculated_tables(spec.series), profiles=profiles(spec.series),
                    rolling=spec.rolling, requires_heading=spec.layout in ('F', 'X') or spec.code == 'C16',
                    alignment=scope, restriction=restriction)

    return tuple(describe(spec) for spec in BOOKS.values())


def inspect_workbook(target, data, *, checkpoint=None):
    """Return original names, escaped names, anchors, physical origin and candidate roles."""
    from hashlib import sha256
    from collections import Counter
    from stratbox.core.formats.spreadsheets.cells import probe_workbook
    from stratbox.domains.cbr.domain import DOMAIN
    from stratbox.domains.cbr.methods.tables.statistics.matching import role
    from stratbox.shared.errors import StratboxValueError
    book = BOOKS.get(target)
    if book is None and target != 'cbr.banking_sector_structure.obs_table_20s':
        raise ValueError('cbr.sheet.unknown_series')
    settings = DOMAIN.series[target].commands['command.table.interpret'].settings
    sheets = []
    for item in probe_workbook(data, checkpoint=checkpoint):
        title = dict(item['anchors']).get('A1', '')
        key = None
        try:
            if book is None:
                state = 'inventory_only'
            elif book.layout == 'X':
                from stratbox.domains.cbr.methods.tables.statistics.headings import industry_heading
                key = industry_heading(book, title, item['name'])
            else:
                key = role(settings, item['name'], title)
            if book is not None:
                state = 'candidate' if key else 'unknown'
                if not key and book.layout in ('A', 'R') and role(settings, item['name']):
                    state = 'conflict'
        except (ValueError, StratboxValueError):
            state = 'conflict'
        if item['visibility'] != 'visible':
            state = 'hidden'
        sheets.append(dict(item, escaped=ascii(item['name']), table=key, state=state))
    counts = Counter(item['table'] for item in sheets if item['state'] == 'candidate')
    for item in sheets:
        if item['state'] == 'candidate' and counts[item['table']] > 1:
            item['state'] = 'ambiguous'
    from stratbox.shared.data.codecs.identity import fingerprint
    for item in sheets:
        item['signature'] = fingerprint((target, item['name'], item['visibility'], item['anchors'],
                                         item['anchor_types'], item['merges'], item['merge_count']))
    return dict(series=target, sha256=sha256(data).hexdigest(), size=len(data),
                sheets=tuple(sheets), missing=tuple(t for t in book.roles if not counts[t]) if book else ())


def request(series, *, issue='rolling', tables=None, material=None, filename=None,
            periods=(), regions=None, retain=(), read_from=None, network='offline',
            edition=None, known_at=None):
    """Expand a workbook request into independently addressable, shareable results."""
    from stratbox.actions.preparation.goals import Goal, Request
    spec = BOOKS[series]
    wanted = spec.roles if tables is None else tuple(tables)
    if isinstance(tables, str) or not wanted or len(set(wanted)) != len(wanted):
        raise ValueError('cbr.sheet.invalid_request')
    inputs = {} if material is None else dict(material=material, format='xlsx')
    if filename:
        inputs['filename'] = filename
    return Request(tuple(Goal(key, target=series, result='records', issue=issue, table=key,
                              inputs=inputs, periods=periods, regions=regions, edition=edition,
                              retain=retain, read_from=read_from) for key in wanted),
                   network=network, known_at=known_at)


def _scope(series, issue, wanted, selection, use):
    from stratbox.shared.data.codecs.identity import fingerprint
    if isinstance(wanted, str):
        raise ValueError('cbr.sheet.invalid_request')
    keys = tuple(sorted(wanted))
    if not keys or len(set(keys)) != len(keys) or series not in BOOKS:
        raise ValueError('cbr.sheet.invalid_request')
    return fingerprint((series, issue, keys, selection, use))


def promote(space, refs, *, expected_candidate='', tables=None, use='source'):
    """Only a coherent, verified set can advance the accepted pointer for this scope."""
    from stratbox.domains.cbr.common.service import profiles
    refs = tuple(refs)
    if not refs:
        raise ValueError('records.empty_release')
    target, issue, edition, selection = (refs[0].metadata['descriptor'][k]
                                        for k in ('target', 'issue', 'edition', 'selection_id'))
    if isinstance(tables, str):
        raise ValueError('cbr.sheet.invalid_request')
    wanted = BOOKS[target].roles if tables is None else tuple(tables)
    scope = _scope(target, issue, wanted, selection, use)
    members = {}
    ready = True
    for ref in refs:
        d = ref.metadata['descriptor']
        key = d['table']
        if (key in members or key not in wanted or d['profile_id'] not in profiles(target)
                or (d['target'], d['issue'], d['edition'], d['selection_id']) != (target, issue, edition, selection)):
            raise ValueError('records.incoherent_edition')
        table = space.open_records(ref, profile=d['profile_id'], selection=selection, purpose=use)['dataset']
        ready &= use in table.coverage.eligible_uses and not table.coverage.pending_controls
        if use != 'source':
            ready &= table.coverage.complete
        members[key] = ref
    missing = tuple(sorted(set(wanted) - members.keys()))
    metadata = dict(target=target, issue=issue, edition=edition, selection=selection, use=use,
                    tables=tuple(sorted(wanted)), missing=missing)
    return space.store.publish_record_snapshot(scope, tuple(members[k] for k in sorted(members)),
        metadata=metadata, complete=ready and not missing, expected_candidate=expected_candidate)


def heads(space, series, issue='rolling', *, tables=None, selection='full', use='source'):
    scope = _scope(series, issue, BOOKS[series].roles if tables is None else tables, selection, use)
    return space.store.record_heads(scope)


def compare(previous, current):
    """An edition comparison reports restatements independently of new periods."""
    def index(tables):
        result = {}
        for table in tables:
            if table.table in result:
                raise ValueError('records.incoherent_edition')
            result[table.table] = table
        if not result or len({(t.series, t.issue, t.edition, t.coverage.scope) for t in result.values()}) != 1:
            raise ValueError('records.incoherent_edition')
        return result

    left, right = index(previous), index(current)
    a, b = next(iter(left.values())), next(iter(right.values()))
    if (a.series, a.issue, a.coverage.scope) != (b.series, b.issue, b.coverage.scope):
        raise ValueError('records.incoherent_edition')
    def rows(table):
        return {tuple(row[k] for k in table.key): (row['period'], row['value'], row['value_status'],
                row['unit'], row['scale']) for row in table.rows}
    changes = {}
    for key in sorted(left.keys() & right.keys()):
        old, new = rows(left[key]), rows(right[key])
        changes[key] = dict(added=tuple(sorted(new.keys() - old.keys())),
                            removed=tuple(sorted(old.keys() - new.keys())),
                            restated=tuple(sorted(k for k in old.keys() & new.keys() if old[k] != new[k])))
    return dict(added=tuple(sorted(right.keys() - left.keys())),
                removed=tuple(sorted(left.keys() - right.keys())), changes=changes)


def portable_zip(space, references):
    """Create a bounded, path-independent package of verified worksheet groups."""
    from io import BytesIO
    from zipfile import ZipFile, ZIP_DEFLATED
    from stratbox.shared.identity import canonical_manifest_bytes
    from stratbox.domains.cbr.common.service import filename, profiles
    result, entries, used = BytesIO(), [], 0
    with ZipFile(result, 'w', compression=ZIP_DEFLATED) as out:
        for ref in references:
            d = ref.metadata['descriptor']
            if d['target'] not in BOOKS or d['profile_id'] not in profiles(d['target']):
                raise ValueError('records.profile_mismatch')
            space.open_records(ref, profile=d['profile_id'], selection=d['selection_id'])
            name = filename(d['target'], d['issue'], d['table'], d['selection_id'], d['edition'])
            if name in entries or len(entries) >= 128:
                raise ValueError('records.package_limit')
            entries.append(name)
            companion = canonical_manifest_bytes(dict(identity=ref.metadata['group_identity'], descriptor=d))
            used += len(companion) + ref.size
            if used > 256 * 1024**2:
                raise ValueError('records.package_limit')
            out.writestr(name, space.read(ref))
            out.writestr(name + '.descriptor.json', companion)
        if not entries:
            raise ValueError('records.empty_release')
        out.writestr('manifest.json', canonical_manifest_bytes(dict(version=1, tables=entries)))
    return result.getvalue()


def import_zip(space, payload):
    """Verify all bytes and descriptor inverses before the first local publication."""
    from io import BytesIO
    from zipfile import ZipFile
    import json
    from stratbox.domains.cbr.common.service import profiles, verify
    from stratbox.shared.data.space.statistical_csv import verify_group, MAX_DESCRIPTOR, MAX_BYTES
    from stratbox.shared.identity import canonical_manifest_bytes
    if type(payload) is not bytes or len(payload) > 257 * 1024**2:
        raise ValueError('records.package_limit')
    verified, keys = [], set()
    with ZipFile(BytesIO(payload)) as archive:
        files = archive.infolist()
        names = {item.filename for item in files}
        if (len(files) > 257 or len(names) != len(files) or len({n.casefold() for n in names}) != len(names)
                or sum(item.file_size for item in files) > 257 * 1024**2 or any(
                    item.is_dir() or item.flag_bits & 1 or item.orig_filename != item.filename
                    or item.filename.startswith(('/', '.')) or '\\' in item.filename or ':' in item.filename
                    or any(p in ('', '.', '..') for p in item.filename.split('/')) for item in files)):
            raise ValueError('records.package_limit')
        tables = {n for n in names if n.endswith('.csv')}
        expected = tables | {name + '.descriptor.json' for name in tables}
        if 'manifest.json' in names:
            expected.add('manifest.json')
            if archive.getinfo('manifest.json').file_size > 64 * 1024:
                raise ValueError('records.package_limit')
            declared = json.loads(archive.read('manifest.json'))
            if (declared['version'] != 1 or set(declared['tables']) != tables
                    or len(declared['tables']) != len(tables)):
                raise ValueError('records.package_manifest')
        if not tables or names != expected:
            raise ValueError('records.package_manifest')
        for name in sorted(tables):
            companion = name + '.descriptor.json'
            if archive.getinfo(companion).file_size > MAX_DESCRIPTOR or archive.getinfo(name).file_size > MAX_BYTES:
                raise ValueError('records.package_limit')
            raw = archive.read(companion)
            part = json.loads(raw)
            if set(part) != {'identity', 'descriptor'} or canonical_manifest_bytes(part) != raw:
                raise ValueError('records.package_manifest')
            group = dict(part, data=archive.read(name))
            desc = group['descriptor']
            series, profile_id, scope = desc['target'], desc['profile_id'], desc['selection_id']
            key = series, desc['issue'], desc['edition'], desc['table'], scope
            if series not in BOOKS or profile_id not in profiles(series) or key in keys:
                raise ValueError('records.profile_mismatch')
            keys.add(key)
            profile = space._catalog.statistics.record_profiles[profile_id]
            table = verify_group(group, profile, scope)['dataset']
            verify(table)
            verified.append((profile, scope, group))
    return tuple(space.retain_records(profile=profile, selection=scope, group=group)['references'][0]
                 for profile, scope, group in verified)
