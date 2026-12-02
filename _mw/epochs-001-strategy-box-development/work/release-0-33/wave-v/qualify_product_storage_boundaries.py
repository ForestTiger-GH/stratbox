"""Measure ten controlled B13 boundaries using real managed product Actions.

Each case runs in a fresh child process. Limit injections affect only the actual
canonical owner call; no record, accepted occurrence or effect is fabricated.
Physical-space cases raise an explicit reserve floor above observed free bytes.
The after-staging I/O case injects a labelled ENOSPC-like error without filling
the filesystem. These are boundary measurements, not throughput samples.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timezone
import errno
from hashlib import sha256
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
from threading import Event, Thread
import time


CASES = ('journal_records', 'journal_bytes', 'object_count', 'object_total_bytes',
         'single_object_bytes', 'proof_read_bytes', 'ledger_page_bytes',
         'journal_free_floor', 'object_free_floor', 'transaction_io_rollback')
EXPECTED_SOURCE = '4024ffc43a429948dcdb53ae812923d8a008a8a9950a17cfb643743bb2b35333'
ROLE = 'stratbox.wave-v-storage-boundary-measurement/1'


def repository_default():
    for candidate in (Path.cwd(), *Path(__file__).resolve().parents):
        if (candidate/'src/stratbox').is_dir() and (candidate/'pyproject.toml').is_file():
            return candidate
    return Path.cwd()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def current_rss():
    try:
        for line in Path('/proc/self/status').read_text().splitlines():
            if line.startswith('VmRSS:'):
                return int(line.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return None


@contextmanager
def measure(report):
    stop = Event()
    samples = []

    def sample():
        while not stop.is_set():
            value = current_rss()
            if value is not None:
                samples.append(value)
            stop.wait(0.005)

    before_cpu = resource.getrusage(resource.RUSAGE_SELF)
    started = time.monotonic()
    thread = Thread(target=sample, daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join(timeout=1)
        after_cpu = resource.getrusage(resource.RUSAGE_SELF)
        report.update(duration_seconds=time.monotonic()-started,
            cpu_seconds=(after_cpu.ru_utime+after_cpu.ru_stime)-(before_cpu.ru_utime+before_cpu.ru_stime),
            rss_sample_interval_seconds=0.005, rss_samples=len(samples),
            sampled_peak_rss_bytes=max(samples) if samples else None,
            process_peak_rss_bytes=after_cpu.ru_maxrss*(1 if sys.platform == 'darwin' else 1024))


def one_case(repository, case, result):
    sys.path[:0] = [str(repository/'src'), str(repository/'tests')]
    from product_lifecycle_helpers import build_product
    from stratbox.core.materials.references import provider_scope
    from stratbox.sdk.profile import LocalProfile
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember, ProductDeliveryQuery, ProductPublicationIntent
    from stratbox.shared.errors import StratboxError

    result.update({'case': case, 'status': 'failed', 'measurement': True, 'sample_count': 1,
        'method': 'Controlled actual-owner boundary with a separately named successful control.',
        'checks': {}, 'injections': [], 'boundary': {}, 'control': {}})

    def check(name, condition):
        result['checks'][name] = bool(condition)
        assert condition, case + ': ' + name

    def action(box, name, inputs, port=None, *, expected='succeeded'):
        with box.invoke(name, inputs=inputs) as value:
            outcome, codes = value.outcome, sorted({item.code for item in value.diagnostics})
            assert outcome == expected, (name, outcome, codes, expected)
            return {'outcome': outcome, 'diagnostics': codes}, value.output(port) if port and outcome == 'succeeded' else None

    with tempfile.TemporaryDirectory(prefix='stratbox-b13-') as temporary:
        directory = Path(temporary)
        fixture_started = time.monotonic()
        with LocalProfile(directory/'profile', artifact_root=directory/'files') as profile:
            journal, box = profile.journal, profile.box
            product = build_product(box)
            publish = ProductPublicationIntent('b13-publish', 'publish', product.scope.slot,
                box.products.current(product.scope.slot), product.reference,
                'Establish a real canonical publication before the measured boundary.', datetime.now(timezone.utc))
            _, publication = action(box, 'command.release.publish', {'intent': publish}, 'publication')
            store = profile.providers['filestore']
            destination = 'deliveries/b13-pending/member.csv'
            member = DeliveryMember(product.member.key, product.member.artifact, destination,
                provider_scope(store, destination))
            pending = DeliveryIntent('b13-pending', product.reference, product.requirements.expectation,
                (member,), provider_scope(store, 'deliveries'), 'deliveries',
                expected=publication.current, evaluated_at=datetime.now(timezone.utc),
                knowledge_cut=box.evidence.knowledge_cut())
            action(box, 'command.delivery.prepare', {'intent': pending}, 'intent')
            result['fixture_seconds'] = time.monotonic()-fixture_started

            def snapshot():
                usage = journal.usage()
                database = journal.ledger.path
                files = {}
                for suffix in ('', '-wal', '-shm'):
                    path = Path(str(database)+suffix)
                    info = path.stat() if path.exists() else None
                    files[suffix or 'database'] = {'size_bytes': info.st_size if info else 0,
                        'allocated_bytes': info.st_blocks*512 if info and hasattr(info, 'st_blocks') else None}
                roots = tuple(journal._db.execute('SELECT owner_type,owner_id,digest FROM roots ORDER BY 1,2,3'))
                sql = '\n'.join(journal._db.iterdump()).encode()
                return {'sqlite_sha256': sha256(sql).hexdigest(),
                    'knowledge_cut': fingerprint(journal.knowledge_cut()), 'usage': usage,
                    'root_count': len(roots), 'roots_sha256': sha256(repr(roots).encode()).hexdigest(),
                    'pending_root_count': journal._db.execute(
                        "SELECT count(*) FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?",
                        (pending.delivery_id,)).fetchone()[0],
                    'ledger_files': files,
                    'sqlite_page_size': journal._db.execute('PRAGMA page_size').fetchone()[0],
                    'sqlite_page_count': journal._db.execute('PRAGMA page_count').fetchone()[0],
                    'sqlite_freelist_count': journal._db.execute('PRAGMA freelist_count').fetchone()[0],
                    'cas_object_count': len(journal.objects._sizes), 'cas_envelope_bytes': journal.objects.bytes_used,
                    'filesystem_free_bytes': shutil.disk_usage(journal.directory).free}

            def obligations():
                record = box.products.delivery(pending.delivery_id)
                check('pending_intent_preserved', record is not None and record.delivery_intent == pending and record.receipt is None)
                check('pending_edition_root_preserved', journal._db.execute(
                    "SELECT count(*) FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?",
                    (pending.delivery_id,)).fetchone()[0] == 1)
                check('pending_member_not_copied', not store.exists(destination))
                check('exact_edition_retained', box.products.edition(product.reference).accepted_use == product.reference)

            result['before'] = snapshot()
            if case == 'proof_read_bytes':
                query = ProductDeliveryQuery(edition=product.reference, limit=1, max_bytes=4*1024**2)
                page = box.products.deliveries(query)
                amount = page.bytes_used
                with measure(result['control']):
                    exact = box.products.deliveries(replace(query, max_bytes=amount))
                check('exact_proof_budget_accepted', exact.records == page.records and exact.complete and exact.bytes_used == amount)
                result['injections'].append({'owner': 'ProductDeliveryQuery', 'dimension': 'max_bytes',
                    'mode': 'Actual caller-provided read budget', 'accepted': amount, 'refused': amount-1})
                before_read = snapshot()
                with measure(result['boundary']):
                    try:
                        box.products.deliveries(replace(query, max_bytes=amount-1))
                    except StratboxError as error:
                        result['boundary']['code'] = error.code
                    else:
                        raise AssertionError('The below-boundary proof read unexpectedly succeeded.')
                after_read = snapshot()
                check('exact_proof_refusal', result['boundary']['code'] == 'evidence.page_limit')
                check('proof_read_is_canonically_read_only', before_read['sqlite_sha256'] == after_read['sqlite_sha256']
                    and before_read['knowledge_cut'] == after_read['knowledge_cut']
                    and before_read['usage'] == after_read['usage'])
                result['owner_boundary'] = {'before': before_read, 'after': after_read}
            else:
                commit = journal.commit_product_transition
                validate = journal._validate_capacity
                put_raw = journal.objects.put_raw
                capacity_guard = journal.ledger.capacity_guard
                mutations = []
                entered = False
                fired = False

                def set_limit(owner, attribute, limit, **details):
                    mutations.append((owner, attribute, getattr(owner, attribute)))
                    setattr(owner, attribute, limit)
                    result['injections'].append({'owner': type(owner).__name__, 'dimension': attribute,
                        'limit': limit, 'mode': 'Controlled boundary configuration inside the real canonical call', **details})

                def validate_boundary(*args, **kwargs):
                    nonlocal fired
                    if entered and not fired and kwargs.get('include_reservations') and kwargs.get('include_active'):
                        held = journal._capacity_reserved(include_active=True, protect_service=True)
                        if case == 'journal_records':
                            used = journal.ledger.usage('facts')[0]
                            set_limit(journal, 'capacity', used+held.records-1,
                                committed=used, reserved=held.records, projected=used+held.records)
                            fired = True
                        elif case == 'journal_bytes':
                            used = journal.ledger.usage('facts')[1]
                            set_limit(journal, 'max_bytes', used+held.bytes-1,
                                committed=used, reserved=held.bytes, projected=used+held.bytes)
                            fired = True
                        elif case == 'ledger_page_bytes':
                            used = journal.ledger.physical_bytes()
                            set_limit(journal.ledger, 'max_bytes', used+held.ledger_bytes-1,
                                allocated_pages_bytes=used, reserved=held.ledger_bytes, projected=used+held.ledger_bytes,
                                wal_is_separate=True)
                            fired = True
                    return validate(*args, **kwargs)

                def put_boundary(ref, raw):
                    nonlocal fired
                    if entered and not fired and ref.kind == 'product.transition' and ref.digest not in journal.objects._sizes:
                        objects = journal.objects
                        reserved_count, reserved_bytes = objects.reserved_capacity()
                        if case == 'object_count':
                            set_limit(objects, 'max_objects', len(objects._sizes)+reserved_count,
                                committed=len(objects._sizes), reserved=reserved_count, incoming=1)
                            fired = True
                        elif case == 'object_total_bytes':
                            set_limit(objects, 'max_bytes', objects.bytes_used+reserved_bytes+len(raw)-1,
                                committed=objects.bytes_used, reserved=reserved_bytes, incoming=len(raw))
                            fired = True
                        elif case == 'single_object_bytes':
                            set_limit(objects, 'max_object_bytes', len(raw)-1, incoming=len(raw))
                            fired = True
                        elif case == 'object_free_floor':
                            free = shutil.disk_usage(objects.directory).free
                            set_limit(objects, 'minimum_free_bytes', free+64*1024**2,
                                observed_actual_free=free, incoming=len(raw),
                                physical_pressure='Controlled reserve-floor injection; no disk filling or actual kernel ENOSPC')
                            fired = True
                    return put_raw(ref, raw)

                def guard_boundary():
                    nonlocal fired
                    if capacity_guard is not None:
                        capacity_guard()
                    if entered and not fired and case == 'transaction_io_rollback':
                        fired = True
                        result['staged'] = snapshot()
                        result['injections'].append({'owner': 'Ledger.capacity_guard', 'dimension': 'commit_io',
                            'mode': 'Controlled ENOSPC-like OSError after real SQL staging before commit; no disk filling',
                            'errno': errno.ENOSPC})
                        raise OSError(errno.ENOSPC, 'Controlled B13 after-staging I/O refusal')

                def measured_commit(*args, **kwargs):
                    nonlocal entered, fired
                    result['owner_boundary'] = {'before': snapshot()}
                    entered = True
                    journal._validate_capacity, journal.objects.put_raw = validate_boundary, put_boundary
                    journal.ledger.capacity_guard = guard_boundary
                    if case == 'journal_free_floor':
                        free = shutil.disk_usage(journal.directory).free
                        set_limit(journal, 'minimum_free_bytes', free+64*1024**2,
                            observed_actual_free=free,
                            physical_pressure='Controlled reserve-floor injection; no disk filling or actual kernel ENOSPC')
                        fired = True
                    try:
                        return commit(*args, **kwargs)
                    except BaseException as error:
                        result['owner_boundary']['error'] = {'type': type(error).__name__, 'code': getattr(error, 'code', None),
                            'errno': getattr(error, 'errno', None)}
                        raise
                    finally:
                        entered = False
                        for owner, attribute, previous in reversed(mutations):
                            setattr(owner, attribute, previous)
                        journal._validate_capacity, journal.objects.put_raw = validate, put_raw
                        journal.ledger.capacity_guard = capacity_guard
                        result['owner_boundary']['after'] = snapshot()
                        result['owner_boundary']['transaction_closed'] = not journal._db.in_transaction

                journal.commit_product_transition = measured_commit
                target = ProductPublicationIntent('b13-refused-'+case, 'withdraw', product.scope.slot,
                    publication.current, product.reference, 'Measure the explicitly controlled boundary.', datetime.now(timezone.utc))
                expected = 'unknown' if case == 'transaction_io_rollback' else 'failed'
                try:
                    with measure(result['boundary']):
                        outcome, _ = action(box, 'command.release.withdraw', {'intent': target}, expected=expected)
                    result['boundary'].update(outcome)
                finally:
                    journal.commit_product_transition = commit
                check('actual_owner_boundary_reached', fired and bool(result['injections']))
                boundary = result['owner_boundary']
                check('refused_canonical_transaction_unchanged', boundary['before']['sqlite_sha256'] == boundary['after']['sqlite_sha256']
                    and boundary['before']['knowledge_cut'] == boundary['after']['knowledge_cut']
                    and boundary['before']['roots_sha256'] == boundary['after']['roots_sha256'])
                check('transaction_closed_after_refusal', boundary['transaction_closed'])
                expected_code = ('evidence.object_limit' if case == 'single_object_bytes' else
                    'evidence.physical_capacity_exhausted' if case.endswith('free_floor') else 'evidence.capacity_exhausted')
                check('exact_boundary_diagnostic', boundary['error']['errno'] == errno.ENOSPC if case == 'transaction_io_rollback'
                    else boundary['error']['code'] == expected_code)
                if case == 'transaction_io_rollback':
                    check('real_staged_prefix_was_rolled_back', result['staged']['sqlite_sha256'] != boundary['before']['sqlite_sha256'])
                check('publication_pointer_unchanged', box.products.current(product.scope.slot) == publication.current)
                obligations()
                control = ProductPublicationIntent('b13-control-'+case, 'withdraw', product.scope.slot,
                    publication.current, product.reference, 'Run a new explicit control after restoring normal limits.', datetime.now(timezone.utc))
                with measure(result['control']):
                    outcome, receipt = action(box, 'command.release.withdraw', {'intent': control}, 'publication')
                result['control'].update(outcome)
                check('normal_control_succeeds', receipt.current.current is None and receipt.previous == publication.current)

            obligations()
            check('ephemeral_reservations_released', journal._work_reservations.entries == {}
                and journal._settlement_allocated == {})
            result['after'] = snapshot()
            result['collection'] = journal.collect_objects(limit=1000, max_scan=10000, max_read_bytes=64*1024**2)
            obligations()
            result['after_collection'] = snapshot()
            journal.validate_integrity()
            result['status'] = 'passed'
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=repository_default())
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--case', choices=CASES)
    parser.add_argument('--expected-source', default=EXPECTED_SOURCE)
    parser.add_argument('--case-timeout', type=float, default=45)
    args = parser.parse_args(argv)
    repository = args.repository.resolve()
    sys.path[:0] = [str(repository/'src'), str(repository/'scripts')]
    from qualification_inventory import source_digest
    from stratbox.shared.build import implementation_identity

    report = {'schema': ROLE, 'status': 'failed', 'measurement': True, 'requirement': 'PL-B13',
        'qualification_kind': 'controlled_boundary_measurement', 'is_frozen_pytest_node': False,
        'source_before_sha256': source_digest(repository), 'build_before_identity': implementation_identity(),
        'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repository, text=True).strip(),
        'probe_sha256': digest(Path(__file__)), 'fixture_helper_sha256': digest(repository/'tests/product_lifecycle_helpers.py'),
        'started_at': datetime.now(timezone.utc).isoformat(), 'cases': [], 'attempted_cases': [],
        'case_selection': [args.case] if args.case else list(CASES),
        'limitations': ['One measured witness per boundary; no median, percentile or throughput claim.',
            'Limits are explicitly injected inside the genuine owner call after normal Action admission.',
            'Physical reserve floors and the after-staging ENOSPC-like error are controlled injections; the disk is not filled.',
            'The ledger page allocation, SQLite file sizes, WAL/SHM and immutable-object bytes are reported separately.',
            'A pending real delivery is preserved; finite service settlement under full capacity remains a separate frozen shared-owner witness.']}
    started = time.monotonic()
    try:
        assert report['source_before_sha256'] == args.expected_source
        if args.case:
            report['attempted_cases'].append(args.case)
            measured_case = {'case': args.case, 'status': 'failed'}
            report['cases'].append(measured_case)
            one_case(repository, args.case, measured_case)
        else:
            native_directory = args.output.parent/(args.output.stem+'-cases')
            native_directory.mkdir(parents=True, exist_ok=True)
            for case in CASES:
                report['attempted_cases'].append(case)
                path = native_directory/(case+'.json')
                process = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--repository', str(repository),
                    '--case', case, '--expected-source', args.expected_source, '--output', str(path)],
                    capture_output=True, text=True, timeout=args.case_timeout, check=False)
                if not path.is_file():
                    raise RuntimeError('Boundary child produced no native report: '+case+' '+process.stderr[-2000:])
                child = json.loads(path.read_text())
                report['cases'].append({'case': case, 'status': child['status'],
                    'path': str(path.relative_to(args.output.parent)), 'sha256': digest(path),
                    'returncode': process.returncode, 'native': child})
                if process.returncode or child['status'] != 'passed':
                    raise RuntimeError('Boundary child did not pass: '+case)
        report['status'] = 'passed'
    except Exception as error:
        report['failure'] = {'type': type(error).__name__, 'message': str(error), 'code': getattr(error, 'code', None)}
    finally:
        report['source_after_sha256'] = source_digest(repository)
        report['source_sha256'] = report['source_after_sha256']
        report['build_after_identity'] = implementation_identity()
        report['source_unchanged'] = report['source_before_sha256'] == report['source_after_sha256'] == args.expected_source
        report['build_unchanged'] = report['build_before_identity'] == report['build_after_identity']
        report['probe_unchanged'] = report['probe_sha256'] == digest(Path(__file__))
        if not (report['source_unchanged'] and report['build_unchanged'] and report['probe_unchanged']):
            report['status'] = 'failed'
        report['duration_seconds'] = time.monotonic()-started
        report['finished_at'] = datetime.now(timezone.utc).isoformat()
        report['completed_cases'] = [case['case'] for case in report['cases'] if case['status'] == 'passed']
        report['all_ten_cases_passed'] = set(report['completed_cases']) == set(CASES)
        report['not_executed_cases'] = [case for case in CASES if case not in report['attempted_cases']]
        report['unfinished_cases'] = [case for case in report['attempted_cases'] if case not in report['completed_cases']]
        write(args.output, report)
        print(json.dumps({key: report.get(key) for key in ('status', 'completed_cases', 'failure', 'duration_seconds')}))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
