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
from .analytical.workspace import AnalyticalWorkspace

_PRODUCTS = {
    'kep2': 'rosstat.kep2.monthly', 'banking_forms': 'cbr.forms.workbook',
    'industry_apk': 'cbr.industries.workbook', 'escrow_history': 'cbr.escrow.history',
    'regional_mart': 'regional_mart',
}


def _frank(space, directory, options):
    from .analytical._managed_inputs import frank
    return frank(space, directory, options)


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


def _forms(space, task, options, tmp):
    from .analytical._form_calendar import form_now
    from .analytical.banking_forms import FORMS
    from .analytical._reporting_forms_originals import FEED, FORMATS
    if space.network_allowed(FEED.id) and (space.mode == 'refresh' or space.reuse == 'validate'):
        return
    conversion = task == 'dbf_csv'
    formats = options.get('format_preference', FORMATS)
    prefix = space.routes.resolve('cbr.reporting_forms.f101').prefix
    first = str(options.get('date_from', '2023-01-01' if conversion else '2024-01-01'))
    last = str(options.get('date_to', '2028-01-01') or '9999-12-31') if conversion else str(
        options.get('date_to') or form_now().date())
    codes = {str(code).removeprefix('form-').removeprefix('0409')
             for code in options.get('form_codes', () if conversion else FORMS) or ()}
    days = {date.fromisoformat(str(d)).isoformat() for d in options.get('dates_override') or ()}

    def requested(code, issue):
        return (not codes or code in codes) and (issue in days if days else first <= issue <= last)
    files = {}
    from ._space_sources_dbf import dbf_inventory
    retained = {}
    for key, group in dbf_inventory(space).items():
        if not requested(*key):
            continue
        head = group[-1]
        digest = head.metadata.get('source_sha256', head.sha256)
        carrier = next((r for r in reversed(group) if r.role == 'originals'
                        and r.member.startswith('source.') and r.member[7:] in formats and r.sha256 == digest), None)
        if carrier:
            retained[key] = carrier
    if space.mode != 'rebuild':
        seen = set()
        for item in space._scan_collection(prefix):
            match = FORM_FILE.fullmatch(item.path.name)
            if not match:
                continue
            code, y, m, d, fmt = match.groups()
            issue = date(int(y), int(m), int(d)).isoformat()
            if fmt.lower() not in formats or not requested(code, issue):
                continue
            if item.conflicts(issue):
                raise ValueError(f'intake.issue_conflict: {item.path.name}')
            if (code, issue) in seen:
                raise ValueError(f'selection.ambiguous_revision: {code} {issue}')
            seen.add((code, issue))
            files[code, issue] = item.path
    # Open only the chosen revision, and let a new manual delivery supersede it.
    for key, ref in retained.items():
        if key not in files:
            state = space.store.probe(ref)
            if state == 'missing':
                continue
            if state == 'restorable':
                space.store.restore(ref)
            files[key] = _native_file(space, ref, tmp)
    if files:
        options['space_form_files'] = files


def _history(space, tmp, task, options):
    from .analytical._managed_inputs import history
    return history(space, tmp, task, options)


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
        _forms(space, task, options, tmp)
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
    from ._space_reuse import product_scope, ready, remember, stamp
    reused = ready(space, task, request, progress)
    if reused is not None:
        return reused
    scope = options.pop('scope', None) or product_scope(task, options)
    providers = space._providers()
    try:
        workspace = AnalyticalWorkspace(space.store.directory('.stratbox/jobs'),
            output_root=space.store.directory('.stratbox/deliveries'), mode=space.mode,
            settings=space._settings, limits=space._limits, providers=providers,
            parallelism=(space.parallelism if space.parallelism is not None or space._settings is not None
                         else 12 if task == 'cbr_originals' else 4), space=space)
        with TemporaryDirectory(dir=space.store.directory('.stratbox/staging')) as folder:
            inputs = _inputs(space, task, Path(folder), options)
            if progress is None:
                result = workspace.run(task, observe=observe, **options)
            else:
                result = workspace._execute(progress, observe, (), options)
            selection = tuple({r.key: r for r in (*inputs, *result.selection)}.values())
            products, roles = _publish(space, task, result, selection, scope)
            manifest = stamp(space, task, request, dict(result.manifest))
            managed = receipt(space, task, (*selection, *products), manifest=manifest,
                              roles=roles, request=request)
            remember(space, task, request, managed)
            return managed
    finally:
        providers['http'].close()
