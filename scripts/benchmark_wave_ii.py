"""Measure the real Functional Core with fixed offline workloads.

Use one interpreter and this same script against both checkouts. Timing samples
do not run tracemalloc; the additional allocation sample is reported separately.
Every case closes results, sessions, file readers and temporary profiles. This
script makes no remote calls and records qualification limits explicitly.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import nullcontext
from dataclasses import asdict, fields, replace
from datetime import datetime, timezone
from hashlib import sha256
import importlib
import json
from pathlib import Path
import platform
import resource
import statistics
import struct
import sys
import tempfile
from threading import Event
from time import perf_counter, sleep

if __package__:
    from .benchmark_wave_i_closure import measured, source_state
else:
    from benchmark_wave_i_closure import measured, source_state

BUILD = 'functional-core-performance'
CALLS = Counter()
RELEASE = None
ENTERED = None
PROGRESS_EVERY = 0
PROGRESS_STARTED = 0.
MAP_JOURNAL_MAX_RECORD_BYTES = 4 * 1024**2


def echo(inputs, settings, context):
    CALLS['echo'] += 1
    if PROGRESS_EVERY and CALLS['echo'] % PROGRESS_EVERY == 0:
        print(json.dumps({'phase': 'physical_progress', 'physical_calls': CALLS['echo'],
            'run_elapsed_seconds': perf_counter() - PROGRESS_STARTED}), flush=True)
    return {'value': inputs['value']}


def read_material(inputs, settings, context):
    with context.open_material(inputs['material']) as source:
        total = 0
        while chunk := source.read(64 * 1024):
            context.checkpoint()
            total += len(chunk)
    return {'value': total}


def diagnostics(inputs, settings, context):
    from stratbox.shared.errors import StratboxValueError
    for index in range(inputs['count']):
        context.diagnostic(StratboxValueError('http.forbidden', context={'status_code': 403}))
    return {'value': inputs['count']}


def held(inputs, settings, context):
    ENTERED.set()
    while not RELEASE.wait(.001):
        context.checkpoint()
    return {'value': inputs['value']}


def held_json_decode(inputs, settings, context):
    from stratbox.core.commands.decoding import json_decode
    CALLS['decode'] += 1
    ENTERED.set()
    assert RELEASE.wait(30), 'Decode consumers did not finish admission'
    return json_decode(inputs, settings, context)


def reserved_effect(inputs, settings, context):
    def perform():
        if inputs['hold']:
            ENTERED.set()
            while not RELEASE.wait(.001):
                context.checkpoint()
        context.checkpoint()
        CALLS['effect_mutation'] += 1
        return {'status': 'confirmed', 'value': inputs['value']}
    receipt = context.effect('benchmark.write', inputs['effect_id'], perform,
        resource=inputs['effect_id'], intent={'value': inputs['value']})
    return {'value': receipt.status}


def _settings_class():
    # This is an explicitly cross-revision qualification tool, not an API alias.
    try:
        return importlib.import_module('stratbox.core.execution.contracts').ExecutionSettings
    except ModuleNotFoundError:
        return importlib.import_module('stratbox.core.execution.service').ExecutionSettings


def _tail(journal):
    return journal.checkpoint().tail


def _facts(journal):
    cursor = 0
    while True:
        page = journal.read_page(after=cursor, limit=1000, scan_limit=10000)
        yield from page.facts
        if not page.has_more:
            return
        cursor = page.scanned_through


def _journal_summary(journal, *, store=None):
    if store is not None:
        from stratbox.core.storage.evidence.fact_stream import _record_bytes
        kinds, largest = Counter(), 0
        for fact in _facts(journal):
            kinds[fact.kind] += 1
            largest = max(largest, len(_record_bytes(fact)))
        limits = store.recovery_metadata()['limits']
        return {'records': sum(kinds.values()), 'kinds': dict(sorted(kinds.items())),
            'retained_bytes': store.usage()['bytes'], 'largest_record_bytes': largest,
            'journal_limits': {'records': limits['capacity'], 'bytes': limits['max_bytes'],
                'record_bytes': limits['max_record_bytes']}}
    kinds = Counter(fact.kind for fact in _facts(journal))
    return {'records': sum(kinds.values()), 'kinds': dict(sorted(kinds.items())),
        'retained_bytes': getattr(journal, '_bytes', None),
        'largest_record_bytes': max(getattr(journal, '_sizes', {}).values(), default=0),
        'journal_limits': {'records': journal.capacity, 'bytes': journal.max_bytes,
            'record_bytes': journal.max_record_bytes}}


def _dbf(records=1000):
    fields = struct.pack('<11sc4xBB14x', b'CODE', b'C', 8, 0) + struct.pack('<11sc4xBB14x', b'VALUE', b'N', 16, 3)
    header = struct.pack('<BBBBIHH20x', 3, 126, 11, 30, records, 97, 25)
    rows = b''.join((b'*' if index % 17 == 0 else b' ') + f'{index:08d}'.encode() + f'{index}.125'.rjust(16).encode()
        for index in range(records))
    return header + fields + b'\r' + rows + b'\x1a'


def benchmark(repository, samples, selected, excluded=(), heavy_samples=1):
    import stratbox
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract, OperationDefinition, GraphBody, Call, InputRef, OutputRef, MapCall
    from stratbox.core.storage.filestore import LocalFileStore
    from stratbox.sdk import StrategyBox, LocalProfile
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.materials.carriers import Material
    from stratbox.shared.errors import ErrorRef

    if not Path(stratbox.__file__).resolve().is_relative_to(repository / 'src'):
        raise RuntimeError('Imported package is not from the selected checkout')
    split_store = (repository / 'src/stratbox/core/storage/evidence/store.py').is_file()
    if split_store:
        from stratbox.core.storage.evidence.store import StateEvidenceStore
        memory_owner = StateEvidenceStore.memory
    else:
        memory_owner = importlib.import_module('stratbox.core.observability.journal.stream').MemoryJournal

    def compose(owner):
        if split_store:
            return owner, owner.journal, {'store': owner}
        return nullcontext(owner), owner, {'journal': owner}

    def summarize(journal, owner):
        return _journal_summary(journal, store=owner if split_store else None)

    def summarize_session(session):
        return summarize(session.journal, session.store if split_store else None)

    Settings = _settings_class()
    before = source_state(repository, implementation_identity)
    number = PortContract('integer', int)
    plain = CommandDefinition('command.benchmark.echo', inputs={'value': number}, outputs={'value': number},
        method=MethodRef('wave_ii_benchmark_fixture:echo'), reuse=ReuseContract(shareable=False, completed=False))
    reader = CommandDefinition('command.benchmark.read', inputs={'material': PortContract('material')}, outputs={'value': number},
        method=MethodRef('wave_ii_benchmark_fixture:read_material'), reuse=ReuseContract(shareable=False, completed=False),
        required_providers=frozenset({'filestore'}))
    noisy = CommandDefinition('command.benchmark.diagnostics', inputs={'count': number}, outputs={'value': number},
        method=MethodRef('wave_ii_benchmark_fixture:diagnostics'), direct_errors=(ErrorRef('http.forbidden'),),
        reuse=ReuseContract(shareable=False, completed=False))
    blocker = CommandDefinition('command.benchmark.held', inputs={'value': number}, outputs={'value': number},
        method=MethodRef('wave_ii_benchmark_fixture:held'), reuse=ReuseContract(shareable=False, completed=False))
    reserving = CommandDefinition('command.benchmark.reserved_effect',
        inputs={'value': number, 'effect_id': PortContract('text', str), 'hold': PortContract('flag', bool)},
        outputs={'value': PortContract('text', str)}, effects=frozenset({'benchmark.write'}),
        method=MethodRef('wave_ii_benchmark_fixture:reserved_effect'),
        reuse=ReuseContract(shareable=False, completed=False))
    chain = OperationDefinition('operation.benchmark.chain', inputs={'value': number}, outputs={'value': number},
        body=GraphBody((Call('one', plain.id, {'value': InputRef('value')}), Call('two', plain.id,
            {'value': OutputRef('one', 'value')})), {'value': OutputRef('two', 'value')}))
    maps = {count: OperationDefinition('operation.benchmark.map' + str(count), outputs={'items': PortContract('items', tuple)},
        body=GraphBody((MapCall('map', plain.id, tuple(range(count)), item_input='value', output_port='value',
            window=4, max_items=count),), {'items': OutputRef('map', 'items')})) for count in (1, 1000, 10000)}
    definitions = (plain, reader, noisy, blocker, chain, *maps.values())
    snapshot = catalog_snapshot(actions=ActionCatalog({item.id: item for item in definitions}), domains=DomainCatalog({}))
    standard = catalog_snapshot()
    # Admission accumulates a three-node PreparedPlan/scope/task slice for
    # each concrete instance, plus six enclosing/template nodes: 30,006.
    # The baseline budget probe bounds retained plan bytes below 113 MB.
    settings = Settings(max_accepted_values=25000, event_capacity=150000,
        max_plan_nodes=40000, max_plan_bytes=256 * 1024**2,
        max_admitted_plan_bytes=512 * 1024**2)
    cases = {}
    last_execution = None

    def measure(name, operation, **kwargs):
        nonlocal last_execution
        global PROGRESS_EVERY
        if name in excluded or selected and name not in selected:
            return
        last_execution = None
        PROGRESS_EVERY = 1000 if name == 'PERF02_map_10000' else 0
        print(json.dumps({'case': name, 'phase': 'starting'}), flush=True)
        if name == 'PERF02_map_10000':
            # At 10,000 items the source baseline's growing accepted-state
            # traversal is a heavy workload. Keep real execution/RSS evidence
            # without making tracemalloc itself the dominant workload.
            times = []
            started = perf_counter()
            try:
                for _ in range(heavy_samples):
                    started = perf_counter()
                    observation = operation()
                    times.append(perf_counter() - started)
                cases[name] = {'status': 'measured', 'sample_count': heavy_samples,
                    'samples_seconds': times, 'median_seconds': statistics.median(times),
                    'minimum_seconds': min(times), 'maximum_seconds': max(times),
                    'process_peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                    'observation': observation,
                    'measurement_limit': 'Heavy 10,000-item actual execution; no warmup or tracemalloc repetition. Separate 1,000-item allocation sample qualifies the same bounded window.'}
            except Exception as error:
                cases[name] = {'status': 'failed', 'exception_type': type(error).__name__,
                    'code': getattr(error, 'code', None), 'detail': str(error)[:512],
                    'context': dict(getattr(error, 'context', {}) or {}),
                    'elapsed_until_failure_seconds': perf_counter() - started,
                    'completed_samples_seconds': times}
        else:
            cases[name] = measured(operation, samples, summarize=lambda value: value, **kwargs)
        if cases[name]['status'] == 'failed' and last_execution is not None:
            cases[name]['observation'] = last_execution
        PROGRESS_EVERY = 0
        print(json.dumps({'case': name, 'status': cases[name]['status'],
            'median_seconds': cases[name].get('median_seconds')}), flush=True)

    def execute(identifier, inputs, expected, *, fresh_catalog=False):
        nonlocal last_execution
        global PROGRESS_STARTED
        selected_snapshot = catalog_snapshot(actions=ActionCatalog({item.id: item for item in definitions}), domains=DomainCatalog({})) if fresh_catalog else snapshot
        owner = memory_owner(capacity=150000, max_bytes=512 * 1024**2,
            max_record_bytes=MAP_JOURNAL_MAX_RECORD_BYTES)
        lifecycle, journal, composition = compose(owner)
        CALLS.clear()
        result = None
        phase = 'prepare'
        with lifecycle, StrategyBox(snapshot=selected_snapshot, settings=settings, build_identity=BUILD, **composition) as box:
            try:
                prepared_at = perf_counter()
                plan = box.prepare(identifier, inputs=inputs)
                prepare_seconds = perf_counter() - prepared_at
                started = PROGRESS_STARTED = perf_counter()
                phase = 'run_and_acceptance'
                with box.run(plan, timeout=5400 if identifier.endswith('map10000') else 120) as result:
                    result.require()
                    value = result.output('items' if identifier in {item.id for item in maps.values()} else 'value')
                    if value != expected:
                        raise AssertionError('Executed result differs from the fixed fixture')
                    execution_seconds = perf_counter() - started
                    statistics = box.session.value_statistics()
                phase = 'released_result'
                released = box.session.value_statistics()
                expected_calls = len(expected) if identifier in {item.id for item in maps.values()} else 2 if identifier == chain.id else 1
                assert CALLS['echo'] == expected_calls, ('physical_calls', CALLS['echo'], expected_calls)
                assert all(released[key] == 0 for key in ('owners', 'live_values', 'resident_bytes', 'working_bytes'))
                return {'items': len(expected) if isinstance(expected, tuple) else 1, 'physical_calls': CALLS['echo'],
                    'prepare_seconds_observed': prepare_seconds, 'run_seconds_observed': execution_seconds,
                    'value_statistics_held': statistics, 'value_statistics_released': released, **summarize(journal, owner)}
            except Exception:
                last_execution = {'phase': phase, 'requested_items': len(expected) if isinstance(expected, tuple) else 1,
                    'physical_calls': CALLS['echo'],
                    'outcome': getattr(result, 'outcome', None),
                    'diagnostics': [{'code': item.code, 'context': dict(item.context),
                        'diagnostic_id': item.diagnostic_id, 'cause_refs': list(item.cause_refs)}
                        for item in getattr(result, 'diagnostics', ())]}
                try:
                    last_execution['value_statistics_after_failure'] = box.session.value_statistics()
                    last_execution.update(summarize(journal, owner))
                except Exception as observation_error:
                    last_execution['observation_error'] = type(observation_error).__name__
                raise

    measure('PERF01_direct_selected_catalog', lambda: execute(plain.id, {'value': 7}, 7))
    measure('PERF01_direct_fresh_catalog', lambda: execute(plain.id, {'value': 7}, 7, fresh_catalog=True))
    measure('PERF01_chain', lambda: execute(chain.id, {'value': 7}, 7))
    for count, definition in maps.items():
        measure('PERF02_map_' + str(count), lambda count=count, definition=definition: execute(definition.id, {}, tuple(range(count))))

    def carriers(kind):
        data = b'x' * (4 * 1024**2)
        class CountedStore(LocalFileStore):
            opened = 0
            def open_read(self, path):
                self.opened += 1
                return super().open_read(path)
        with tempfile.TemporaryDirectory(prefix='stratbox-perf-material-') as directory:
            store = CountedStore(directory)
            with StrategyBox(snapshot=standard, providers={'filestore': store}, build_identity=BUILD) as box:
                overlay = box.overlay(reader)
                material = Material(data)
                retained = None
                if kind == 'staged':
                    with box.session.staging.builder('benchmark') as builder:
                        builder.write(data)
                        material = builder.seal()
                elif kind == 'retained':
                    retained = box.invoke('command.artifact.commit', inputs={'material': material, 'destination': 'objects'})
                    retained.require()
                    material = retained.output('reference')
                before_reads = store.opened
                before_values = box.session.value_statistics()
                try:
                    with box.invoke(reader.id, inputs={'material': material}, snapshot=overlay) as result:
                        result.require()
                        assert result.output() == len(data)
                    state = box.session.staging.status()
                    after_values = box.session.value_statistics()
                    assert state['readers'] == 0
                    return {'bytes': len(data), 'provider_opens': store.opened - before_reads,
                        'readers_after': state['readers'], 'sha256': sha256(data).hexdigest(),
                        'owned_identity_passes': after_values['exact_identity_passes'] - before_values['exact_identity_passes'],
                        'owned_seal_operations': after_values['sealed_values'] - before_values['sealed_values'],
                        'values_after_reader_result_close': after_values}
                finally:
                    if retained is not None:
                        retained.close()
                    box.session.staging.release('benchmark')
    for carrier in ('ram', 'staged', 'retained'):
        measure('PERF03_material_' + carrier, lambda carrier=carrier: carriers(carrier))

    def shared_acquisition():
        from stratbox.shared.data.materials.acquisition import RequestSpec
        release = Event()
        class Provider:
            calls = 0
            def fetch(self, request):
                self.calls += 1
                assert release.wait(30), 'Fixture callers did not finish admission'
                return Material(b'{"value":123.125}')
        provider = Provider()
        request = RequestSpec('https://publisher.example/offline-fixture', observation_id='shared-observation')
        with StrategyBox(snapshot=standard, providers={'http': provider}, build_identity=BUILD) as box:
            plan = box.prepare('command.material.fetch', inputs={'request': request})
            try:
                handles = [box.submit(plan) for _ in range(4)]
                # Fetch shares only live work: completed reuse is disabled.
                # Submission admission alone does not establish that every
                # consumer has joined the held physical generation.
                deadline = perf_counter() + 10
                while sum(fact.kind == 'work.joined' for fact in _facts(box.session.journal)) < 3:
                    if perf_counter() >= deadline:
                        raise AssertionError('Expected three logical acquisition consumers to join one producer')
                    sleep(.001)
            finally:
                release.set()
            results = [handle.result(timeout=30) for handle in handles]
            try:
                for result in results:
                    result.require()
                    assert result.output('material').data == b'{"value":123.125}'
                assert provider.calls == 1, ('physical_acquisitions', provider.calls)
                summary = summarize_session(box.session)
                journal = box.session.journal
                evidence = box.session.evidence if split_store else journal
                material_acceptances = 0
                for fact in _facts(journal):
                    if fact.kind == 'acceptance.committed':
                        material_acceptances += sum(row['output_name'] == 'material'
                            for row in evidence.acceptance_records(fact))
                    elif fact.kind == 'output.accepted' and fact.output_name == 'material':
                        material_acceptances += 1
                assert material_acceptances == 4, ('material_acceptances', material_acceptances)
                return {'provider_calls': provider.calls, 'logical_results': len(results),
                    'value_statistics': box.session.value_statistics(), **summary}
            finally:
                for result in results:
                    result.close()
    measure('PERF04_shared_acquisition', shared_acquisition)

    def shared_decode():
        global RELEASE, ENTERED
        RELEASE, ENTERED = Event(), Event()
        CALLS.clear()
        decoder = standard.actions.definitions['command.json.decode']
        action = replace(decoder, method=replace(decoder.method, locator='wave_ii_benchmark_fixture:held_json_decode'))
        selected_snapshot = catalog_snapshot(actions=ActionCatalog({action.id: action}),
            domains=DomainCatalog({}), errors=standard.errors)
        with StrategyBox(snapshot=selected_snapshot, build_identity=BUILD) as box:
            handles = [box.submit(action.id, inputs={'material': Material(b'{"value":123.125}',
                source_id='benchmark.decode.' + str(index))}) for index in range(4)]
            assert ENTERED.wait(10)
            # Admission completion does not mean the coordinator has joined
            # every demand. Release the physical fixture only after its three
            # logical peers have actually joined that generation.
            deadline = perf_counter() + 10
            while sum(fact.kind == 'work.joined' for fact in _facts(box.session.journal)) < 3:
                if perf_counter() >= deadline:
                    RELEASE.set()
                    raise AssertionError('Expected three logical decode consumers to join one producer')
                sleep(.001)
            RELEASE.set()
            results = [handle.result(timeout=30) for handle in handles]
            try:
                for index, result in enumerate(results):
                    result.require()
                    assert result.output('physical').material.source_id == 'benchmark.decode.' + str(index)
                assert CALLS['decode'] == 1, CALLS
                return {'physical_calls': CALLS['decode'], 'logical_results': len(results),
                    'logical_sources': [result.output('physical').material.source_id for result in results],
                    'value_statistics': box.session.value_statistics(),
                    **summarize_session(box.session)}
            finally:
                for result in results:
                    result.close()
                RELEASE.set()
    measure('PERF04_shared_decode', shared_decode)

    def large_acceptance():
        from stratbox.shared.data.datasets.models import SourceDataset
        from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
        dataset = SourceDataset('benchmark.observations', tuple({'key': str(i), 'value': i} for i in range(15000)),
            source_uses=tuple(SourceUse(SourceCoordinate('benchmark.source.' + str(i)), 'interpreted_source', 'domain_validated') for i in range(50)))
        # Compare the same default limits and retain any bounded refusal.
        owner = memory_owner()
        lifecycle, journal, composition = compose(owner)
        from stratbox.actions.model import CommandDefinition
        command = replace(plain, id='command.benchmark.large', inputs={'value': PortContract('dataset')}, outputs={'value': PortContract('dataset')})
        selected_snapshot = catalog_snapshot(actions=ActionCatalog({command.id: command}), domains=DomainCatalog({}))
        with lifecycle, StrategyBox(snapshot=selected_snapshot, build_identity=BUILD, **composition) as box:
            with box.invoke(command.id, inputs={'value': dataset}) as result:
                summary = summarize(journal, owner)
                limits = summary['journal_limits']
                return {'outcome': result.outcome, 'diagnostic_codes': sorted(result.diagnostic_codes),
                    'max_record_bytes': limits['record_bytes'], 'max_records': limits['records'],
                    'max_bytes': limits['bytes'], 'observations': 15000, 'source_uses': 50, **summary}
    measure('PERF05_large_acceptance', large_acceptance)

    def dbf_export(workers):
        from stratbox.shared.data.dbf import DBFPreservationPolicy
        data = _dbf()
        material = Material(data)
        # Four independently executed conversions, so the serial/parallel
        # comparison cannot become a measurement of completed-work reuse.
        action = replace(standard.actions.definitions['command.dbf.export_csv'],
            id='command.benchmark.dbf_export', reuse=ReuseContract(shareable=False, completed=False))
        selected_snapshot = catalog_snapshot(actions=standard.actions.with_definitions(action),
            domains=standard.domains, errors=standard.errors)
        with StrategyBox(snapshot=selected_snapshot, settings=Settings(max_workers=workers), build_identity=BUILD) as box:
            handles = [box.submit(action.id, inputs={'material': material,
                'policy': DBFPreservationPolicy()}, parameters={'placement': 'buffered'}) for _ in range(4)]
            results = [handle.result(timeout=60) for handle in handles]
            try:
                identities = []
                for result in results:
                    result.require()
                    output = result.output('csv')
                    identities.append(output.identity.sha256)
                assert len(set(identities)) == 1
                return {'input_sha256': sha256(data).hexdigest(), 'input_bytes': len(data),
                    'records': 1000, 'runs': 4, 'output_sha256': identities[0]}
            finally:
                for result in results:
                    result.close()
    measure('PERF06_dbf_serial', lambda: dbf_export(1))
    measure('PERF06_dbf_parallel', lambda: dbf_export(4))

    def cancellation():
        global RELEASE, ENTERED
        RELEASE, ENTERED = Event(), Event()
        with StrategyBox(snapshot=snapshot, settings=Settings(max_workers=2), build_identity=BUILD) as box:
            handle = box.submit(blocker.id, inputs={'value': 1})
            assert ENTERED.wait(10)
            try:
                with box.invoke(plain.id, inputs={'value': 2}) as independent:
                    independent.require()
                    assert independent.output() == 2
                assert handle.cancel()
                with handle.result(timeout=10) as cancelled:
                    assert cancelled.outcome == 'cancelled'
                with box.invoke(plain.id, inputs={'value': 3}) as following:
                    following.require()
                    assert following.output() == 3
                return {'independent': 2, 'cancelled': True, 'following': 3,
                    'value_statistics': box.session.value_statistics()}
            finally:
                RELEASE.set()
    measure('PERF07_concurrency_cancellation', cancellation)

    def reservations_and_cancellation():
        global RELEASE, ENTERED
        RELEASE, ENTERED = Event(), Event()
        CALLS.clear()
        try:
            state_type = importlib.import_module('stratbox.core.effects.state').FileEffectState
        except ModuleNotFoundError:
            state_type = importlib.import_module('stratbox.core.execution.effect_state').FileEffectState
        with tempfile.TemporaryDirectory(prefix='stratbox-perf-reservation-') as directory:
            ledger = state_type(directory, max_receipt_bytes=4096, max_hot_bytes=8192)
            selected_snapshot = catalog_snapshot(actions=ActionCatalog({plain.id: plain, reserving.id: reserving}),
                domains=DomainCatalog({}))
            with StrategyBox(snapshot=selected_snapshot, settings=Settings(max_workers=2),
                    providers={'effect_state': ledger}, build_identity=BUILD) as box:
                handle = box.submit(reserving.id, inputs={'value': 1, 'effect_id': 'pending', 'hold': True})
                assert ENTERED.wait(10)
                try:
                    reserved = dict(ledger.usage())
                    assert reserved['reserved_bytes'] > 0
                    with box.invoke(plain.id, inputs={'value': 2}) as independent:
                        independent.require()
                        assert independent.output() == 2
                    assert handle.cancel()
                    RELEASE.set()
                    with handle.result(timeout=10) as cancelled:
                        assert cancelled.outcome in {'cancelled', 'unknown'}
                        cancelled_outcome = cancelled.outcome
                    assert ledger.get('pending').status == 'unknown'
                    assert CALLS['effect_mutation'] == 0
                    with box.invoke(reserving.id, inputs={'value': 3, 'effect_id': 'following', 'hold': False}) as following:
                        following.require()
                        assert following.output() == 'confirmed'
                    assert CALLS['effect_mutation'] == 1
                    usage = dict(ledger.usage())
                    assert 0 < usage['reserved_bytes'] <= reserved['reserved_bytes']
                    return {'physical_calls': CALLS['effect_mutation'], 'independent': 2,
                        'cancelled_outcome': cancelled_outcome, 'pending_status': ledger.get('pending').status,
                        'following_status': ledger.get('following').status,
                        'reserved_before_cancellation': reserved, 'usage_after_following': usage,
                        'value_statistics': box.session.value_statistics()}
                finally:
                    RELEASE.set()
    measure('PERF07_effect_reservations', reservations_and_cancellation)

    def bounded_diagnostics(count):
        release = Event()
        def observer(fact):
            release.wait(60)
        owner = memory_owner(capacity=30000, max_bytes=256 * 1024**2)
        lifecycle, journal, composition = compose(owner)
        settings = Settings(diagnostic_capacity=64, observer_queue_capacity=8, observer_queue_bytes=65536)
        try:
            with lifecycle, StrategyBox(snapshot=snapshot, settings=settings, observer=observer, build_identity=BUILD, **composition) as box:
                with box.invoke(noisy.id, inputs={'count': count}) as result:
                    result.require()
                    assert result.output() == count
                    retained = len(result.diagnostics)
                    assert retained <= 80
                    health = box.session.observer_status()
                    assert health.queued <= 8 and health.dropped > 0
                    return {'emitted': count, 'retained': retained, 'observer_queued': health.queued,
                        'observer_dropped': health.dropped, 'journal_records': summarize(journal, owner)['records'],
                        'outcome': result.outcome}
        finally:
            release.set()
    for count in (1000, 10000):
        measure('PERF08_diagnostics_' + str(count), lambda count=count: bounded_diagnostics(count))

    def recovery():
        from stratbox.core.recovery import validate_recovery_package, restore_recovery_package
        with tempfile.TemporaryDirectory(prefix='stratbox-perf-recovery-') as directory:
            root = Path(directory)
            with LocalProfile(root / 'live', artifact_root=root / 'artifacts') as profile:
                with profile.box.invoke('command.artifact.commit', inputs={'material': Material(b'recovery fixture'), 'destination': 'objects'}) as result:
                    result.require()
                    receipt_id = result.output('reference').effect_id
                profile.maintain()
                manifest = profile.export_recovery(root / 'package')
                validate_recovery_package(root / 'package')
                sizes = [path.stat().st_size for path in (root / 'package').rglob('*') if path.is_file()]
                providers = {'filestore': profile.providers['filestore'], 'datasets': profile.providers['datasets']}
            restored = restore_recovery_package(root / 'package', root / 'restored', providers=providers)
            try:
                assert restored['providers']['effect_state'].get(receipt_id).status == 'confirmed'
                return {'package_files': len(sizes), 'package_bytes': sum(sizes),
                    'unknown_count': manifest['owners']['effect_state']['unknown_count'], 'restored_confirmed': True}
            finally:
                restored['providers']['source_state'].close()
                restored['store' if split_store else 'journal'].close()
    measure('PERF09_recovery', recovery)

    def overlays():
        import gc
        from weakref import ref
        with StrategyBox(snapshot=snapshot, build_identity=BUILD, snapshot_limit=4, snapshot_owner_limit=4) as box:
            weak = []
            for index in range(25):
                overlay = box.overlay(replace(plain, id='command.benchmark.overlay_' + str(index)))
                weak.append(ref(overlay))
                plan = box.prepare('command.benchmark.overlay_' + str(index), inputs={'value': index}, snapshot=overlay)
                with box.run(plan) as result:
                    result.require()
                    assert result.output() == index
                del result, plan, overlay
            gc.collect()
            remaining = sum(item() is not None for item in weak)
            assert remaining == 0
            return {'created_overlays': len(weak), 'remaining_overlays': remaining,
                'value_statistics': box.session.value_statistics()}
    measure('PERF10_overlay_lifetimes', overlays)
    after = source_state(repository, implementation_identity)
    return {'schema': 'stratbox.functional-core-performance/1',
        'recorded_at': datetime.now(timezone.utc).isoformat(), 'source_before': before, 'source_after': after,
        'source_unchanged': before == after,
        'environment': {'python': sys.version, 'executable': sys.executable,
            'platform': platform.platform(), 'machine': platform.machine(),
            'process_peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},
        'parameters': {'samples': samples, 'offline': True, 'map_window': 4,
            'map_max_plan_nodes': settings.max_plan_nodes,
            'map_max_plan_bytes': settings.max_plan_bytes,
            'map_max_admitted_plan_bytes': settings.max_admitted_plan_bytes,
            'map_journal_record_bytes': MAP_JOURNAL_MAX_RECORD_BYTES,
            'map_journal_bytes': 512 * 1024**2, 'map_journal_records': 150000,
            'map_timeout_seconds': 5400, 'heavy_progress_every_physical_calls': 1000,
            'execution_settings': {item.name: dict(settings.capacities) if item.name == 'capacities'
                else asdict(settings.run_limits) if item.name == 'run_limits' else getattr(settings, item.name)
                for item in fields(settings)},
            'allocation_sample': 'One separate tracemalloc repetition after timing samples.'},
        'cases': cases, 'limits': [
            'Process RSS is a cumulative native process high-water mark, not per-case Python allocation.',
            'Timing includes fixture setup when the case creates a temporary profile or client.',
            'Counters describe observed provider opens and public outcomes; they do not claim native copy counts.',
            'Journal and projection record-limit failures are retained for the selected checkout.',
            'These offline fixtures do not qualify live publishers, full notebooks or desktop/mobile hosts.']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--samples', type=int, default=5)
    parser.add_argument('--case', action='append', default=[])
    parser.add_argument('--exclude-case', action='append', default=[])
    parser.add_argument('--heavy-samples', type=int, default=1)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.samples < 1 or args.heavy_samples < 1:
        parser.error('--samples and --heavy-samples must be positive')
    repository = args.repository.resolve()
    sys.path.insert(0, str(repository / 'src'))
    sys.modules['wave_ii_benchmark_fixture'] = sys.modules[__name__]
    report = benchmark(repository, args.samples, set(args.case), set(args.exclude_case), args.heavy_samples)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    failed = [name for name, result in report['cases'].items() if result['status'] != 'measured']
    print(json.dumps({'output': str(args.output), 'cases': len(report['cases']), 'failed': failed,
        'source_unchanged': report['source_unchanged']}))
    return int(bool(failed) or not report['source_unchanged'])


if __name__ == '__main__':
    raise SystemExit(main())
