"""Repeated offline State & Evidence matrix with isolated process measurements.

The default matrix runs one warmup and five measured samples for W01--W04,
except the million-row case, which runs once per compared implementation.
Each sample uses a fresh process and fresh local durable owners. The baseline
uses its own source tree with the same 16 KiB journal / 4 KiB projection-row
caps; a bounded refusal is preserved as a distinct outcome, never a speedup.
The million-row case uses a small fixture-selector input and produces a real
int64 array with one million rows and two columns. Full numeric coverage and
the portable reread are checked separately from its one source-use binding.
The retained mapping-row attempts document their plan/copy object-limit refusal;
the numeric carrier case does not claim that those routes became supported.

Example:
  python scripts/benchmark_state_evidence.py --baseline /path/to/baseline \
      --output /path/to/evidence/state-evidence.json

``--quick`` is a development subset. Raw sample JSON remains beside the summary
so a failed or interrupted measurement is not replaced by a later recapture.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from collections.abc import Mapping
from contextlib import ExitStack
from dataclasses import asdict, dataclass, fields, is_dataclass
from datetime import datetime, timezone
from hashlib import sha256
import inspect
import json
import os
from pathlib import Path
import platform
import resource
import sqlite3
import statistics
import subprocess
import sys
import tempfile
from time import perf_counter
import traceback
import tracemalloc


_PORTS = ('value',)
_FIXTURE_VALUE = None
_WORKER = {'calls': 0, 'milliseconds': 0.0, 'started': None}
_MiB = 1024**2


def emit(inputs, settings, context):
    started = perf_counter()
    if _WORKER['started'] is None:
        _WORKER['started'] = started
    _WORKER['calls'] += 1
    result = {name: inputs['value'] for name in _PORTS}
    _WORKER['milliseconds'] += (perf_counter() - started) * 1000
    return result


def produce(inputs, settings, context):
    count = (len(_FIXTURE_VALUE.rows) if hasattr(_FIXTURE_VALUE, 'rows')
        else len(_FIXTURE_VALUE) if _FIXTURE_VALUE is not None else None)
    if inputs['observations'] != count:
        raise AssertionError('The bounded fixture selector disagrees with its scientific data')
    return emit({'value': _FIXTURE_VALUE}, settings, context)


@dataclass(frozen=True)
class Case:
    name: str
    workload: str
    observations: int
    source_uses: int
    ports: int = 1
    repetitions: int = 5
    warmups: int = 1
    generated_output: bool = False
    carrier: str = 'source_dataset'


def cases(quick=False):
    if quick:
        return (Case('W01-small', 'W01', 8, 1, repetitions=1, warmups=0),
            Case('W02-ports-3', 'W02', 32, 10, 3, repetitions=1, warmups=0),
            Case('W03-sources-50-dev', 'W03', 128, 50, repetitions=1, warmups=0))
    return (Case('W01-small', 'W01', 8, 1),
        Case('W02-ports-3', 'W02', 32, 10, 3), Case('W02-ports-10', 'W02', 32, 10, 10),
        *(Case('W03-sources-' + str(count), 'W03', 15000, count) for count in (1, 10, 50, 100, 1000, 4000)),
        Case('W04-observations-15000', 'W04', 15000, 1),
        Case('W04-observations-100000', 'W04', 100000, 1),
        Case('W04-observations-1000000-array-produced', 'W04', 1000000, 1,
            repetitions=1, warmups=0, generated_output=True, carrier='ndarray'))


def _jsonable(value):
    if is_dataclass(value) and not isinstance(value, type):
        return {field.name: _jsonable(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list, set, frozenset)):
        return [_jsonable(item) for item in value]
    return value if value is None or isinstance(value, (str, int, float, bool)) else str(value)


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(_jsonable(value), stream, indent=2, sort_keys=True)
        stream.write('\n')


def _revision(repository):
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repository, text=True).strip()


def _tree_identity(repository):
    """Hash the actual executable tree, including uncommitted benchmark fixes."""
    digest = sha256()
    names = subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard'], cwd=repository, text=True).splitlines()
    for name in sorted(set(names)):
        path = repository / name
        if not path.is_file() or not (name.startswith(('src/', 'scripts/', 'tests/')) or name == 'pyproject.toml'):
            continue
        digest.update(name.encode() + b'\0')
        with path.open('rb') as stream:
            while block := stream.read(1024 * 1024):
                digest.update(block)
    return digest.hexdigest()


def _proc_io():
    path = Path('/proc/self/io')
    if not path.is_file():
        return {}
    return {key: int(value) for key, value in (line.split(':', 1) for line in path.read_text().splitlines())}


def _difference(before, after):
    return {key: value - before.get(key, 0) for key, value in after.items()}


def _percentile(values, quantile):
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = int(position)
    return ordered[lower] + (ordered[min(lower + 1, len(ordered) - 1)] - ordered[lower]) * (position - lower)


class Measurements:
    """Count actual API calls; instrumentation is the same in each variant."""
    def __init__(self, record_bytes=None):
        self.record_bytes = record_bytes
        self.phase = 'setup'
        self.counts = defaultdict(Counter)
        self.times = defaultdict(lambda: defaultdict(float))
        self._undo = []

    def _wrap_aliases(self, original, label):
        if original is None:
            return
        def measured(*args, **kwargs):
            phase = self.phase
            self.counts[phase][label] += 1
            started = perf_counter()
            try:
                return original(*args, **kwargs)
            finally:
                self.times[phase][label] += (perf_counter() - started) * 1000
        for module in tuple(sys.modules.values()):
            if module is None or not getattr(module, '__name__', '').startswith('stratbox.'):
                continue
            for name, value in tuple(vars(module).items()):
                if value is original:
                    self._undo.append((module, name, original))
                    setattr(module, name, measured)

    def __enter__(self):
        from importlib import import_module
        from importlib.util import find_spec
        from stratbox.shared.data.codecs.identity import fingerprint
        record_bytes = self.record_bytes
        if record_bytes is None:
            current = 'stratbox.core.storage.evidence.fact_stream'
            historical = 'stratbox.core.observability.journal.stream'
            record_bytes = import_module(current if find_spec(current) else historical)._record_bytes
        self._wrap_aliases(fingerprint, 'semantic_fingerprint_calls')
        self._wrap_aliases(record_bytes, 'journal_record_encode_calls')
        try:
            from stratbox.core.storage.evidence.objects import encode
            self._wrap_aliases(encode, 'immutable_object_encode_calls')
        except ModuleNotFoundError:
            pass
        import stratbox.core.storage.source_state.sqlite as state_module
        source_encode = getattr(state_module, '_encode', None)
        if source_encode is None:
            from stratbox.core.storage.source_state.ports import encode as source_encode
        self._wrap_aliases(source_encode, 'projection_record_encode_calls')
        self._wrap_aliases(sha256, 'sha256_constructor_calls')
        original_sync, original_connect = os.fsync, sqlite3.connect
        def fsync(descriptor):
            phase = self.phase
            self.counts[phase]['python_fsync_calls'] += 1
            started = perf_counter()
            try:
                return original_sync(descriptor)
            finally:
                self.times[phase]['python_fsync_calls'] += (perf_counter() - started) * 1000
        def connect(*args, **kwargs):
            connection = original_connect(*args, **kwargs)
            def trace(statement):
                verb = statement.lstrip().split(None, 1)[0].upper() if statement.strip() else ''
                self.counts[self.phase]['sqlite_statements'] += 1
                if verb in {'BEGIN', 'COMMIT', 'ROLLBACK'}:
                    self.counts[self.phase]['sqlite_' + verb.lower()] += 1
            connection.set_trace_callback(trace)
            return connection
        self._undo.extend(((os, 'fsync', original_sync), (sqlite3, 'connect', original_connect)))
        os.fsync, sqlite3.connect = fsync, connect
        return self

    def __exit__(self, *_):
        for module, name, original in reversed(self._undo):
            setattr(module, name, original)

    def report(self):
        return {'counts_by_phase': dict(self.counts), 'cumulative_call_ms_by_phase': dict(self.times),
            'notes': ['Function counters count calls through imported Stratbox aliases, including their stated phase.',
                'Cumulative call times can overlap and are not summed into wall time.',
                'Python fsync counts exclude SQLite internal sync calls; SQLite transaction counts use its trace callback.']}

    def wrap_method(self, owner, name, label):
        original = getattr(owner, name)
        def measured(*args, **kwargs):
            phase = self.phase
            self.counts[phase][label] += 1
            started = perf_counter()
            try:
                return original(*args, **kwargs)
            finally:
                self.times[phase][label] += (perf_counter() - started) * 1000
        self._undo.append((owner, name, original))
        setattr(owner, name, measured)


def _scientific_digest(rows):
    digest = sha256()
    count = 0
    for count, row in enumerate(rows, 1):
        if set(row) != {'subject', 'value'} or row['subject'] != str(count - 1) or row['value'] != count - 1:
            raise AssertionError('Scientific row identity or exact coverage changed')
        digest.update(json.dumps((row['subject'], row['value']), separators=(',', ':')).encode() + b'\n')
    return {'rows': count, 'sha256': digest.hexdigest(), 'columns': ['subject', 'value']}


def _db_state(connection):
    names = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    logical = {}
    for name in names:
        columns = [row[1] for row in connection.execute('PRAGMA table_info("' + name + '")')]
        expression = '+'.join('coalesce(length(CAST("' + column + '" AS BLOB)),0)' for column in columns)
        logical[name] = connection.execute('SELECT coalesce(sum(' + expression + '),0) FROM "' + name + '"').fetchone()[0]
    return {'rows': {name: connection.execute('SELECT count(*) FROM "' + name + '"').fetchone()[0] for name in names},
        'encoded_cell_bytes': logical,
        'page_size': connection.execute('PRAGMA page_size').fetchone()[0],
        'pages': connection.execute('PRAGMA page_count').fetchone()[0],
        'free_pages': connection.execute('PRAGMA freelist_count').fetchone()[0],
        'temporary_pages': connection.execute('PRAGMA temp.page_count').fetchone()[0],
        'synchronous': connection.execute('PRAGMA synchronous').fetchone()[0],
        'journal_mode': connection.execute('PRAGMA journal_mode').fetchone()[0]}


def _storage(root, journal, state):
    files = {path.relative_to(root).as_posix(): path.stat().st_size for path in root.rglob('*') if path.is_file()}
    buckets = Counter()
    for name, size in files.items():
        kind = ('wal' if name.endswith('-wal') else 'shared_memory' if name.endswith('-shm') else
            'database' if name.endswith('.sqlite') else 'immutable_objects' if name.startswith('journal/objects/') else 'other')
        buckets[kind] += size
    result = {'physical_bytes': dict(buckets), 'total_physical_bytes': sum(files.values()), 'file_count': len(files),
        'source': _jsonable(state.storage_usage()), 'source_sqlite': _db_state(state._db)}
    if hasattr(journal, '_db'):
        result['ledger_sqlite'] = _db_state(journal._db)
    if hasattr(journal, 'usage'):
        result['canonical'] = journal.usage()
    return result


def _diagnostics(result):
    return [{'code': getattr(item, 'code', None), 'text': str(item)[:2000]} for item in result.diagnostics]


def _defaults(owner):
    return {name: value.default for name, value in inspect.signature(owner).parameters.items()
        if value.default is not inspect.Parameter.empty and not name.startswith('_')}


def _query_pages(state, journal, refs, case, uses, modern):
    from stratbox.shared.data.processing import SourceStateKey
    from stratbox.shared.data.codecs.identity import fingerprint
    latencies = []
    key = SourceStateKey('fixture.source.0')
    for _ in range(20):
        started = perf_counter()
        page = state.read((key,), stream_id=journal.stream_id, view='history', limit=32,
            **({'max_bytes': 256 * 1024, 'scan_limit': 10000} if modern else {}))
        latencies.append((perf_counter() - started) * 1000)
        values = page.results if modern else page.outputs
        assert len(values) == case.ports, (len(values), case.ports)
    counts, page_bytes, all_latencies = [], 0, []
    if modern:
        from stratbox.shared.data.processing import SourceStateReadBudget
        from stratbox.core.storage.source_state.ports import encode
        budget = SourceStateReadBudget(max_records=128, max_bytes=256 * 1024, max_scan=10000)
        expected_uses = tuple((ordinal, fingerprint(use)) for ordinal, use in enumerate(uses))
        for ref in refs:
            cursor, collected = None, []
            while True:
                started = perf_counter()
                page = state.links(ref, budget=budget, cursor=cursor)
                all_latencies.append((perf_counter() - started) * 1000)
                page_bytes += len(encode(page).encode())
                collected.extend((link.ordinal, link.source_use_id) for link in page.matching_links)
                if page.next_cursor is None:
                    break
                cursor = page.next_cursor
            assert len(collected) == case.source_uses
            assert tuple(sorted(collected)) == expected_uses
            counts.append(len(collected))
    else:
        keys = tuple(SourceStateKey('fixture.source.' + str(index)) for index in range(case.source_uses))
        after, count = None, 0
        while True:
            started = perf_counter()
            page = state.read(keys, stream_id=journal.stream_id, view='history', limit=128, after=after)
            all_latencies.append((perf_counter() - started) * 1000)
            count += len(page.outputs)
            assert all(value.source_uses == uses for value in page.outputs)
            if page.next_after is None:
                break
            after = page.next_after
        assert count == case.source_uses * case.ports
        counts = [case.source_uses] * case.ports
    return {'one_source_samples': len(latencies), 'one_source_p50_ms': statistics.median(latencies),
        'one_source_p95_ms': _percentile(latencies, .95), 'all_links_pages': len(all_latencies),
        'all_links_p50_ms': statistics.median(all_latencies), 'all_links_p95_ms': _percentile(all_latencies, .95),
        'links_per_logical_result': counts, 'encoded_all_link_page_bytes': page_bytes if modern else None}


def run_sample(repository, case, variant, *, allocations=True):
    global _PORTS, _FIXTURE_VALUE
    sys.path.insert(0, str(repository / 'src'))
    import stratbox
    if not Path(stratbox.__file__).resolve().is_relative_to((repository / 'src').resolve()):
        raise RuntimeError('The requested implementation did not win Python import resolution')
    sys.modules['wave_iii_benchmark_fixture'] = sys.modules[__name__]
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.core.storage.source_state.projection import SourceStateIndex
    from stratbox.core.storage.source_state import SQLiteSourceState
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
    from stratbox.shared.identity import ByteIdentity
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.sdk import StrategyBox
    split_store = (repository / 'src/stratbox/core/storage/evidence/store.py').is_file()
    if split_store:
        from stratbox.core.storage.evidence.fact_stream import _record_bytes
        from stratbox.core.storage.evidence.store import StateEvidenceStore
        from stratbox.core.runtime.source_projection import advance_source_state
        open_owner = StateEvidenceStore.open
        modern = True
    else:
        from importlib import import_module
        historical_journal = import_module('stratbox.core.observability.journal')
        historical_stream = import_module('stratbox.core.observability.journal.stream')
        _record_bytes = historical_stream._record_bytes
        open_owner = getattr(historical_journal, 'SQLiteJournal', None)
        modern = open_owner is not None
        if not modern:
            open_owner = historical_journal.FileJournal
    _PORTS = tuple('value' + str(index) for index in range(case.ports))
    if case.carrier == 'ndarray':
        import numpy as np
        port = PortContract('numeric_observations', np.ndarray)
        command_inputs = {'observations': PortContract('integer', int),
            'context': PortContract('source_context', SourceDataset)}
    else:
        port = PortContract('dataset', SourceDataset)
        command_inputs = {'observations': PortContract('integer', int)} if case.generated_output else {'value': port}
    command = CommandDefinition('command.fixture.evidence',
        inputs=command_inputs,
        outputs={name: port for name in _PORTS}, method=MethodRef('wave_iii_benchmark_fixture:' +
            ('produce' if case.generated_output else 'emit')),
        action_stage='calculate', data_stages={name: 'observations' for name in _PORTS},
        reuse=ReuseContract(shareable=False, completed=False))
    snapshot = catalog_snapshot(actions=ActionCatalog({command.id: command}), domains=DomainCatalog({}))
    settings_kwargs = {'max_workers': 1, 'max_retained_bytes': 1024 * _MiB,
        'max_plan_bytes': 1024 * _MiB, 'max_admitted_plan_bytes': 1024 * _MiB}
    settings = ExecutionSettings(**settings_kwargs)
    journal_kwargs = {'max_record_bytes': 16384}
    if modern:
        journal_kwargs.update(max_value_bytes=512 * _MiB, max_object_bytes=64 * _MiB,
            max_objects_bytes=512 * _MiB, max_ledger_bytes=512 * _MiB)
    source_kwargs = {'max_record_bytes': 4096}
    report = {'schema': 'stratbox.state-evidence-sample/1', 'variant': variant, 'fixture': asdict(case),
        'started_at': datetime.now(timezone.utc).isoformat(),
        'version': stratbox.__version__, 'git_revision': _revision(repository),
        'executable_tree_sha256': _tree_identity(repository), 'implementation_identity': implementation_identity(),
        'python': platform.python_version(), 'sqlite': sqlite3.sqlite_version, 'platform': platform.platform(),
        'configuration': {'journal': journal_kwargs, 'source_state': source_kwargs, 'execution': settings_kwargs,
            'original_source_defaults': _defaults(SQLiteSourceState)},
        'allocation_tracking': allocations, 'phase_ms': {}, 'outcome': 'not_started'}
    io_before, cpu_before = _proc_io(), resource.getrusage(resource.RUSAGE_SELF)
    if allocations:
        tracemalloc.start(1)
    overall = perf_counter()
    with Measurements(_record_bytes) as measurements, tempfile.TemporaryDirectory(prefix='stratbox-state-benchmark-') as directory:
        root = Path(directory)
        started = perf_counter()
        measurements.phase = 'fixture'
        uses = tuple(SourceUse(SourceCoordinate('fixture.source.' + str(index),
            material_identity=ByteIdentity.of(str(index).encode())), 'interpreted_source', 'domain_validated')
            for index in range(case.source_uses))
        if case.carrier == 'ndarray':
            axis = np.arange(case.observations, dtype=np.int64)
            dataset = np.column_stack((axis, axis))
            del axis
            source_context = SourceDataset('fixture.context', (), source_uses=uses)
            def scientific_rows(value):
                assert isinstance(value, np.ndarray)
                assert value.shape == (case.observations, 2) and value.dtype == np.dtype('int64')
                return ({'subject': str(int(subject)), 'value': int(amount)} for subject, amount in value)
            def value_identity(value):
                return fingerprint(value)
            report['scientific_representation'] = {'carrier': 'numpy.ndarray',
                'shape': list(dataset.shape), 'dtype': dataset.dtype.str,
                'observations': case.observations, 'scalar_cells': int(dataset.size),
                'buffer_bytes': int(dataset.nbytes), 'columns': ['subject_index', 'value'],
                'coverage': 'Every row index and every int64 value is checked, then the complete ordered sequence is hashed.',
                'provenance': 'The small context input identifies the synthetic source; numeric coverage is established by the full array check.'}
        else:
            rows = tuple({'subject': str(index), 'value': index} for index in range(case.observations))
            dataset = SourceDataset('fixture.large', rows, source_uses=uses)
            del rows
            def scientific_rows(value):
                assert value.source_uses == uses
                return value.rows
            def value_identity(value):
                return value.identity
        _FIXTURE_VALUE = dataset if case.generated_output else None
        expected_identity = value_identity(dataset)
        report['scientific_input'] = _scientific_digest(scientific_rows(dataset))
        report['value_identity'] = expected_identity
        report['source_use_sequence_identity'] = fingerprint(uses)
        report['phase_ms']['fixture'] = (perf_counter() - started) * 1000
        measurements.phase = 'setup'
        with ExitStack() as cleanup:
            owner = cleanup.enter_context(open_owner(root / 'journal', **journal_kwargs))
            if split_store:
                journal, evidence, backend = owner.journal, owner.evidence, owner._backend
                composition = {'store': owner}
            else:
                journal = evidence = backend = owner
                composition = {'journal': journal}
            report['configuration']['original_journal_defaults'] = _defaults(type(backend))
            state = cleanup.enter_context(SQLiteSourceState(root / 'source-state.sqlite', **source_kwargs))
            measurements.wrap_method(backend, 'append', 'journal_append_calls')
            if modern:
                measurements.wrap_method(backend, 'commit_acceptance', 'canonical_commit_calls')
                measurements.wrap_method(backend.objects, 'get', 'immutable_object_get_calls')
            report['storage_before'] = _storage(root, backend, state)
            refs = []
            try:
                measurements.phase = 'invocation'
                started = invocation_started = perf_counter()
                with StrategyBox(snapshot=snapshot, settings=settings, providers={'source_state': state},
                        build_identity='state-evidence-identical-fixture', **composition) as box:
                    invocation_inputs = ({'observations': case.observations}
                        if case.generated_output else {'value': dataset})
                    if case.carrier == 'ndarray':
                        invocation_inputs['context'] = source_context
                    with box.invoke(command.id, inputs=invocation_inputs) as result:
                        report['phase_ms']['invocation'] = (perf_counter() - started) * 1000
                        report['run_outcome'], report['diagnostics'] = result.outcome, _diagnostics(result)
                        if result.outcome != 'succeeded':
                            raise RuntimeError('Invocation did not establish accepted outputs')
                        measurements.phase = 'scientific_verification'
                        started = perf_counter()
                        actual_identities = []
                        for name in _PORTS:
                            value = result.outputs[name]
                            actual_identity = value_identity(value)
                            actual_identities.append(actual_identity)
                            assert actual_identity == expected_identity
                            assert _scientific_digest(scientific_rows(value)) == report['scientific_input']
                            if modern:
                                refs.append(result.accepted_use(name))
                        report['scientific_output_identities'] = actual_identities
                        report['phase_ms']['scientific_verification'] = (perf_counter() - started) * 1000
                measurements.phase = 'projection'
                started = perf_counter()
                if split_store:
                    checkpoint = advance_source_state(state, journal, evidence,
                        owner.capacity.reconcile_projection_capacity, max_pages=1000, page_limit=128)
                else:
                    checkpoint = SourceStateIndex(state).advance(journal, max_pages=1000, page_limit=128)
                report['phase_ms']['projection'] = (perf_counter() - started) * 1000
                assert checkpoint.applied_through == journal.checkpoint().tail
                measurements.phase = 'query'
                started = perf_counter()
                report['query'] = _query_pages(state, journal, refs, case, uses, modern)
                report['phase_ms']['query'] = (perf_counter() - started) * 1000
                measurements.phase = 'proof_and_value_read'
                started = perf_counter()
                if modern:
                    proof_refs, payload_roots = defaultdict(list), set()
                    for ref in refs:
                        accepted = evidence.accepted_record(ref, max_bytes=64 * _MiB)
                        assert accepted['source_uses'] == uses
                        compact = evidence.read_object(accepted['record_ref'], max_bytes=64 * _MiB)
                        for name, proof in compact.get('proof_refs', {}).items():
                            proof_refs[name].append(proof)
                        payload_roots.add(accepted['value_payload_ref'])
                    restored = evidence.value(refs[0], max_bytes=512 * _MiB)
                    assert value_identity(restored) == expected_identity
                    assert _scientific_digest(scientific_rows(restored)) == report['scientific_input']
                    if case.carrier == 'ndarray':
                        small_read_bytes = min(8 * _MiB, case.observations)
                        try:
                            evidence.value(refs[0], max_bytes=small_read_bytes)
                        except ValueError as error:
                            assert getattr(error, 'code', None) == 'evidence.object_limit'
                            report['canonical_read'] = {'max_bytes': 512 * _MiB,
                                'full_exact_reread': True, 'small_read_bytes': small_read_bytes,
                                'small_read_refusal': error.code}
                        else:
                            raise AssertionError('An undersized payload read was accepted')
                    report['proof_sharing'] = {name: {'logical_references': len(values),
                        'unique_objects': len(set(values)), 'logical_reference_bytes': sum(ref.size for ref in values),
                        'unique_object_bytes': sum(ref.size for ref in set(values))} for name, values in proof_refs.items()}
                    report['unique_payload_roots'] = len(payload_roots)
                    if case.ports > 1:
                        assert len(payload_roots) == 1
                        assert report['proof_sharing']['source_uses']['unique_objects'] == 1
                    owner.validate_integrity()
                    validation = {'evidence': evidence} if split_store else {}
                    state.validate_against(journal, max_bytes=512 * _MiB, **validation)
                report['phase_ms']['proof_and_value_read'] = (perf_counter() - started) * 1000
                report['outcome'] = 'passed'
            except Exception as error:
                reason = (str(error) + ' ' + str(report.get('diagnostics', ''))).lower()
                bounded = any(token in reason for token in ('capacity', 'exhausted', 'limit', 'quota'))
                report['outcome'] = 'refused' if not modern and bounded else 'failed'
                report['error'] = {'type': type(error).__name__, 'code': getattr(error, 'code', None),
                    'message': str(error)[:4000], 'context': _jsonable(getattr(error, 'context', {})),
                    'traceback': traceback.format_exc(limit=6)}
            measurements.phase = 'measurement'
            report['storage_after'] = _storage(root, backend, state)
            checkpoint = state.checkpoint(journal.stream_id)
            report['source_applied_through'] = checkpoint.applied_through if checkpoint else None
            report['journal_checkpoint'] = _jsonable(journal.checkpoint())
            facts, after, largest, event_counts, acceptance_sizes = 0, 0, 0, Counter(), []
            while True:
                page = journal.read_page(after=after, limit=1000)
                for fact in page.facts:
                    size = len(_record_bytes(fact))
                    largest = max(largest, size)
                    facts += 1
                    event_counts[fact.kind] += 1
                    if fact.kind in {'acceptance.committed', 'output.accepted'}:
                        acceptance_sizes.append(size)
                after = page.scanned_through
                if not page.has_more:
                    break
            report['journal_records'] = {'count': facts, 'largest_bytes': largest,
                'event_kinds': dict(event_counts), 'acceptance_record_bytes': acceptance_sizes}
            if modern and report['outcome'] == 'passed':
                assert event_counts['acceptance.committed'] == 1
                assert largest <= 16384 and max(acceptance_sizes) <= 4096
                table_rows = report['storage_after']['source_sqlite']['rows']
                assert table_rows['result_index'] == case.ports
                assert table_rows['source_links'] == case.ports * case.source_uses
            report['worker'] = dict(_WORKER)
            report['worker'].pop('started')
            report['worker']['admission_to_worker_ms'] = ((_WORKER['started'] - invocation_started) * 1000
                if _WORKER['started'] is not None else None)
            report['worker']['queue_wait_ms'] = None
            report['worker']['queue_wait_note'] = 'The public runtime exposes no separate queue-duration counter; admission_to_worker includes preparation and sealing.'
            report['instrumentation'] = measurements.report()
    report['elapsed_wall_ms'] = (perf_counter() - overall) * 1000
    report['core_pipeline_wall_ms'] = sum(report['phase_ms'].get(name, 0) for name in ('invocation', 'projection'))
    cpu_after = resource.getrusage(resource.RUSAGE_SELF)
    report['cpu_ms'] = {'user': (cpu_after.ru_utime - cpu_before.ru_utime) * 1000,
        'system': (cpu_after.ru_stime - cpu_before.ru_stime) * 1000}
    report['resource_counters'] = {name: getattr(cpu_after, name) - getattr(cpu_before, name)
        for name in ('ru_minflt', 'ru_majflt', 'ru_inblock', 'ru_oublock', 'ru_nvcsw', 'ru_nivcsw')}
    report['peak_rss_bytes'] = cpu_after.ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
    report['io'] = _difference(io_before, _proc_io())
    if allocations:
        current, peak = tracemalloc.get_traced_memory()
        report['python_allocation'] = {'current_bytes': current, 'peak_bytes': peak,
            'tracer_memory_bytes': tracemalloc.get_tracemalloc_memory(), 'traceback_frames': 1}
        tracemalloc.stop()
    return report


def _summary(samples):
    grouped = defaultdict(list)
    for sample in samples:
        if sample['sample_role'] == 'measured':
            grouped[(sample['fixture']['name'], sample['variant'])].append(sample)
    rows = []
    for (name, variant), values in sorted(grouped.items()):
        row = {'case': name, 'variant': variant, 'samples': len(values),
            'outcomes': dict(Counter(value['outcome'] for value in values))}
        for key in ('elapsed_wall_ms', 'core_pipeline_wall_ms', 'peak_rss_bytes'):
            numbers = [value[key] for value in values if key in value]
            row[key] = {'p50': statistics.median(numbers), 'p95': _percentile(numbers, .95),
                'minimum': min(numbers), 'maximum': max(numbers)} if numbers else None
        row['identity_parity'] = len({value.get('value_identity') for value in values}) == 1
        phases = sorted({phase for value in values for phase in value.get('phase_ms', {})})
        row['phase_p50_ms'] = {phase: statistics.median(value['phase_ms'][phase]
            for value in values if phase in value.get('phase_ms', {})) for phase in phases}
        rows.append(row)
    comparisons = []
    for name in sorted({key[0] for key in grouped}):
        target, baseline = grouped.get((name, 'target'), ()), grouped.get((name, 'baseline'), ())
        if not target or not baseline:
            continue
        same_fixture = {value.get('value_identity') for value in (*target, *baseline)}
        comparable = (len(same_fixture) == 1 and None not in same_fixture
            and all(value['outcome'] == 'passed' and value.get('process_returncode') == 0
                for value in (*target, *baseline)))
        comparison = {'case': name, 'scientific_fixture_identity_equal': len(same_fixture) == 1,
            'same_successful_outcome': comparable, 'relative_timing_comparable': comparable}
        if comparable:
            comparison['target_to_baseline_median_wall_ratio'] = statistics.median(value['elapsed_wall_ms'] for value in target) / statistics.median(value['elapsed_wall_ms'] for value in baseline)
            comparison['target_to_baseline_median_core_pipeline_ratio'] = statistics.median(value['core_pipeline_wall_ms'] for value in target) / statistics.median(value['core_pipeline_wall_ms'] for value in baseline)
            comparison['investigate_over_15_percent'] = comparison['target_to_baseline_median_core_pipeline_ratio'] > 1.15
        else:
            comparison['reason'] = 'Refused, failed or scientifically different runs are not speed comparisons.'
        comparisons.append(comparison)
    return rows, comparisons


def orchestrate(args):
    target = Path(__file__).resolve().parents[1]
    variants = [('target', target)] + ([('baseline', args.baseline.resolve())] if args.baseline else [])
    if args.variants:
        variants = [(name, path) for name, path in variants if name in args.variants]
        if not variants or set(args.variants) != {name for name, _ in variants}:
            raise ValueError('Every requested variant requires its repository path')
    selected = [case for case in cases(args.quick) if not args.case or case.name in args.case]
    if not selected:
        raise ValueError('No selected benchmark case')
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    raw = output.with_suffix('')
    raw = raw.parent / (raw.name + '-samples')
    raw.mkdir(parents=True, exist_ok=False)
    manifest = {'schema': 'stratbox.state-evidence-matrix/1', 'created_at': datetime.now(timezone.utc).isoformat(),
        'status': 'running', 'quick': args.quick, 'fixtures': [asdict(case) for case in selected],
        'allocation_tracking': not args.no_allocations, 'raw_directory': str(raw),
        'variants': {name: {'repository': str(path), 'git_revision': _revision(path),
            'executable_tree_sha256': _tree_identity(path)} for name, path in variants},
        'measurement_notes': ['Fresh subprocess and fresh local durable stores for each warmup and measured sample.',
            'Warmups are stored as raw evidence and excluded from distribution summaries.',
            'The million-row fixture has one full measured run per implementation and no warmup.',
            'The million-row numeric-array case uses a bounded selector plus source context; actual 1M rows/2M int64 cells and full reread are verified.',
            'Mapping-row SourceDataset million-row attempts retain their finite plan/copy object-limit refusals as separate evidence.',
            'Tracemalloc, SQLite trace callbacks and function counters are enabled identically in compared variants.',
            'Plan and runtime retained-value budgets are declared at 1 GiB before every fixture; journal record16KiB and source row4KiB remain fixed.',
            'This offline Linux matrix does not claim remote filesystems, hardware power-loss safety or live publisher performance.']}
    _write(raw / 'matrix.json', manifest)
    samples = []
    for case in selected:
        for variant, repository in variants:
            for index in range(case.warmups + case.repetitions):
                role = 'warmup' if index < case.warmups else 'measured'
                sample_path = raw / f'{case.name}-{variant}-{role}-{index:02d}.json'
                log_path = sample_path.with_suffix('.log')
                command = [sys.executable, str(Path(__file__).resolve()), '--worker',
                    '--repository', str(repository), '--variant', variant, '--fixture', json.dumps(asdict(case)),
                    '--output', str(sample_path), '--sample-role', role, '--sample-index', str(index)]
                if args.no_allocations:
                    command.append('--no-allocations')
                environment = dict(os.environ)
                environment['PYTHONPATH'] = str(repository / 'src')
                print(json.dumps({'case': case.name, 'variant': variant, 'role': role, 'sample': index, 'phase': 'starting'}), flush=True)
                started = perf_counter()
                with log_path.open('x', encoding='utf-8') as log:
                    completed = subprocess.run(command, cwd=repository, env=environment, stdout=log, stderr=subprocess.STDOUT)
                if sample_path.is_file():
                    sample = json.loads(sample_path.read_text())
                else:
                    sample = {'schema': 'stratbox.state-evidence-sample/1', 'fixture': asdict(case),
                        'variant': variant, 'outcome': 'process_failed', 'process_returncode': completed.returncode,
                        'elapsed_wall_ms': (perf_counter() - started) * 1000, 'log_path': str(log_path)}
                    _write(sample_path, sample)
                sample.update(sample_role=role, sample_index=index, raw_path=str(sample_path),
                    process_returncode=completed.returncode)
                samples.append(sample)
                print(json.dumps({'case': case.name, 'variant': variant, 'role': role,
                    'outcome': sample['outcome'], 'elapsed_wall_ms': sample.get('elapsed_wall_ms')}), flush=True)
    summary, comparisons = _summary(samples)
    target_passed = all(sample.get('process_returncode') == 0 and
        (sample['outcome'] == 'passed' if sample['variant'] == 'target'
         else sample['outcome'] in {'passed', 'refused'}) for sample in samples)
    frozen = all(sample.get('executable_tree_sha256') == manifest['variants'][sample['variant']]['executable_tree_sha256']
        for sample in samples)
    target_passed = target_passed and frozen
    final = {**manifest, 'status': 'passed' if target_passed else 'failed',
        'completed_at': datetime.now(timezone.utc).isoformat(), 'summary': summary,
        'comparisons': comparisons, 'samples': samples, 'source_trees_unchanged': frozen,
        'qualification': 'development_subset' if args.quick else 'full_matrix' if not args.case else 'selected_cases'}
    _write(output, final)
    return 0 if target_passed else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--variants', nargs='+', choices=('target', 'baseline'),
        help='Capture one immutable side now and the paired side after its freeze; retain both raw reports.')
    parser.add_argument('--quick', action='store_true')
    parser.add_argument('--case', action='append')
    parser.add_argument('--no-allocations', action='store_true', help='Explicit timing-only run; allocation metrics remain absent.')
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--repository', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('--variant', choices=('target', 'baseline'), help=argparse.SUPPRESS)
    parser.add_argument('--fixture', help=argparse.SUPPRESS)
    parser.add_argument('--sample-role', default='measured', help=argparse.SUPPRESS)
    parser.add_argument('--sample-index', type=int, default=0, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        result = run_sample(args.repository.resolve(), Case(**json.loads(args.fixture)), args.variant,
            allocations=not args.no_allocations)
        result.update(sample_role=args.sample_role, sample_index=args.sample_index)
        _write(args.output.resolve(), result)
        return 0 if result['outcome'] == 'passed' or args.variant == 'baseline' else 1
    return orchestrate(args)


if __name__ == '__main__':
    raise SystemExit(main())
