"""Apply the reviewed Wave III dispositions to complete frozen inventories.

Every difference remains in the output. Rules name exact changed contracts;
unknown changes fail the review instead of being removed from comparison.
This Work report qualifies static contracts, not executed scientific results.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parent
sys.path.insert(0, str(OWNER.parents[4]))
from scripts.qualification_evidence import write_evidence
from scripts.qualification_wave_ii_contracts import compare_rows, inventory


PORTABLE_ADDITIONS = {
    'data.object_ref': 'Immutable object identity binds realm, kind, schema, digest and byte size.',
    'data.accepted_use_ref': 'Exact occurrence reference binds stream, accepted-value identity and scientific value identity.',
    'data.authority_query': 'Typed exact authority request replaces detached identity-only boolean qualification.',
    'data.authority_decision': 'Explicit authorization status, bounded matches and reason preserve ambiguity and failure.',
    'data.dependency_edge': 'Direct dependency binds exact producer and consumer accepted occurrences.',
    'data.dependency_page': 'Bounded dependency traversal carries its exact horizon, continuation and completeness.',
    'data.accepted_use_summary': 'One bounded result summary retains exact identity, counts, proof references and explicit payload availability.',
    'data.source_link': 'Separate source occurrence link preserves position, role, coordinate and provenance without copying full result proof.',
    'data.source_state_query': 'Typed query distinguishes wildcard and exact-empty coordinates and binds requested horizon.',
    'data.source_state_read_budget': 'Finite result, byte and scan limits belong to the public query contract.',
    'data.source_state_page': 'Normalized results and matching links replace duplicated rich outputs and carry exact coverage and continuation.',
}
PORTABLE_REMOVALS = {
    'data.retained_output': 'Retired duplicated per-coordinate result DTO; exact result and source links have separate target contracts.',
    'data.source_state_snapshot': 'Retired rich snapshot DTO; bounded SourceStatePage declares actual horizon, coverage and continuation.',
}
NEW_ERRORS = {
    'acceptance': set('commit_conflict commit_unknown exact_use_required'.split()),
    'evidence': set(('accepted_use_conflict accepted_use_invalid accepted_use_missing authority_decision_invalid '
        'authority_query_invalid capacity_exhausted commit_conflict cursor_invalid dependency_cycle dependency_invalid '
        'dependency_missing fact_conflict ledger_corrupt manifest_invalid object_corrupt object_limit object_missing '
        'page_limit path_invalid payload_unavailable physical_capacity_exhausted projection_capacity_exhausted '
        'projection_catchup_required projection_cut_invalid provider_unsupported query_invalid readonly realm_mismatch '
        'reference_invalid reservation_conflict reservation_invalid reservation_missing reservations_active '
        'reserved_event retention_protected').split()),
    'journal': {'consumer_regression'},
    'notification': {'member_limit', 'member_resolver_required'},
    'profile': set(('capacity_invalid maintenance_policy_invalid maintenance_preview_expired maintenance_preview_required '
        'maintenance_retention_protected physical_maintenance_required projection_backlog_exhausted '
        'retirement_projection_incomplete watermark_invalid').split()),
    'recovery': set(('dependency_closure_incomplete effect_checkpoint_conflict guarantee_conflict '
        'journal_checkpoint_conflict owner_checkpoint_integrity source_state_checkpoint_conflict unindexed_file').split()),
    'source_state': set(('acceptance_event_required canonical_conflict canonical_cut_incomplete current_order_conflict '
        'cursor_expired immutable_conflict link_count_conflict link_invalid link_result_missing manifest_invalid '
        'manifest_resolver_required projection_batch_invalid query_invalid').split()),
}
NEW_ERROR_REASONS = {
    'acceptance': 'Atomic commitment identity, uncertainty and exact-use failures now have explicit typed contracts.',
    'evidence': 'The canonical ledger, immutable object owner, bounded query and reservation boundaries report this exact failure condition.',
    'journal': 'A durable consumer cannot move backward and thereby invalidate its recorded acknowledgement.',
    'notification': 'Bounded atomic-group member resolution requires a qualified resolver and finite member capacity.',
    'profile': 'Typed finite maintenance, protected retirement, admission watermarks and backlog expose explicit refusal conditions.',
    'recovery': 'Independent package verification checks exact owner cuts, full dependency closure, declared guarantee and complete file inventory.',
    'source_state': 'Normalized replay and cross-owner validation expose exact identity, linkage, immutable-row, cursor and query failures.',
}
REMOVED_ERRORS = {
    'journal.checkpoint_invalid': 'SQLite owner integrity and continuity validation replace the retired JSON checkpoint parser.',
    'journal.corrupt_record': 'SQLite ledger and immutable-object integrity errors replace the retired line-record parser.',
    'journal.segment_geometry_conflict': 'Segment geometry is absent from the target SQLite journal owner.',
    'journal.segment_location_conflict': 'Segment placement is absent from the target SQLite journal owner.',
    'journal.sequence_conflict': 'Transactional SQLite sequence uniqueness and retained-interval validation replace line-file sequencing.',
    'recovery.authoritative_segment_conflict': 'Exact journal checkpoint and canonical-root validation replace segment-file comparison.',
}
PROSE_ERROR_IDS = set(('journal.byte_capacity_exhausted journal.capacity_exhausted journal.checkpoint_destination_invalid '
    'journal.checkpoint_limit_invalid journal.checkpoint_size_limit journal.closed journal.coverage_gap '
    'journal.stream_identity_conflict journal.stream_identity_invalid journal.stream_identity_missing '
    'journal.writer_namespace_closed journal.writer_state_stale_reopen_required processing.state_snapshot_required '
    'recovery.manifest_identity_invalid recovery.persistent_local_profile_required source_state.acquisition_binding_invalid '
    'source_state.history_horizon_invalid source_state.horizon_invalid source_state.output_invalid '
    'source_state.output_position_invalid source_state.snapshot_limit').split())


def action_change(identifier, change):
    path, before, after = (change[name] for name in ('path', 'before', 'after'))
    if path == '/contract/settlement_only' and before is None and type(after) is bool:
        expected = identifier in {'command.artifact.reconcile', 'command.notification.reconcile'}
        if identifier.startswith('command.') and after is expected:
            return ('Explicit sealed command capability: only the two authored reconciliation commands declare '
                'settlement_only=True; every other existing command receives the False default. Exact retained-effect checks remain mandatory.')
    if identifier == 'command.processing.assess' and path == '/contract/inputs/state/value_type/python_type':
        if before == 'SourceStateSnapshot' and after == 'SourceStatePage':
            return 'Pure assessment consumes a normalized bounded page and refuses incomplete evidence before qualifying reuse.'
    if identifier == 'command.source.state.read':
        if path == '/contract/outputs/state/value_type/python_type' and (before, after) == ('SourceStateSnapshot', 'SourceStatePage'):
            return 'Return normalized result/link pages with exact horizon, coverage and continuation.'
        if path == '/contract/inputs/after' and after is None and before.get('type_id') == 'state_cursor':
            return 'Remove the untyped offset entrance; continuation is an authenticated query-bound cursor.'
        expected = {'cursor': ('state_cursor', 'str'), 'max_bytes': ('read_byte_budget', 'int'),
            'scan_limit': ('read_scan_budget', 'int')}
        key = path.removeprefix('/contract/inputs/')
        if key in expected and before is None and isinstance(after, dict):
            type_id, python_type = expected[key]
            if (after.get('type') == 'PortContract' and after.get('type_id') == type_id
                    and after.get('value_type') == {'python_type': python_type} and after.get('required') is False):
                return 'Add the explicit typed continuation or finite byte/scan budget for the normalized source query.'
    if identifier == 'command.notification.prepare':
        if path == '/contract/direct_errors':
            old, new = ({row['code'] for row in value} for value in (before, after))
            if new == old | {'notification.member_resolver_required', 'notification.member_limit',
                    'notification.journal_stream_changed', 'notification.cursor_expired'}:
                return 'Declare atomic-group member resolution, stream binding and expired continuation failure conditions.'
        if path == '/contract/parameters/after_intent' and before is None and isinstance(after, dict):
            if (after.get('type') == 'ParameterContract' and after.get('value_type') == {'python_type': 'str'}
                    and after.get('nullable') is True and after.get('required') is False
                    and after.get('sensitivity') == 'public'):
                return 'A finite within-sequence intent tie-breaker continues a partially consumed acceptance group without duplication or loss.'
    return None


def portable_change(identifier, change):
    path, before, after = (change[name] for name in ('path', 'before', 'after'))
    if path == '' and before is None and identifier in PORTABLE_ADDITIONS:
        return PORTABLE_ADDITIONS[identifier]
    if path == '' and after is None and identifier in PORTABLE_REMOVALS:
        return PORTABLE_REMOVALS[identifier]
    if identifier == 'data.retained_representation' and path == '/fields':
        if after == before + [{'annotation': 'AcceptedUseRef | None', 'init': True, 'name': 'evidence_use'}]:
            return 'The retained HTTP representation can carry the exact accepted acquisition occurrence across restart; detached equal evidence is insufficient.'
    if identifier == 'data.source_observation' and path == '/fields/9/name' and (before, after) == ('acquisition_evidence', 'evidence_ref'):
        return 'Replace embedded acquisition proof with its immutable ObjectRef; canonical proof validation establishes content and committed order.'
    if identifier == 'data.state_projection_checkpoint' and path == '/fields':
        if after == before + [{'annotation': 'int', 'init': True, 'name': name} for name in ('generation', 'schema_epoch')]:
            return 'Projection generation and schema epoch invalidate stale cursors and prevent old seeds from being interpreted under new contracts.'
    return None


def error_change(identifier, change):
    path, before, after = (change[name] for name in ('path', 'before', 'after'))
    family, _, suffix = identifier.partition('.')
    if path == '' and before is None and suffix in NEW_ERRORS.get(family, ()):
        return NEW_ERROR_REASONS[family]
    if path == '' and after is None and identifier in REMOVED_ERRORS:
        return REMOVED_ERRORS[identifier]
    if identifier in PROSE_ERROR_IDS and path in {'/definition/owner', '/definition/description'}:
        return ('The exact code follows the target SQLite/normalized owner and explanatory contract. '
            'Category, severity, retry, disclosure and context fields are compared independently and remain unchanged.')
    if identifier == 'source_state.capacity_exhausted' and path == '/definition/context_schema/dimension/allowed_values':
        added = {'read_bytes', 'scan_operations', 'retention_records', 'projection_records', 'projection_bytes',
            'validation_records', 'validation_bytes', 'validation_object_bytes'}
        if set(after) == set(before) | added and len(after) == len(before) + len(added):
            return 'Name the finite read, scan, retention, projection and canonical-validation budget dimensions in the same structured quota error.'
    return None


def file_reference(path):
    content = path.read_bytes()
    return {'path': str(path), 'sha256': sha256(content).hexdigest(), 'bytes': len(content)}


def review(before, after, plans, inputs):
    rows = {
        'actions': compare_rows(before['actions'], after['actions'], 'id', classify=action_change),
        'domain_bindings': compare_rows(before['domain_bindings'], after['domain_bindings'], 'owner'),
        'domains': compare_rows([{'id': key, 'contract': value} for key, value in before['domains'].items()],
            [{'id': key, 'contract': value} for key, value in after['domains'].items()], 'id'),
        'portable_types': compare_rows(before['portable_types'], after['portable_types'], 'type_id', classify=portable_change),
        'errors': compare_rows([{'id': row['definition']['code'], 'definition': row['definition']} for row in before['error_definitions']],
            [{'id': row['definition']['code'], 'definition': row['definition']} for row in after['error_definitions']], 'id', classify=error_change),
        'locators': compare_rows(before['locator_qualification'], after['locator_qualification'], 'locator'),
    }
    unresolved = [{'inventory': name, **row} for name, entries in rows.items()
        for row in entries if row['disposition'] == 'unresolved']
    for name, capture in (('baseline', before), ('target', after)):
        if capture['counts']['violations'] or not capture['source']['unchanged']:
            unresolved.append({'inventory': name, 'reason': 'Inventory was not a stable qualified source capture.'})
    if not (len(before['actions']) == len(after['actions']) == 105 and
            len(before['domain_bindings']) == len(after['domain_bindings']) == 1012):
        unresolved.append({'inventory': 'published_counts', 'reason': 'The required complete baseline action/binding population changed.'})
    if not (len(before['locator_qualification']) == len(after['locator_qualification']) == 168):
        unresolved.append({'inventory': 'locators', 'reason': 'Both compared trees must resolve every authored locator and signature.'})

    prepared = []
    for row in plans['comparison']:
        changes = []
        for change in row['differences']:
            accepted = (change['path'].endswith('/command/settlement_only')
                and change['before'] is None and change['after'] is False)
            changes.append({**change, 'raw_comparator_disposition': change['disposition'],
                'disposition': 'A bound command now seals the explicit False settlement_only default; all selected commands, inputs, outputs, obligations and structural membership are otherwise unchanged.' if accepted else None})
        accepted = row['before_status'] == row['after_status'] == 'prepared' and all(change['disposition'] for change in changes)
        prepared.append({**row, 'differences': changes, 'reviewed_status': 'passed' if accepted else 'unresolved',
            'unexplained_differences': sum(change['disposition'] is None for change in changes)})
        if not accepted:
            unresolved.append({'inventory': 'prepared_plans', 'fixture': row['fixture'], 'differences': changes})
    counts = plans['counts']
    if (not plans['source_unchanged'] or not plans['baseline_ref_verification']['matched']
            or counts['prepared_before'] != counts['fixtures'] or counts['prepared_after'] != counts['fixtures']
            or counts['uncovered_composites'] or counts['binding_admission_failures']):
        unresolved.append({'inventory': 'prepared_plans', 'reason': 'A source, baseline archive, fixture, composite or selected binding gate failed.'})
    return {'schema': 'stratbox.wave-iii-contract-dispositions/1',
        'status': 'passed' if not unresolved else 'incomplete', 'baseline': before['source'], 'target': after['source'],
        'inputs': inputs, 'counts': {name: dict(Counter(row['disposition'] for row in values)) for name, values in rows.items()},
        'entries': rows, 'prepared': {'counts': {**counts,
            'reviewed_fixtures': len(prepared), 'reviewed_differences': sum(len(row['differences']) for row in prepared),
            'unexplained_differences': sum(row['unexplained_differences'] for row in prepared)},
            'baseline_ref_verification': plans['baseline_ref_verification'], 'fixtures': prepared,
            'composite_coverage': plans['composite_coverage'], 'source_unchanged': plans['source_unchanged']},
        'unresolved': unresolved,
        'limits': ['This complete static contract review does not replace executed scientific or crash qualification.',
            'The original prepared comparison remains intact, including its 344 REVIEW_REQUIRED default-field differences.',
            'Every before/after difference is retained; no broad identity or scientific-data field filter manufactures parity.',
            'Baseline locator qualification is a separate unchanged-source recapture; the original baseline inventory remains preserved.']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--current', type=Path, required=True)
    parser.add_argument('--plans', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    inputs = {name: file_reference(getattr(args, name)) for name in ('baseline', 'current', 'plans')}
    report = review(inventory(args.baseline), inventory(args.current), inventory(args.plans), inputs)
    summary = {key: value for key, value in report.items() if key not in {'entries', 'prepared'}}
    summary['prepared'] = {key: value for key, value in report['prepared'].items() if key != 'fixtures'}
    write_evidence(args.output, report, summary,
        omissions=('Complete per-action, domain, binding, type, error, locator and prepared-plan differences remain in the compressed full evidence.',))
    print(json.dumps({'status': report['status'], 'counts': report['counts'],
        'prepared_counts': report['prepared']['counts'], 'unresolved': len(report['unresolved'])}))
    return int(bool(report['unresolved']))


if __name__ == '__main__':
    raise SystemExit(main())
