"""Verified reuse of an exact analytical selection, independent of presentation paths."""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from hashlib import sha256
from time import monotonic
from uuid import uuid4

from stratbox.shared.errors import StratboxError

from stratbox.sdk._requests import logical
from stratbox.sdk.space.results.receipts import receipt, reopen
from stratbox.sdk.analytical.execution.run_state import read_json, write_json
from stratbox.sdk._requests import request_digest
from stratbox.sdk.analytical.forms.calendar import form_now
from stratbox.sdk.analytical.history.snapshot import index_snapshot, observed_complete, open_targets

from stratbox.sdk.analytical.catalog import TASKS


def product_scope(task, options):
    """Provide one short standard view and a stable, disjoint view per custom profile."""
    spec = TASKS[task]
    if not spec.reusable:
        return 'selection-' + request_digest(logical(options))[:20]
    defaults = spec.defaults
    custom = {k: v for k, v in options.items()
              if k in spec.content_fields and logical(v) != logical(defaults[k])}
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
    targets = TASKS[task].targets
    if not targets:
        from stratbox.sdk.analytical.history.naming import SOURCES
        targets = [SOURCES[f] for f in args.get('series', SOURCES)]
    return sorted({space.routes.resolve(t).prefix for t in targets})


def _key(space, task, request, *, preview=False):
    spec = TASKS.get(task)
    if spec is None:
        return None
    if not spec.reusable:
        return
    if task == 'escrow_history' and not request.get('records_only') and not (
            request.get('save_originals', True) or request.get('save_records', True)):
        # No managed source evidence anchors a future product reuse.
        return
    if task == 'banking_forms':
        from stratbox.sdk.analytical.forms.appearance import appearance
        selected = space._scope.peek('excel_styles') if preview else space._scope.resolve('excel_styles')
        if selected is None:
            return
        request = dict(request, appearance=appearance(selected.adapter))
    if task == 'banking_forms' and not request.get('date_to'):
        # The effective calendar and the observed cut-off both advance daily.
        request = dict(request, observed_through=form_now().date().isoformat())
    if task in {'industry_apk', 'escrow_history'} and (request.get('source_inputs') or request.get('accepted_issues')):
        return
    return request_digest([task, spec.product, spec.coverage, request, space.routes.digest, space._catalog.identity,
                           space._naming.descriptor(), space.extracted_naming])


def _sources(space, task, request):
    """Bind the head of each source, including redeliveries and late manual inputs."""
    refs = []
    only_records = task == 'escrow_history' and request.get('records_only')
    roles = ('records',) if only_records else ('originals', 'readables', 'technical', 'records')
    for prefix in _prefixes(space, task, request):
        for role in roles:
            refs.extend(space.store.list(role, prefix))
    if task == 'banking_forms':
        codes = set(map(str, request.get('form_codes', ())))
        first = request.get('date_from', '2024-01-01')
        refs = [r for r in refs if (not codes or r.metadata['slot'][-3:] in codes)
                and first <= r.metadata['issue'] <= (request.get('date_to') or '9999-12-31')]
    elif task in {'industry_apk', 'escrow_history'}:
        if open_targets(task, request) or only_records and not request.get('issues'):
            first = request.get('date_from') or ''
            last = request.get('date_to') or '9999-12-31'
            refs = [r for r in refs if first <= r.metadata['issue'] <= last]
        else:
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
    if not key:
        return manifest
    targets = open_targets(task, request)
    if targets:
        if not observed_complete(manifest):
            return manifest
        indexes, _ = index_snapshot(space, targets)
        if indexes is None:
            return manifest
    elif manifest['outcome']['execution'] != 'succeeded':
        return manifest
    manifest['reuse_basis'] = {'key': key, 'build': _build(space), 'sources': _sources(space, task, request)}
    if targets:
        manifest['reuse_basis']['indexes'] = indexes
    return manifest


def remember(space, task, request, result):
    if not result.manifest.get('reuse_basis') or not result.product_refs:
        return
    key = _key(space, task, request)
    if key:
        save_hint(space, key, result)


def save_hint(space, key, result):
    data = {'run': result.run_id, 'snapshot': result.snapshot_id, **result.manifest['reuse_basis']}
    write_json(space.store.checked(_pointer(key)), data)


def _manual_change(space, task, request, previous):
    if task == 'escrow_history' and request.get('records_only'):
        return False
    proofs = {(r.metadata.get('slot'), r.metadata.get('issue'),
               r.metadata.get('source_sha256') or r.sha256) for r in previous.selection if r.role != 'wiki'}
    seen = set()
    for prefix in _prefixes(space, task, request):
        for item in space._scan_collection(prefix):
            if task != 'banking_forms':
                if any(r.role == 'originals' and r.metadata.get('filename') == item.path.name
                       and r.sha256 == sha256(item.bytes()).hexdigest() for r in previous.selection):
                    continue
                return True
            from stratbox.sdk.space.intake.recognition import FORM_FILE
            match = FORM_FILE.fullmatch(item.path.name)
            if not match:
                continue
            code, y, m, d, fmt = match.groups()
            if request.get('format_preference') and fmt.lower() not in request['format_preference']:
                continue
            day = date(int(y), int(m), int(d)).isoformat()
            if not request.get('date_from', '2024-01-01') <= day <= (request.get('date_to') or '9999-12-31'):
                continue
            if request.get('form_codes') and code not in map(str, request['form_codes']):
                continue
            if item.conflicts(day) or (code, day) in seen:
                return True
            seen.add((code, day))
            if ('form-0409' + code, day, sha256(item.bytes()).hexdigest()) not in proofs:
                return True
    return False


def ready(space, task, request, progress=None, *, preview=False, regional=None, checked_index=False):
    started = monotonic()
    if space.mode in ('rebuild', 'refresh'):
        return
    if regional is None and space.reuse == 'validate' and space.network_allowed('cbr.') and task != 'kep2':
        return
    key = regional or _key(space, task, request, preview=preview)
    if not key:
        return
    targets = () if regional else open_targets(task, request)
    if targets and preview and not checked_index:
        return  # Local preview cannot assert a closed publisher window.
    reads = 0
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
            if previous.manifest.get('space_request') != request:
                return
            if _manual_change(space, task, request, previous):
                return
            if targets:
                if not observed_complete(previous.manifest):
                    return
                indexes, reads = index_snapshot(space, targets, discover=not preview)
                if indexes is None:
                    return
                basis['indexes'] = indexes
            elif previous.outcome != 'succeeded':
                return
            basis['sources'] = _sources(space, task, request)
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
    except (ValueError, KeyError, TypeError, OSError, RuntimeError, StratboxError) as error:
        if getattr(error, 'outcome', None) in {'cancelled', 'unknown'}:
            raise
        return
    return reuse_result(space, task, previous, request, progress, reads=reads, started=started)


def current(space, result):
    prefix = result.product_refs[0].prefix
    found = [r for r in space.store.list('wiki', prefix) if r.prefix == prefix]
    edition = [r for r in found if r.build == found[-1].build]
    return ({r.key for r in edition} == {r.key for r in result.product_refs}
            and space.store.check_members(edition) and all(space.store.is_current(r) for r in edition))


def reuse_result(space, task, previous, request, progress, *, reads=0, started=None):
    """Attach existing verified members to a fresh run without inheriting elapsed work."""
    from stratbox.sdk.analytical.execution.progress import TaskCancelled
    if progress is not None and progress.close_admission():
        raise TaskCancelled('Cancelled before reusing a product.')
    source = previous.manifest
    meta = {k: source[k] for k in ('coverage', 'outcome', 'artifacts', 'products', 'scope', 'settings',
             'metrics', 'warnings', 'dates', 'task_contract', 'input_snapshot', 'missing', 'rejected', 'reuse_basis') if k in source}
    if started is not None and 'elapsed_seconds' in meta.get('metrics', {}):
        meta['metrics'] = dict(meta['metrics'], elapsed_seconds=round(monotonic() - started, 6))
    units = {'stages': {'reused': len(previous.product_refs)}}
    meta.update(task={**source['task'], 'run_id': progress.run_id if progress else uuid4().hex},
                reused_from=source.get('reused_from') or previous.run_id, progress_work={'units': units},
                reuse={'products': len(previous.product_refs), 'requests': reads, 'computed': 0})
    result = receipt(space, task, previous.selection, manifest=meta, roles=source['space_roles'], request=request)
    if progress is not None:
        progress.finish(meta['outcome'], groups=meta.get('coverage', {}).get('groups', {}), units=units,
                        confirmed=meta.get('coverage', {}).get('fulfillment'))
    return result
