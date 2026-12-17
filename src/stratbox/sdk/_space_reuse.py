"""Verified reuse of an exact analytical selection, independent of presentation paths."""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from hashlib import sha256
from uuid import uuid4

from stratbox.shared.errors import StratboxError

from ._space_results import logical, receipt, reopen
from .analytical._run_state import read_json, request_digest, write_json

_CLOSED_PRODUCTS = {'banking_forms', 'escrow_history', 'industry_apk', 'kep2'}


def product_scope(task, options):
    """Provide one short standard view and a stable, disjoint view per custom profile."""
    if task not in _CLOSED_PRODUCTS:
        return 'selection-' + request_digest(logical(options))[:20]
    from inspect import signature
    from importlib import import_module
    from .analytical.workspace import _TASKS
    run = import_module(f'{__package__}.analytical.{_TASKS[task]}').run
    params = signature(run).parameters
    omitted = {'allow_partial', 'window', 'save_originals', 'probe_missing_selected_forms',
               'max_history_rows', 'zip_output', 'format_preference', 'output_format'}
    custom = {k: v for k, v in options.items()
              if k not in omitted and (k not in params or logical(v) != logical(params[k].default))}
    if not custom:
        return 'default'
    labels = [str(options[k]) for k in ('issue', 'date_from', 'date_to') if options.get(k)]
    if task == 'banking_forms' and options.get('form_codes'):
        labels[:0] = [str(k) for k in options['form_codes'][:6]]
    label = '-'.join(labels) if labels else 'custom'
    if not label.isascii() or not label.replace('-', '').isalnum() or len(label) > 60:
        label = 'custom'
    return label + '-' + request_digest(logical(custom))[:12]


def _prefixes(space, task, args):
    if task == 'banking_forms':
        targets = ('cbr.reporting_forms.f101',)
    elif task == 'kep2':
        targets = ('rosstat.short_term_indicators',)
    elif task == 'escrow_history':
        targets = ('cbr.project_finance.escrow',)
    else:
        from .analytical.industry import SOURCES
        targets = [SOURCES[f] for f in args.get('series', SOURCES)]
    return sorted({space.routes.resolve(t).prefix for t in targets})


def _key(space, task, request):
    if task not in _CLOSED_PRODUCTS:
        return
    if task == 'banking_forms' and not request.get('date_to'):
        return
    if task in {'industry_apk', 'escrow_history'}:
        issues = request.get('issues')
        if not issues or (isinstance(issues, dict)
                          and not all(issues.get(f) for f in request.get('series', ('debt', 'issuance')))):
            return
    return request_digest([task, request, space.routes.digest, space._catalog.identity,
                           space._naming.descriptor(), space.extracted_naming])


def _sources(space, task, request):
    """Bind the head of each source, including redeliveries and late manual inputs."""
    refs = []
    for prefix in _prefixes(space, task, request):
        for role in ('originals', 'readables', 'records'):
            refs.extend(space.store.list(role, prefix))
    if task == 'banking_forms':
        codes = set(map(str, request.get('form_codes', ())))
        first = request.get('date_from', '2024-01-01')
        refs = [r for r in refs if (not codes or r.metadata['slot'][-3:] in codes)
                and first <= r.metadata['issue'] <= request['date_to']]
    elif task in {'industry_apk', 'escrow_history'}:
        issues = request['issues']
        days = {d for values in issues.values() for d in values} if isinstance(issues, dict) else set(issues)
        refs = [r for r in refs if r.metadata['issue'] in days]
    order = space.store.delivery_order(refs)
    heads = defaultdict(int)
    for r in refs:
        heads[r.prefix] = max(heads[r.prefix], order.get(r.key, 0))
    return request_digest([(r.key, r.sha256, order.get(r.key, 0)) for r in refs
                           if order.get(r.key, 0) == heads[r.prefix]])


def _pointer(key):
    return f'.stratbox/reuse/products/{key}.json'


def _build(space):
    from stratbox.shared.build import implementation_identity
    if not hasattr(space, '_reuse_build'):
        from importlib.metadata import PackageNotFoundError, version
        versions = {}
        for package in ('numpy', 'pandas', 'openpyxl', 'xlsxwriter'):
            try:
                versions[package] = version(package)
            except PackageNotFoundError:
                versions[package] = None
        space._reuse_build = request_digest([implementation_identity(), versions])
    return space._reuse_build


def stamp(space, task, request, manifest):
    key = _key(space, task, request)
    if key and manifest['outcome']['execution'] == 'succeeded':
        manifest['reuse_basis'] = {'key': key, 'build': _build(space), 'sources': _sources(space, task, request)}
    return manifest


def remember(space, task, request, result):
    if result.outcome != 'succeeded' or not result.product_refs:
        return
    key = _key(space, task, request)
    if key:
        save_hint(space, key, result)


def save_hint(space, key, result):
    data = {'run': result.run_id, 'snapshot': result.snapshot_id, **result.manifest['reuse_basis']}
    write_json(space.store.checked(_pointer(key)), data)


def _manual_change(space, task, request, previous):
    proofs = {(r.metadata.get('slot'), r.metadata.get('issue'),
               r.metadata.get('source_sha256') or r.sha256) for r in previous.selection if r.role != 'wiki'}
    for prefix in _prefixes(space, task, request):
        for item in space._scan_collection(prefix):
            if task != 'banking_forms':
                if any(r.role == 'originals' and r.metadata.get('filename') == item.path.name
                       and r.sha256 == sha256(item.bytes()).hexdigest() for r in previous.selection):
                    continue
                return True
            from ._space_intake import FORM_FILE
            match = FORM_FILE.fullmatch(item.path.name)
            if not match:
                continue
            code, y, m, d, _ = match.groups()
            day = date(int(y), int(m), int(d)).isoformat()
            if not request.get('date_from', '2024-01-01') <= day <= request['date_to']:
                continue
            if request.get('form_codes') and code not in map(str, request['form_codes']):
                continue
            if item.declared and item.declared != day:
                return True
            if ('form-0409' + code, day, sha256(item.bytes()).hexdigest()) not in proofs:
                return True
    return False


def ready(space, task, request, progress=None, *, preview=False, regional=None):
    if space.mode in ('rebuild', 'refresh'):
        return
    if regional is None and space.reuse == 'validate' and space.network_allowed('cbr.') and task != 'kep2':
        return
    key = regional or _key(space, task, request)
    if not key:
        return
    path = space.store.checked(_pointer(key))
    if not path.is_file():
        return
    try:
        index = read_json(path)
        if index['build'] != _build(space):
            return
        previous = reopen(space, task, index['run'], preview=True)
        if previous.snapshot_id != index['snapshot'] or not previous.product_refs:
            return
        basis = {'key': key, 'build': _build(space)}
        if regional:
            if previous.manifest.get('input_snapshot') != regional:
                return
            if previous.outcome != 'succeeded' and not (previous.outcome == 'partial'
                                                         and request.get('allow_partial', True)):
                return
        else:
            if previous.outcome != 'succeeded' or previous.manifest.get('space_request') != request:
                return
            basis['sources'] = _sources(space, task, request)
            if _manual_change(space, task, request, previous):
                return
        if previous.manifest.get('reuse_basis') != basis or not current(space, previous):
            return
        states = [(r, space.store.probe(r)) for r in previous.selection]
        if any(status not in {'ready', 'restorable'} for _, status in states):
            return
        reports = [a for a in previous.manifest.get('artifacts', ())
                   if a.get('role') == 'report' and a.get('delivery') == 'confirmed']
        if reports and len(previous.reports()) != len(reports):
            return
        if preview:
            return previous
        for ref, status in states:
            if status == 'restorable':
                space.store.restore(ref)
    except (ValueError, KeyError, TypeError, OSError, StratboxError):
        return
    return reuse_result(space, task, previous, request, progress)


def current(space, result):
    prefix = result.product_refs[0].prefix
    found = [r for r in space.store.list('wiki', prefix) if r.prefix == prefix]
    edition = [r for r in found if r.build == found[-1].build]
    return ({r.key for r in edition} == {r.key for r in result.product_refs}
            and space.store.check_members(edition) and all(space.store.is_current(r) for r in edition))


def reuse_result(space, task, previous, request, progress):
    """Attach existing verified members to a fresh run without inheriting elapsed work."""
    from .analytical._progress import TaskCancelled
    if progress is not None and progress.close_admission():
        raise TaskCancelled('Cancelled before reusing a product.')
    source = previous.manifest
    meta = {k: source[k] for k in ('coverage', 'outcome', 'artifacts', 'products', 'scope', 'settings',
             'metrics', 'warnings', 'dates', 'input_snapshot', 'missing', 'reuse_basis') if k in source}
    units = {'stages': {'reused': len(previous.product_refs)}}
    meta.update(task={**source['task'], 'run_id': progress.run_id if progress else uuid4().hex},
                reused_from=source.get('reused_from') or previous.run_id, progress_work={'units': units},
                reuse={'products': len(previous.product_refs), 'requests': 0, 'computed': 0})
    result = receipt(space, task, previous.selection, manifest=meta, roles=source['space_roles'], request=request)
    if progress is not None:
        progress.finish(meta['outcome'], groups=meta.get('coverage', {}).get('groups', {}), units=units)
    return result