"""Bind notebook recipes to the same registered inputs, outputs and receipt owner."""
from __future__ import annotations

from datetime import date
from pathlib import Path
import shutil
import json
from hashlib import sha256
from tempfile import TemporaryDirectory

from ._space_intake import FORM_FILE
from ._space_results import logical, receipt
from .analytical._run_state import request_digest
from .analytical.workspace import AnalyticalWorkspace

_PRODUCTS = {
    'kep2': 'rosstat.kep2.monthly', 'banking_forms': 'cbr.forms.workbook',
    'industry_apk': 'cbr.industries.workbook', 'escrow_history': 'cbr.escrow.history',
    'regional_mart': 'regional_mart',
}


def _deliveries(space, prefix):
    """Reuse the newest observed carrier even after a return to older bytes."""
    refs = space.store.list('originals', prefix)
    order = space.store.delivery_order(refs)
    return sorted(refs, key=lambda ref: order.get(ref.key, 0))


def _frank(space, directory, options):
    selected = options.get('expected_families')
    targets = set(selected) if selected else {r.target for r in space.routes.entries if r.target.startswith('frg.')}
    prefixes = {space.routes.resolve(k).prefix for k in targets}
    directory.mkdir()
    names = {}
    total = 0
    limit = int(options.get('max_archive_gib', 16) * 1024**3)
    member_limit = options.get('max_member_bytes') or limit
    unpacked_limit = options.get('max_unpacked_bytes') or limit

    def stage(filename, source):
        nonlocal total
        if Path(filename).name != filename or '/' in filename or '\\' in filename:
            raise ValueError('Invalid delivered report name.')
        digest = sha256(source).digest()
        previous = names.get(filename.casefold())
        if previous:
            if digest == previous:
                return
            raise ValueError(f'Conflicting reports under the same name: {filename}')
        total += len(source)
        if total > unpacked_limit or len(names) >= options.get('max_files', 1000):
            raise ValueError('Frank RG delivery exceeds the requested limits.')
        names[filename.casefold()] = digest
        (directory / filename).write_bytes(source)

    for prefix in sorted(prefixes):
        if space.mode != 'rebuild':
            for item in space._scan_collection(prefix, max_files=options.get('max_files', 1000)):
                stage(item.path.name, item.bytes(limit=member_limit))
        for ref in reversed(_deliveries(space, prefix)):
            name = ref.metadata.get('filename')
            if name and name.casefold() not in names and ref.metadata['target'] in targets:
                if ref.size > member_limit:
                    raise ValueError('Frank RG member exceeds the requested limit.')
                stage(name, space.read(ref))
    options['input_dir'] = directory


def _native_file(space, ref, tmp):
    """Feed parsers the publisher name even when a user chose a dated public copy."""
    path = space.store.path(ref)
    name = ref.metadata.get('filename')
    if not name or name == path.name:
        return path
    if Path(name).name != name or '\\' in name or name.startswith('.'):
        raise ValueError('Invalid publisher filename.')
    folder = tmp / sha256(ref.key.encode()).hexdigest()
    folder.mkdir()
    return shutil.copyfile(path, folder / name)


def _forms(space, options, tmp):
    prefix = space.routes.resolve('cbr.reporting_forms.f101').prefix
    first = str(options.get('date_from') or '')
    last = str(options.get('date_to') or '9999-12-31')
    codes = {str(code).removeprefix('form-').removeprefix('0409')
             for code in options.get('form_codes') or ()}
    days = {date.fromisoformat(str(d)).isoformat() for d in options.get('dates_override') or ()}

    def requested(code, issue):
        return (not codes or code in codes) and (issue in days if days else first <= issue <= last)
    files = {}
    retained = {}
    for ref in _deliveries(space, prefix):
        if ref.member.startswith('source.') and requested(ref.metadata['slot'][-3:], ref.metadata['issue']):
            retained[(ref.metadata['slot'][-3:], ref.metadata['issue'])] = ref
    if space.mode != 'rebuild':
        seen = set()
        for item in space._scan_collection(prefix):
            match = FORM_FILE.fullmatch(item.path.name)
            if not match:
                continue
            code, y, m, d, fmt = match.groups()
            issue = date(int(y), int(m), int(d)).isoformat()
            if not requested(code, issue):
                continue
            if item.declared and item.declared != issue:
                raise ValueError(f'intake.issue_conflict: {item.path.name}')
            if (code, issue) in seen:
                raise ValueError(f'selection.ambiguous_revision: {code} {issue}')
            seen.add((code, issue))
            files[code, issue] = item.path
    # Open only the chosen revision, and let a new manual delivery supersede it.
    for key, ref in retained.items():
        if key not in files:
            files[key] = _native_file(space, ref, tmp)
    if files and (space.mode != 'refresh' or not space.network_allowed('cbr.reporting_forms.publications')):
        options['space_form_files'] = files


def _history(space, tmp, task, options):
    from .analytical.escrow import SOURCE
    from .analytical.industry import SOURCES
    sources = ({'escrow': SOURCE} if task == 'escrow_history' else
               {k: SOURCES[k] for k in options.get('series', SOURCES)})
    maps = {}
    used = []
    for family, target in sources.items():
        if space.mode != 'rebuild':
            space.admit(target)
        chosen = {}
        for ref in _deliveries(space, space.routes.resolve(target).prefix):
            if ref.metadata['target'] != target:
                continue
            if ref.member.endswith('.xlsx'):
                chosen[ref.metadata['issue']] = ref
        wanted = options.get('issues') or ()
        if isinstance(wanted, dict):
            wanted = wanted.get(family, ())
        for day, ref in chosen.items():
            if not str(options.get('date_from') or '') <= day <= str(options.get('date_to') or '9999-12-31'):
                continue
            if wanted and day not in set(map(str, wanted)):
                continue
            name = ref.metadata.get('filename') or day + '.xlsx'
            if name in {ref.member, ref.metadata['slot'] + '.xlsx'}:
                if task == 'industry_apk':
                    from .analytical.industry import _PREFIXES
                    name = f"{_PREFIXES[family]}_{day.replace('-', '')}.xlsx"
                else:
                    name = date.fromisoformat(day).strftime('%d%m%Y.xlsx')
            if Path(name).name != name or '\\' in name:
                raise ValueError('Invalid history input filename.')
            folder = tmp / family / date.fromisoformat(day).isoformat()
            folder.mkdir(parents=True)
            shutil.copyfile(space.store.path(ref), folder / name)
            maps.setdefault(family, {})[day] = folder / name
            used.append(ref)
    if maps and space.mode != 'refresh':
        options['original_inputs'] = maps['escrow'] if task == 'escrow_history' else maps
    return tuple(used) if 'original_inputs' in options else ()


def _inputs(space, task, tmp, options):
    if task == 'regional_mart':
        from ._space_mart import prepare_mart
        return prepare_mart(space, tmp, options)
    if task == 'kep2':
        target = 'rosstat.short_term_indicators'
        if space.mode != 'rebuild':
            space.admit(target, issue=options.get('issue'))
        ref = space.resolve(target, issue=options.get('issue'))
        options.update(source=_native_file(space, ref, tmp), issue=ref.metadata['issue'])
        return (ref,)
    if task == 'frank_rg':
        _frank(space, tmp / 'reports', options)
    if task in {'dbf_csv', 'banking_forms'}:
        _forms(space, options, tmp)
    if task in {'industry_apk', 'escrow_history'}:
        return _history(space, tmp, task, options)
    return ()


def _publish(space, task, result, selection, scope):
    members, roles, expected = {}, {}, {}
    if result.outcome not in {'succeeded', 'partial'} or task not in _PRODUCTS:
        return (), {}
    for item in result.manifest['artifacts']:
        if item['role'] not in {'result', 'workbook', 'metadata', 'marker'} or item['delivery'] != 'confirmed':
            continue
        name = item['name']
        path = result.output_dir / name
        if (path.resolve() != path or not path.is_relative_to(result.output_dir)
                or path.stat().st_size != item['size']):
            raise ValueError('Unexpected analytical member.')
        members[name] = path
        roles[name] = item['role']
        expected[name] = item['sha256']
    if task == 'regional_mart':
        marker = result.output_dir / 'complete.json'
        if marker.is_symlink() or marker.resolve() != marker or marker.stat().st_size > 8 * 1024**2:
            raise ValueError('Invalid regional delivery marker.')
        data = marker.read_bytes()
        confirmed = dict(json.loads(data)['value']['mapping'])
        if confirmed['delivery_id'] != result.manifest['metrics']['delivery_id'] or len(members) != 4:
            raise ValueError('Unconfirmed regional delivery.')
        members[marker.name] = data
        roles[marker.name] = 'marker'
        expected[marker.name] = sha256(data).hexdigest()
    if not members:
        return (), {}
    if result.outcome == 'partial':
        scope += '-partial'
    refs = space.publish_product(_PRODUCTS[task], scope, members, parents=selection,
                                 metadata={'member_sha256': expected, 'status': result.outcome})
    return refs, {ref.relative_path: roles[ref.member] for ref in refs}


def run_analytical(space, task, options, observe, progress):
    request = logical(options)
    if task == 'regional_mart':
        from stratbox.actions.products.regional_mart.profile import PROFILE_ID
        if options.get('profile') != PROFILE_ID:
            from ._regional import run
            return run(space, options, observe, progress)
        options.pop('profile')
    scope = options.pop('scope', None) or 'selection-' + request_digest(request)[:20]
    providers = space._providers()
    try:
        workspace = AnalyticalWorkspace(space.store.directory('.stratbox/jobs'),
            output_root=space.store.directory('.stratbox/deliveries'), mode=space.mode,
            settings=space._settings, limits=space._limits, providers=providers,
            parallelism=space.parallelism, space=space)
        with TemporaryDirectory(dir=space.store.directory('.stratbox/staging')) as folder:
            inputs = _inputs(space, task, Path(folder), options)
            if progress is None:
                result = workspace.run(task, observe=observe, **options)
            else:
                result = workspace._execute(progress, observe, (), options)
            selection = tuple({r.key: r for r in (*inputs, *result.selection)}.values())
            products, roles = _publish(space, task, result, selection, scope)
            return receipt(space, task, (*selection, *products), manifest=result.manifest,
                           roles=roles, request=request)
    finally:
        providers['http'].close()
