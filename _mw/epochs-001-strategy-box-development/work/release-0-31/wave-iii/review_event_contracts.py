"""Capture reviewed event emitters, consumers and retired contract boundaries.

This engineering artifact performs a static comparison only. Executed fault,
bounded-read and workload evidence is required separately before gate closure.
"""
from __future__ import annotations

import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path


OWNER = Path(__file__).resolve().parent
REPOSITORY = OWNER.parents[4]
BASELINE_COMMIT = 'fc1f26b3c170f75a1effdfd4bf9c3d948822b65a'

EVENTS = {
    'output.accepted': ('retired', 'Individual rich acceptance facts are rejected. Atomic acceptance.committed replaces the old accepted-output publication path.'),
    'acceptance.committed': ('atomic_group', 'One compact fact binds commit, member manifest, context and counts. Accepted rows, authority, direct edges and roots share its SQLite transaction.'),
    'output.reported': ('atomic_group', 'Reported output members remain visible without creating accepted scientific authority. Verified native session-only members may carry no accepted identity.'),
    'accepted.retired': ('retirement', 'A compact retirement manifest binds exact accepted occurrences. Replay removes the corresponding derived rows; independent observation roots survive.'),
    'source.observed': ('observation', 'The original observation resides in canonical fact.details with immutable sequence. The event exposes bounded selectors and a verified reference.'),
    'run.admitted': ('reserved_service', 'Fixed scalar/reference lifecycle schema; pre-execution reservation protects the terminal floor and requires no new CAS object.'),
    'run.started': ('reserved_service', 'Fixed scalar/reference lifecycle schema; no growing proof or dependency list.'),
    'run.finished': ('reserved_service', 'Bounded diagnostic references and counts preserve terminal truth within the independent service reserve.'),
    'work.started': ('reserved_service', 'Fixed scalar/reference lifecycle schema and dependency_count.'),
    'work.joined': ('reserved_service', 'Logical shared-work participation remains distinct from physical execution; fixed metadata only.'),
    'work.finished': ('reserved_service', 'Physical work terminal outcome and bounded diagnostic references/counts.'),
    'work.reused': ('reserved_service', 'Logical reuse is recorded without a new physical-work claim or transferred authority.'),
    'work.consumer_finished': ('reserved_service', 'A logical consumer records its own bounded terminal outcome.'),
    'scope.completed': ('details', 'Growing required scopes and obligation diagnostics live in fact.details; parent scope and outcome remain bounded selectors.'),
    'binding.resolved': ('details', 'Exact binding identities remain selectors; any growing provider-role metadata moves to fact.details.'),
    'instance.admitted': ('details', 'A structural instance binds exact instance and parent/current binding identities. Dynamic expansion stays under its finite plan envelope.'),
    'map.completed': ('aggregate', 'Exact ordinal statuses live in fact.details with a compact units summary. Scope records retain exact accepted members and structural bindings.'),
    'collection.completed': ('aggregate', 'Exact member statuses live in fact.details; no full output values or proof are repeated in the event.'),
    'iteration.assessed': ('details', 'Each actual Repeat iteration records pass_number and converged; the final accepted scope binds the exact output occurrence.'),
    'diagnostic.emitted': ('diagnostic', 'The full safe diagnostic occurrence lives in fact.details; fixed ID/code/severity/outcome selectors preserve independent occurrences.'),
    'effect.intent_updated': ('effect', 'The effect ledger owns the intent; the event carries its exact effect identity and kind.'),
    'effect.settled': ('effect', 'The effect ledger preserves confirmed physical truth independently of journal publication. The event references its exact identity/outcome.'),
    'effect.rejected': ('effect', 'The effect ledger preserves an explicit rejection; bounded event selectors never establish an accepted value.'),
    'effect.unknown': ('effect', 'Unknown physical outcome remains addressable and requires reconciliation; absence of a fact cannot authorize repetition.'),
}

ROLE_PATHS = {
    'src/stratbox/sdk/evidence_models.py': 'typed compact public page validation',
    'src/stratbox/core/observability/facts.py': 'mandatory publication and post-durability optional observer',
    'src/stratbox/core/notifications/consumption.py': 'qualified member selection and replay certification',
    'src/stratbox/core/effects/execution.py': 'physical effect outcome publisher',
    'src/stratbox/core/effects/reconciliation.py': 'exact retained effect reconciliation publisher',
    'src/stratbox/core/execution/admission/owner.py': 'binding resolution publisher',
    'src/stratbox/core/execution/coordinator/engine.py': 'run/work/scope/diagnostic publisher and reservation boundary',
    'src/stratbox/core/execution/graph/engine.py': 'dynamic-instance and aggregate publisher',
    'src/stratbox/core/execution/acceptance/scopes.py': 'atomic structural forwarding publisher',
    'src/stratbox/core/execution/acceptance/engine.py': 'atomic command output publisher',
    'src/stratbox/core/observability/projections/source_state.py': 'epoch-checked manifest replay and explicit legacy refusal',
    'src/stratbox/core/observability/journal/sqlite.py': 'canonical event/acceptance/retirement transaction owner',
    'src/stratbox/core/observability/journal/reservations.py': 'reserved lifecycle schema and resource charge owner',
    'src/stratbox/core/storage/source_state/capacity.py': 'same-interpreter future projection estimator',
    'src/stratbox/core/storage/source_state/sqlite_validation.py': 'canonical proof and exact-sequence validation',
    'src/stratbox/core/storage/filestore/types.py': 'error-code namespace collision, not an event consumer',
    'src/stratbox/actions/catalog/diagnostics.py': 'error-code namespace collision, not an event consumer',
    'src/stratbox/shared/errors/definitions/effect.py': 'error-code namespace collision, not an event consumer',
    'examples/rosstat_originals_offline.py': 'ordinary SDK notification selector for committed groups',
}

GENERIC_READ_PATHS = {
    'src/stratbox/sdk/state.py': 'explicit byte-budgeted detail/acceptance reads and bounded state advance',
    'src/stratbox/core/runtime/profiles/local.py': 'retained consumer handshake at the actual durable source cut',
    'src/stratbox/core/notifications/recovery.py': 'bounded retained suffix and certified consumer progress',
    'src/stratbox/core/execution/context.py': 'declared journal-member verification capability',
    'src/stratbox/core/notifications/dispatch.py': 'notification intent acknowledgement, not a journal cursor',
    'src/stratbox/core/observability/journal/recovery.py': 'bounded overlap equality between journal owners',
    'src/stratbox/core/observability/journal/stream.py': 'certified pages, histories and cursor envelopes',
}

READ_METHODS = frozenset({'read_page', 'acceptance_records', 'acceptance_page',
    'resolve_fact', 'journal_members', 'acknowledge', 'register_consumer'})
RETIRED_SYMBOLS = frozenset({'FileJournal', 'RetainedOutput', 'SourceStateSnapshot',
    'has_validation_certificate', 'has_acquisition_evidence', 'has_source_use'})
HISTORICAL_SCRIPTS = {
    'scripts/qualification_fixtures/wave_ii/create_baseline.py': 'Preserved 0.29-to-0.30 historical fixture generator; its version-specific README fixes the intended package.',
    'scripts/qualification_fixtures/wave_ii/verify_current.py': 'Preserved 0.30 historical verifier; not a target-runtime reader or current release gate.',
    'scripts/benchmark_state_evidence.py': 'Explicit baseline subprocess adapter only; the target branch imports SQLiteJournal. This allows identical fixture comparison without a production compatibility path.',
}


def nodes_with_scope(tree):
    def walk(node, scope=(), function=None):
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            scope = (*scope, node.name)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            function = node
        yield node, '.'.join(scope), function
        for child in ast.iter_child_nodes(node):
            yield from walk(child, scope, function)
    return walk(tree)


def event_strings(node):
    return sorted({item.value for item in ast.walk(node) if isinstance(item, ast.Constant)
        and isinstance(item.value, str) and item.value in EVENTS})


def call_kind(call):
    name = ast.unparse(call.func)
    if name in {'self._fact', 'coordinator._fact', 'self.record', 'self.facts.append'}:
        return call.args[1] if len(call.args) > 1 else None
    if name == 'scope.record':
        return call.args[0] if call.args else None
    if name in {'self.journal.append', 'self.journal.commit_acceptance',
                'self.facts.commit_acceptance', 'self._new_fact'}:
        return next((item.value for item in call.keywords if item.arg == 'kind'), None)
    return False


def collect(repository):
    files = sorted({*repository.joinpath('src').rglob('*.py'),
        *repository.joinpath('examples').rglob('*.py'), *repository.joinpath('scripts').rglob('*.py')})
    emitters, occurrences, consumers, retired, digests = [], [], [], [], {}
    for path in files:
        relative = path.relative_to(repository).as_posix()
        raw = path.read_bytes()
        digests[relative] = hashlib.sha256(raw).hexdigest()
        tree = ast.parse(raw)
        for node, scope, function in nodes_with_scope(tree):
            location = {'path': relative, 'scope': scope, 'line': getattr(node, 'lineno', None)}
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in EVENTS and not relative.startswith('scripts/'):
                occurrences.append({**location, 'kind': node.value, 'role': ROLE_PATHS.get(relative)})
            symbol = (node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute)
                else node.name if isinstance(node, ast.alias) else None)
            if symbol in RETIRED_SYMBOLS:
                retired.append({**location, 'symbol': symbol, 'disposition': HISTORICAL_SCRIPTS.get(relative)})
            if not isinstance(node, ast.Call) or not relative.startswith(('src/', 'examples/')):
                continue
            if isinstance(node.func, ast.Attribute) and node.func.attr in READ_METHODS:
                consumers.append({**location, 'call': ast.unparse(node),
                    'role': ROLE_PATHS.get(relative, GENERIC_READ_PATHS.get(relative))})
            kind = call_kind(node)
            if kind is False:
                continue
            kinds = event_strings(kind) if kind is not None else []
            if isinstance(kind, ast.Name) and function is not None and not kinds:
                for item in ast.walk(function):
                    if isinstance(item, ast.Assign) and any(isinstance(target, ast.Name) and target.id == kind.id for target in item.targets):
                        kinds.extend(event_strings(item.value))
            emitters.append({**location, 'call': ast.unparse(node),
                'kinds': sorted(set(kinds)), 'generic_dispatch': not kinds,
                'fields': [item.arg or '**mapping' for item in node.keywords]})
    return {'files': digests, 'emitters': emitters, 'event_occurrences': occurrences,
        'read_and_ack_calls': consumers, 'retired_symbols': retired}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    baseline = collect(args.baseline.resolve())
    target = collect(REPOSITORY)
    violations = []
    for row in target['event_occurrences'] + target['read_and_ack_calls']:
        if not row['role']:
            violations.append({'reason': 'unreviewed_event_or_consumer_location', **row})
    for row in target['retired_symbols']:
        if not row['disposition']:
            violations.append({'reason': 'retired_target_consumer', **row})
    legacy = [row for row in target['event_occurrences'] if row['kind'] == 'output.accepted']
    if len(legacy) != 2 or {row['path'] for row in legacy} != {
            'src/stratbox/core/observability/journal/sqlite.py',
            'src/stratbox/core/observability/projections/source_state.py'}:
        violations.append({'reason': 'unexpected_legacy_event_path', 'observed': legacy})
    growing_tree = ast.parse((REPOSITORY / 'src/stratbox/core/observability/journal/sqlite.py').read_text())
    growing = next(ast.literal_eval(node.value.args[0]) for node in growing_tree.body
        if isinstance(node, ast.Assign) and any(isinstance(item, ast.Name) and item.id == '_GROWING' for item in node.targets))
    current = collect(REPOSITORY)
    if target['files'] != current['files']:
        violations.append({'reason': 'reviewed_files_changed_during_capture'})
    report = {'schema': 'stratbox.wave-iii-event-contract-review/1',
        'captured_at': datetime.now(timezone.utc).isoformat(), 'baseline_commit': BASELINE_COMMIT,
        'status': 'passed_static_review' if not violations else 'failed',
        'scope': 'Exact Python call sites and literal selectors in source/examples; historical benchmark adapters classified separately. This does not assert runtime execution.',
        'boundaries': {
            'canonical_commit': 'One SQLite transaction contains accepted rows, exact authority, direct dependency edges, canonical roots and the compact fact.',
            'observer': 'FactPublisher offers only after append/commit returns; callback failure cannot revoke commitment.',
            'growing_fields': sorted(growing),
            'generic_compaction': 'Inline selector values are at most 512 encoded bytes each and 2048 aggregate bytes; growing fields always move to fact.details. Every full event still passes its finite max_record_bytes envelope.',
            'service_exception': 'Reserved lifecycle events use a separately validated bounded scalar/reference shape and avoid allocating a new CAS object to settle.',
            'group_shape': 'member_count/accepted_count/commit_id/manifest_ref/context_ref/epoch; each accepted identity and proof lives once in immutable records.',
            'arbitrary_neutral_kind': 'The low-level journal permits neutral event names through the same safe bounded compaction. Reserved acceptance/report/retirement and legacy acceptance names reject generic append.',
            'schema_cutover': 'Storage owner epoch 2, producer authority epoch 2 and recovery v3. Earlier incompatible owners reject before mutation; explicit guards are not legacy readers.',
        },
        'event_dispositions': [{'kind': kind, 'family': family, 'decision': decision}
            for kind, (family, decision) in EVENTS.items()],
        'counts': {'baseline_emitters': len(baseline['emitters']), 'target_emitters': len(target['emitters']),
            'target_literal_occurrences': len(target['event_occurrences']),
            'target_read_ack_calls': len(target['read_and_ack_calls']),
            'historical_symbol_occurrences': len(target['retired_symbols']),
            'retired_target_consumers': sum(not row['disposition'] for row in target['retired_symbols']),
            'violations': len(violations)},
        'baseline': baseline, 'target': target, 'violations': violations,
        'required_executed_evidence': ['Q13–Q28 atomicity/event/observer vectors',
            'Q29–Q45 normalized replay/read vectors', 'Q53/Q56 consumer and capacity handshake',
            'Q76 huge-proof bounded SDK/notification consumers', 'Actual maximum aggregate workloads',
            'Full frozen-tree regression and release/import checks']}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'counts': report['counts'], 'output': str(args.output)}, indent=2))
    raise SystemExit(bool(violations))


if __name__ == '__main__':
    main()
