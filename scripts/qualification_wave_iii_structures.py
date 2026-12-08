"""Exercise the actual finite structural routes with 10,000 members or passes.

Dispatch selects one member from 10,000 declared alternatives. Repeat executes
10,000 successive passes; Map executes 10,000 members; Collect binds 10,000
literals. These are their distinct public semantics, not substituted events.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import platform
import resource
import sys
from time import perf_counter


def echo(inputs, settings, context):
    value = inputs['value']
    if type(value) is int and value % 1000 == 0:
        print(json.dumps({'progress_member': value}), flush=True)
    return {'value': value}


def increment(inputs, settings, context):
    value = inputs['value'] + 1
    if value % 1000 == 0:
        print(json.dumps({'progress_pass': value}), flush=True)
    return {'value': value}


def qualify(family, members, *, lifecycle=False):
    repository = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repository/'src'))
    sys.modules['wave_iii_structures'] = sys.modules[__name__]
    from stratbox import __version__
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import (CommandDefinition, MethodRef, PortContract, ReuseContract,
        OperationDefinition, GraphBody, InputRef, OutputRef, Call, MapCall, CollectCall,
        RepeatUntil, SemanticPredicate, DispatchCall)
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.evidence.fact_stream import _record_bytes
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.sdk import StrategyBox

    kind = str if family == 'dispatch' else int
    port = PortContract('fixture.'+kind.__name__, kind)
    command = CommandDefinition('command.fixture.'+family,
        inputs={'value': port}, outputs={'value': port},
        method=MethodRef('wave_iii_structures:'+('increment' if family == 'repeat' else 'echo')),
        reuse=ReuseContract(shareable=False, completed=False))
    if family == 'map':
        step = MapCall('members', command.id, tuple(range(members)), item_input='value',
            output_port='value', window=4, max_items=members)
        expected, output = tuple(range(members)), 'items'
    elif family == 'repeat':
        body = GraphBody((Call('step', command.id, {'value': InputRef('state')}),),
            {'state': OutputRef('step', 'value')})
        step = RepeatUntil('members', body, 0, stop=SemanticPredicate(operator='minimum', expected=members),
            max_passes=members)
        expected, output = members, 'state'
    elif family == 'dispatch':
        alternatives = {'file': command.id, **{'alternative.'+str(index): command.id for index in range(1, members)}}
        step = DispatchCall('members', 'fixture.dat', alternatives, input_name='value', output_port='value',
            selector_kind='acquisition_kind')
        expected, output = 'fixture.dat', 'value'
    else:
        step = CollectCall('members', tuple(range(members)), min_items=members)
        expected, output = tuple(range(members)), 'items'
    operation = OperationDefinition('operation.fixture.'+family,
        outputs={'value': PortContract('fixture.result', type(expected))},
        body=GraphBody((step,), {'value': OutputRef('members', output)}))
    snapshot = catalog_snapshot(actions=ActionCatalog({command.id:command, operation.id:operation}),
        domains=DomainCatalog({}))
    settings = ExecutionSettings(max_retained_bytes=512*1024**2, max_accepted_values=30000,
        event_capacity=250000, max_plan_nodes=100000, max_admitted_nodes=200000,
        max_plan_bytes=256*1024**2, max_admitted_plan_bytes=512*1024**2,
        run_limits={'seconds':3600})
    store = StateEvidenceStore.memory(capacity=250000, max_bytes=256*1024**2,
        max_objects_bytes=512*1024**2, max_objects=200000, max_accepted_uses=30000)
    started = perf_counter()
    with store, StrategyBox(snapshot=snapshot, store=store, settings=settings,
            build_identity='wave-iii-structures') as box:
        with box.invoke(operation.id) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.outputs['value'] == expected
            counts, largest, after, aggregates = Counter(), 0, 0, []
            previous_state, direct_bindings_checked = None, 0
            lifecycle_records, lifecycle_basis_uses = 0, 0
            while True:
                page = store.journal.read_page(after=after, limit=1000)
                for fact in page.facts:
                    size = len(_record_bytes(fact))
                    counts[fact.kind] += 1
                    largest = max(largest, size)
                    if lifecycle and fact.kind == 'acceptance.committed':
                        from stratbox.shared.data.processing.basis import BasisManifest
                        for accepted_record in store.evidence.acceptance_records(fact):
                            if accepted_record.get('forwarded'):
                                continue
                            manifest = BasisManifest(accepted_record.get('basis_uses', ()), accepted_record.get('basis_build_identity'))
                            assert isinstance(manifest, BasisManifest)
                            assert accepted_record.get('basis_complete') is True
                            assert accepted_record.get('basis_cut') is not None
                            assert any(use.subject_key.kind == 'method' for use in manifest.uses)
                            lifecycle_records += 1
                            lifecycle_basis_uses += len(manifest.uses)
                    if (family == 'repeat' and fact.kind == 'acceptance.committed'
                            and fact.data['accepted_count']):
                        record, = store.evidence.acceptance_records(fact)
                        expected_dependencies = () if previous_state is None else (previous_state,)
                        assert record['dependency_uses'] == expected_dependencies
                        assert tuple(binding['accepted_use_ref'] for binding in record['input_bindings']) == expected_dependencies
                        assert all(binding['input_name'] == 'value' for binding in record['input_bindings'])
                        assert all(binding['value_identity'] == previous_state.value_identity
                            for binding in record['input_bindings'])
                        dependencies_page = store.evidence.dependencies(record['accepted_use_ref'], limit=2,
                            scan_limit=2, max_bytes=8192)
                        assert not dependencies_page.cursor
                        assert tuple(edge.dependency for edge in dependencies_page.edges) == expected_dependencies
                        previous_state = record['accepted_use_ref']
                        direct_bindings_checked += 1
                    if fact.kind in {'map.completed', 'collection.completed'}:
                        statuses = store.evidence.resolve_fact(fact).data['statuses']
                        assert len(statuses) == members and set(statuses.values()) == {'succeeded'}
                        aggregates.append({'kind':fact.kind, 'members':len(statuses), 'record_bytes':size})
                after = page.scanned_through
                if not page.has_more:
                    break
            assert largest <= 4096, (largest, counts)
            if family == 'repeat':
                assert counts['iteration.assessed'] == members
                assert direct_bindings_checked == members
                assert result.accepted_use('value') == previous_state
            canonical = store.usage()
            assert canonical['edges'] == (members - 1 if family == 'repeat' else 0)
            accepted = canonical['accepted_uses']
            assert accepted == (members if family in {'map','repeat'} else 1 if family == 'dispatch' else 0)
            lifecycle_evidence = None
            if lifecycle:
                from stratbox.shared.data.expectations import ExpectationSet, MemberKey, evaluate_coverage
                scope = 'fixture.structures.' + family
                required = tuple(MemberKey('scope_output', scope, (('ordinal', str(index)),))
                    for index in range(members))
                expectation = ExpectationSet(scope, fingerprint((family, members)), required, closed=True)
                # The verified public result above establishes these exact members;
                # Dispatch checks its finite declaration and one selected outcome.
                phase = 'observed' if family == 'dispatch' else 'accepted'
                coverage = evaluate_coverage(expectation, required, phase=phase, observation_closed=True)
                assert coverage.status == 'complete'
                assert lifecycle_records == accepted
                lifecycle_evidence = {'accepted_records_checked': lifecycle_records,
                    'actual_basis_uses': lifecycle_basis_uses, 'coverage_members': members,
                    'coverage_identity': coverage.identity, 'coverage_status': coverage.status, 'coverage_phase': phase,
                    'scope': scope, 'qualification_authority': False,
                    'dispatch_scope': 'declared alternatives; exactly one executed' if family == 'dispatch' else None}
            outcome = dict(status='passed', family=family, members=members, seconds=perf_counter()-started,
                output_identity=fingerprint(result.outputs['value']), expected_identity=fingerprint(expected),
                event_kinds=dict(counts), largest_journal_record_bytes=largest, aggregates=aggregates,
                direct_bindings_checked=direct_bindings_checked,
                canonical=canonical, peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            if lifecycle_evidence is not None:
                outcome['lifecycle'] = lifecycle_evidence
    return {'schema':'stratbox.wave-iii-structures/1', 'version':__version__, 'python':platform.python_version(),
        'implementation_identity':implementation_identity(), 'case':outcome,
        'settings':{'journal_record_limit':16384, 'max_value_bytes':512*1024**2,
            'max_retained_bytes':settings.max_retained_bytes, 'max_plan_nodes':settings.max_plan_nodes,
            'max_plan_bytes':settings.max_plan_bytes, 'deadline_seconds':3600},
        'scope':'Actual offline local execution; no external workflow or publisher call.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--family', choices=('map','repeat','dispatch','collect'), required=True)
    parser.add_argument('--members', type=int, default=10000)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.members <= 10000:
        parser.error('members must be within 1..10000')
    print(json.dumps({'family':args.family,'members':args.members,'phase':'starting'}), flush=True)
    report = qualify(args.family, args.members)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    print(json.dumps({'family':args.family,'status':'passed','seconds':report['case']['seconds']}), flush=True)


if __name__ == '__main__':
    main()
