"""Qualify finite refresh shapes through actual acquired source and branch work.

Two earlier Work graph attempts and their exact helper sources remain retained.
This finite helper uses ordinary Operation and Scenario layers, concrete per-date
inputs, and four dependency lanes in Cascade; it requests no mapped-field
projection from a TemplateInput. The unchanged scheduler admits four workers.

One fresh default-profile worker is used for each of 58/93/197 members. The
controlled local transport supplies one workbook; each branch selects another
date and performs ordinary View/render/retain/bind Actions. This Work probe does
not edit frozen implementation files, create publication facts, or certify a
real publisher universe. Run only in the coordinator's assigned quiet slot.
"""
from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import asdict
from datetime import date, datetime, timezone
from decimal import Decimal
from hashlib import sha256
from io import StringIO
import csv
import gzip
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from threading import Lock, get_ident
from time import perf_counter


SOURCE = 'cbr.monetary_statistics.monetary_agg'
SHAPES = (58, 93, 197)
WINDOW = 4
READ_LIMIT = 4 * 1024**2
TOTAL_READ_LIMIT = 64 * 1024**2
WORKER_SECONDS = 600
SETTLEMENT_SECONDS = 30


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_new(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')


def frozen_files(path, freeze):
    descriptor = freeze['full_evidence']
    raw = (path.parent/descriptor['path']).read_bytes()
    if sha256(raw).hexdigest() != descriptor['sha256']:
        raise ValueError('The selected source-freeze full evidence digest differs.')
    decoded = gzip.decompress(raw)
    if sha256(decoded).hexdigest() != descriptor['uncompressed_sha256']:
        raise ValueError('The decoded source-freeze full evidence digest differs.')
    full = json.loads(decoded)
    if any(full[name] != freeze[name] for name in ('commit', 'source_sha256', 'build_identity')):
        raise ValueError('The selected source-freeze summary differs from its full evidence.')
    return {entry['path']: entry['sha256'] for entry in full['files']}


def dates():
    return tuple(date(2010 + index // 12, 1 + index % 12, 1) for index in range(197))


def declarations(count):
    from stratbox.actions.catalog.definitions import standard_action_catalog
    from stratbox.actions.commands._contracts import DATASET, P
    from stratbox.actions.model import (
        Call, CascadeDefinition, CollectCall, GraphBody, InputRef, OutputRef,
        OperationDefinition, ScenarioDefinition, SourceBindingPolicy,
    )
    catalog = standard_action_catalog()
    member = catalog.get('operation.product.member')
    select = catalog.get('command.observations.select')
    member_operation = OperationDefinition(
        'operation.qualification.refresh_member',
        inputs={'dataset': DATASET, 'query': select.inputs['query'],
                'key': member.inputs['key'], 'destination': member.inputs['destination'],
                'profile': member.inputs['profile']},
        outputs={'member': member.outputs['member']},
        body=GraphBody((
            Call('select', select.id,
                 {'dataset': InputRef('dataset'), 'query': InputRef('query')}, target=None),
            Call('form', member.id, {'dataset': OutputRef('select', 'dataset'),
                 'key': InputRef('key'), 'profile': InputRef('profile'),
                 'destination': InputRef('destination')}, target=None),
        ), {'member': OutputRef('form', 'member')}, required_completions=('select', 'form')),
        source_binding=SourceBindingPolicy(bind_target=False),
        summary='Select one declared observed date and retain its exact representation.',
    )
    branch = ScenarioDefinition(
        'scenario.qualification.refresh_member',
        inputs=member_operation.inputs, outputs=member_operation.outputs,
        body=GraphBody((Call('member', member_operation.id,
            {name: InputRef(name) for name in member_operation.inputs}, target=None),),
            {'member': OutputRef('member', 'member')}, required_completions=('member',)),
        source_binding=SourceBindingPolicy(bind_target=False),
        summary='Require the declared selection and retained member formation.',
    )
    names = tuple(f'member{index:03d}' for index in range(count))
    # Concrete finite inputs resolve before execution. Four ordinary dependency
    # lanes bound active complete branch bodies without mapped-field projection.
    calls = tuple(Call(name, branch.id, {
        'dataset': InputRef('dataset'), 'profile': InputRef('profile'),
        'query': InputRef('items', name + '.query'),
        'key': InputRef('items', name + '.key'),
        'destination': InputRef('items', name + '.destination'),
    }, target=None, depends_on=(() if index < WINDOW else (names[index - WINDOW],)))
        for index, name in enumerate(names))
    cascade = CascadeDefinition(
        'cascade.qualification.refresh_members',
        inputs={'dataset': DATASET, 'items': P('mapping', Mapping), 'profile': member.inputs['profile']},
        outputs={'members': P('result_collection', tuple)},
        body=GraphBody((*calls, CollectCall('members',
            tuple(OutputRef(name, 'member') for name in names), min_items=count)),
            {'members': OutputRef('members', 'items')}, required_completions=(*names, 'members')),
        source_binding=SourceBindingPolicy(bind_target=False),
        summary='Run four finite lanes of independent refresh members with exact collection.',
    )
    return catalog.with_definitions(member_operation, branch, cascade), cascade.id


class ActualWork:
    """Measure concurrent real delegates; no sleeps or artificial barriers."""
    def __init__(self):
        self.lock = Lock()
        self.active = self.peak = 0
        self.attempts = Counter()
        self.active_by_stage = Counter()
        self.peak_by_stage = Counter()
        self.threads = set()
        self.stage_seconds = Counter()

    @contextmanager
    def instrument(self):
        from stratbox.shared.data.datasets import operations
        from stratbox.core.rendering import products
        from stratbox.core.publication import artifacts, assembly
        originals = []
        try:
            for owner, name, label in (
                (operations, 'observations_select', 'selection'),
                (products, 'view_prepare', 'view'),
                (products, 'product_render', 'render'),
                (artifacts, 'artifact_commit', 'retain'),
                (assembly, 'product_bind', 'bind'),
            ):
                original = getattr(owner, name)
                def measured(*args, _original=original, _label=label, **kwargs):
                    started = perf_counter()
                    with self.lock:
                        self.active += 1
                        self.peak = max(self.peak, self.active)
                        self.attempts[_label] += 1
                        self.active_by_stage[_label] += 1
                        self.peak_by_stage[_label] = max(
                            self.peak_by_stage[_label], self.active_by_stage[_label])
                        self.threads.add(get_ident())
                    try:
                        return _original(*args, **kwargs)
                    finally:
                        with self.lock:
                            self.active -= 1
                            self.active_by_stage[_label] -= 1
                            self.stage_seconds[_label] += perf_counter() - started
                originals.append((owner, name, original))
                setattr(owner, name, measured)
            yield
        finally:
            for owner, name, original in reversed(originals):
                setattr(owner, name, original)

    def report(self):
        with self.lock:
            return {'peak_active_actual_calls': self.peak, 'active_after_run': self.active,
                'declared_window': WINDOW,
                'attempts': dict(self.attempts), 'worker_thread_count': len(self.threads),
                'peak_active_by_stage': dict(self.peak_by_stage),
                'cumulative_stage_seconds': dict(self.stage_seconds),
                'measurement_scope': 'Overlapping actual selection/View/render/retain/bind delegates; retention includes physical effect settlement, and cumulative times overlap.'}


def requirements(fixture):
    from stratbox.shared.data.expectations import MemberKey
    from stratbox.shared.data.product_lifecycle import (
        ProductContract, ProductMemberRule, ProductPublicationPolicy, ProductScope, RepresentationProfile,
    )
    from stratbox.shared.data.qualifications import ScopeRef
    product_id = 'adhoc:qualification.refresh-shape'
    profile = RepresentationProfile('fixture.refresh.csv', 'csv', 'text/csv',
        'stratbox.core.commands.products:product_render')
    selected = dates()[:fixture.case.members]
    rules = tuple(ProductMemberRule(MemberKey('product_content', product_id,
        (('role', day.isoformat()),)), day.isoformat(), ('data.source_dataset',),
        producer_ids=('command.observations.select',), target_ids=(SOURCE,),
        completeness='selected_scope', representation_profile_id=profile.profile_id,
        required_qualification_kinds=('valid_observations',)) for day in selected)
    contract = ProductContract(product_id, '1', 'fixed_scope', rules, (profile,),
        ProductPublicationPolicy(require_current=False, required_profiles=(profile.profile_id,)),
        required_roles=tuple(rule.role for rule in rules))
    scope = ProductScope(product_id, 'fixed_scope', (), 'controlled-date-selection',
        ScopeRef('source', SOURCE), knowledge_policy='pinned',
        evaluated_at=datetime(2026, 12, 2, tzinfo=timezone.utc))
    result = contract.requirements(scope, fixture.box.snapshot.identity)
    return result, profile


def execute_refresh(fixture):
    from tests.product_domain_fixtures import extract, workbook
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.expectations import evaluate_coverage
    from stratbox.shared.data.selection import ObservationQuery
    from stratbox.shared.identity import ByteIdentity
    f, report = fixture, fixture.report
    with f.phase('requirements'):
        required, profile = requirements(f)
        report['product_limits'] = asdict(required.limits)
        expected = tuple(rule.key for rule in required.member_rules)
        items = {f'member{index:03d}': {'key': rule.key, 'query': ObservationQuery(periods=(rule.role,)),
            'destination': 'retained/date-' + rule.role}
            for index, rule in enumerate(required.member_rules)}
        report['branch_admission'] = {'kind': 'finite_cascade', 'lanes': WINDOW,
            'dependency_distance': WINDOW, 'branch_count': len(items),
            'scope': 'Independent ordinary Scenario calls; each lane waits for its previous complete member.'}
        report['independent_expectation'] = {
            'members': len(expected), 'identity': required.expectation.identity,
            'keys': [key.identity for key in expected], 'declared_before_acquisition': True,
        }
        report['configuration']['catalog_identity'] = f.box.snapshot.identity
    with f.phase('prework_metrics'):
        report['storage_before'] = benchmark.storage(f.profile)
        report['physical_before'] = benchmark.physical(f.root)
    with f.phase('source_fixture'):
        source_dates = dates()
        # Source-shaped vocabulary is escaped so this Work source remains English.
        content = workbook((('Monetary aggregate, \u043c\u043b\u0440\u0434 \u0440\u0443\u0431.', *source_dates),
            ('M2', *range(1, 198))), sheet='\u0414\u0435\u043d\u0435\u0436\u043d\u044b\u0435 \u0430\u0433\u0440\u0435\u0433\u0430\u0442\u044b')
        report['fixture_identity'] = {'rows': 197, 'selected_rows': f.case.members,
            'input_bytes': len(content), 'input_identity': asdict(ByteIdentity.of(content)),
            'expected_dates_identity': fingerprint(tuple(day.isoformat() for day in source_dates)),
            'source': SOURCE, 'external_publisher_qualified': False}
    with f.phase('actual_acquisition_and_interpretation'):
        source = extract(f.box, SOURCE, content, 'controlled-refresh-capture')
        source_ref = source.accepted_use('dataset')
        data = source.output('dataset')
        actual = {row['period']: row['value'] for row in data.rows}
        wanted = {day.isoformat(): Decimal(index + 1) for index, day in enumerate(source_dates)}
        if len(data.rows) != 197 or actual != wanted or not data.assessment.complete:
            raise AssertionError('The actual domain route differs from the declared controlled dates/values.')
        if not any(use.coordinate.material_identity == ByteIdentity.of(content) for use in data.source_uses):
            raise AssertionError('The interpreted source lost its actually acquired byte identity.')
        if f.http.total() != 1:
            raise AssertionError('The declared shared source was not acquired by exactly one physical exchange.')
        source_claims = f.box.evidence.qualifications(source_ref)
        report['acquisition'] = {'accepted_source': benchmark._jsonable(source_ref),
            'source_run_id': source.run_id, 'physical_exchanges': f.http.total(),
            'exchange_counts': f.http.snapshot(), 'content_identity': fingerprint(data),
            'source_claims': benchmark._jsonable(source_claims), 'rows': len(data.rows),
            'assessment': data.assessment.status, 'outcome': source.outcome,
            'diagnostics': list(source.diagnostic_codes),
            'effects': dict(Counter(receipt.status for receipt in source.effects.values())),
            'scope_count': len(source.scopes)}
        source.close()
    work = ActualWork()
    try:
        with work.instrument():
            members = f.action('refresh_members', f.cascade_id, {
                'dataset': f.box.evidence.bind(source_ref), 'items': items, 'profile': profile,
            }, ports=('members',)).outputs['members']
    finally:
        report['actual_parallel_work'] = work.report()
        report['acquisition']['physical_exchanges_after_branches'] = f.http.total()
    if f.http.total() != 1:
        raise AssertionError('Independent refresh branches reacquired the shared physical source.')
    if (len(members) != f.case.members or {m.key for m in members} != set(expected)
            or len({m.content for m in members}) != f.case.members
            or len({m.representation for m in members}) != f.case.members):
        raise AssertionError('The independent refresh changed exact membership or reused one selected occurrence.')
    coverage = evaluate_coverage(required.expectation, tuple(m.key for m in members),
        phase='selected', observation_closed=True, max_members=required.limits.max_members)
    report['coverage'] = benchmark._jsonable(coverage)
    if coverage.status != 'complete':
        raise AssertionError('The independently declared refresh membership is incomplete.')
    report['read_limits'] = {'per_value_bytes': READ_LIMIT, 'aggregate_decoded_bytes': TOTAL_READ_LIMIT,
        'metadata_bytes_per_read': READ_LIMIT, 'member_count_bound': f.case.members}
    bytes_read = 0
    def value(reference):
        nonlocal bytes_read
        size = f.journal.value_size(reference, max_bytes=READ_LIMIT)
        if size > READ_LIMIT or bytes_read + size > TOTAL_READ_LIMIT:
            raise AssertionError('The declared readback budget is insufficient; no successful prefix is invented.')
        result = f.box.evidence.value(reference, max_bytes=min(READ_LIMIT, TOTAL_READ_LIMIT - bytes_read))
        bytes_read += size
        return result
    with f.phase('full_member_readbacks'):
        retained_source = value(source_ref)
        if fingerprint(retained_source) != report['acquisition']['content_identity']:
            raise AssertionError('The exact retained source body differs from its accepted scientific input.')
        rows_by_key = {rule.key: rule.role for rule in required.member_rules}
        checked = []
        for member in members:
            selected = value(member.content)
            period = rows_by_key[member.key]
            if len(selected.rows) != 1 or selected.rows[0]['period'] != period or selected.rows[0]['value'] != wanted[period]:
                raise AssertionError('A selected refresh member differs from its independent date/value.')
            dependencies = f.box.evidence.dependencies(member.content)
            if dependencies.cursor is not None or source_ref not in {edge.dependency for edge in dependencies.edges}:
                raise AssertionError('A selected member lacks its exact common accepted source dependency.')
            encoded = value(member.representation)
            reference = member.artifact.reference
            if f.store.inspect_file(reference.location).identity != member.artifact.byte_identity:
                raise AssertionError('A retained refresh artifact differs from its declared byte identity.')
            with f.store.open_read(reference.location) as stream:
                raw = stream.read(member.artifact.byte_identity.size + 1)
            if raw != encoded.data or ByteIdentity.of(raw) != member.artifact.byte_identity:
                raise AssertionError('The retained refresh bytes differ from the exact accepted representation.')
            parsed = tuple(csv.DictReader(StringIO(raw.decode('utf-8'))))
            expected_row = {key: '' if item is None else str(item) for key, item in selected.rows[0].items()}
            if len(parsed) != 1 or parsed[0] != expected_row:
                raise AssertionError('A retained refresh CSV does not preserve every selected cell.')
            checked.append({'key': member.key.identity, 'period': period,
                'content': benchmark._jsonable(member.content),
                'representation': benchmark._jsonable(member.representation),
                'byte_identity': asdict(member.artifact.byte_identity),
                'exact_common_source_dependency': True, 'all_selected_cells_equal': True})
    report['member_readbacks'] = checked
    report['decoded_readback_bytes'] = bytes_read
    attempts = report['actual_parallel_work']['attempts']
    if any(attempts.get(stage, 0) != f.case.members for stage in ('selection', 'view', 'render', 'retain', 'bind')):
        raise AssertionError('The recorded ordinary processing work differs from the declared independent branches.')
    usage = f.journal.usage()
    managed = {name: usage.get(name, 0) for name in (
        'product_editions', 'product_slots', 'product_transitions',
        'product_delivery_intents', 'product_delivery_outcomes')}
    if any(managed.values()):
        raise AssertionError('The refresh shape created unrequested managed publication obligations.')
    report['guarantees'] = {'exact_independent_coverage': True,
        'actual_shared_acquisition': True, 'distinct_selected_occurrences': True,
        'full_member_readbacks': True, 'zero_managed_records': True,
        'managed_records': managed,
        'bounded_parallel_work': (report['actual_parallel_work']['peak_active_actual_calls'] <= WINDOW
            and report['actual_parallel_work']['active_after_run'] == 0),
        'parallelism_observed': report['actual_parallel_work']['peak_active_actual_calls'] > 1}


def worker(args):
    global benchmark
    repository = args.repository.resolve()
    sys.path[:0] = [str(repository/'scripts'), str(repository), str(repository/'src')]
    import benchmark_product_lifecycle as benchmark
    from tests.product_domain_fixtures import FixtureHTTP
    from stratbox.sdk.profile import LocalProfile
    class CountedHTTP(FixtureHTTP):
        def __init__(self):
            super().__init__()
            self.counts = Counter()
            self.lock = Lock()
        def exchange_into(self, request, sink, *, cancelled):
            with self.lock:
                self.counts['exchange_into'] += 1
            return super().exchange_into(request, sink, cancelled=cancelled)
        def exchange(self, request, *, cancelled=None):
            with self.lock:
                self.counts['exchange'] += 1
            return super().exchange(request, cancelled=cancelled)
        def total(self):
            with self.lock:
                return sum(self.counts.values())
        def snapshot(self):
            with self.lock:
                return dict(self.counts)
    class RefreshFixture(benchmark.Fixture):
        def __init__(self, root, case, meter, report):
            self.root, self.case, self.meter, self.report = root, case, meter, report
            self.http = CountedHTTP()
            catalog, self.cascade_id = declarations(case.members)
            self.open_profile = lambda: LocalProfile(root/'profile', artifact_root=root/'files',
                catalog=catalog, providers={'http': self.http})
            self.profile = self.open_profile()
            self.connect()
            report['configuration'] = {'persistent': benchmark._jsonable(self.profile.limits),
                'execution': benchmark._jsonable(self.box.session.settings),
                'journal': benchmark._jsonable(self.journal.recovery_metadata()['limits'])}
    freeze_path = args.freeze.resolve()
    freeze_bytes = freeze_path.read_bytes()
    freeze = json.loads(freeze_bytes)
    selected_files = frozen_files(freeze_path, freeze)
    script = Path(__file__).resolve()
    own_before = digest(script)
    helpers = {name: digest(repository/name) for name in (
        'tests/product_domain_fixtures.py', 'src/stratbox/core/execution/contracts.py')}
    harness_before = benchmark.harness_sources()
    expected_helpers = {**helpers, **{'scripts/'+name: value for name, value in harness_before.items()}}
    if any(selected_files.get(name) != value for name, value in expected_helpers.items()):
        raise ValueError('A selected frozen helper/harness differs from the original source freeze.')
    from stratbox.shared.build import implementation_identity
    if (benchmark.source_digest(repository) != freeze['source_sha256']
            or benchmark.git(repository, 'rev-parse', 'HEAD') != freeze['commit']
            or implementation_identity() != freeze['build_identity']):
        raise ValueError('The selected source/build differs before capture begins.')
    case = benchmark.Case(f'actual-refresh-members-{args.members}', 'PL-B07', 'actual_refresh',
        members=args.members, rows=197, source_uses=1, samples=1, warmups=0, timeout=WORKER_SECONDS,
        sampling_reason='One fresh actual acquisition/independent refresh shape; no statistical latency claim.')
    original_fixture, original_execute = benchmark.Fixture, benchmark.execute
    benchmark.Fixture, benchmark.execute = RefreshFixture, execute_refresh
    def expired(*_):
        signal.setitimer(signal.ITIMER_REAL, 0)
        raise benchmark.SampleTimeout()
    alarm, termination = signal.signal(signal.SIGALRM, expired), signal.signal(signal.SIGTERM, expired)
    signal.setitimer(signal.ITIMER_REAL, WORKER_SECONDS)
    try:
        report = benchmark.run_sample(repository, case, 'current', allocations=False)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, alarm)
        signal.signal(signal.SIGTERM, termination)
        benchmark.Fixture, benchmark.execute = original_fixture, original_execute
    issues = []
    report['build_identity_after'] = implementation_identity()
    report['commit_after'] = benchmark.git(repository, 'rev-parse', 'HEAD')
    if not (report['source_unchanged'] and report['source_before_sha256'] == freeze['source_sha256']
            and report['commit'] == report['commit_after'] == freeze['commit']
            and report['build_identity'] == report['build_identity_after'] == freeze['build_identity']):
        issues.append('The captured source/build differs from the selected exact freeze.')
    if digest(script) != own_before or freeze_path.read_bytes() != freeze_bytes:
        issues.append('The Work probe or selected source-freeze artifact changed during capture.')
    if digest(freeze_path.parent/freeze['full_evidence']['path']) != freeze['full_evidence']['sha256']:
        issues.append('The selected source-freeze full evidence changed during capture.')
    if any(digest(repository/name) != value for name, value in helpers.items()):
        issues.append('A frozen helper changed during capture.')
    harness_after = benchmark.harness_sources()
    if harness_before != harness_after or report['harness_sources'] != harness_before:
        issues.append('The captured frozen benchmark harness changed during capture.')
    complete = report['outcome'] == 'completed' and all(report.get('guarantees', {}).get(key) is True for key in (
        'exact_independent_coverage', 'actual_shared_acquisition', 'distinct_selected_occurrences',
        'full_member_readbacks', 'zero_managed_records', 'bounded_parallel_work', 'parallelism_observed'))
    report.update(schema='stratbox.product-refresh-shape-probe/1',
        status='passed' if complete and not issues else 'incomplete',
        capture_integrity_status='passed' if not issues else 'failed',
        measurement_status=('passed' if report['outcome'] == 'completed' and not issues
            else 'incomplete' if not issues else 'failed'),
        validation_issues=issues, measured_samples=1, warmups=0,
        source_freeze={'path': str(freeze_path), 'sha256': sha256(freeze_bytes).hexdigest()},
        supplemental_harness={'path': str(script), 'sha256': own_before},
        supplemental_frozen_helpers=helpers,
        harness_sources_before=harness_before, harness_sources_after=harness_after,
        frozen_harness_binding_verified=not any(selected_files.get(name) != value
            for name, value in expected_helpers.items()),
        scope='Actual controlled acquisition plus distinct selection/View/CSV/retain/bind branches and independent membership.',
        limitations=['No publisher-wide, original 197-DBF or production SLA qualification.',
            'No managed sealing/publication/delivery is requested by this required refresh scope.',
            'Peak concurrency of zero or one remains unqualified for parallel work, even if all branches complete.',
            'One native attempt has no latency distribution or Python-allocation claim.'],
        command=[sys.executable, *sys.argv])
    write_new(args.output.resolve(), report)
    print(json.dumps({key: report.get(key) for key in ('status', 'outcome', 'end_to_end_ms',
        'actual_parallel_work', 'decoded_readback_bytes', 'validation_issues')}, sort_keys=True), flush=True)
    return int(report['status'] != 'passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--freeze', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--members', type=int, choices=SHAPES)
    args = parser.parse_args()
    if args.worker:
        if args.members is None:
            parser.error('--worker requires --members')
        return worker(args)
    if args.members is not None:
        parser.error('The parent capture always runs all three exact shapes.')
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError('Native evidence already exists; choose a fresh output path.')
    sample_root = output.with_suffix('.samples')
    sample_root.mkdir(parents=True, exist_ok=False)
    script = Path(__file__).resolve()
    own_before = digest(script)
    freeze_bytes = args.freeze.resolve().read_bytes()
    freeze = json.loads(freeze_bytes)
    samples = []
    for count in SHAPES:
        path = sample_root/f'actual-refresh-members-{count}.json'
        command = [sys.executable, str(script), '--worker', '--members', str(count),
            '--repository', str(args.repository.resolve()), '--freeze', str(args.freeze.resolve()),
            '--output', str(path)]
        environment = dict(os.environ)
        environment['PYTHONPATH'] = str(args.repository.resolve()/'src')
        started = perf_counter()
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   text=True, env=environment)
        forced = deadline_expired = False
        try:
            stdout, stderr = process.communicate(timeout=WORKER_SECONDS)
        except subprocess.TimeoutExpired:
            deadline_expired = True
            process.terminate()
            try:
                stdout, stderr = process.communicate(timeout=SETTLEMENT_SECONDS)
            except subprocess.TimeoutExpired:
                forced = True
                process.kill()
                stdout, stderr = process.communicate()
        if path.exists():
            native = json.loads(path.read_text())
        else:
            native = {'schema': 'stratbox.product-refresh-shape-probe/1',
                'status': 'incomplete', 'outcome': 'timed_out' if deadline_expired else 'failed',
                'measurement_status': 'incomplete', 'members': count,
                'capture_integrity_status': 'incomplete',
                'record_scope': 'Parent-level termination accounting only; no native worker metrics survived.',
                'partial_state': 'Unavailable after worker termination; no zero-state or completion assertion.',
                'stderr': stderr[-12000:], 'stdout': stdout[-12000:]}
            write_new(path, native)
        samples.append({'members': count, 'path': str(path), 'sha256': digest(path),
            'status': native['status'], 'outcome': native['outcome'],
            'measurement_status': native.get('measurement_status'),
            'capture_integrity_status': native.get('capture_integrity_status'),
            'source_before_sha256': native.get('source_before_sha256'),
            'source_after_sha256': native.get('source_after_sha256'),
            'source_unchanged': native.get('source_unchanged'),
            'build_identity': native.get('build_identity'),
            'build_identity_after': native.get('build_identity_after'),
            'exit_code': process.returncode, 'forced_termination': forced,
            'parent_deadline_expired': deadline_expired,
            'parent_elapsed_seconds': perf_counter()-started, 'command': command,
            'stdout': stdout[-12000:], 'stderr': stderr[-12000:]})
        print(json.dumps({key: samples[-1][key] for key in ('members', 'status', 'outcome', 'exit_code')},
                         sort_keys=True), flush=True)
    unchanged = digest(script) == own_before and args.freeze.resolve().read_bytes() == freeze_bytes
    valid = unchanged and all(item['measurement_status'] == 'passed' for item in samples)
    integrity = unchanged and all(item['capture_integrity_status'] == 'passed' for item in samples)
    result = {'schema': 'stratbox.product-refresh-shape-qualification/1',
        'status': 'passed' if valid and all(item['status'] == 'passed' and item['exit_code'] == 0 for item in samples) else 'incomplete',
        'measurement_status': 'passed' if valid else 'incomplete',
        'capture_integrity_status': 'passed' if integrity else 'incomplete',
        'source_sha256': freeze['source_sha256'], 'source_commit': freeze['commit'],
        'source_unchanged': all(item['source_unchanged'] is True for item in samples),
        'build_identity': freeze['build_identity'],
        'source_freeze': {'path': str(args.freeze.resolve()), 'sha256': sha256(freeze_bytes).hexdigest()},
        'supplemental_harness': {'path': str(script), 'sha256': own_before},
        'harness_and_freeze_unchanged': unchanged, 'samples': samples,
        'requirements': ['PL-B07'], 'warmups_per_shape': 0, 'measured_samples_per_shape': 1,
        'worker_timeout_seconds': WORKER_SECONDS, 'settlement_grace_seconds': SETTLEMENT_SECONDS,
        'scope': 'Three actual finite refresh shapes; synthetic source, independently selected dates, one shared acquisition.',
        'cost_acceptance': 'not_decided', 'scientific_publisher_qualification': 'not_claimed'}
    write_new(output, result)
    return int(result['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
