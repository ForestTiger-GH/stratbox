"""Measure actual finite product routes in fresh processes and durable profiles.

Default key cases use one warmup and five measured samples. The scale matrix
contains explicitly expensive single-sample attempts with declared finite
limits; named large-proof cases author a 64 MiB ProductContract allowance while
unchanged-default attempts remain separate. An admitted-limit refusal remains
a refusal. Optional --baseline runs
only the identical one-shot workload, because the old implementation has no
equivalent managed publication obligation.

All native samples are retained beside --output. Choose a new output path for
each capture. --quick is development evidence, never the default sample policy.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, ExitStack
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from hashlib import sha256
from io import BytesIO
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import platform
import resource
import signal
import statistics
import subprocess
import sys
import tempfile
from threading import Lock, local
from time import perf_counter
import traceback
import tracemalloc
from types import SimpleNamespace

if __package__:
    from .benchmark_state_evidence import Measurements, _db_state, _difference, _jsonable, _proc_io
    from .qualification_inventory import git, source_digest
    from .benchmark_progress import (WorkerProgress, FixedBudgetUnits, atomic_json, cold_prefix,
        sample_directory, wait_for_budgeted_worker)
else:
    from benchmark_state_evidence import Measurements, _db_state, _difference, _jsonable, _proc_io
    from qualification_inventory import git, source_digest
    from benchmark_progress import (WorkerProgress, FixedBudgetUnits, atomic_json, cold_prefix,
        sample_directory, wait_for_budgeted_worker)


REPOSITORY = Path(__file__).resolve().parents[1]
MIB = 1024**2
HISTORY_BUDGET_UNITS = ('core_history', 'maintenance', 'recovery_export',
    'recovery_verify', 'recovery_restore', 'restored_readback')


def harness_sources():
    root = Path(__file__).resolve().parent
    return {name: sha256((root/name).read_bytes()).hexdigest() for name in (
        'benchmark_product_lifecycle.py', 'benchmark_state_evidence.py', 'qualification_inventory.py',
        'qualification_evidence.py', 'benchmark_progress.py')}


def environment():
    packages = {}
    for package in ('numpy', 'pandas', 'openpyxl', 'XlsxWriter', 'highspy'):
        try:
            packages[package] = version(package)
        except PackageNotFoundError:
            packages[package] = None
    return {'python': sys.version, 'platform': platform.platform(), 'cpu_count': os.cpu_count(),
            'packages': packages}


@dataclass(frozen=True)
class Case:
    name: str
    criterion: str
    kind: str
    members: int = 1
    rows: int = 8
    source_uses: int = 1
    format: str = 'csv'
    editions: int = 1
    samples: int = 5
    warmups: int = 1
    timeout: int = 600
    budget_units: tuple[str, ...] = ()
    product_proof_bytes: int = 4 * MIB
    destinations: int = 1
    repeat_delivery: bool = False
    retained_bytes: int = 256 * MIB
    sampling_reason: str = 'Key finite route: one warmup and five fresh-process measured samples.'


def cases(matrix):
    core = (
        Case('one-shot-small', 'PL-B01', 'one_shot'),
        Case('managed-member-1', 'PL-B05', 'managed'),
        Case('managed-members-10', 'PL-B05', 'managed', members=10),
        Case('history-editions-10', 'PL-B06', 'history', editions=10),
        Case('delivery-members-10', 'PL-B08', 'delivery', members=10),
        Case('publication-lost-ack', 'PL-B10', 'publication_reconcile'),
        Case('same-slot-publish-race', 'PL-B10', 'same_slot'),
        Case('independent-slot-publish-race', 'PL-B10', 'independent_slots'),
        Case('delivery-lost-ack-10', 'PL-B12', 'delivery_reconcile', members=10),
        Case('transition-quota', 'PL-B13', 'quota'),
        Case('recovery-pending-delivery', 'PL-B14', 'recovery'),
    )
    heavy = dict(samples=1, warmups=0,
        sampling_reason='Explicit scale attempt: one native sample limits expensive setup; no statistical latency claim.')
    scale = (
        Case('one-shot-observations-100000', 'PL-B03', 'one_shot', rows=100000, **heavy),
        Case('managed-observations-100000-large-proof', 'PL-B03', 'managed',
             rows=100000, product_proof_bytes=64*MIB, **heavy),
        Case('managed-observations-100000-large-proof-recovery', 'PL-B14', 'recovery',
             rows=100000, product_proof_bytes=64*MIB, **heavy),
        Case('xlsx-observations-100000-large-proof', 'PL-B03', 'delivery',
             rows=100000, format='xlsx', product_proof_bytes=64*MIB, **heavy),
        *(Case(f'xlsx-observations-{count}', 'PL-B03', 'delivery', rows=count,
               format='xlsx', **heavy) for count in (15000, 100000)),
        *(Case(f'source-uses-{count}', 'PL-B04', 'managed', source_uses=count, **heavy)
          for count in (10, 50, 100, 1000, 4000)),
        Case('source-uses-4000-large-retained', 'PL-B04', 'managed', source_uses=4000,
             retained_bytes=2*1024*MIB, **heavy),
        *(Case(f'managed-members-{count}', 'PL-B05', 'managed', members=count, **heavy)
          for count in (100, 1000, 10000)),
        Case('managed-members-1000-large-proof', 'PL-B05', 'managed', members=1000,
             product_proof_bytes=64*MIB, **heavy),
        Case('proof-budget-1-byte', 'PL-B13', 'managed', product_proof_bytes=1, **heavy),
        *(Case(f'history-editions-{count}', 'PL-B06', 'history', editions=count, **heavy)
          for count in (100, 1000)),
        Case('history-shared-content-editions-1000', 'PL-B06', 'history_shared', editions=1000, **heavy),
        Case('history-shared-content-editions-1000-phased', 'PL-B06', 'history_shared_phased',
             editions=1000, budget_units=HISTORY_BUDGET_UNITS, **heavy),
        *(Case(f'finite-members-{count}', 'PL-B07', 'finite', members=count, **heavy)
          for count in (58, 93, 197)),
        Case('archive-delivery-10', 'PL-B08', 'archive', members=10, **heavy),
        *(Case(f'delivery-destinations-{count}', 'PL-B08', 'delivery_fanout',
               destinations=count, repeat_delivery=True, **heavy) for count in (1, 10, 100)),
        Case('retention-reopen-cycles-120', 'PL-B11', 'cycles', editions=120, **heavy),
    )
    return core if matrix == 'core' else scale if matrix == 'scale' else (*core, *scale)


class RouteRefusal(Exception):
    def __init__(self, action, outcome, codes):
        self.action, self.outcome, self.codes = action, outcome, tuple(codes)
        super().__init__(f'{action}: {outcome}: {", ".join(self.codes)}')


class SampleTimeout(Exception):
    """The parent reached the explicit sample wall-time envelope."""


class CountedStream:
    def __init__(self, stream, meter):
        self.stream, self.meter = stream, meter

    def __getattr__(self, name):
        return getattr(self.stream, name)

    def __enter__(self):
        self.stream.__enter__()
        return self

    def __exit__(self, *args):
        return self.stream.__exit__(*args)

    def read(self, *args):
        value = self.stream.read(*args)
        self.meter.counts[self.meter.phase]['file_stream_read_bytes'] += len(value)
        return value

    def readinto(self, value):
        count = self.stream.readinto(value)
        self.meter.counts[self.meter.phase]['file_stream_read_bytes'] += count or 0
        return count

    def write(self, value):
        count = self.stream.write(value)
        self.meter.counts[self.meter.phase]['file_stream_write_bytes'] += count
        return count


class CountedLock:
    """Delegate the same RLock, measuring outer acquisition wait and hold time."""
    def __init__(self, lock, meter):
        self.lock, self.meter, self.local = lock, meter, local()

    @property
    def held(self):
        return bool(getattr(self.local, 'depth', 0))

    def __enter__(self):
        started = perf_counter()
        self.lock.acquire()
        acquired = perf_counter()
        if not self.held:
            self.local.started, self.local.phase = acquired, self.meter.phase
            self.meter.counts[self.meter.phase]['journal_outer_lock_acquisitions'] += 1
            self.meter.times[self.meter.phase]['journal_outer_lock_wait_ms'] += (acquired-started)*1000
        self.local.depth = getattr(self.local, 'depth', 0) + 1
        return self

    def __exit__(self, *_):
        self.local.depth -= 1
        if not self.local.depth:
            self.meter.times[self.local.phase]['journal_outer_lock_hold_ms'] += (perf_counter()-self.local.started)*1000
        self.lock.release()

    def __getattr__(self, name):
        return getattr(self.lock, name)


class EvidenceOwners:
    """Adapt the historical product benchmark checkout to current role-specific calls."""

    def __init__(self, owner, *, split):
        self.store = owner
        self.journal = owner.journal if split else owner
        self.evidence = owner.evidence if split else owner
        self.acceptance = owner.acceptance if split else owner
        self.products = owner.products if split else owner
        self.backend = owner._backend if split else owner
        self.capacity = owner.capacity if split else None

    @classmethod
    def from_profile(cls, profile):
        owner = getattr(profile._runtime, 'store', None)
        return cls(owner if owner is not None else profile.journal, split=owner is not None)

    @classmethod
    def from_restore(cls, restored):
        split = 'store' in restored
        return cls(restored['store' if split else 'journal'], split=split)

    def advance(self, state, *, max_pages, page_limit):
        if self.capacity is None:
            from stratbox.core.storage.source_state.projection import SourceStateIndex
            return SourceStateIndex(state).advance(self.journal, max_pages=max_pages, page_limit=page_limit)
        from stratbox.core.runtime.source_projection import advance_source_state
        return advance_source_state(state, self.journal, self.evidence, self.capacity.reconcile_projection_capacity,
            max_pages=max_pages, page_limit=page_limit)


class ProductMeasurements(Measurements):
    def __init__(self):
        super().__init__()
        self._science_local = local()
        self.scientific_objects = defaultdict(set)
        self.scientific_counts = defaultdict(Counter)

    def _wrap_aliases(self, original, label):
        if label != 'semantic_fingerprint_calls':
            return super()._wrap_aliases(original, label)
        from stratbox.shared.data.datasets.models import SourceDataset
        from stratbox.shared.data.products import View, EncodedProduct
        def attributed(*args, **kwargs):
            phase = self.phase
            self.counts[phase][label] += 1
            started = perf_counter()
            try:
                result = original(*args, **kwargs)
                if args and isinstance(args[0], (SourceDataset, View, EncodedProduct)):
                    key = getattr(type(args[0]), '__semantic_type_id__', type(args[0]).__name__) + ':' + result
                    self.scientific_counts[phase]['fingerprint_calls:' + key] += 1
                return result
            finally:
                self.times[phase][label] += (perf_counter() - started) * 1000
        for module in tuple(sys.modules.values()):
            if module is not None and getattr(module, '__name__', '').startswith('stratbox.'):
                for name, value in tuple(vars(module).items()):
                    if value is original:
                        self._undo.append((module, name, original))
                        setattr(module, name, attributed)

    def __enter__(self):
        super().__enter__()
        from inspect import signature
        from stratbox.core.storage.evidence import payloads
        from stratbox.shared.data.datasets.models import SourceDataset
        from stratbox.shared.data.products import View, EncodedProduct
        from stratbox.shared.data.codecs.identity import fingerprint
        original = payloads.prepare_payload
        has_shared_parameter = 'shared_ref' in signature(original).parameters
        def attributed(value, objects, *, max_value_bytes, shared_ref=None):
            previous = getattr(self._science_local, 'identity', None)
            if isinstance(value, (SourceDataset, View, EncodedProduct)):
                identity = getattr(type(value), '__semantic_type_id__', type(value).__name__) + ':' + fingerprint(value)
                self._science_local.identity = identity
                self.scientific_counts[self.phase]['encode_attempts:' + identity] += 1
            try:
                options = {'max_value_bytes': max_value_bytes}
                if has_shared_parameter:
                    options['shared_ref'] = shared_ref
                elif shared_ref is not None:
                    raise ValueError('The selected historical runtime has no shared-payload encoding.')
                return original(value, objects, **options)
            finally:
                self._science_local.identity = previous
        self._undo.append((payloads, 'prepare_payload', original))
        payloads.prepare_payload = attributed
        return self

    def report(self):
        return {**super().report(),
            'scientific_payload_counts_by_phase': {key: dict(value) for key, value in self.scientific_counts.items()},
            'scientific_objects_attributed': len(self.scientific_objects),
            'scientific_attribution_scope': 'Exact carrier semantic identities, offered encodings, newly stored objects and actual reads of their named immutable objects; shared objects may serve multiple identities. Read attribution starts after put returns a known reference; its initial internal verification reads remain unattributed.'}

    def attach(self, backend, store):
        lock = CountedLock(backend._lock, self)
        self._undo.append((backend, '_lock', backend._lock))
        backend._lock = lock
        objects = backend.objects
        put, read = objects.put, objects._read
        def attributed_put(kind, value):
            before = len(objects._sizes)
            ref = put(kind, value)
            identity = getattr(self._science_local, 'identity', None)
            if identity is not None:
                self.scientific_objects[ref].add(identity)
                self.scientific_counts[self.phase]['object_put_attempts:' + identity] += 1
                if len(objects._sizes) > before:
                    self.scientific_counts[self.phase]['new_object_bytes:' + identity] += ref.size
            return ref
        def attributed_read(ref):
            raw = read(ref)
            for identity in self.scientific_objects.get(ref, ()):
                self.scientific_counts[self.phase]['object_read_calls:' + identity] += 1
                self.scientific_counts[self.phase]['object_read_bytes:' + identity] += len(raw)
            return raw
        self._undo.extend(((objects, 'put', put), (objects, '_read', read)))
        objects.put, objects._read = attributed_put, attributed_read
        for name in ('prepare_value', 'commit_acceptance', 'accepted_record', 'accepted_summary',
                     'value', 'value_size', 'qualifications', 'dependencies', 'currentness',
                     'product_token', 'product_edition', 'product_edition_record', 'product_editions',
                     'product_history', 'commit_product_transition', '_commit_product_transition',
                     'resolve_product_transition', 'register_product_delivery', 'record_product_delivery',
                     'product_delivery', 'resolve_product_delivery', 'retire_accepted'):
            if hasattr(backend, name):
                self.wrap_method(backend, name, 'journal.' + name)
        for name in ('inspect_file_budgeted', 'open_read', 'stage_write'):
            original = getattr(store, name)
            if name == 'open_read':
                def measured(path, _original=original):
                    self.counts[self.phase]['filestore.open_read'] += 1
                    self.counts[self.phase]['physical_calls_while_journal_locked'] += int(lock.held)
                    return CountedStream(_original(path), self)
            elif name == 'stage_write':
                @contextmanager
                def measured(path, _original=original):
                    self.counts[self.phase]['filestore.stage_write'] += 1
                    self.counts[self.phase]['physical_calls_while_journal_locked'] += int(lock.held)
                    with _original(path) as stage:
                        stage.stream = CountedStream(stage.stream, self)
                        yield stage
            else:
                def measured(*args, _original=original, **kwargs):
                    self.counts[self.phase]['filestore.inspect_file'] += 1
                    self.counts[self.phase]['physical_calls_while_journal_locked'] += int(lock.held)
                    value = _original(*args, **kwargs)
                    self.counts[self.phase]['verified_file_read_bytes'] += value.identity.size
                    return value
            self._undo.append((store, name, original))
            setattr(store, name, measured)


def physical(root):
    sizes = Counter()
    ledgers = {}
    files = 0
    for path in root.rglob('*'):
        if not path.is_file():
            continue
        files += 1
        name = path.relative_to(root).as_posix()
        kind = ('wal' if name.endswith('-wal') else 'shared_memory' if name.endswith('-shm') else
                'database' if name.endswith('.sqlite') else 'proof_objects' if '/objects/' in name else
                'material_files' if name.startswith('files/') else 'other')
        sizes[kind] += path.stat().st_size
        if path.name.startswith('ledger.sqlite'):
            ledgers[name] = path.stat().st_size
    return {'bytes': dict(sizes), 'total_bytes': sum(sizes.values()), 'files': files,
            'ledger_files': ledgers}


def storage(profile):
    owners = EvidenceOwners.from_profile(profile)
    db = owners.backend._db
    return {'canonical': owners.store.usage(), 'ledger': _db_state(db),
            'largest_fact_bytes': db.execute('SELECT coalesce(max(size),0) FROM facts').fetchone()[0],
            'active_roots': db.execute('SELECT owner_type,count(*) FROM roots GROUP BY owner_type').fetchall()}


def renderer():
    from stratbox.core.runtime.access import ProviderAccess
    class XLSXRenderer:
        command_access = ProviderAccess(frozenset({'render'}))
        def render(self, view, *, format, checkpoint):
            if format != 'xlsx':
                raise ValueError('The benchmark renderer implements XLSX only.')
            import xlsxwriter
            stream = BytesIO()
            workbook = xlsxwriter.Workbook(stream, {'in_memory': True})
            workbook.set_properties({'created': datetime(2026, 1, 1)})
            sheet = workbook.add_worksheet('observations')
            columns = ('period', 'metric', 'subject', 'value')
            sheet.write_row(0, 0, columns)
            for index, row in enumerate(view.value.rows, 1):
                if index % 256 == 0:
                    checkpoint()
                sheet.write_row(index, 0, [row[column] for column in columns])
            workbook.close()
            return stream.getvalue(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    return XLSXRenderer()


class Fixture:
    def __init__(self, root, case, meter, report):
        from stratbox.actions.catalog import DomainCatalog
        from stratbox.sdk.profile import LocalProfile, PersistentLimits
        from stratbox.core.execution.contracts import ExecutionSettings
        self.root, self.case, self.meter, self.report = root, case, meter, report
        self.artifact_refs = {}
        limits = PersistentLimits(journal={'max_product_transitions': 1}) if case.kind == 'quota' else None
        catalog = None
        if case.kind == 'finite':
            from stratbox.actions.catalog.definitions import standard_action_catalog
            from stratbox.actions.model import GraphBody, InputRef, MapCall, OperationDefinition, OutputRef, PortContract
            catalog = standard_action_catalog()
            bind = catalog.get('command.product.bind')
            shared = ('content', 'representation', 'reference', 'profile')
            operation = OperationDefinition('operation.benchmark.members',
                inputs={**{name: bind.inputs[name] for name in shared},
                        'keys': PortContract('tuple', tuple)},
                outputs={'members': PortContract('result_collection', tuple)},
                body=GraphBody((MapCall('members', bind.id, InputRef('keys'),
                    item_input='key', inputs={name: InputRef(name) for name in shared},
                    output_port='member', max_items=case.members, window=4),),
                    {'members': OutputRef('members', 'items')}))
            catalog = catalog.with_definitions(operation)
        self.open_profile = lambda: LocalProfile(root/'profile', artifact_root=root/'files',
            domains=DomainCatalog({}), providers={'renderer': renderer()}, limits=limits, catalog=catalog,
            settings=ExecutionSettings(max_retained_bytes=case.retained_bytes))
        self.profile = self.open_profile()
        self.connect()
        self.report['configuration'] = {
            'persistent': _jsonable(self.profile.limits),
            'execution': _jsonable(self.box.session.settings),
            'journal': _jsonable(self.owners.store.recovery_metadata()['limits']),
        }

    def connect(self):
        self.box, self.store = self.profile.box, self.profile.providers['filestore']
        self.owners = EvidenceOwners.from_profile(self.profile)
        backend = self.owners.backend
        self.meter.attach(backend, self.store)
        original = backend.qualifications
        def observed(reference, **options):
            page = original(reference, **options)
            stage = self.artifact_refs.get(reference)
            shape = self.artifact_claim_shape(page, reference, stage[1]) if stage is not None else None
            row = {'phase': self.meter.phase, 'reference': asdict(reference),
                'claims': len(page.claims), 'complete': page.complete,
                'scanned': page.scanned, 'logical_bytes': page.bytes_used,
                'query_limits': _jsonable(options), 'artifact_stage': stage[0] if stage else None,
                'exact_expected_artifact_scope_claims': shape}
            self.report.setdefault('actual_canonical_qualification_reads', []).append(row)
            self.meter.counts[self.meter.phase]['canonical_qualification_queries'] += 1
            self.meter.counts[self.meter.phase]['canonical_qualification_logical_bytes'] += page.bytes_used
            return page
        backend.qualifications = observed

    def artifact_claim_shape(self, page, reference, producer):
        expected = {'fixture.product.' + str(i) for i in range(self.case.source_uses)}
        return (page.complete and len(page.claims) == self.case.source_uses
            and len({claim.proof_ref for claim in page.claims}) == self.case.source_uses
            and {claim.scope.key for claim in page.claims} == expected
            and all(claim.kind == 'artifact_representation' and claim.scope.kind == 'source'
                and claim.subject.accepted_use == reference and claim.subject.value_identity == reference.value_identity
                and claim.outcome == 'pass' and claim.proof_ref is not None
                and claim.rule.rule_id == producer + '.artifact_representation' for claim in page.claims))

    def mark_artifact(self, reference, stage, producer):
        self.artifact_refs[reference] = stage, producer
        self.report.setdefault('artifact_references', []).append({
            'reference': asdict(reference), 'stage': stage, 'producer': producer})

    def verify_artifact_claims(self, view, rendered, retained):
        reads = self.report.get('actual_canonical_qualification_reads', ())
        for reference, phase in ((view, 'render'), (rendered, 'retention')):
            selected = [row for row in reads if row['reference'] == asdict(reference) and row['phase'] == phase]
            if not selected or not all(row['exact_expected_artifact_scope_claims'] for row in selected):
                raise AssertionError('The actual canonical input consumer did not restore the complete exact source-claim suffix.')
        with self.phase('artifact_qualification_readback'):
            for reference in (view, rendered, retained):
                producer = self.artifact_refs[reference][1]
                page = self.owners.evidence.qualifications(reference, limit=10000, scan_limit=10000, max_bytes=1024**3)
                if not self.artifact_claim_shape(page, reference, producer):
                    raise AssertionError('Canonical artifact claims omit a source scope or exact accepted subject.')
        self.report['artifact_claim_authority'] = {
            'sources_per_artifact': self.case.source_uses, 'complete_actual_input_restoration': True,
            'view_render_retention_exact_claim_sets': True,
            'per_claim_canonical_authority_witnesses_checked': True,
            'authority_verifier': 'Canonical qualifications checks every selected claim against its indexed immutable authority witness.'}

    @contextmanager
    def phase(self, name):
        previous, self.meter.phase = self.meter.phase, name
        start = perf_counter()
        try:
            yield
        finally:
            self.report['phase_ms'][name] = self.report['phase_ms'].get(name, 0) + (perf_counter()-start)*1000
            progress = getattr(self.meter, 'progress', None)
            if progress is not None and sys.exc_info()[0] is None:
                progress.completed(name)
            self.meter.phase = previous

    def action(self, phase, action, inputs, *, parameters=None, ports=(), refs=(), allowed=('succeeded',)):
        with self.phase(phase):
            started = perf_counter()
            plan = self.box.prepare(action, inputs=inputs, parameters=parameters)
            prepare_ms = (perf_counter()-started)*1000
            started = perf_counter()
            with self.box.run(plan) as result:
                outcome, codes = result.outcome, tuple(item.code for item in result.diagnostics)
                self.report['calls'].append({'phase': phase, 'action': action,
                    'prepare_ms': prepare_ms, 'run_ms': (perf_counter()-started)*1000,
                    'tasks': len(plan.tasks), 'outcome': outcome, 'diagnostics': codes,
                    'effects': dict(Counter(receipt.status for receipt in result.effects.values()))})
                if outcome not in allowed:
                    raise RouteRefusal(action, outcome, codes)
                return SimpleNamespace(outcome=outcome, codes=codes,
                    outputs={name: result.output(name) for name in ports},
                    references={name: result.accepted_use(name) for name in refs})

    def content(self, *, number=0):
        from stratbox.shared.data.assessment import Assessment
        from stratbox.shared.data.datasets.models import SourceDataset
        from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
        from stratbox.shared.identity import ByteIdentity
        from stratbox.shared.data.codecs.identity import fingerprint
        with self.phase('fixture'):
            uses = tuple(SourceUse(SourceCoordinate('fixture.product.' + str(index),
                material_identity=ByteIdentity.of(str(index).encode())),
                'interpreted_source', 'domain_validated') for index in range(self.case.source_uses))
            rows = tuple({'period': '2026-11', 'metric': 'fixture.value', 'subject': str(index),
                          'value': index + number} for index in range(self.case.rows))
            value = SourceDataset('fixture.product', rows, source_uses=uses, assessment=Assessment('complete'))
            self.report['fixture_identity'] = {'rows': len(rows), 'row_sha256': fingerprint(rows),
                'source_uses': len(uses), 'source_uses_identity': fingerprint(uses),
                'full_input_identity': fingerprint(value), 'format': self.case.format}
        accepted = self.action('content_acceptance', 'command.observations.validate',
            {'dataset': value}, ports=('dataset',), refs=('dataset',))
        self.report['fixture_identity']['accepted_content_identity'] = fingerprint(accepted.outputs['dataset'])
        return accepted.references['dataset']

    def requirements(self, *, product_id='adhoc:benchmark.product'):
        from stratbox.shared.data.expectations import MemberKey
        from stratbox.shared.data.product_lifecycle import (
            ProductContract, ProductLimits, ProductMemberRule, ProductPublicationPolicy, ProductScope, RepresentationProfile,
        )
        from stratbox.shared.data.qualifications import ScopeRef
        with self.phase('requirements'):
            limits = ProductLimits(max_proof_bytes=self.case.product_proof_bytes)
            self.report['product_limits'] = asdict(limits)
            profile = RepresentationProfile('fixture.' + self.case.format, self.case.format,
                'text/csv' if self.case.format == 'csv' else
                'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                'stratbox.core.commands.products:product_render',
                required_sheets=('observations',) if self.case.format == 'xlsx' else ())
            rules = tuple(ProductMemberRule(MemberKey('product_content', product_id,
                (('role', f'member-{index:05}'),)), f'member-{index:05}', ('data.source_dataset',),
                completeness='selected_scope', representation_profile_id=profile.profile_id)
                for index in range(self.case.members))
            contract = ProductContract(product_id, '1', 'fixed_scope', rules, (profile,),
                ProductPublicationPolicy(require_current=False, required_profiles=(profile.profile_id,)),
                required_roles=tuple(rule.role for rule in rules), limits=limits)
            scope = ProductScope(product_id, 'fixed_scope', (), 'selected', ScopeRef('source', 'fixture.product'),
                knowledge_policy='pinned', evaluated_at=datetime(2026, 12, 2, tzinfo=timezone.utc))
            requirements = contract.requirements(scope, self.box.snapshot.identity)
            self.report['product_limits'] = asdict(requirements.limits)
        return requirements, profile

    def build(self, *, number=0, product_id='adhoc:benchmark.product'):
        requirements, profile = self.requirements(product_id=product_id)
        content = self.content(number=number)
        view = self.action('view', 'command.view.prepare', {'dataset': self.box.evidence.bind(content)}, refs=('view',))
        self.mark_artifact(view.references['view'], 'view', 'command.view.prepare')
        represented = self.action('render', 'command.product.render',
            {'view': self.box.evidence.bind(view.references['view'])},
            parameters={'format': profile.format}, ports=('product',), refs=('product',))
        representation = represented.references['product']
        self.mark_artifact(representation, 'render', 'command.product.render')
        retained = self.action('retention', 'command.artifact.commit',
            {'material': self.box.evidence.bind(representation), 'destination': 'retained'},
            ports=('reference',), refs=('reference',))
        self.mark_artifact(retained.references['reference'], 'retention', 'command.artifact.commit')
        self.verify_artifact_claims(view.references['view'], representation, retained.references['reference'])
        if self.case.format == 'csv':
            self.verify_csv(retained.outputs['reference'], number=number)
        elif self.case.format == 'xlsx':
            self.verify_xlsx(retained.outputs['reference'], number=number)
        self.report['representation_identity'] = asdict(represented.outputs['product'].identity)
        inputs = {'content': self.box.evidence.bind(content),
            'representation': self.box.evidence.bind(representation),
            'reference': retained.outputs['reference'], 'profile': profile}
        if self.case.kind == 'finite':
            from stratbox.core.publication import assembly
            original, counter_lock = assembly.product_bind, Lock()
            active = peak = attempts = 0
            def counted_bind(*args, **kwargs):
                nonlocal active, peak, attempts
                with counter_lock:
                    active += 1
                    peak, attempts = max(peak, active), attempts + 1
                try:
                    return original(*args, **kwargs)
                finally:
                    with counter_lock:
                        active -= 1
            assembly.product_bind = counted_bind
            try:
                members = self.action('binding', 'operation.benchmark.members',
                    {**inputs, 'keys': tuple(rule.key for rule in requirements.member_rules)},
                    ports=('members',)).outputs['members']
            finally:
                assembly.product_bind = original
            if (len(members) != self.case.members or attempts != self.case.members
                    or any(member.content != content or member.representation != representation for member in members)):
                raise AssertionError('The bounded map did not preserve every exact selected member.')
            self.report['finite_work'] = {'members': len(members), 'binding_attempts': attempts,
                'declared_window': 4, 'observed_peak_active_bindings': peak,
                'distinct_content_occurrences': len({member.content for member in members}),
                'distinct_representation_occurrences': len({member.representation for member in members}),
                'physical_retention_actions': sum(call['action'] == 'command.artifact.commit'
                                                  for call in self.report['calls']),
                'scope': 'Independent exact binding work through the ordinary bounded MapCall; physical formation and retention are shared.'}
        else:
            members = tuple(self.action('binding', 'command.product.bind', {
                **inputs, 'key': rule.key,
            }, ports=('member',)).outputs['member'] for rule in requirements.member_rules)
        return self.seal(requirements, members)

    def verify_csv(self, reference, *, number=0):
        import csv
        from io import StringIO
        with self.phase('csv_numeric_readback'), self.store.open_read(reference.location) as source:
            rows = csv.DictReader(StringIO(source.read().decode('utf-8-sig')))
            if set(rows.fieldnames or ()) != {'period', 'metric', 'subject', 'value'}:
                raise AssertionError('The retained CSV omitted a declared scientific column.')
            count = 0
            for index, row in enumerate(rows):
                if row != {'period': '2026-11', 'metric': 'fixture.value',
                        'subject': str(index), 'value': str(index + number)}:
                    raise AssertionError('A retained CSV scientific cell differs from the original observations.')
                count += 1
            if count != self.case.rows:
                raise AssertionError('The retained CSV has a different observation count.')
            self.report['csv_numeric_readback'] = {'rows': count, 'cells': count * 4,
                'all_selected_cells_equal': True}

    def verify_xlsx(self, reference, *, number=0):
        from openpyxl import load_workbook

        with self.phase('xlsx_numeric_readback'), self.store.open_read(reference.location) as source:
            workbook = load_workbook(source, read_only=True, data_only=False)
            try:
                if workbook.sheetnames != ['observations']:
                    raise AssertionError('The retained workbook has different worksheets.')
                rows = workbook['observations'].iter_rows(values_only=True)
                if next(rows, ()) != ('period', 'metric', 'subject', 'value'):
                    raise AssertionError('The retained workbook has different scientific columns.')
                count = 0
                for index, row in enumerate(rows):
                    if row != ('2026-11', 'fixture.value', str(index), index + number):
                        raise AssertionError('A retained workbook scientific cell differs from the original observations.')
                    count += 1
                if count != self.case.rows:
                    raise AssertionError('The retained workbook has a different observation count.')
                self.report['xlsx_numeric_readback'] = {'rows': count, 'cells': count * 4,
                    'all_selected_cells_equal': True}
            finally:
                workbook.close()

    def seal(self, requirements, members):
        candidate = self.action('assembly', 'command.release.assemble',
            {'requirements': requirements, 'members': members}, refs=('candidate',))
        assessment = self.action('qualification', 'command.product.qualify',
            {'candidate': self.box.evidence.bind(candidate.references['candidate'])},
            ports=('assessment',), refs=('assessment',))
        self.report['product_assessment'] = assessment.outputs['assessment'].outcome
        self.report['product_assessment_detail'] = {
            'complete': assessment.outputs['assessment'].complete,
            'findings': _jsonable(assessment.outputs['assessment'].findings),
            'coverage': _jsonable(assessment.outputs['assessment'].coverage.counts),
            'accepted_reference': _jsonable(assessment.references['assessment']),
        }
        edition = self.action('seal', 'command.product.seal', {
            'candidate': self.box.evidence.bind(candidate.references['candidate']),
            'assessment': self.box.evidence.bind(assessment.references['assessment']),
        }, ports=('edition',), refs=('edition',))
        return SimpleNamespace(requirements=requirements, members=members,
            reference=edition.references['edition'], edition=edition.outputs['edition'],
            candidate=candidate.references['candidate'], assessment=assessment.references['assessment'])

    def reseal(self, previous):
        edition = self.action('seal', 'command.product.seal', {
            'candidate': self.box.evidence.bind(previous.candidate),
            'assessment': self.box.evidence.bind(previous.assessment),
        }, ports=('edition',), refs=('edition',))
        return SimpleNamespace(**{**vars(previous),
            'reference': edition.references['edition'], 'edition': edition.outputs['edition']})

    def transition(self, product, identity, *, operation=None, token=None):
        from stratbox.shared.data.product_lifecycle import ProductPublicationIntent
        token = token or self.box.products.current(product.requirements.slot)
        operation = operation or ('publish' if token.current is None else 'replace')
        return ProductPublicationIntent(identity, operation, product.requirements.slot, token,
            product.reference, 'Controlled benchmark transition.', datetime.now(timezone.utc),
            token.current if operation == 'replace' else None)

    def publish(self, product, identity, **options):
        intent = self.transition(product, identity, **options)
        receipt = self.action('publication', 'command.release.' + intent.operation,
            {'intent': intent}, ports=('publication',)).outputs['publication']
        if receipt.current.current != product.reference:
            raise AssertionError('The actual publication pointer differs from the intended exact edition.')
        return receipt

    def delivery_intent(self, product, *, identity='delivery'):
        from stratbox.core.materials.references import provider_scope
        from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember
        members = tuple(DeliveryMember(member.key, member.artifact,
            f'deliveries/{identity}/member-{index}.{self.case.format}',
            provider_scope(self.store, f'deliveries/{identity}/member-{index}.{self.case.format}'))
            for index, member in enumerate(product.members))
        marker = f'deliveries/{identity}/complete.json'
        return DeliveryIntent(identity, product.reference, product.requirements.expectation, members,
            provider_scope(self.store, 'deliveries'), 'deliveries',
            marker_destination=marker, marker_provider_scope=provider_scope(self.store, marker),
            expected=self.box.products.current(product.requirements.slot),
            evaluated_at=datetime.now(timezone.utc), knowledge_cut=self.owners.evidence.knowledge_cut())

    def read(self, product):
        from stratbox.shared.data.product_lifecycle import ProductAvailabilityRequest, ProductHistoryQuery
        with self.phase('reads'):
            token = self.box.products.current(product.requirements.slot)
            metadata = self.box.products.edition(product.reference)
            manifest = self.box.products.manifest(product.reference, limit=1, max_bytes=65536,
                max_read_bytes=product.requirements.limits.max_bytes)
            if metadata.accepted_use != product.reference:
                raise AssertionError('Compact metadata returned another edition.')
            request = ProductHistoryQuery(product.requirements.slot, cut=self.owners.evidence.knowledge_cut(), limit=4)
            count = pages = size = scans = 0
            while True:
                page = self.box.products.history(request)
                count += len(page.records); pages += 1; size += page.bytes_used; scans += page.scanned
                if page.complete:
                    break
                request = replace(request, cursor=page.cursor)
            if count:
                detail = self.box.products.transition_detail(page.records[-1].transition_id, max_bytes=65536)
                self.box.describe_product(detail, max_bytes=65536)
            availability = self.box.products.availability(ProductAvailabilityRequest(
                product.reference, datetime.now(timezone.utc)))
            self.report['reads'] = {'history_records': count, 'history_pages': pages,
                'history_bytes': size, 'history_scanned': scans, 'current_generation': token.generation,
                'manifest_view_truncated': manifest.get('view_truncated'),
                'availability': [item.status for item in availability]}

    def reopen(self):
        with self.phase('reopen'):
            self.profile.close()
            self.profile = self.open_profile()
            self.connect()


def execute_phased_history(f):
    """Six independently bounded units on one exact durable history state."""
    from stratbox.core.recovery import validate_recovery_package, restore_recovery_package
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.product_lifecycle import ProductHistoryQuery
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    case, report = f.case, f.report
    if tuple(case.budget_units) != HISTORY_BUDGET_UNITS:
        raise ValueError('The phased history case requires its fixed six-unit declaration.')

    def advance(name):
        f.budget_units.advance(name)
        if getattr(f.meter, 'progress', None) is not None:
            f.meter.progress._write()

    product = f.build()
    publication = f.publish(product, 'publication-0')
    references = [product.reference]
    for index in range(1, case.editions):
        product = f.reseal(product)
        references.append(product.reference)
        publication = f.publish(product, f'publication-{index}')
    if (len(set(references)) != case.editions
            or f.owners.store.usage()['product_transitions'] != case.editions):
        raise AssertionError('The exact distinct editions and transition history cardinalities differ.')
    f.read(product)
    if report['reads']['history_records'] != case.editions:
        raise AssertionError('The complete history traversal omitted an edition.')
    f.reopen()
    f.read(product)
    if report['reads']['history_records'] != case.editions:
        raise AssertionError('Cold reopen changed the complete edition history.')
    report['history_state_identity'] = {'stream_id': f.owners.journal.stream_id,
        'ordered_published_editions_sha256': fingerprint(tuple(references)),
        'current_edition': asdict(product.reference), 'current_token': _jsonable(publication.current),
        'candidate': asdict(product.candidate), 'assessment': asdict(product.assessment),
        'core_cut': asdict(f.owners.evidence.knowledge_cut())}

    advance('maintenance')
    with f.phase('retirement_gc'):
        orphan = f.reseal(product)
        f.owners.advance(f.profile.providers['source_state'], max_pages=1000, page_limit=1000)
        try:
            f.owners.store.retire_accepted((references[-1],))
        except ValueError as error:
            if 'retention_protected' not in str(error):
                raise
        else:
            raise AssertionError('The current published edition was retired.')
        if f.owners.store.retire_accepted((orphan.reference,)) != 1:
            raise AssertionError('The unpublished cleanup witness was not retired.')
        f.owners.advance(f.profile.providers['source_state'], max_pages=1000, page_limit=1000)
        abandoned = f.owners.acceptance.prepare_value(('abandoned-preparation', case.name),
            lease_id='history.gc.witness')
        f.owners.acceptance.release_prepared('history.gc.witness')
        collection_pages = []
        for _ in range(64):
            page = f.owners.store.collect_objects(limit=10000)
            collection_pages.append(page)
            if page['scan_complete']:
                break
        else:
            raise AssertionError('The finite incremental collection did not complete.')
        collected = {key: sum(page[key] for page in collection_pages)
            for key in ('objects_deleted', 'objects_scanned', 'bytes_read', 'bytes_reclaimed')}
        collected['scan_complete'] = collection_pages[-1]['scan_complete']
        if collected['objects_deleted'] < 1:
            raise AssertionError('The unreachable preparation witness was not collected.')
        report['retirement_gc'] = {'retired_unpublished_editions': 1,
            'published_current_protected': True, 'abandoned_preparation': _jsonable(abandoned),
            'collection': collected, 'collection_pages': collection_pages}
    report['history_state_identity']['recovery_cut'] = asdict(f.owners.evidence.knowledge_cut())
    report['history_state_identity']['retired_unpublished_edition'] = asdict(orphan.reference)
    providers = {'filestore': f.store, 'datasets': f.profile.providers['datasets']}
    payload_codecs = getattr(f.owners.store, 'payload_codecs', None)
    report['storage'] = storage(f.profile)
    report['physical_live'] = physical(f.root)

    advance('recovery_export')
    with f.phase('recovery_export'):
        manifest = f.profile.export_recovery(f.root/'package')
    report['history_state_identity']['recovery_manifest_sha256'] = fingerprint(manifest)
    advance('recovery_verify')
    with f.phase('recovery_verify'):
        if validate_recovery_package(f.root/'package') != manifest:
            raise AssertionError('The exact history recovery manifest differs.')
    f.profile.close()
    advance('recovery_restore')
    with f.phase('recovery_restore'):
        restored = restore_recovery_package(f.root/'package', f.root/'restored',
            providers=providers, **({'payload_codecs': payload_codecs} if payload_codecs is not None else {}))
    advance('restored_readback')
    try:
        with f.phase('recovery_exact_history_readback'):
            owners = EvidenceOwners.from_restore(restored)
            if (owners.products.product_token(product.requirements.slot) != publication.current
                    or owners.store.usage()['product_editions'] != case.editions+1
                    or not owners.products.product_edition_record(orphan.reference).retired
                    or owners.evidence.value(product.reference, max_bytes=4*MIB) != product.edition
                    or owners.evidence.value(product.candidate, max_bytes=4*MIB).manifest != product.edition.manifest
                    or owners.evidence.value(product.assessment, max_bytes=4*MIB) != product.edition.qualification):
                raise AssertionError('Restoration changed an exact edition, candidate, assessment or retired witness.')
            query = ProductHistoryQuery(product.requirements.slot, cut=owners.evidence.knowledge_cut(), limit=4)
            restored_references, pages = [], 0
            while True:
                page = owners.products.product_history(query)
                restored_references.extend(record.current.current for record in page.records)
                pages += 1
                if page.complete:
                    break
                query = replace(query, cursor=page.cursor)
            if tuple(restored_references) != tuple(references):
                raise AssertionError('Restoration changed an exact ordered publication history member.')
            expected_scopes = {'fixture.product.'+str(i) for i in range(case.source_uses)}
            for item in report['artifact_references']:
                reference = AcceptedUseRef(**item['reference'])
                claims = owners.evidence.qualifications(reference, limit=10000, scan_limit=10000, max_bytes=1024**3)
                if (not claims.complete or len(claims.claims) != case.source_uses
                        or {claim.scope.key for claim in claims.claims} != expected_scopes
                        or len({claim.proof_ref for claim in claims.claims}) != case.source_uses
                        or any(claim.kind != 'artifact_representation' or claim.scope.kind != 'source'
                            or claim.subject.accepted_use != reference
                            or claim.subject.value_identity != reference.value_identity
                            or claim.outcome != 'pass' or claim.proof_ref is None
                            or claim.rule.rule_id != item['producer']+'.artifact_representation'
                            for claim in claims.claims)):
                    raise AssertionError('Restoration changed an exact artifact qualification claim.')
            for member in product.members:
                value = owners.evidence.value(member.content, max_bytes=64*MIB)
                if (fingerprint(value) != report['fixture_identity']['accepted_content_identity']
                        or fingerprint(value.rows) != report['fixture_identity']['row_sha256']
                        or fingerprint(value.source_uses) != report['fixture_identity']['source_uses_identity']
                        or f.store.inspect_file(member.artifact.reference.location).identity != member.artifact.byte_identity):
                    raise AssertionError('Restoration changed scientific content, source identities or retained bytes.')
            report['history_axis'] = {'distinct_editions': len(set(references)),
                'committed_transitions': case.editions, 'scientific_candidates': 1,
                'scientific_assessments': 1, 'physical_representations': 1,
                'additional_retired_unpublished_editions': 1, 'cold_complete_history': True,
                'retirement_gc_and_exact_recovery': True, 'restored_history_records': len(restored_references),
                'restored_history_pages': pages, 'exact_restored_claims_and_scientific_content': True}
    finally:
        restored['providers']['source_state'].close()
        EvidenceOwners.from_restore(restored).store.close()


def execute(fixture):
    f, case, report = fixture, fixture.case, fixture.report
    if case.kind == 'history_shared_phased':
        return execute_phased_history(f)
    if case.kind == 'one_shot':
        content = f.content()
        catalog = f.box.snapshot.actions.definitions
        action = ('operation.product.retain' if report['variant'] == 'current'
                  or 'operation.product.retain' in catalog else 'operation.product.publish')
        retained = f.action('one_shot_retention', action, {
            'dataset': f.box.evidence.bind(content), 'destination': 'retained',
        }, parameters={'format': case.format}, ports=('reference', 'product'))
        report['representation_identity'] = asdict(retained.outputs['reference'].identity)
        if case.format == 'csv':
            f.verify_csv(retained.outputs['reference'])
        elif case.format == 'xlsx':
            f.verify_xlsx(retained.outputs['reference'])
        with f.phase('physical_readback'):
            if f.store.inspect_file(retained.outputs['reference'].location).identity != retained.outputs['reference'].identity:
                raise AssertionError('The retained one-shot bytes differ from the actual receipt.')
        usage = f.owners.store.usage()
        if any(usage.get(key, 0) for key in ('product_editions', 'product_transitions', 'product_delivery_intents')):
            raise AssertionError('One-shot retention created a managed product obligation.')
        report['guarantees'] = {'managed_records': 0, 'exact_retained_bytes': True}
        return
    if case.kind == 'archive':
        from stratbox.shared.data.materials.carriers import Material
        from stratbox.shared.data.expectations import MemberKey
        from stratbox.shared.data.product_lifecycle import ProductContract, ProductMemberRule, ProductPublicationPolicy, ProductScope, RepresentationProfile
        from stratbox.shared.data.qualifications import ScopeRef
        archived = f.action('archive_formation', 'operation.archive.retain', {
            'members': tuple({'name': f'member-{index}.bin', 'material': Material((str(index)*1024).encode())}
                for index in range(case.members)), 'destination': 'archives',
        }, ports=('reference',), refs=('reference',))
        profile = RepresentationProfile('fixture.archive', 'zip', 'application/zip',
            'command.artifact.commit', intended_use='originals')
        product_id = 'adhoc:benchmark.archive'
        contract = ProductContract(product_id, '1', 'fixed_scope', (
            ProductMemberRule(MemberKey('product_content', product_id, (('role', 'archive'),)),
                'archive', ('data.immutable_material_ref',), representation_profile_id=profile.profile_id),
        ), (profile,), ProductPublicationPolicy(require_current=False), required_roles=('archive',))
        scope = ProductScope(product_id, 'fixed_scope', (), 'selected', ScopeRef('originals', product_id), knowledge_policy='pinned')
        requirements = contract.requirements(scope, f.box.snapshot.identity)
        exact = f.box.evidence.bind(archived.references['reference'])
        member = f.action('binding', 'command.product.bind', {'content': exact, 'representation': exact,
            'reference': archived.outputs['reference'], 'key': requirements.member_rules[0].key,
            'profile': profile}, ports=('member',)).outputs['member']
        product = f.seal(requirements, (member,))
    else:
        product = f.build()
    if case.kind in {'same_slot', 'independent_slots'}:
        other = f.build(number=1, product_id='adhoc:benchmark.other' if case.kind == 'independent_slots'
                        else product.requirements.scope.product_id)
        intents = (f.transition(product, 'writer-a'), f.transition(other, 'writer-b'))
        with f.phase('publication_race'):
            def invoke(intent):
                with f.box.invoke('command.release.publish', inputs={'intent': intent}) as result:
                    return {'outcome': result.outcome, 'diagnostics': [item.code for item in result.diagnostics]}
            with ThreadPoolExecutor(max_workers=2) as workers:
                results = tuple(workers.map(invoke, intents))
        successes = sum(item['outcome'] == 'succeeded' for item in results)
        expected = 2 if case.kind == 'independent_slots' else 1
        if successes != expected or f.owners.store.usage()['product_transitions'] != expected:
            raise AssertionError('Concurrent publication violated exact CAS cardinality.')
        if f.meter.counts['publication_race']['physical_calls_while_journal_locked']:
            raise AssertionError('A physical provider ran while the canonical journal lock was held.')
        report['race'] = {'writers': 2, 'successful_transitions': successes, 'results': results,
                          'external_physical_calls_under_journal_lock': 0}
        return
    if case.kind == 'publication_reconcile':
        original = f.owners.backend._commit_product_transition
        def lose_ack(*args, **kwargs):
            original(*args, **kwargs)
            raise OSError('Injected loss after an actual committed transition.')
        intent = f.transition(product, 'lost-ack')
        f.owners.backend._commit_product_transition = lose_ack
        try:
            f.action('publication', 'command.release.publish', {'intent': intent}, allowed=('unknown',))
        finally:
            f.owners.backend._commit_product_transition = original
        f.action('publication_reconciliation', 'command.release.reconcile', {'intent': intent}, ports=('publication',))
        if f.owners.store.usage()['product_transitions'] != 1:
            raise AssertionError('Reconciliation created another publication transition.')
        report['guarantees'] = {'canonical_transitions': 1, 'settled_without_second_commit': True}
        f.read(product)
        return
    publication = f.publish(product, 'publication-0')
    if case.kind == 'delivery_fanout':
        from stratbox.core.publication import delivery as delivery_module
        original_copy = delivery_module.copy_named
        copies = []
        def counted_copy(value, named, context, **options):
            copies.append(named.destination)
            return original_copy(value, named, context, **options)
        delivery_module.copy_named = counted_copy
        try:
            intent = None
            for number in range(case.destinations):
                intent = f.delivery_intent(product, identity='destination-' + str(number))
                f.action('delivery', 'operation.delivery.deliver', {'intent': intent})
                receipt = f.box.products.delivery(intent.delivery_id).receipt
                if receipt.outcome != 'confirmed':
                    raise AssertionError('The destination did not receive a confirmed exact edition.')
                for member in intent.members:
                    if f.store.inspect_file(member.destination).identity != member.artifact.byte_identity:
                        raise AssertionError('A destination differs from the declared exact member bytes.')
            before_repeat = len(copies)
            outcomes = f.owners.store.usage()['product_delivery_outcomes']
            if case.repeat_delivery:
                f.action('delivery_repeat', 'operation.delivery.deliver', {'intent': intent})
                if (f.meter.counts['delivery_repeat']['file_stream_write_bytes']
                        or f.owners.store.usage()['product_delivery_outcomes'] != outcomes):
                    raise AssertionError('Exact-intent redelivery created a new physical write or canonical outcome.')
                if any(key.startswith('encode_attempts:') for key in f.meter.scientific_counts['delivery_repeat']):
                    raise AssertionError('Exact-intent redelivery reencoded a scientific carrier.')
            report['delivery_fanout'] = {'destinations': case.destinations,
                'scientific_candidates': 1, 'representations': 1,
                'initial_copy_named_calls': before_repeat,
                'repeat_copy_named_calls': len(copies) - before_repeat,
                'repeat_physical_write_bytes': f.meter.counts['delivery_repeat']['file_stream_write_bytes'],
                'confirmed_intents': f.owners.store.usage()['product_delivery_intents'],
                'exact_member_readback': True}
        finally:
            delivery_module.copy_named = original_copy
        f.read(product)
        return
    if case.kind == 'history_shared':
        references = [product.reference]
        for index in range(1, case.editions):
            product = f.reseal(product)
            references.append(product.reference)
            publication = f.publish(product, f'publication-{index}')
        if len(set(references)) != case.editions:
            raise AssertionError('Resealing reused an edition occurrence instead of creating exact distinct editions.')
        if f.owners.store.usage()['product_transitions'] != case.editions:
            raise AssertionError('The canonical transition history has a different cardinality.')
        f.read(product)
        if report['reads']['history_records'] != case.editions:
            raise AssertionError('The complete history page traversal omitted an edition.')
        with f.phase('retirement_gc'):
            orphan = f.reseal(product)
            f.owners.advance(f.profile.providers['source_state'], max_pages=1000, page_limit=1000)
            try:
                f.owners.store.retire_accepted((references[-1],))
            except ValueError as error:
                if 'retention_protected' not in str(error):
                    raise
            else:
                raise AssertionError('The current published edition was retired.')
            if f.owners.store.retire_accepted((orphan.reference,)) != 1:
                raise AssertionError('The unpublished cleanup witness was not retired.')
            f.owners.advance(f.profile.providers['source_state'], max_pages=1000, page_limit=1000)
            abandoned = f.owners.acceptance.prepare_value(('abandoned-preparation', case.name),
                lease_id='history.gc.witness')
            f.owners.acceptance.release_prepared('history.gc.witness')
            collection_pages = []
            for _ in range(64):
                page = f.owners.store.collect_objects(limit=10000)
                collection_pages.append(page)
                if page['scan_complete']:
                    break
            else:
                raise AssertionError('The finite incremental collection did not complete.')
            collected = {key: sum(page[key] for page in collection_pages)
                for key in ('objects_deleted', 'objects_scanned', 'bytes_read', 'bytes_reclaimed')}
            collected['scan_complete'] = collection_pages[-1]['scan_complete']
            if collected['objects_deleted'] < 1:
                raise AssertionError('The unreachable preparation witness was not collected.')
            report['retirement_gc'] = {'retired_unpublished_editions': 1,
                'published_current_protected': True, 'abandoned_preparation': _jsonable(abandoned),
                'collection': collected, 'collection_pages': collection_pages}
        f.reopen()
        f.read(product)
        if report['reads']['history_records'] != case.editions:
            raise AssertionError('Cold reopen changed the complete edition history.')
        from stratbox.core.recovery import validate_recovery_package, restore_recovery_package
        with f.phase('recovery_export'):
            manifest = f.profile.export_recovery(f.root/'package')
        with f.phase('recovery_verify'):
            if validate_recovery_package(f.root/'package') != manifest:
                raise AssertionError('The exact history recovery manifest differs.')
        providers = {'filestore': f.store, 'datasets': f.profile.providers['datasets']}
        payload_codecs = getattr(f.owners.store, 'payload_codecs', None)
        report['storage'] = storage(f.profile)
        report['physical_live'] = physical(f.root)
        f.profile.close()
        with f.phase('recovery_restore'):
            restored = restore_recovery_package(f.root/'package', f.root/'restored',
                providers=providers, **({'payload_codecs': payload_codecs} if payload_codecs is not None else {}))
        try:
            owners = EvidenceOwners.from_restore(restored)
            if owners.products.product_token(product.requirements.slot) != publication.current:
                raise AssertionError('History restoration changed the exact current edition.')
            if owners.store.usage()['product_editions'] != case.editions + 1:
                raise AssertionError('Restoration changed historical edition membership.')
            restored_body = owners.evidence.value(product.reference, max_bytes=4*1024**2)
            if restored_body != product.edition:
                raise AssertionError('The restored exact current scientific edition differs.')
            report['history_axis'] = {'distinct_editions': len(set(references)),
                'committed_transitions': case.editions, 'scientific_candidates': 1,
                'scientific_assessments': 1, 'physical_representations': 1,
                'additional_retired_unpublished_editions': 1,
                'cold_complete_history': True, 'retirement_gc_and_exact_recovery': True}
        finally:
            restored['providers']['source_state'].close()
            EvidenceOwners.from_restore(restored).store.close()
        return
    if case.kind in {'history', 'cycles'}:
        for index in range(1, case.editions):
            product = f.build(number=index)
            publication = f.publish(product, f'publication-{index}')
            if case.kind == 'cycles' and index % 20 == 0:
                f.reopen()
                if f.box.products.current(product.requirements.slot) != publication.current:
                    raise AssertionError('Reopen changed the exact current token.')
        with f.phase('retention_protection'):
            try:
                f.owners.store.retire_accepted((product.reference,))
            except ValueError as error:
                if 'retention_protected' not in str(error):
                    raise
            else:
                raise AssertionError('The current exact edition was retired.')
        report['guarantees'] = {'editions': case.editions, 'protected_current': True,
                              'reopens': (case.editions-1)//20 if case.kind == 'cycles' else 0}
    elif case.kind == 'quota':
        intent = f.transition(product, 'withdraw-over-quota', operation='withdraw')
        refused = f.action('quota_boundary', 'command.release.withdraw', {'intent': intent}, allowed=('failed',))
        if f.box.products.current(product.requirements.slot) != publication.current or f.owners.store.usage()['product_transitions'] != 1:
            raise AssertionError('Quota refusal left a partial canonical transition.')
        report['expected_refusal'] = {'diagnostics': refused.codes, 'pointer_unchanged': True,
                                     'profile': {'max_product_transitions': 1}}
    elif case.kind in {'delivery', 'delivery_reconcile', 'archive'}:
        from stratbox.core.publication import delivery as delivery_module
        intent = f.delivery_intent(product)
        copy = delivery_module.copy_named
        copies = []
        def actual_copy(value, named, context, **options):
            result = copy(value, named, context, **options)
            copies.append(named.destination)
            if case.kind == 'delivery_reconcile' and named.destination == intent.members[len(intent.members)//2].destination:
                raise OSError('Injected loss after the actual conditional physical write.')
            return result
        delivery_module.copy_named = actual_copy
        try:
            f.action('delivery', 'operation.delivery.deliver', {'intent': intent},
                     allowed=('unknown',) if case.kind == 'delivery_reconcile' else ('succeeded',))
        finally:
            delivery_module.copy_named = copy
        observed = f.box.products.delivery(intent.delivery_id)
        if case.kind == 'delivery_reconcile':
            if observed.receipt.outcome != 'unknown':
                raise AssertionError('The lost acknowledgment was promoted to delivery success.')
            with f.phase('pending_evidence'):
                if not f.owners.backend._db.execute("SELECT 1 FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?", (intent.delivery_id,)).fetchone():
                    raise AssertionError('The unknown delivery lost its retention root.')
            for member, outcome in zip(intent.members, observed.receipt.members):
                if outcome.status == 'unknown':
                    f.action('delivery_reconciliation', 'command.delivery.reconcile',
                        {'intent': intent, 'member': member}, ports=('outcome',))
            f.action('delivery_aggregation', 'command.delivery.aggregate',
                     {'intent': intent, 'outcomes': ()}, ports=('delivery',))
        receipt = f.box.products.delivery(intent.delivery_id).receipt
        if receipt.outcome != 'confirmed':
            raise AssertionError('The measured physical delivery did not become confirmed.')
        with f.phase('physical_readback'):
            for member in intent.members:
                if f.store.inspect_file(member.destination).identity != member.artifact.byte_identity:
                    raise AssertionError('Readback differs from the exact declared member bytes.')
        if case.format == 'xlsx':
            from openpyxl import load_workbook
            with f.phase('xlsx_numeric_readback'), f.store.open_read(intent.members[0].destination) as source:
                workbook = load_workbook(source, read_only=True, data_only=True)
                try:
                    if workbook.sheetnames != ['observations']:
                        raise AssertionError('Delivered XLSX sheet structure differs from the declared representation.')
                    rows = workbook['observations'].iter_rows(values_only=True)
                    if next(rows) != ('period', 'metric', 'subject', 'value'):
                        raise AssertionError('Delivered XLSX columns differ from the selected numerical fixture.')
                    row_count = 0
                    for index, row in enumerate(rows):
                        if row != ('2026-11', 'fixture.value', str(index), index):
                            raise AssertionError('Delivered XLSX numerical cells differ from the original observations.')
                        row_count += 1
                    if row_count != case.rows:
                        raise AssertionError('Delivered XLSX row count differs from the original observations.')
                    report['xlsx_numeric_readback'] = {'rows': row_count, 'cells': 4*row_count,
                                                       'all_selected_cells_equal': True}
                finally:
                    workbook.close()
        report['delivery'] = {'members': len(intent.members), 'initial_actual_copy_calls': len(copies),
            'member_bytes': sum(member.artifact.byte_identity.size for member in intent.members),
            'outcome': receipt.outcome, 'marker': bool(receipt.marker_effect_id),
            'canonical_outcomes': f.owners.store.usage()['product_delivery_outcomes']}
        if f.box.products.current(product.requirements.slot) != publication.current:
            raise AssertionError('Physical delivery changed canonical publication.')
    elif case.kind == 'recovery':
        from stratbox.core.recovery import restore_recovery_package, validate_recovery_package
        from stratbox.shared.data.codecs.identity import fingerprint
        f.read(product)
        intent = f.delivery_intent(product)
        f.action('pending_registration', 'command.delivery.prepare', {'intent': intent})
        with f.phase('recovery_export'):
            manifest = f.profile.export_recovery(f.root/'package')
        with f.phase('recovery_verify'):
            if validate_recovery_package(f.root/'package') != manifest:
                raise AssertionError('Recovery verification changed the package manifest.')
        providers = {'filestore': f.store, 'datasets': f.profile.providers['datasets']}
        payload_codecs = getattr(f.owners.store, 'payload_codecs', None)
        report['physical_live'] = physical(f.root)
        f.profile.close()
        with f.phase('recovery_restore'):
            restored = restore_recovery_package(f.root/'package', f.root/'restored',
                providers=providers, **({'payload_codecs': payload_codecs} if payload_codecs is not None else {}))
        try:
            owners = EvidenceOwners.from_restore(restored)
            if owners.products.product_token(product.requirements.slot) != publication.current:
                raise AssertionError('Restoration changed the exact publication pointer.')
            with f.phase('recovery_exact_scientific_readback'):
                edition = owners.evidence.value(product.reference, max_bytes=64*MIB)
                if edition != product.edition:
                    raise AssertionError('Restoration changed the exact sealed scientific edition.')
                for member in edition.manifest.members:
                    value = owners.evidence.value(member.content, max_bytes=64*MIB)
                    identity = report['fixture_identity']
                    if (fingerprint(value) != identity['accepted_content_identity']
                            or fingerprint(value.rows) != identity['row_sha256']
                            or fingerprint(value.source_uses) != identity['source_uses_identity']):
                        raise AssertionError('Restored scientific content, numerical rows or source vector differs.')
                    if f.store.inspect_file(member.artifact.reference.location).identity != member.artifact.byte_identity:
                        raise AssertionError('Restored exact member names different retained representation bytes.')
            pending = owners.products.product_delivery(intent.delivery_id)
            if pending.receipt is not None or any(f.store.exists(member.destination) for member in intent.members):
                raise AssertionError('Restoration silently completed a pending physical delivery.')
            report['recovery'] = {'pending_retained': True, 'pointer_exact': True,
                                  'exact_edition_content_rows_sources_and_artifact': True,
                                  'scientific_rows': case.rows,
                                  'package_bytes': physical(f.root/'package')['total_bytes']}
            report['storage'] = {'canonical': owners.store.usage(),
                                 'ledger': _db_state(owners.backend._db)}
        finally:
            restored['providers']['source_state'].close()
            EvidenceOwners.from_restore(restored).store.close()
        return
    f.read(product)


def run_sample(repository, case, variant, *, allocations=True, output=None):
    sys.path.insert(0, str(repository/'src'))
    import stratbox
    from stratbox.shared.build import implementation_identity
    if not Path(stratbox.__file__).resolve().is_relative_to(repository/'src'):
        raise RuntimeError('The selected source checkout did not own imports.')
    source_before = source_digest(repository)
    report = {'schema': 'stratbox.product-benchmark-sample/1', 'case': asdict(case), 'variant': variant,
        'started_at': datetime.now(timezone.utc).isoformat(), 'source_before_sha256': source_before,
        'build_identity': implementation_identity(), 'commit': git(repository, 'rev-parse', 'HEAD'),
        'package_version': stratbox.__version__, 'python': platform.python_version(),
        'harness_sources': harness_sources(),
        'environment': environment(),
        'platform': platform.platform(), 'allocation_tracking': allocations, 'calls': [], 'phase_ms': {},
        'qualification_scope': {'canonical_control_plane': True,
            'exact_synthetic_numerical_source_and_representation_content': True,
            'positive_economic_scientific_qualification_required': False,
            'reason': 'The controlled fixture uses an empty DomainCatalog; its member contract requires exact type/profile/selected scope and no economic scientific qualification.'},
        'profile': 'Default LocalProfile/execution limits; product proof allowance is explicit in case/product_limits; the quota case reduces its transition allowance.',
        'outcome': 'not_started'}
    io_before, cpu_before = _proc_io(), resource.getrusage(resource.RUSAGE_SELF)
    if allocations:
        tracemalloc.start(1)
    started = perf_counter()
    budget_units = FixedBudgetUnits(case.budget_units, case.timeout) if case.budget_units else None
    if budget_units is not None:
        report['budget_units'] = budget_units.state
        report['budget_scope'] = ('Six fixed independent units on the same exact durable history; '
            'the complete core build/seal/publish/history/reopen route is one unit. '
            'Each unit is bounded by the declared timeout; total round trip remains reported.')
    retained_profile = output.with_suffix('.profile') if output is not None else None
    with ProductMeasurements() as meter, sample_directory(retained_profile) as root, ExitStack() as observations:
        fixture = None
        if output is not None:
            progress_path = output.with_suffix('.progress.json')
            meter.progress = observations.enter_context(WorkerProgress(progress_path,
                report=report, meter=meter, profile_root=root))
            report['surviving_observations'] = {'progress_path': str(progress_path),
                'profile_root': str(root), 'stack_path': str(meter.progress.stack_path)}
        try:
            setup_started = perf_counter()
            fixture = Fixture(root, case, meter, report)
            fixture.budget_units = budget_units
            report['phase_ms']['profile_setup'] = (perf_counter()-setup_started)*1000
            report['storage_before'] = storage(fixture.profile)
            report['physical_before'] = physical(root)
            execute(fixture)
            report['outcome'] = 'completed'
        except SampleTimeout:
            report.update(outcome='timed_out', error={
                'message': 'The explicit sample time limit expired; completed phases and durable state were captured.',
                'timeout_seconds': case.timeout})
        except RouteRefusal as error:
            report.update(outcome='bounded_refusal' if any(
                part in code for code in error.codes for part in ('limit', 'capacity', 'budget')) else 'refused',
                refusal={'action': error.action, 'run_outcome': error.outcome, 'codes': error.codes})
        except Exception as error:
            code = getattr(error, 'code', None)
            bounded = isinstance(code, str) and any(word in code for word in ('limit', 'capacity', 'budget'))
            declared_maximum = report.get('product_limits', {}).get('max_members')
            declared_limit = (code == 'product.contract_invalid' and declared_maximum is not None
                              and case.members > declared_maximum)
            report.update(outcome='bounded_refusal' if bounded or declared_limit else 'failed',
                error={'type': type(error).__name__, 'code': code, 'message': str(error)[:2000],
                       'traceback': traceback.format_exc()[-12000:]})
            if declared_limit:
                report['refusal_scope'] = (f'Requested membership exceeds the unchanged '
                    f'ProductLimits.max_members={declared_maximum} default at declaration admission.')
        finally:
            meter.phase = 'measurement'
            if fixture is not None:
                if 'storage' not in report:
                    try:
                        report['storage'] = storage(fixture.profile)
                    except Exception as error:
                        report['storage_measurement_error'] = str(error)
                if 'refusal_scope' in report and 'canonical' in report.get('storage', {}):
                    usage = report['storage']['canonical']
                    remaining = {key: usage.get(key, 0) for key in ('product_editions', 'product_slots',
                        'product_transitions', 'product_delivery_intents', 'product_delivery_outcomes')}
                    report['guarantees'] = {'managed_partial_state': remaining,
                        'zero_managed_partial_state': not any(remaining.values())}
                    if any(remaining.values()):
                        report.update(outcome='failed', error={'message': 'Declaration refusal left managed partial state.'})
                report.setdefault('physical_live', physical(root))
                fixture.profile.close()
            report['physical_closed'] = physical(root)
            report['instrumentation'] = meter.report()
    report['end_to_end_ms'] = (perf_counter()-started)*1000
    report['pipeline_ms'] = sum(call['prepare_ms']+call['run_ms'] for call in report['calls'])
    report['python_peak_bytes'] = tracemalloc.get_traced_memory()[1] if allocations else None
    if allocations:
        tracemalloc.stop()
    cpu_after = resource.getrusage(resource.RUSAGE_SELF)
    report['rss_peak_bytes'] = cpu_after.ru_maxrss*(1024 if sys.platform != 'darwin' else 1)
    report['cpu_seconds'] = cpu_after.ru_utime+cpu_after.ru_stime-cpu_before.ru_utime-cpu_before.ru_stime
    report['process_io_delta'] = _difference(io_before, _proc_io())
    physical_live = report.get('physical_live', report['physical_closed'])
    report['profile_physical_bytes'] = physical_live['total_bytes']
    report['ledger_database_bytes'] = physical_live['ledger_files'].get('profile/journal/ledger.sqlite', 0)
    report['ledger_wal_bytes'] = physical_live['ledger_files'].get('profile/journal/ledger.sqlite-wal', 0)
    report['proof_object_bytes'] = report.get('storage', {}).get('canonical', {}).get('object_bytes')
    phase_counts = report['instrumentation']['counts_by_phase']
    report['file_stream_write_bytes'] = sum(counts.get('file_stream_write_bytes', 0) for counts in phase_counts.values())
    report['verified_file_read_bytes'] = sum(counts.get('verified_file_read_bytes', 0) for counts in phase_counts.values())
    report['source_after_sha256'] = source_digest(repository)
    report['source_unchanged'] = source_before == report['source_after_sha256']
    report['finished_at'] = datetime.now(timezone.utc).isoformat()
    if budget_units is not None and report['outcome'] == 'completed':
        budget_units.complete()
        if getattr(meter, 'progress', None) is not None:
            meter.progress._write()
    report['measurement_limits'] = [
        'Controlled selected table and count shapes establish no publisher certification.',
        'Provider stream bytes and successful identity-inspection bytes count actual instrumented reads; failed partial inspections can add uncounted read bytes.',
        'Process I/O is reported separately; SQLite internal sync calls are absent from Python fsync counters.',
        'Function cumulative times overlap; phase wall times and end-to-end wall time are separate.',
        'Pipeline time sums directly requested Action preparation/execution; the concurrent race has its separate wall phase.',
        'No independent compute/queue-wait attribution is claimed.',
        'Scientific attribution adds one exact carrier fingerprint per encoding attempt; its cost is part of this instrumented capture.',
        'Process I/O includes the measurement progress sidecar; profile physical sizes exclude that sidecar.',
        'Large-proof cases explicitly admit a 64 MiB product proof scope; unchanged-default refusal attempts remain separate cases.',
    ]
    return report


QUALIFICATION_MAP = {
    'PL-B01': {'existing_script': 'scripts/benchmark_state_evidence.py', 'scope': 'W01-small paired workload remains separate; this harness adds a paired one-shot retention case.'},
    'PL-B02': {'existing_script': 'scripts/benchmark_state_evidence.py', 'scope': 'W02-ports-3 and W03-sources-50 require their unchanged native paired capture.'},
    'PL-B03': {'scope': 'Actual controlled 100k row one-shot and managed/XLSX routes with exact readback. Named large-proof cases explicitly admit 64 MiB proofs; unchanged-default attempts remain independently visible.'},
    'PL-B04': {'existing_script': 'scripts/benchmark_lifecycle_evidence.py', 'scope': 'Actual managed source-use vector scales plus the existing canonical basis/index probes.'},
    'PL-B05': {'scope': 'Actual member binding, independent assembly, qualification and sealing; default refusals remain visible.'},
    'PL-B06': {'scope': 'Actual accepted editions, conditional transitions and bounded canonical history pages.'},
    'PL-B07': {'scope': 'Finite 58/93/197-member count shapes through an ordinary bounded MapCall, measured actual concurrent binding, shared physical formation/retention and exact membership; no publisher refresh SLA.'},
    'PL-B08': {'scope': 'Real copies and exact byte readback; large XLSX and multi-member archive attempts are in the scale matrix.'},
    'PL-B09': {'existing_script': 'scripts/benchmark_lifecycle_evidence.py', 'scope': 'Existing actual canonical fanout/depth impact workloads; execute and attach separately.'},
    'PL-B10': {'tests': ['tests/core_target/products/test_publication_ledger.py::test_two_same_token_writers_produce_one_publication'], 'scope': 'Actual same-slot/independent-slot races, measured lock wait/hold and physical-provider calls while the journal lock is held.'},
    'PL-B11': {'scope': '120 actual build/publication cycles with reopen and current-root protection; historical retirement latency is separately qualified.'},
    'PL-B12': {'scope': 'Actual writes with one lost acknowledgment, durable pending state and exact reconciliation without resending that member.'},
    'PL-B13': {'tests': ['tests/core_target/products/test_publication_ledger.py::test_transaction_failure_leaves_no_pointer_history_root_or_usage_prefix', 'tests/core_target/products/test_publication_ledger.py::test_transition_capacity_refusal_preserves_slot_and_service_truth'], 'scope': 'Actual transition quota refusal. Other record/proof/object/free-space dimensions require their independent native negative tests.'},
    'PL-B14': {'scope': 'Actual export, verification and fenced restoration of an exact current edition and pending delivery.'},
    'PL-B15': {'scope': 'Original publisher archives and optional real SORS fixtures require an explicit external-input capture; synthetic shapes do not substitute.', 'external_input_required': True},
}


def numeric_summary(samples, key):
    values = [sample[key] for sample in samples if isinstance(sample.get(key), (int, float))]
    return {'count': len(values), 'median': statistics.median(values), 'min': min(values),
            'max': max(values)} if values else None


def capture(args):
    repository = args.repository.resolve()
    selected = tuple(case for case in cases(args.matrix) if not args.case or case.name in args.case)
    if not selected or args.case and set(args.case) - {case.name for case in cases(args.matrix)}:
        raise ValueError('Select existing case names within the requested matrix.')
    if args.quick:
        selected = tuple(replace(case, samples=1, warmups=0,
            sampling_reason='Explicit --quick development capture: one sample, no statistical claim.') for case in selected)
    elif args.samples is not None or args.warmups is not None:
        selected = tuple(replace(case, samples=args.samples if args.samples is not None else case.samples,
            warmups=args.warmups if args.warmups is not None else case.warmups,
            sampling_reason='Explicit independent process sample count.') for case in selected)
    if args.output.exists():
        raise FileExistsError('Native evidence already exists; choose a fresh --output path.')
    sample_root = args.output.parent/(args.output.stem+'.samples')
    sample_root.mkdir(parents=True, exist_ok=False)
    source_before, harness = source_digest(repository), harness_sources()
    variant_sources = {'current': source_before}
    if args.baseline is not None:
        variant_sources['baseline'] = source_digest(args.baseline.resolve())
    reports = []
    for case in selected:
        variants = [('current', repository)]
        if args.baseline is not None and case.kind == 'one_shot':
            variants.insert(0, ('baseline', args.baseline.resolve()))
        for variant, checkout in variants:
            for role, count in (('warmup', case.warmups), ('measured', case.samples)):
                for index in range(count):
                    path = sample_root/f'{case.name}.{variant}.{role}.{index}.json'
                    command = [sys.executable, str(Path(__file__).resolve()), '--worker',
                        '--repository', str(checkout), '--fixture', json.dumps(asdict(case)),
                        '--variant', variant, '--output', str(path)]
                    if args.no_allocations:
                        command.append('--no-allocations')
                    started = perf_counter()
                    process = subprocess.Popen(command, cwd=checkout, stdout=subprocess.PIPE,
                                               stderr=subprocess.PIPE, text=True)
                    try:
                        watchdog = None
                        if case.budget_units:
                            stdout, stderr, watchdog = wait_for_budgeted_worker(process,
                                path.with_suffix('.progress.json'), case.budget_units, case.timeout, started)
                        else:
                            stdout, stderr = process.communicate(timeout=case.timeout)
                        native = json.loads(path.read_text()) if path.is_file() else {
                            'outcome': 'failed', 'error': {'message': stderr[-12000:]}, 'case': asdict(case), 'variant': variant}
                        native['exit_code'] = process.returncode
                        if watchdog is not None:
                            native['budget_watchdog'] = watchdog
                    except subprocess.TimeoutExpired as timeout_error:
                        if hasattr(signal, 'SIGUSR1'):
                            process.send_signal(signal.SIGUSR1)
                        process.terminate()
                        try:
                            stdout, stderr = process.communicate(timeout=30)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            stdout, stderr = process.communicate()
                        native = json.loads(path.read_text()) if path.is_file() else {
                            'outcome': 'timed_out', 'case': asdict(case), 'variant': variant,
                            'error': {'message': 'The explicit sample time limit expired.', 'timeout_seconds': case.timeout,
                                      'stdout_tail': stdout[-12000:], 'stderr_tail': stderr[-12000:]}}
                        native['exit_code'] = process.returncode
                        native['outcome'] = 'timed_out'
                        native['timeout_settlement_grace_seconds'] = 30
                        if hasattr(timeout_error, 'budget_watchdog'):
                            native['budget_watchdog'] = timeout_error.budget_watchdog
                        progress = path.with_suffix('.progress.json')
                        if progress.is_file():
                            native['last_observation'] = json.loads(progress.read_text())
                        profile_root = path.with_suffix('.profile')
                        if profile_root.is_dir():
                            native['cold_committed_prefix'] = cold_prefix(profile_root)
                        native['termination'] = {'requested': True, 'exit_code': process.returncode,
                            'forced_kill': process.returncode == -getattr(signal, 'SIGKILL', 9)}
                    native.update(sample_role=role, sample_index=index, parent_elapsed_ms=(perf_counter()-started)*1000,
                                  command=command, sample_path=str(path.relative_to(args.output.parent)))
                    atomic_json(path, native)
                    native['sample_sha256'] = sha256(path.read_bytes()).hexdigest()
                    reports.append(native)
                    print(f'{case.name} {variant} {role} {index}: {native["outcome"]}', flush=True)
    summaries = []
    for case in selected:
        for variant in sorted({item['variant'] for item in reports if item['case']['name'] == case.name}):
            measured = [item for item in reports if item['case']['name'] == case.name
                        and item['variant'] == variant and item['sample_role'] == 'measured']
            summaries.append({'case': asdict(case), 'variant': variant,
                'outcomes': dict(Counter(item['outcome'] for item in measured)),
                'metrics': {key: numeric_summary(measured, key) for key in
                    ('end_to_end_ms', 'pipeline_ms', 'python_peak_bytes', 'rss_peak_bytes', 'cpu_seconds',
                     'profile_physical_bytes', 'ledger_database_bytes', 'ledger_wal_bytes',
                     'proof_object_bytes', 'file_stream_write_bytes', 'verified_file_read_bytes')},
                'phase_ms': {phase: numeric_summary([item['phase_ms'] for item in measured if 'phase_ms' in item], phase)
                    for phase in sorted({phase for item in measured for phase in item.get('phase_ms', {})})}})
    comparisons, costs = [], []
    for case in selected:
        pair = {row['variant']: row for row in summaries if row['case']['name'] == case.name}
        if set(pair) != {'baseline', 'current'}:
            continue
        samples = {variant: [item for item in reports if item['case']['name'] == case.name
            and item['variant'] == variant and item['sample_role'] == 'measured'] for variant in pair}
        complete = all(item['outcome'] == 'completed' for group in samples.values() for item in group)
        signatures = {variant: {(item.get('fixture_identity', {}).get('row_sha256'),
            item.get('fixture_identity', {}).get('source_uses_identity'),
            json.dumps(item.get('representation_identity'), sort_keys=True)) for item in group}
            for variant, group in samples.items()}
        narrow_equal = complete and signatures['baseline'] == signatures['current'] and len(signatures['current']) == 1
        full = {variant: {item.get('fixture_identity', {}).get('accepted_content_identity') for item in group}
                for variant, group in samples.items()}
        comparisons.append({'case': case.name, 'native_completed': complete,
            'exact_rows_sources_and_representation_equal': narrow_equal,
            'full_accepted_content_comparator': complete and full['baseline'] == full['current'] and len(full['current']) == 1,
            'comparison_scope': 'Exact numerical rows, source-use vector and representation bytes; accepted occurrences and physical scopes are independently identified.'})
        if narrow_equal:
            for metric, before in pair['baseline']['metrics'].items():
                after = pair['current']['metrics'][metric]
                if before and after and before['median'] > 0:
                    delta = after['median']-before['median']; ratio = delta/before['median']
                    if ratio > .15:
                        costs.append({'case': case.name, 'metric': metric, 'baseline': before, 'current': after,
                            'absolute_delta': delta, 'relative_delta': ratio, 'status': 'open_release_owner_decision',
                            'attribution': 'Unknown; measured nested call counters and phase timings are available.',
                            'mitigation': 'Profile the exact flagged phase while preserving its functional and evidence obligations.'})
    coverage = []
    for criterion, mapping in QUALIFICATION_MAP.items():
        matching = [row for row in summaries if row['case']['criterion'] == criterion and row['variant'] == 'current']
        coverage.append({'criterion': criterion, **mapping, 'measured_cases': [row['case']['name'] for row in matching],
            'status': 'measured_scope' if matching else 'external_input_required' if mapping.get('external_input_required')
                      else 'separate_evidence_required',
            'native_outcomes': {row['case']['name']: row['outcomes'] for row in matching},
            'test_references_are_execution_claims': False})
    unchanged = (source_before == source_digest(repository) and harness == harness_sources()
                 and (args.baseline is None or variant_sources['baseline'] == source_digest(args.baseline.resolve())))
    valid = all(item.get('source_unchanged') and item['outcome'] in {'completed', 'bounded_refusal', 'refused'}
                and item.get('source_before_sha256') == variant_sources[item['variant']]
                and item.get('harness_sources') == harness
                for item in reports)
    report = {'schema': 'stratbox.product-benchmark/1', 'status': 'measured' if unchanged and valid else 'incomplete',
        'source_sha256': source_before, 'source_unchanged': unchanged, 'harness_sources': harness,
        'variant_source_sha256': variant_sources,
        'sample_policy': ('Development only' if args.quick else
                          'Per-case independent warmup and measured sample counts.'),
        'samples': reports, 'cases': summaries, 'comparisons': comparisons, 'open_cost_flags': costs,
        'positive_attempts_without_completion': [
            {'case': row['case']['name'], 'variant': row['variant'], 'outcomes': row['outcomes']}
            for row in summaries if set(row['outcomes']) != {'completed'}],
        'qualification_map': coverage, 'scope': ['Real ordinary Actions, canonical commits and local file operations.',
            'Positive completion and native refusal remain separate outcomes.',
            'New managed obligations are unpaired with old physical exports.',
            'Referenced tests and existing workload scripts require their own executed source-bound evidence.']}
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    return report['status'] != 'measured'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=REPOSITORY)
    parser.add_argument('--baseline', type=Path)
    parser.add_argument('--matrix', choices=('core', 'scale', 'all'), default='core')
    parser.add_argument('--case', action='append')
    parser.add_argument('--quick', action='store_true')
    parser.add_argument('--samples', type=int, help='Override the measured fresh-process samples per case.')
    parser.add_argument('--warmups', type=int, help='Override the fresh-process warmup samples per case.')
    parser.add_argument('--no-allocations', action='store_true')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--fixture', help=argparse.SUPPRESS)
    parser.add_argument('--variant', default='current', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    overrides = args.samples is not None or args.warmups is not None
    if ((args.quick and overrides) or (args.samples is not None and not 1 <= args.samples <= 25)
            or (args.warmups is not None and not 0 <= args.warmups <= 10)):
        parser.error('Choose 1–25 samples and 0–10 warmups, or use --quick on its own.')
    args.output = args.output.resolve()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.worker:
        def terminate_sample(*_):
            raise SampleTimeout()
        signal.signal(signal.SIGTERM, terminate_sample)
        report = run_sample(args.repository.resolve(), Case(**json.loads(args.fixture)), args.variant,
                            allocations=not args.no_allocations, output=args.output)
        with args.output.open('x') as stream:
            json.dump(report, stream, indent=2, sort_keys=True)
            stream.write('\n')
        return report['outcome'] not in {'completed', 'bounded_refusal', 'refused'} or not report['source_unchanged']
    return capture(args)


if __name__ == '__main__':
    raise SystemExit(main())
