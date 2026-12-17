"""Managed regional execution. One pinned input set, one verified three-book edition."""
from __future__ import annotations

from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from stratbox.actions.products.regional_mart.assembly import assemble, delivery
from stratbox.actions.products.regional_mart.catalog import OPENING, START, calendar, sheets_for, targets_for
from stratbox.actions.products.regional_mart.evidence import Matrix, _period
from stratbox.actions.products.regional_mart.profile import BOOK_NAMES, PRODUCT_ID
from stratbox.shared.reference.geography import registry_bytes, registry_digest
from stratbox.shared.time.reporting_dates import month_end

from ._regional_archive import auto_import
from ._regional_inputs import _reviewed_inputs, issue_limit, sources
from ._regional_prepare import _unreviewed, prepare
from ._space_results import receipt
from .analytical._progress import TaskProgress, TaskCancelled

_OPTIONS = {'profile', 'as_of', 'date_from', 'date_to', 'allow_partial', 'archive_folder',
            'prepare', 'snapshot_id', 'network_targets'}
_MSK = timezone(timedelta(hours=3))


def _date(value):
    if type(value) is date:
        return value
    if isinstance(value, str) and len(value) == 10:
        return date.fromisoformat(value)
    raise ValueError('Specify a calendar date in YYYY-MM-DD format.')


def _pinned(space, token, *, preview=False):
    if not token:
        return None, {}
    meta = space.store.snapshot_info(token)['metadata']
    if meta.get('task') == PRODUCT_ID:
        load = space.store.inspect_snapshot if preview else space.store.load_snapshot
        tokens = {r.metadata.get('input_snapshot') for r in load(token)
                  if r.role == 'wiki' and r.metadata.get('target') == PRODUCT_ID}
        if len(tokens) != 1 or None in tokens:
            raise ValueError('Expected a published regional result or its input snapshot.')
        token = tokens.pop()
        meta = space.store.snapshot_info(token)['metadata']
    if meta.get('schema') != 'regional-inputs.v1' or meta['registry_sha256'] != registry_digest():
        raise ValueError('Expected a matching regional input selection and territory registry.')
    return token, meta


def _settings(options, pinned):
    if extra := set(options) - _OPTIONS:
        raise ValueError(f'Unsupported regional options: {sorted(extra)}')
    if 'date_from' in options and _date(options['date_from']) not in {OPENING, START}:
        raise ValueError('Standard regional profiles always include the December 2019 comparison.')
    profile = options.get('profile', pinned.get('profile', 'ru-macro'))
    if pinned and options.get('archive_folder') is not None:
        raise ValueError('A pinned replay cannot import an external archive.')
    if options.get('prepare', 'missing') not in {'missing', 'refresh', 'local'}:
        raise ValueError('Expected missing/refresh/local preparation.')
    if type(options.get('allow_partial', True)) is not bool:
        raise ValueError('allow_partial must be boolean.')
    cutoff = _date(options.get('as_of', pinned.get('as_of', datetime.now(_MSK).date())))
    closed = cutoff.replace(day=1) - timedelta(days=1)
    end = _date(options.get('date_to', pinned.get('end', closed)))
    if end > closed or end < OPENING or end > date(2199, 12, 31) or month_end(end) != end:
        raise ValueError('date_to must be a closed month end on or after December 2019.')
    settings = dict(schema='regional-inputs.v1', registry_sha256=registry_digest(),
                    profile=profile, as_of=cutoff.isoformat(), end=end.isoformat())
    if pinned and any(pinned[k] != v for k, v in settings.items()):
        raise ValueError('Cannot change calendar or profile on a pinned regional replay.')
    return settings, cutoff, end


def selection(settings, options, cutoff, as_of):
    months = calendar(cutoff - timedelta(days=1))['monthly']
    targets = targets_for(s for s in sheets_for(settings['profile'])
                          if any(_period(s, day, as_of=as_of) for day in months))
    requested = options.get('network_targets')
    if requested is not None:
        if (options.get('snapshot_id') or options.get('prepare') == 'local'
                or not isinstance(requested, (tuple, list)) or not requested
                or any(t not in targets for t in requested) or len(set(requested)) != len(requested)):
            raise ValueError('Specify unique network_targets from the active profile for an unpinned network plan.')
    return targets


def _intake(space, targets, options, cutoff, as_of, progress, observe, failures):
    notices = []
    if space.mode != 'rebuild':
        scans = {}
        auto_import(space, folder=options.get('archive_folder'), targets=targets,
                    cutoff=cutoff, checkpoint=progress.check)
        for target in targets:
            progress.check()
            route = space.routes.resolve(target)
            prefix = route.prefix
            if prefix not in scans:
                scans[prefix] = space._scan_collection(prefix)
            items, skipped = _reviewed_inputs(route, scans[prefix], issue_limit(target, cutoff, as_of))
            if skipped:
                notices.append(_unreviewed(target, skipped))
            space._admit(target, inspected=items)
    elif options.get('archive_folder') is not None:
        raise ValueError('A rebuild cannot admit new regional observations.')
    policy = options.get('prepare', 'missing')
    notices.extend(prepare(space, cutoff=cutoff, targets=targets, refresh=policy == 'refresh',
                           checkpoint=progress.check, observe=observe, local=policy == 'local',
                           failures=failures, as_of=as_of, network_targets=options.get('network_targets')))
    return [s.replace(str(space.root), '<DATA_ROOT>') for s in notices]


def _role(ref):
    if ref.member in BOOK_NAMES.values():
        return 'workbook'
    return 'marker' if ref.member == 'COMMITTED.json' else 'metadata'


def _acquisition(space, sources, missing, failures, policy):
    """Describe the selected input snapshot, including earlier denied reads on replay."""
    selected = {role: sum(s.role == role for s in sources) for role in ('originals', 'records')}
    available = {s.target for s in sources}
    affected = set(failures).union(missing)
    folders = {space.incoming(t, create=False).relative_to(space.root).as_posix() for t in affected}
    return dict(selected=selected, available_targets=sorted(available), policy=policy,
                missing_targets=sorted(missing), failed_targets=failures,
                denied_targets=sorted(t for t, codes in failures.items() if 'http.forbidden' in codes),
                paused_targets=sorted(t for t, codes in failures.items() if 'http.origin_suspended' in codes),
                fallback_targets=sorted(available.intersection(failures)),
                folders=sorted(folders))


def _publish(space, matrix, refs, matrix_inputs, folder, settings, options, progress, failures, policy):
    totals = assemble(matrix, matrix_inputs)
    present = {source.target for source in matrix.sources}
    required = {target for role, sheets in matrix.plans.items() for sheet in sheets
                if matrix.coverage[role][sheet.metric_id]['required'] for target in sheet.targets}
    missing = sorted(required - present)
    access = totals['acquisition'] = _acquisition(space, matrix.sources, missing, failures, policy)
    access['out_of_scope'] = sorted(set(targets_for(matrix.sheets)) - required)
    if access['denied_targets']:
        matrix.warn(f"HTTP 403 on {len(access['denied_targets'])} regional source(s). "
                    "Inspect acquisition details and supply verified local inputs if needed.")
    if access['paused_targets']:
        matrix.warn(f"Requests paused locally for {len(access['paused_targets'])} regional source(s). "
                    "These requests did not reach the publisher.")
    if access['fallback_targets']:
        matrix.warn(f"Using available evidence for {len(access['fallback_targets'])} source(s) "
                    "with unconfirmed deliveries. Check issue coverage before use.")
    if not totals['values']:
        matrix.warn('Нет пригодных наблюдений за закрытые периоды. Проверьте перечень входных файлов.')
    elif not totals['satisfied']:
        matrix.warn('Есть только дополнительные значения. Ни одна плановая позиция не заполнена.')
    if missing:
        matrix.warn(f'Отсутствуют источники ({len(missing)}). Соответствующие ячейки пусты.')
    complete = (0 < totals['satisfied'] == totals['required'] and not missing
                and not required.intersection(failures) and not matrix.rejected)
    execution = 'succeeded' if complete else 'partial'
    if not totals['values'] or not complete and not options.get('allow_partial', True):
        execution = 'failed'
    outcome = dict(execution=execution, coverage='complete' if complete else 'partial' if totals['values'] else 'empty')
    scope = matrix.profile
    if not complete:
        scope += '-partial'
    products = ()
    members = {} if execution == 'failed' else delivery(
        matrix, folder, outcome, totals)
    if progress.close_admission():
        raise TaskCancelled('Regional publication cancelled before commit.')
    if members:
        products = space.publish_product(PRODUCT_ID, scope, members, parents=refs, metadata={
            'status': execution, 'input_snapshot': matrix.snapshot_id, 'registry_sha256': registry_digest()})
        order = tuple(BOOK_NAMES.values())
        products = tuple(sorted(products, key=lambda r: order.index(r.member) if r.member in order else len(order)))
        for ref in products:
            space.store.verify(ref)
    manifest = dict(outcome=outcome, scope=scope, metrics=totals, settings=settings,
                    warnings=list(matrix.warnings), rejected=matrix.rejected, input_snapshot=matrix.snapshot_id,
                    missing={t: space.incoming(t, create=False).relative_to(space.root).as_posix() for t in missing},
                    dates={role: [d.isoformat() for d in axis] for role, axis in matrix.axes.items()})
    from ._space_reuse import _build, save_hint
    if products:
        manifest['reuse_basis'] = {'key': matrix.snapshot_id, 'build': _build(space)}
    result = receipt(space, PRODUCT_ID, (*refs, *products), manifest=manifest,
                     roles={r.relative_path: _role(r) for r in products}, run_id=progress.run_id, request=options)
    if products:
        save_hint(space, matrix.snapshot_id, result)
    progress.finish(outcome, phases={'selection': len(refs), 'publication': len(products)})
    return result


def run(space, options, observe, progress):
    progress = progress or TaskProgress(PRODUCT_ID, uuid4().hex)
    pinned, previous = _pinned(space, options.get('snapshot_id'))
    settings, as_of, end = _settings(options, previous)
    progress.check()
    digest = settings['registry_sha256']
    selection_cutoff = end + timedelta(days=1)
    targets = selection(settings, options, selection_cutoff, as_of)
    policy = previous.get('policy', {}) if pinned else {
        target: ('local' if options.get('prepare') == 'local' else
                 'restricted' if not space.network_allowed(target) else
                 'unselected' if target not in (options.get('network_targets') or targets) else 'enabled')
        for target in targets}
    failures = previous.get('failed_targets', {})
    notices = previous['notices'] if pinned else _intake(
        space, targets, options, selection_cutoff, as_of, progress, observe, failures)
    space.store.create_document(f'_registry/dictionaries/geography/{digest}/regional.json', registry_bytes())
    options = {k: v for k, v in options.items() if k != 'archive_folder'}
    refs, selected = sources(space, targets, selection_cutoff, pinned, as_of=as_of)
    metadata = {**settings, 'notices': notices, 'policy': policy}
    if failures:
        metadata['failed_targets'] = failures
    snapshot = pinned or space.store.snapshot(refs, metadata=metadata)
    from ._space_reuse import ready
    reused = ready(space, PRODUCT_ID, options, progress, regional=snapshot)
    if reused is not None:
        return reused
    with TemporaryDirectory(dir=space.store.directory('.stratbox/staging')) as path:
        with closing(Matrix(path, settings['profile'], end, snapshot, progress.check, as_of=as_of)) as matrix:
            for msg in notices:
                matrix.warn(msg)
            return _publish(space, matrix, refs, selected, Path(path), settings, options, progress, failures, policy)
