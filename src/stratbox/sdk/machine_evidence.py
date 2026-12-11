"""Deliberate machine schemas that never traverse scientific bodies or proofs."""
from __future__ import annotations

from collections.abc import Mapping
from itertools import islice
import json

from stratbox.sdk.evidence_models import AcceptancePage, EvidenceSummary
from stratbox.shared.data.journal import JournalCheckpoint, JournalPage
from stratbox.shared.data.processing import AcceptedUseSummary, SourceStatePage
from stratbox.shared.data.state_evidence import AcceptedUseRef, DependencyPage, ObjectRef
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from stratbox.shared.identity import ByteIdentity

_UNSPECIFIED_CURSOR = object()

def _expect(value, kind):
    if not isinstance(value, kind):
        raise StratboxTypeError('machine.unsupported_projection', context={'subject': type(value).__name__})


def _reference(value):
    if value is None:
        return None
    if isinstance(value, ObjectRef):
        return {'kind': value.kind, 'schema': value.schema, 'digest': value.digest,
            'size': value.size, 'realm': value.realm}
    if isinstance(value, AcceptedUseRef):
        return {'stream_id': value.stream_id, 'accepted_value_id': value.accepted_value_id,
            'value_identity': value.value_identity}
    if isinstance(value, ByteIdentity):
        return {'sha256': value.sha256, 'size': value.size}
    raise StratboxTypeError('machine.unsupported_projection', context={'subject': type(value).__name__})


def _size(value):
    return len(json.dumps(value, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode())


def _pack(schema, metadata, groups=(), *, offset=0, limit=100, max_bytes=65536):
    """Each display collection has its own exact offset and omitted-item count."""
    if (type(offset) is not int or not 0 <= offset <= 10000 or type(limit) is not int or not 1 <= limit <= 1000
            or type(max_bytes) is not int or max_bytes < 256):
        raise StratboxValueError('machine.invalid_projection_limit')
    result = {'schema': schema, 'disclosure': 'public_summary', **metadata, 'view_pages': {}}
    for name, values, total, _convert in groups:
        result[name] = []
        result['view_pages'][name] = {'offset': min(offset, total), 'total': total,
            'returned': 0, 'next_offset': min(offset, total) if offset < total else None}
    result.update(complete=False, truncated=True, view_truncated=True)
    used = _size(result) + 128
    if used > max_bytes:
        raise StratboxValueError('evidence.page_limit')
    for name, values, total, convert in groups:
        start = min(offset, total)
        for item in islice(values, start, min(total, start + limit)):
            entry = convert(item)
            size = _size(entry) + 1
            if used + size > max_bytes:
                break
            result[name].append(entry)
            used += size
        returned = len(result[name])
        result['view_pages'][name].update(returned=returned,
            next_offset=start + returned if start + returned < total else None)
    view_complete = all(page['offset'] == 0 and page['next_offset'] is None
        for page in result['view_pages'].values())
    result['view_truncated'] = not view_complete
    result['complete'] = bool(metadata.get('complete', True) and view_complete)
    result['truncated'] = not result['complete']
    if _size(result) > max_bytes:
        raise StratboxValueError('evidence.page_limit')
    return result


def _evidence(value):
    _expect(value, EvidenceSummary)
    return {'record_ref': _reference(value.record_ref), 'accepted_use_ref': _reference(value.accepted_use_ref),
        'value_identity': value.value_identity, 'producer_action_id': value.producer_action_id,
        'output_name': value.output_name, 'output_role': value.output_role,
        'output_disposition': value.output_disposition, 'data_stage': value.data_stage, 'forwarded': value.forwarded,
        'proof_refs': {name: _reference(ref) for name, ref in value.proof_refs},
        'proof_field_count': len(value.proof_refs), 'proof_member_counts': None,
        'value_payload_ref': _reference(value.value_payload_ref),
        'observation_proof_ref': _reference(value.observation_proof_ref),
        'payload_status': value.payload_status, 'payload_durability': value.payload_durability,
        'proof_resolved': False, 'authority_status': 'requires_exact_query'}


def evidence_summary_view(value, *, max_bytes=65536):
    _expect(value, (EvidenceSummary, ObjectRef))
    summary = _evidence(value) if isinstance(value, EvidenceSummary) else {
        'object_ref': _reference(value), 'content_status': 'not_read', 'member_count': None}
    return _pack('stratbox.evidence-summary/1', {'complete': True, **summary}, max_bytes=max_bytes)


def acceptance_page_view(page, *, offset=0, limit=100, max_bytes=65536):
    _expect(page, AcceptancePage)
    return _pack('stratbox.acceptance-page/1', {'stream_id': page.stream_id, 'sequence': page.sequence,
        'commit_id': page.commit_id, 'kind': page.kind, 'manifest_ref': _reference(page.manifest_ref),
        'horizon': page.sequence, 'generation': page.generation, 'offset': page.offset, 'total': page.total,
        'next_cursor': page.next_cursor, 'has_more': page.has_more, 'complete': page.complete,
        'scanned': page.scanned, 'bytes_read': page.bytes_used},
        (('entries', page.entries, len(page.entries), _evidence),), offset=offset, limit=limit, max_bytes=max_bytes)


def _source_summary(value):
    _expect(value, AcceptedUseSummary)
    return {'accepted_use_ref': _reference(value.accepted_use_ref), 'accepted_value_id': value.accepted_value_id,
        'value_identity': value.value_identity, 'stage': value.stage, 'action_id': value.action_id,
        'basis_identity': value.basis_identity, 'accepted_at': value.accepted_at.isoformat(), 'sequence': value.sequence,
        'source_link_count': value.source_link_count, 'manifest_ref': _reference(value.manifest_ref),
        'assessment_ref': _reference(value.assessment_ref), 'assessment_complete': value.assessment_complete,
        'material_count': value.material_count, 'material_basis_identity': value.material_basis_identity,
        'effect_count': value.effect_count, 'effects_complete': value.effects_complete,
        'certificate_count': value.certificate_count, 'certificate_ref': _reference(value.certificate_ref),
        'retained_representation': value.retained_reference is not None, 'persistent': value.persistent,
        'value_payload_ref': _reference(value.value_payload_ref), 'payload_status': value.payload_status,
        'payload_durability': value.payload_durability, 'output_name': value.output_name, 'output_role': value.output_role,
        'represents_accepted_id': value.represents_accepted_id, 'restore_via': value.restore_via}


def _key(value):
    return None if value is None else {'source_id': value.source_id, 'issue_id': value.issue_id, 'asset_id': value.asset_id}


def _link(value):
    return {'accepted_value_id': value.accepted_value_id, 'link_id': value.link_id, 'key': _key(value.key),
        'source_use_id': value.source_use_id, 'sequence': value.sequence, 'coordinate_id': value.coordinate_id,
        'input_role': value.input_role, 'qualification': value.qualification,
        'evidence_ref': _reference(value.evidence_ref) if isinstance(value.evidence_ref, (ObjectRef, AcceptedUseRef)) else None,
        'evidence_identity': value.evidence_ref if isinstance(value.evidence_ref, str) else None,
        'material_identity': _reference(value.material_identity), 'ordinal': value.ordinal, 'fold_slot': value.fold_slot}


def _observation(value):
    return {'key': _key(value.key), 'observation_id': value.observation_id, 'observed_at': value.observed_at.isoformat(),
        'comparison_scope': value.comparison_scope, 'evidence_identity': value.evidence_identity,
        'material_identity': _reference(value.material_identity), 'representation_identity': value.representation_identity,
        'evidence_ref': _reference(value.evidence_ref), 'sequence': value.sequence,
        'retained_representation': value.retained_reference is not None}


def source_state_page_view(page, *, offset=0, limit=100, max_bytes=65536):
    _expect(page, SourceStatePage)
    checkpoint = page.checkpoint
    return _pack('stratbox.source-state-page/1', {'stream_id': checkpoint.stream_id,
        'schema_epoch': checkpoint.schema_epoch, 'horizon': checkpoint.applied_through,
        'generation': checkpoint.generation, 'retained_after': checkpoint.retained_after,
        'observed_tail': checkpoint.observed_tail, 'minimum_applied_through': page.minimum_applied_through,
        'history_retained_after': page.history_retained_after, 'view': page.view,
        'coverage_reason': page.coverage_reason, 'complete': page.complete,
        'next_cursor': page.next_cursor, 'starts_cursor': page.starts_cursor, 'scanned': page.scanned}, (
            ('keys', page.keys, len(page.keys), _key),
            ('results', page.results, len(page.results), _source_summary),
            ('matching_links', page.matching_links, len(page.matching_links), _link),
            ('observations', page.observations, len(page.observations), _observation)),
        offset=offset, limit=limit, max_bytes=max_bytes)


def dependency_page_view(page, *, starts_cursor=_UNSPECIFIED_CURSOR, offset=0, limit=100, max_bytes=65536):
    _expect(page, DependencyPage)
    known_origin = starts_cursor is not _UNSPECIFIED_CURSOR
    if known_origin and starts_cursor is not None and (not isinstance(starts_cursor, str) or len(starts_cursor) > 8192):
        raise StratboxValueError('machine.invalid_projection_limit')
    return _pack('stratbox.dependency-page/1', {'stream_id': page.stream_id, 'horizon': page.horizon,
        'complete': known_origin and starts_cursor is None and page.cursor is None, 'next_cursor': page.cursor,
        'starts_cursor': starts_cursor if known_origin else None, 'origin_known': known_origin,
        'total': None, 'scanned': page.scanned, 'bytes_read': page.bytes_used},
        (('edges', page.edges, len(page.edges), lambda edge: {'dependent': _reference(edge.dependent),
            'dependency': _reference(edge.dependency), 'relation': edge.relation}),),
        offset=offset, limit=limit, max_bytes=max_bytes)


def _fact(value):
    refs = {}
    for name in ('manifest_ref', 'details_ref', 'context_ref', 'retirement_ref'):
        if isinstance(value.data.get(name), ObjectRef):
            refs[name] = _reference(value.data[name])
    counts = {name: value.data[name] for name in ('member_count', 'accepted_count', 'retired_count', 'units')
        if type(value.data.get(name)) is int and value.data[name] >= 0}
    return {'stream_id': value.stream_id, 'sequence': value.sequence, 'kind': value.kind,
        'run_id': value.run_id, 'scope_id': value.scope_id, 'command_id': value.command_id,
        'output_name': value.output_name, 'occurred_at': value.occurred_at.isoformat(), 'references': refs,
        'counts': counts, 'data_fields': len(value.data), 'details_included': False}


def journal_page_view(page, *, offset=0, limit=100, max_bytes=65536):
    _expect(page, JournalPage)
    return _pack('stratbox.journal-page/1', {'stream_id': page.stream_id, 'after': page.after,
        'scanned_through': page.scanned_through, 'horizon': page.tail, 'retained_after': page.retained_after,
        'complete': not page.has_more, 'has_more': page.has_more, 'next_after': page.scanned_through if page.has_more else None,
        'filter': {'run_id': page.filters.get('run_id')} if page.filters else {},
        'global_acknowledgement': not bool(page.filters)},
        (('facts', page.facts, len(page.facts), _fact),), offset=offset, limit=limit, max_bytes=max_bytes)


def fulfillment_page_view(page, *, offset=0, limit=100, max_bytes=65536):
    from dataclasses import asdict
    from stratbox.shared.data.expectations import FulfillmentPage

    _expect(page, FulfillmentPage)

    def record_view(record):
        return {**asdict(record), 'status': record.status}

    return _pack('stratbox.fulfillment-page/1', {
        'availability': page.availability, 'version': page.version, 'next_offset': page.next_offset,
        'next_cursor': page.next_cursor, 'publication_refs': page.publication_refs,
        'complete': page.next_cursor is None and page.next_offset is None
            and page.availability in {'recorded', 'not_recorded'}},
        (('records', page.records, len(page.records), record_view),),
        offset=offset, limit=limit, max_bytes=max_bytes)


def result_view(result, *, offset=0, limit=100, detail_offset=0, detail_limit=100, max_bytes=65536):
    from stratbox.core.execution.results import RunResult
    _expect(result, RunResult)
    if type(detail_offset) is not int or not 0 <= detail_offset <= 10000 or type(detail_limit) is not int or not 1 <= detail_limit <= 1000:
        raise StratboxValueError('machine.invalid_projection_limit')
    def output(entry):
        name, refs = entry
        start = min(detail_offset, len(refs))
        selected = tuple(islice(refs, start, start + detail_limit))
        return {'name': name, 'accepted_uses': [_reference(ref) for ref in selected], 'total': len(refs),
            'offset': start, 'next_offset': start + len(selected) if start + len(selected) < len(refs) else None,
            'complete': start == 0 and len(selected) == len(refs)}
    result_page = _pack('stratbox.result/1', {'run_id': result.run_id, 'action_id': result.action_id,
        'outcome': result.outcome, 'intent_id': result.intent_id, 'plan_identity': result.plan_identity,
        'catalog_identity': result.catalog_identity, 'binding_id': result.binding_id,
        'runtime_values': 'released' if result._closed else 'owned', 'values_included': False,
        'fulfillment_available': result.has_fulfillment,
        'diagnostics_omitted_count': result.diagnostics_omitted_count, 'complete': not result.diagnostics_truncated}, (
            ('outputs', result.accepted_uses.items(), len(result.accepted_uses), output),
            ('diagnostic_refs', result.diagnostics, len(result.diagnostics), lambda value: value.diagnostic_id),
            ('failure_refs', result.failure_refs, len(result.failure_refs), lambda value: value),
            ('effect_ids', result.effect_ids, len(result.effect_ids), lambda value: value),
            ('unresolved_effect_ids', result.unresolved_effect_ids, len(result.unresolved_effect_ids), lambda value: value)),
        offset=offset, limit=limit, max_bytes=max_bytes)
    if any(not entry['complete'] for entry in result_page['outputs']):
        result_page.update(complete=False, truncated=True, view_truncated=True)
    return result_page


def _checkpoint(value):
    if value is None:
        return None
    _expect(value, JournalCheckpoint)
    return {'stream_id': value.stream_id, 'retained_after': value.retained_after,
        'archived_through': value.archived_through, 'tail': value.tail, 'consumer_count': len(value.consumers)}


def maintenance_report_view(report, *, offset=0, limit=100, max_bytes=65536):
    from stratbox.core.storage.source_state.maintenance import SourceStateMaintenance
    _expect(report, Mapping)
    def counter(source, name):
        value = source.get(name)
        return value if type(value) is int and value >= 0 else None
    def projection(value):
        _expect(value, SourceStateMaintenance)
        return {name: getattr(value, name) for name in ('stream_id', 'through', 'disposition', 'records',
            'source_links', 'representations', 'coordinates', 'has_more', 'history_retained_after', 'retired_current')}
    rows = report.get('projection', ())
    if not isinstance(rows, tuple):
        raise StratboxValueError('evidence.query_invalid')
    pending = report.get('pending_obligations', {})
    objects = report.get('objects') or {}
    usage = report.get('usage', {})
    physical = usage.get('physical', {})
    ledger = usage.get('ledger', {})
    for source in (pending, objects, usage, physical, ledger):
        _expect(source, Mapping)
    return _pack('stratbox.maintenance-report/1', {'through': counter(report, 'through'),
        'complete': report.get('remaining_work') is False,
        'remaining_work': report.get('remaining_work') if type(report.get('remaining_work')) is bool else None,
        'remaining_projection_backlog': counter(report, 'remaining_projection_backlog'),
        'retirement': {name: counter(report, name) for name in ('accepted_uses_retired', 'acceptance_groups_retired',
            'observation_proofs_retired', 'effect_receipts_archived')},
        'journal_archive': _checkpoint(report.get('journal_archive')), 'journal_prune': _checkpoint(report.get('journal_prune')),
        'pending_obligations': {name: counter(pending, name) for name in ('unknown_effects', 'notifications')},
        'objects': {name: counter(objects, name) for name in ('objects_deleted', 'bytes_reclaimed', 'objects_scanned', 'bytes_read')},
        'mark_complete': objects.get('scan_complete') if type(objects.get('scan_complete')) is bool else None,
        'physical_bytes': {name: counter(physical, name) for name in ('database_bytes', 'wal_bytes', 'shared_memory_bytes', 'object_bytes')},
        'canonical_usage': {name: counter(ledger, name) for name in ('records', 'bytes', 'objects', 'object_bytes',
            'accepted_uses', 'edges', 'reserved_objects', 'reserved_bytes', 'reserved_accepted_uses')}},
        (('projection', rows, len(rows), projection),), offset=offset, limit=limit, max_bytes=max_bytes)
