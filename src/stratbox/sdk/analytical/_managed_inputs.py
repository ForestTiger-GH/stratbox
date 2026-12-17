"""Select managed publisher inputs before opening a history or directory task."""

from collections import defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path


def _heads(space, prefixes):
    groups = defaultdict(list)
    for prefix in sorted(set(prefixes)):
        refs = space.store.list('originals', prefix)
        order = space.store.delivery_order(refs)
        for ref in sorted(refs, key=lambda ref: order.get(ref.key, 0)):
            if ref.member.startswith('source.'):
                groups[ref.metadata['target']].append(ref)
    return groups


def rolling_candidates(space, target, inspected):
    """Only an unambiguous publisher or route name identifies a rolling slot."""
    from .._space_sources import matches_publisher
    route = space.routes.resolve(target)
    allowed = {route.slot, *route.aliases}
    return tuple(item for item in inspected if item.path.stem.lower().replace('_', '-') in allowed
                 or matches_publisher(space._catalog, route, item.path.name))


def intake(space, target, scans):
    if space.mode == 'rebuild':
        return ()
    route = space.routes.resolve(target)
    if route.prefix not in scans:
        scans[route.prefix] = space._scan_collection(route.prefix)
    rows = scans[route.prefix]
    if route.partition == 'rolling':
        rows = rolling_candidates(space, target, rows)
    return space._admit(target, inspected=rows)


def history(space, tmp, task, options):
    """Bind latest heads by exact family/date and let discovery fill gaps."""
    from .escrow import SOURCE
    from .industry import SOURCES
    sources = ({'escrow': SOURCE} if task == 'escrow_history' else
               {key: SOURCES[key] for key in options.get('series', SOURCES)})
    families, scans = {}, {}
    for family, target in sources.items():
        intake(space, target, scans)
        if space.network_allowed(target) and (space.mode == 'refresh' or space.reuse == 'validate'):
            continue
        families[family] = target
    groups = _heads(space, (space.routes.resolve(target).prefix for target in families.values()))
    first, last = str(options.get('date_from') or ''), str(options.get('date_to') or '9999-12-31')
    maps = {}
    for family, target in families.items():
        wanted = options.get('issues') or ()
        if isinstance(wanted, dict):
            wanted = wanted.get(family) or ()
        days = set(map(str, wanted))
        heads = {ref.metadata['issue']: ref for ref in groups[target] if ref.member.endswith('.xlsx')}
        for day, ref in heads.items():
            if first <= day <= last and (not days or day in days):
                if (space.network_allowed(target) and not space.store.checked(ref.relative_path).is_file()
                        and space.store.probe(ref) == 'missing'):
                    continue
                maps.setdefault(family, {})[day] = ref
    if maps:
        options['original_inputs'] = maps['escrow'] if task == 'escrow_history' else maps
    return ()


def history_name(ref):
    from .industry import SOURCES, _PREFIXES
    name = ref.metadata.get('filename')
    if not name or name in {ref.member, ref.metadata['slot'] + '.xlsx'}:
        day = date.fromisoformat(ref.metadata['issue'])
        for family, target in SOURCES.items():
            if target == ref.metadata['target']:
                return f"{_PREFIXES[family]}_{day:%Y%m%d}.xlsx"
        return day.strftime('%d%m%Y.xlsx')
    if Path(name).name != name or '\\' in name:
        raise ValueError('Unsafe publisher filename.')
    return name


def frank(space, directory, options):
    """Stage only new or changed files. Inventory limits apply across all families."""
    from .frank_directory import _families
    targets = _families(options.get('expected_families'))
    prefixes = {space.routes.resolve(target).prefix for target in targets}
    directory.mkdir()
    max_files = options.get('max_files', 1000)
    if type(max_files) is not int or not 1 <= max_files <= 10000:
        raise ValueError('max_files must be between 1 and 10000.')
    limit = int(options.get('max_archive_gib', 16) * 1024**3)
    member_limit = options.get('max_member_bytes') or limit
    unpacked_limit = options.get('max_unpacked_bytes') or limit
    known = {}
    for target, refs in _heads(space, prefixes).items():
        if target in targets:
            for ref in refs:
                if name := ref.metadata.get('filename'):
                    known[name.casefold()] = ref
    options.update(input_dir=directory, registered_reports=(), inventory_problem=None)
    staged, total = {}, 0
    if space.mode != 'rebuild':
        for prefix in sorted(prefixes):
            try:
                rows = space._scan_collection(prefix, max_files=max_files)
            except ValueError as error:
                if not str(error).startswith('intake.limit'):
                    raise
                options['inventory_problem'] = {'code': 'frank_rg.inventory_limit'}
                return
            for item in rows:
                source = item.bytes(limit=member_limit)
                filename = item.path.name
                key, digest = filename.casefold(), sha256(source).hexdigest()
                if key in staged:
                    if staged[key] != digest:
                        options['inventory_problem'] = {'code': 'frank_rg.delivery_conflict', 'filename': filename}
                        return
                    continue
                total += len(source)
                if total > unpacked_limit or len(staged) >= max_files:
                    options['inventory_problem'] = {'code': 'frank_rg.inventory_limit'}
                    return
                staged[key] = digest
                if key in known and known[key].sha256 == digest:
                    continue
                known.pop(key, None)
                (directory / filename).write_bytes(source)
    if len(set(known) | set(staged)) > max_files:
        options['inventory_problem'] = {'code': 'frank_rg.inventory_limit'}
        return
    options['registered_reports'] = tuple(known.values())
