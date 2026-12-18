"""Portable views of managed analytical workflow status and deliveries."""

from __future__ import annotations

from collections import Counter
from itertools import islice

from stratbox.core.execution.progress import validate_progress_page
from stratbox.sdk.machine import _logical_progress, _progress_document, _progress_page, project

from stratbox.sdk.analytical.execution.progress import AnalyticalProgressSnapshot
from stratbox.sdk.analytical.results import AnalyticalResult
from stratbox.sdk._summary import fulfillment_summary


def analytical_task_catalog() -> tuple[dict, ...]:
    """Return the supported desktop-neutral preflight and presentation contracts."""
    from stratbox.actions.products.regional_mart.contracts import DEFAULT_PROFILE, PERIOD_PROFILES, PROFILE_ID
    from stratbox.actions.products.regional_mart.pilot.profile import SHEETS
    from stratbox.actions.products.regional_mart.periods.catalog import sheets_for, targets_for
    return (
        {
            'id': 'cbr_originals', 'kind': 'analytical_task',
            'modes': ['update', 'offline', 'refresh', 'rebuild'],
            'parameters': {
                'source_ids': {'type': 'string_list', 'default': None},
                'allow_partial': {'type': 'boolean', 'default': True},
            },
        },
        {
            'id': 'escrow_history', 'kind': 'analytical_task',
            'modes': ['update', 'offline', 'refresh', 'rebuild'],
            'parameters': {
                'date_from': {'type': 'date', 'default': None},
                'date_to': {'type': 'date', 'default': None},
                'issues': {'type': 'string_list', 'default': []},
                'regions_mode': {'type': 'string', 'default': 'latest', 'choices': ['latest', 'custom']},
                'custom_regions': {'type': 'string_list', 'default': []},
                'original_inputs': {'type': 'local_originals', 'default': None},
                'source_inputs': {'type': 'local_index', 'default': None},
                'output_format': {'type': 'string', 'default': 'zip', 'choices': ['xlsx', 'zip']},
                'include_originals_in_zip': {'type': 'boolean', 'default': True},
                'allow_partial': {'type': 'boolean', 'default': True},
            },
        },
        {
            'id': 'regional_mart', 'kind': 'analytical_task', 'modes': ['offline'],
            'action': {'id': 'scenario.regional_mart.build', 'profile': PROFILE_ID,
                       'inputs': [sheet.series_id for sheet in SHEETS],
                       'qualification': 'declared_territory_month_coordinates'},
            'managed': {'entry': 'DataSpace.run', 'default_profile': DEFAULT_PROFILE,
                        'modes': ['update', 'offline', 'refresh', 'rebuild'],
                        'profiles': {key: {'inputs': list(targets_for(sheets_for(key))),
                                           'qualification': 'required_positions_sources_and_acquisition'}
                                     for key in PERIOD_PROFILES}},
            'parameters': {
                'data_root': {'type': 'local_catalog', 'default': None, 'required': True},
                'date_from': {'type': 'date', 'default': None, 'required': True},
                'date_to': {'type': 'date', 'default': None, 'required': True},
                'geography': {'type': 'string_list', 'default': ['iso3166-1-alpha2:RU']},
                'allow_partial': {'type': 'boolean', 'default': False},
            },
        },
    )


def _analytical_logical(logical, revision):
    states = {name: logical.get(name, 0) for name in (
        'succeeded', 'partial', 'failed', 'skipped', 'blocked', 'cancelled', 'unknown', 'pending', 'active')}
    return _logical_progress(logical.get('known', 0), logical.get('settled', 0),
        logical.get('total_status', 'open'), states, revision=revision,
        active_plans=logical.get('active_plans', 0), admission_closed=logical.get('admission_closed', False))


def analytical_progress_view(snapshot: AnalyticalProgressSnapshot, *, limit: int = 20,
                             obligation_offset: int = 0, max_bytes: int = 65536) -> dict:
    """Project a task and one page of related runs through the common progress contract."""
    if not isinstance(snapshot, AnalyticalProgressSnapshot):
        raise TypeError('Expected an analytical progress snapshot.')
    validate_progress_page(None, obligation_offset, limit)
    elapsed_ns = round(snapshot.elapsed_seconds * 1_000_000_000)
    confirmed = fulfillment_summary(snapshot.confirmed)
    confirmed_rows = confirmed['records'] if confirmed is not None else []
    rows = [dict(group, group_id=key, status='operational') for key, group in snapshot.coverage.items()]
    rows.extend({**record, 'coverage_status': record['status'], 'status': 'recorded'}
                for record in confirmed_rows)
    primary = {(record['run_id'], record['scope_id'], record['rule_id'], record['phase'])
               for record in confirmed_rows}
    rows.extend(record for record in snapshot.related_obligations
                if (record['run_id'], record['scope_id'], record['rule_id'], record['phase']) not in primary)
    active = snapshot.active_runs[:limit]
    obligations = rows[obligation_offset:obligation_offset + limit]
    end = obligation_offset + len(obligations)
    remaining = snapshot.active_runs_remaining + len(snapshot.active_runs) - len(active)
    return project(_progress_document(
        run_kind='analytical_task', run_id=snapshot.run_id, action_id=snapshot.task,
        revision=snapshot.revision, phase=snapshot.status if snapshot.outcome is None else 'finished',
        state=snapshot.outcome['execution'] if snapshot.outcome else None,
        cancel_requested=snapshot.cancel_requested,
        logical=_analytical_logical(snapshot.logical, snapshot.revision),
        hierarchy=_progress_page(snapshot.revision, list(active), offset=snapshot.active_runs_offset,
            next_offset=snapshot.active_runs_offset + len(active) if remaining else None, remaining=remaining),
        obligations=_progress_page(snapshot.revision, obligations, offset=obligation_offset,
            next_offset=end if len(rows) > end else None, coverage=snapshot.coverage,
            coverage_status=snapshot.outcome['coverage'] if snapshot.outcome else None),
        physical=snapshot.physical,
        timing={'elapsed_ns': elapsed_ns, 'estimate': None},
        activity=_progress_page(snapshot.revision, list(snapshot.activity[:limit]),
            truncated=snapshot.activity_truncated or len(snapshot.activity) > limit,
            source_revisions={row['run_id']: row['activity_revision'] for row in active}),
        delivery=snapshot.phases.get('delivery', {}).get('products', {}),
        elapsed_seconds=snapshot.elapsed_seconds, coverage=snapshot.coverage,
        units=snapshot.units, active_work=snapshot.active_work,
        fulfillment=confirmed, phases={name: row.get('status') or ('active' if row.get('active') else 'idle')
            for name, row in snapshot.phases.items()},
        coverage_status=snapshot.outcome['coverage'] if snapshot.outcome else None,
    ), max_items=10000, max_bytes=max_bytes)


def _terminal_progress(manifest, limit):
    task, outcome = manifest['task'], manifest['outcome']
    work = manifest.get('progress_work', {})
    return analytical_progress_view(AnalyticalProgressSnapshot(
        task['run_id'], task['name'], 0, outcome['execution'],
        work.get('cancel_requested', outcome['execution'] == 'cancelled'),
        manifest['metrics'].get('elapsed_seconds', 0), manifest['coverage']['groups'],
        work.get('logical', {'total_status': 'incomplete', 'admission_closed': True}),
        work.get('physical', {}), {'delivery': {'products': dict(Counter(
            row['delivery'] for row in manifest['products']))}},
        outcome, confirmed=manifest['coverage'].get('fulfillment'), units=work.get('units'),
        related_obligations=tuple(manifest['coverage'].get('related_obligations', ()))), limit=limit)

def analytical_result_view(result: AnalyticalResult, *, offset: int = 0, limit: int = 50,
                           max_bytes: int = 65536) -> dict:
    """Describe one page of declared deliveries and identify those available now."""
    if not isinstance(result, AnalyticalResult):
        raise TypeError('Expected an analytical result.')
    if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 200:
        raise ValueError('Invalid analytical result page.')
    manifest = result.manifest
    task, outcome = manifest['task'], manifest['outcome']
    products = manifest['products']
    available, primary = result.presentation()
    availability = {path.relative_to(result.output_dir).as_posix() for path in available}
    primary_names = {path.relative_to(result.output_dir).as_posix() for path in primary}
    rows = [{
        'name': row['name'], 'role': row['role'], 'required': row['required'],
        'product_key': row['product_key'], 'delivery': row['delivery'],
        'sha256': row.get('sha256'), 'size': row.get('size'),
        'available': row['name'] in availability, 'primary': row['name'] in primary_names,
        'edition_id': row.get('edition_id'),
    } for row in islice(products, offset, offset + limit)]
    failure = manifest.get('failure') or {}
    diagnostics = tuple(islice(manifest.get('diagnostics', ()), 50))
    return project({
        'schema': 'stratbox.analytical.result/1',
        'run_kind': 'analytical_task', 'run_id': task['run_id'], 'action_id': task['name'],
        'execution_outcome': outcome['execution'], 'coverage_status': outcome['coverage'],
        'coverage': manifest['coverage']['groups'],
        'fulfillment': fulfillment_summary(manifest['coverage'].get('fulfillment')),
        'edition_identity': manifest.get('metrics', {}).get('edition_identity'),
        'progress': _terminal_progress(manifest, limit),
        'deliveries': rows, 'total_deliveries': len(products), 'offset': offset,
        'next_offset': offset + len(rows) if offset + len(rows) < len(products) else None,
        'diagnostic_codes': list(dict.fromkeys(item['code'] for item in (failure, *diagnostics) if item.get('code'))),
    }, max_items=3000, max_bytes=max_bytes)


