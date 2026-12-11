"""Portable views of managed analytical workflow status and deliveries."""

from __future__ import annotations

from itertools import islice

from stratbox.sdk.machine import project

from ._progress import AnalyticalProgressSnapshot
from .workspace import AnalyticalResult


def analytical_task_catalog() -> tuple[dict, ...]:
    """Return the supported desktop-neutral preflight and presentation contracts."""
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
            'parameters': {
                'data_root': {'type': 'local_catalog', 'default': None, 'required': True},
                'date_from': {'type': 'date', 'default': None, 'required': True},
                'date_to': {'type': 'date', 'default': None, 'required': True},
                'geography': {'type': 'string_list', 'default': ['iso3166-1-alpha2:RU']},
                'allow_partial': {'type': 'boolean', 'default': False},
            },
        },
    )


def analytical_progress_view(snapshot: AnalyticalProgressSnapshot, *, max_bytes: int = 65536) -> dict:
    """Project a task revision without paths, provider handles or evidence payloads."""
    if not isinstance(snapshot, AnalyticalProgressSnapshot):
        raise TypeError('Expected an analytical progress snapshot.')
    return project({
        'schema': 'stratbox.analytical.progress/1',
        'run_kind': 'analytical_task',
        'run_id': snapshot.run_id,
        'action_id': snapshot.task,
        'revision': snapshot.revision,
        'phase': snapshot.status if snapshot.outcome is None else 'finished',
        'execution_outcome': snapshot.outcome['execution'] if snapshot.outcome else None,
        'cancel_requested': snapshot.cancel_requested,
        'elapsed_seconds': snapshot.elapsed_seconds,
        'logical': snapshot.logical,
        'coverage': snapshot.coverage,
        'delivery': snapshot.phases.get('delivery', {}).get('products', {}),
        'phases': {name: row.get('status') for name, row in snapshot.phases.items()},
    }, max_items=1000, max_bytes=max_bytes)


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
        'deliveries': rows, 'total_deliveries': len(products), 'offset': offset,
        'next_offset': offset + len(rows) if offset + len(rows) < len(products) else None,
        'diagnostic_codes': list(dict.fromkeys(item['code'] for item in (failure, *diagnostics) if item.get('code'))),
    }, max_items=3000, max_bytes=max_bytes)


def fulfillment_summary(page: dict | None) -> dict | None:
    """Keep rule outcomes and exact identities without witness payloads or member examples."""
    if page is None:
        return None
    keys = ('run_id', 'scope_id', 'action_id', 'rule_id', 'phase', 'status', 'basis_identity', 'expectation_identity',
            'applicability', 'admission', 'reason_code')
    return {'availability': page.get('availability'), 'version': page.get('version'),
            'next_offset': page.get('next_offset'), 'next_cursor': page.get('next_cursor'),
            'publication_refs': page.get('publication_refs', []),
            'records': [{**{key: rule.get(key) for key in keys},
                         'counts': (rule.get('coverage') or {}).get('counts')}
                        for rule in page.get('records', ())]}
