"""One predeclared 100-member B12 delivery and bounded-projection measurement.

This composes the frozen benchmark fixture with actual local Actions. One
acknowledgement is lost after its real file write. A durable reopen precedes
exact reconciliation. No effect receipt or canonical row is fabricated, and
the default admitted resource limits are retained.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
from threading import Lock
import time


MEMBERS = 100
SOURCE = '4024ffc43a429948dcdb53ae812923d8a008a8a9950a17cfb643743bb2b35333'
SCHEMA = 'stratbox.wave-v-large-delivery-measurement/1'


def repository_default():
    for candidate in (Path.cwd(), *Path(__file__).resolve().parents):
        if (candidate/'src/stratbox').is_dir() and (candidate/'pyproject.toml').is_file():
            return candidate
    return Path.cwd()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def wire(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


class SampleTimeout(Exception):
    pass


def worker(repository, output, timeout):
    sys.path[:0] = [str(repository/'src'), str(repository/'scripts')]
    from benchmark_product_lifecycle import (
        Case, Fixture, ProductMeasurements, RouteRefusal, environment, harness_sources, physical, storage,
    )
    from qualification_inventory import source_digest
    from stratbox.core.publication import delivery as delivery_owner
    from stratbox.core.publication.marker import marker_material
    from stratbox.sdk.machine import result_view
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.expectations import evaluate_coverage
    from stratbox.shared.data.product_lifecycle import ProductDeliveryQuery
    from stratbox.shared.errors import StratboxError

    case = Case('delivery-lost-ack-100-bounded-views', 'PL-B12', 'delivery_reconcile',
        members=MEMBERS, rows=8, source_uses=1, samples=1, warmups=0, timeout=timeout,
        sampling_reason='Predeclared large boundary: one fresh sample; no SLA or statistical latency claim.')
    report = {'schema': SCHEMA, 'status': 'failed', 'measurement': True, 'requirement': 'PL-B12',
        'case': asdict(case), 'sample_count': 1, 'is_frozen_pytest_node': False,
        'source_before_sha256': source_digest(repository), 'build_before_identity': implementation_identity(),
        'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repository, text=True).strip(),
        'probe_sha256': digest(Path(__file__)), 'harness_sources': harness_sources(),
        'environment': environment(), 'started_at': datetime.now(timezone.utc).isoformat(),
        'calls': [], 'phase_ms': {}, 'checks': {}, 'reads': [], 'projections': {}, 'resource_snapshots': {},
        'limitations': ['One isolated source-bound sample, without latency or throughput guarantees.',
            'One exact eight-row CSV representation is shared by 100 independently declared member keys and destinations.',
            'The lost acknowledgement follows a real completed local conditional copy; no disk or network outage is claimed.',
            'Default profile, execution, product and delivery limits remain unchanged; any bounded refusal remains explicit.']}
    started, cpu_before = time.monotonic(), resource.getrusage(resource.RUSAGE_SELF)
    fixture = None
    copy = delivery_owner.copy_named
    copies, copy_lock = [], Lock()
    target_destination = None
    injected = False

    def check(name, condition):
        report['checks'][name] = bool(condition)
        assert condition, name

    def canonical_state():
        return {'cut': fingerprint(fixture.journal.knowledge_cut()),
            'sql': sha256('\n'.join(fixture.journal._db.iterdump()).encode()).hexdigest()}

    def readonly(name, operation):
        before = canonical_state()
        try:
            return operation()
        finally:
            after = canonical_state()
            check(name+'.canonical_read_only', before == after)
            report['reads'].append({'name': name, 'before': before, 'after': after})

    def refusal(name, expected_code, operation):
        try:
            readonly(name, operation)
        except StratboxError as error:
            check(name+'.exact_refusal', error.code == expected_code)
            report['projections'][name] = {'code': error.code}
        else:
            raise AssertionError(name+': expected '+expected_code)

    def resource_snapshot(name, root):
        report['resource_snapshots'][name] = {'storage': storage(fixture.profile), 'physical': physical(root),
            'page_count': fixture.journal._db.execute('PRAGMA page_count').fetchone()[0],
            'page_size': fixture.journal._db.execute('PRAGMA page_size').fetchone()[0],
            'freelist_count': fixture.journal._db.execute('PRAGMA freelist_count').fetchone()[0]}

    def copy_and_lose_once(value, named, context, **options):
        nonlocal injected
        receipt = copy(value, named, context, **options)
        with copy_lock:
            copies.append(named.destination)
            lose = named.destination == target_destination and not injected
            if lose:
                injected = True
        if lose:
            raise OSError('Controlled loss of acknowledgement after the actual verified local member copy.')
        return receipt

    def has_truncation(value):
        if isinstance(value, dict):
            if '__truncated__' in value or isinstance(value.get('truncated'), str):
                return True
            return any(has_truncation(item) for item in value.values())
        return isinstance(value, list) and any(has_truncation(item) for item in value)

    def member_pages(name, value, *, max_bytes, maximum=7):
        identifiers, pages, offset = [], [], 0
        while True:
            view = readonly(name+'.'+str(offset), lambda: fixture.box.describe_product(
                value, offset=offset, limit=maximum, max_bytes=max_bytes))
            page = view['view_pages']['members']
            check(name+'.byte_bound.'+str(offset), len(wire(view)) <= max_bytes)
            check(name+'.item_bound.'+str(offset), 0 < page['returned'] <= maximum)
            check(name+'.exact_total.'+str(offset), page['total'] == MEMBERS)
            check(name+'.source_complete.'+str(offset), view['source_complete'] is True)
            if offset == 0:
                check(name+'.display_truncated', view['view_truncated'] is True and view['complete'] is False)
                report['projections'][name+'.first'] = view
            identifiers.extend(row['key']['identity'] for row in view['members'])
            pages.append({'offset': offset, 'returned': page['returned'], 'bytes': len(wire(view)), 'next_offset': page['next_offset']})
            if page['next_offset'] is None:
                break
            check(name+'.advances.'+str(offset), page['next_offset'] > offset)
            offset = page['next_offset']
        expected = [member.key.identity for member in value.members]
        check(name+'.exact_members_once', identifiers == expected and len(set(identifiers)) == MEMBERS)
        report['projections'][name+'.pages'] = pages

    with ProductMeasurements() as meter, tempfile.TemporaryDirectory(prefix='stratbox-b12-100-') as temporary:
        root = Path(temporary)
        try:
            check('exact_frozen_source_before', report['source_before_sha256'] == SOURCE)
            fixture = Fixture(root, case, meter, report)
            product = fixture.build()
            check('predeclared_member_count_admitted', len(product.members) == MEMBERS
                and len(product.requirements.expectation.required) == MEMBERS)
            publication = fixture.publish(product, 'b12-publish')
            intent = fixture.delivery_intent(product, identity='b12-delivery-100')
            target_destination = intent.members[MEMBERS//2].destination
            report['expectation'] = {'identity': intent.expectation.identity, 'required': len(intent.expectation.required),
                'member_keys_identity': fingerprint(tuple(member.key for member in intent.members)),
                'member_bytes': sum(member.artifact.byte_identity.size for member in intent.members)}
            resource_snapshot('before_delivery', root)
            delivery_owner.copy_named = copy_and_lose_once
            with fixture.phase('large_delivery'):
                plan = fixture.box.prepare('operation.delivery.deliver', inputs={'intent': intent})
                with fixture.box.run(plan) as run:
                    check('initial_run_is_unknown', run.outcome == 'unknown')
                    report['initial_run'] = {'outcome': run.outcome, 'diagnostics': list(run.diagnostic_codes),
                        'diagnostics_count': len(run.diagnostics), 'diagnostics_omitted_count': run.diagnostics_omitted_count,
                        'effect_count': len(run.effect_ids), 'unresolved_effect_count': len(run.unresolved_effect_ids),
                        'plan_identity': plan.fingerprint}
                    view = readonly('live_result_view', lambda: result_view(run, limit=7, detail_limit=7, max_bytes=8192))
                    check('live_result_projection_is_bounded', len(wire(view)) <= 8192
                        and all(page['returned'] <= 7 for page in view['view_pages'].values())
                        and view['values_included'] is False)
                    report['projections']['live_result'] = view
                    check('actual_diagnostic_exists', bool(run.diagnostics))
                    occurrence = next((item for item in run.diagnostics if item.code == 'product.delivery_unknown'), run.diagnostics[0])
                    diagnostic = readonly('actual_diagnostic', lambda: fixture.box.describe_diagnostic(
                        run, occurrence.diagnostic_id, max_bytes=8192))
                    tiny = readonly('tiny_actual_diagnostic', lambda: fixture.box.describe_diagnostic(
                        run, occurrence.diagnostic_id, max_bytes=128))
                    check('diagnostic_projection_is_bounded', len(wire(diagnostic)) <= 8192 and len(wire(tiny)) <= 128)
                    check('diagnostic_truncation_is_explicit', has_truncation(tiny))
                    report['projections']['diagnostic'] = diagnostic
                    report['projections']['diagnostic_tiny'] = tiny
                    report['projections']['error_definition'] = readonly('actual_error_definition',
                        lambda: fixture.box.describe_error(occurrence.code))

            unknown = fixture.box.products.delivery(intent.delivery_id)
            check('durable_unknown_receipt', unknown.receipt is not None and unknown.receipt.outcome == 'unknown')
            states = Counter(member.status for member in unknown.receipt.members)
            check('exact_initial_member_states', states == {'confirmed': MEMBERS-1, 'unknown': 1})
            member_destinations = {member.destination for member in intent.members}
            check('one_actual_copy_per_initial_member', Counter(copies) == {path: 1 for path in member_destinations})
            check('marker_is_deferred', not fixture.store.exists(intent.marker_destination))
            check('durable_pending_root', fixture.journal._db.execute(
                "SELECT count(*) FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?",
                (intent.delivery_id,)).fetchone()[0] == 1)
            report['initial_member_states'] = dict(states)
            coverage = evaluate_coverage(intent.expectation,
                (member.key for member in unknown.receipt.members if member.status == 'confirmed'),
                phase='delivered', observation_closed=True)
            report['initial_coverage'] = asdict(coverage.counts)
            check('initial_expected_coverage_is_exact', coverage.counts.required == MEMBERS and coverage.counts.satisfied == MEMBERS-1)
            member_pages('unknown_receipt', unknown.receipt, max_bytes=8192)
            member_pages('delivery_intent', intent, max_bytes=8192)
            manifest_view = readonly('bounded_manifest', lambda: fixture.box.products.manifest(
                product.reference, limit=7, max_bytes=16384))
            check('manifest_projection_is_bounded', len(wire(manifest_view)) <= 16384
                and manifest_view['view_pages']['members']['total'] == MEMBERS
                and 0 < manifest_view['view_pages']['members']['returned'] <= 7
                and manifest_view['source_complete'] is True and manifest_view['view_truncated'] is True)
            report['projections']['manifest'] = manifest_view
            delivery_page = readonly('delivery_page', lambda: fixture.box.products.deliveries(
                ProductDeliveryQuery(edition=product.reference, limit=1)))
            check('bounded_actual_delivery_page', len(delivery_page.records) == 1 and delivery_page.complete
                and delivery_page.bytes_used <= 4*1024**2 and delivery_page.scanned <= 1000)
            report['delivery_read'] = {'bytes_used': delivery_page.bytes_used, 'scanned': delivery_page.scanned}
            record_view = readonly('delivery_record_projection', lambda: fixture.box.describe_product(unknown, max_bytes=4096))
            check('compact_delivery_record_exact_counts', record_view['member_count'] == MEMBERS
                and record_view['confirmed_count'] == MEMBERS-1 and record_view['unknown_count'] == 1
                and len(wire(record_view)) <= 4096)
            report['projections']['delivery_record'] = record_view
            refusal('tiny_canonical_delivery', 'evidence.page_limit', lambda: fixture.box.products.delivery(intent.delivery_id, max_bytes=1))
            refusal('tiny_member_projection', 'evidence.page_limit', lambda: fixture.box.describe_product(unknown.receipt, max_bytes=256))
            projected = wire(report['projections'])
            forbidden = [str(root), 'deliveries/', product.members[0].artifact.reference.location]
            check('machine_projections_do_not_expose_paths', all(value.encode() not in projected for value in forbidden))
            resource_snapshot('durable_unknown', root)

            with fixture.phase('durable_reopen'):
                fixture.profile.close()
                fixture.profile = fixture.open_profile()
                fixture.connect()
            reopened = readonly('reopened_delivery', lambda: fixture.box.products.delivery(intent.delivery_id))
            check('reopen_preserves_exact_unknown', reopened == unknown)
            check('reopen_does_not_send', Counter(copies) == {path: 1 for path in member_destinations})
            by_key = {member.key: member for member in intent.members}
            uncertain = [member for member in reopened.receipt.members if member.status == 'unknown']
            for member in uncertain:
                reconciled = fixture.action('exact_member_reconciliation', 'command.delivery.reconcile',
                    {'intent': intent, 'member': by_key[member.key]}, ports=('outcome',)).outputs['outcome']
                check('reconciled_exact_member', reconciled.key == member.key and reconciled.effect_id == member.effect_id
                    and reconciled.status == 'confirmed')
            check('member_reconciliation_does_not_copy', Counter(copies) == {path: 1 for path in member_destinations})
            final = fixture.action('exact_aggregation', 'command.delivery.aggregate',
                {'intent': intent, 'outcomes': ()}, ports=('delivery',)).outputs['delivery']
            check('exact_final_member_coverage', final.outcome == 'confirmed'
                and {member.key for member in final.members} == set(intent.expectation.required)
                and all(member.status == 'confirmed' for member in final.members))
            final_coverage = evaluate_coverage(intent.expectation, (member.key for member in final.members),
                phase='delivered', observation_closed=True)
            report['final_coverage'] = asdict(final_coverage.counts)
            check('all_expected_members_satisfied', final_coverage.status == 'complete'
                and final_coverage.counts.required == final_coverage.counts.satisfied == MEMBERS)
            expected_copies = {**{path: 1 for path in member_destinations}, intent.marker_destination: 1}
            check('only_deferred_marker_added', Counter(copies) == expected_copies)
            check('old_unknown_history_preserved', fixture.journal.resolve_product_delivery(intent, unknown.receipt).receipt == unknown.receipt)
            check('completed_pending_root_released', fixture.journal._db.execute(
                "SELECT count(*) FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?",
                (intent.delivery_id,)).fetchone()[0] == 0)
            before_readback = canonical_state()
            with fixture.phase('full_physical_readback'):
                readback = []
                for member in intent.members:
                    actual = fixture.store.inspect_file(member.destination).identity
                    check('full_member_hash.'+member.key.identity, actual == member.artifact.byte_identity)
                    readback.append({'key': member.key.identity, 'sha256': actual.sha256, 'bytes': actual.size})
                marker_identity = fixture.store.inspect_file(intent.marker_destination).identity
                check('full_marker_hash', marker_identity == marker_material(intent, product.edition).identity)
                report['readback'] = {'members': readback, 'member_bytes': sum(item['bytes'] for item in readback),
                    'marker': asdict(marker_identity), 'all_100_full_hashes_match': True}
            check('physical_readback_does_not_change_canonical_state', canonical_state() == before_readback)
            replay = fixture.action('exact_delivery_replay', 'operation.delivery.deliver',
                {'intent': intent}, ports=('delivery',)).outputs['delivery']
            check('exact_replay_without_duplicate_committed_copy', replay == final and Counter(copies) == expected_copies)
            check('publication_pointer_unchanged', fixture.box.products.current(product.requirements.slot) == publication.current)
            check('exact_canonical_delivery_history', fixture.journal.usage()['product_delivery_intents'] == 1
                and fixture.journal.usage()['product_delivery_outcomes'] == 2)
            member_pages('confirmed_receipt', final, max_bytes=8192)
            fixture.journal.validate_integrity()
            resource_snapshot('confirmed_and_replayed', root)
            report['physical_copy_counts'] = {'unique_member_destinations': len(member_destinations),
                'member_copy_calls': sum(Counter(copies)[path] for path in member_destinations),
                'marker_copy_calls': Counter(copies)[intent.marker_destination], 'all_copy_calls': len(copies)}
            report['status'] = 'passed'
        except RouteRefusal as error:
            report.update(status='incomplete', outcome='bounded_refusal' if any(
                word in code for code in error.codes for word in ('limit', 'capacity', 'budget')) else 'refused',
                failure={'action': error.action, 'outcome': error.outcome, 'codes': list(error.codes)})
        except SampleTimeout:
            report.update(status='incomplete', outcome='timed_out', failure={'timeout_seconds': timeout})
        except Exception as error:
            report.update(status='failed', outcome='failed', failure={'type': type(error).__name__,
                'code': getattr(error, 'code', None), 'message': str(error)})
        finally:
            delivery_owner.copy_named = copy
            if fixture is not None:
                try:
                    resource_snapshot('final_observation', root)
                except Exception as error:
                    report['resource_snapshot_error'] = str(error)
                fixture.profile.close()
            report['physical_closed'] = physical(root)
            report['instrumentation'] = meter.report()

    cpu_after = resource.getrusage(resource.RUSAGE_SELF)
    report.update(duration_seconds=time.monotonic()-started,
        cpu_seconds=(cpu_after.ru_utime+cpu_after.ru_stime)-(cpu_before.ru_utime+cpu_before.ru_stime),
        rss_peak_bytes=cpu_after.ru_maxrss*(1 if sys.platform == 'darwin' else 1024),
        rss_scope='One fresh process, including fixture formation, reads, physical delivery and reconciliation.',
        finished_at=datetime.now(timezone.utc).isoformat(), source_after_sha256=source_digest(repository),
        build_after_identity=implementation_identity())
    report['source_sha256'] = report['source_after_sha256']
    report['source_unchanged'] = report['source_before_sha256'] == report['source_after_sha256'] == SOURCE
    report['build_unchanged'] = report['build_before_identity'] == report['build_after_identity']
    report['probe_unchanged'] = report['probe_sha256'] == digest(Path(__file__))
    if not (report['source_unchanged'] and report['build_unchanged'] and report['probe_unchanged']):
        report['status'] = 'failed'
    write(output, report)
    return report['status'] != 'passed'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=repository_default())
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--timeout', type=int, default=180)
    parser.add_argument('--worker', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.worker:
        def terminate(*_):
            raise SampleTimeout()
        signal.signal(signal.SIGTERM, terminate)
        return worker(args.repository.resolve(), args.output.resolve(), args.timeout)
    args.output = args.output.resolve()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    raw = args.output.with_name(args.output.stem+'.sample.json')
    command = [sys.executable, str(Path(__file__).resolve()), '--worker', '--repository', str(args.repository.resolve()),
        '--output', str(raw), '--timeout', str(args.timeout)]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=args.timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.terminate()
        try:
            stdout, stderr = process.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
    if raw.is_file():
        native = json.loads(raw.read_text())
        report = {key: value for key, value in native.items() if key != 'instrumentation'}
        report['native_sample'] = {'path': raw.name, 'sha256': digest(raw), 'status': native['status']}
        report['returncode'] = process.returncode
        report['capture_timed_out'] = timed_out
        if process.returncode or timed_out:
            report['status'] = 'incomplete' if timed_out else native['status'] if native['status'] != 'passed' else 'failed'
    else:
        report = {'schema': SCHEMA, 'status': 'incomplete' if timed_out else 'failed', 'measurement': True,
            'requirement': 'PL-B12', 'members': MEMBERS, 'capture_timed_out': timed_out,
            'returncode': process.returncode, 'failure': {'message': 'No complete native sample was captured.',
                'stdout_tail': stdout[-2000:], 'stderr_tail': stderr[-4000:]}}
    write(args.output, report)
    print(json.dumps({key: report.get(key) for key in ('status', 'physical_copy_counts', 'duration_seconds', 'failure')}))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
