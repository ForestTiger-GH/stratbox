"""Exercise all five canonical product row quotas through actual local Actions.

This is native functional boundary evidence, not a collected pytest node or a
throughput measurement. Observers call the real journal methods unchanged and
record SQLite state immediately around their rejected transaction boundaries.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time


DIMENSIONS = ('product_editions', 'product_slots', 'product_transitions',
              'product_delivery_intents', 'product_delivery_outcomes')
EXPECTED_SOURCE = '4024ffc43a429948dcdb53ae812923d8a008a8a9950a17cfb643743bb2b35333'
DEFAULT_REPOSITORY = Path('/workspace/scratch/b8e898e3e59c/stratbox')


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=DEFAULT_REPOSITORY)
    parser.add_argument('--output', type=Path, default=Path('/tmp/product-quotas.json'))
    parser.add_argument('--expected-source', default=EXPECTED_SOURCE)
    parser.add_argument('--dimension', choices=DIMENSIONS, action='append')
    args = parser.parse_args(argv)
    repository = args.repository.resolve()
    sys.path[:0] = [str(repository/'src'), str(repository/'tests'), str(repository/'scripts')]
    from qualification_inventory import source_digest
    from product_lifecycle_helpers import build_product, table_requirements
    from stratbox.core.materials.references import provider_scope
    from stratbox.sdk.profile import LocalProfile, PersistentLimits
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.assessment import Assessment
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember, ProductPublicationIntent

    dimensions = args.dimension or list(DIMENSIONS)
    report = {'schema': 'stratbox.wave-v-product-quota-qualification/1', 'status': 'failed',
        'requirements': ['PL-Q65', 'PL-I23'], 'qualification_kind': 'native_functional',
        'is_frozen_pytest_node': False, 'measurement': False,
        'source_before_sha256': source_digest(repository), 'build_before_identity': implementation_identity(),
        'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repository, text=True).strip(),
        'probe_sha256': sha(Path(__file__)), 'fixture_helper_sha256': sha(repository/'tests/product_lifecycle_helpers.py'),
        'started_at': datetime.now(timezone.utc).isoformat(), 'dimensions': {},
        'limitations': [
            'The five product row dimensions retain audit history; collection does not reclaim historical row quotas.',
            'Exact transaction atomicity permits unrooted CAS staging before a refused commit; bounded collection is inspected separately.',
            'General journal/proof/object/physical-space ceilings and service settlement are separate common-owner contracts.',
            'No throughput or large-scale cost claim is made by this boundary probe.']}
    started = time.monotonic()

    def call(box, action, inputs, port=None, *, failed=False):
        with box.invoke(action, inputs=inputs) as result:
            codes = sorted({item.code for item in result.diagnostics})
            expected = 'failed' if failed else 'succeeded'
            assert result.outcome == expected, (action, result.outcome, codes)
            return (codes if failed else result.output(port) if port else None)

    def counters(journal):
        usage = journal.usage()
        return {key: usage[key] for key in DIMENSIONS}

    def snapshot(journal):
        raw = '\n'.join(journal._db.iterdump()).encode()
        return {'sqlite_sha256': sha256(raw).hexdigest(),
            'cut': fingerprint(journal.knowledge_cut()), 'counts': counters(journal),
            'root_count': journal._db.execute('SELECT count(*) FROM roots').fetchone()[0]}

    def observe(journal, method_name, observations):
        original = getattr(journal, method_name)

        def observed(*values, **options):
            selected = method_name != 'commit_acceptance' or any(
                record.get('product_edition') for record in options.get('records', ()))
            if not selected:
                return original(*values, **options)
            before = snapshot(journal)
            try:
                return original(*values, **options)
            except BaseException as error:
                after = snapshot(journal)
                observations.append({'method': method_name, 'code': getattr(error, 'code', None),
                    'type': type(error).__name__, 'before': before, 'after': after,
                    'complete_sqlite_unchanged': before == after, 'transaction_closed': not journal._db.in_transaction})
                raise

        setattr(journal, method_name, observed)

    def transition(profile, product, identity, operation='publish'):
        return ProductPublicationIntent(identity, operation, product.scope.slot,
            profile.box.products.current(product.scope.slot), product.reference,
            'Exercise the exact canonical product row quota.', datetime.now(timezone.utc))

    def publish(profile, product, identity):
        intent = transition(profile, product, identity)
        receipt = call(profile.box, 'command.release.publish', {'intent': intent}, 'publication')
        return intent, receipt

    def delivery(profile, product, identity):
        store = profile.providers['filestore']
        members = tuple(DeliveryMember(member.key, member.artifact,
            f'deliveries/{identity}/member-{index}.csv',
            provider_scope(store, f'deliveries/{identity}/member-{index}.csv'))
            for index, member in enumerate(product.edition.manifest.members))
        return DeliveryIntent(identity, product.reference, product.requirements.expectation, members,
            provider_scope(store, 'deliveries'), 'deliveries',
            expected=profile.box.products.current(product.scope.slot),
            evaluated_at=datetime.now(timezone.utc), knowledge_cut=profile.box.evidence.knowledge_cut())

    def prepare_second_members(profile):
        requirements, representation = table_requirements(profile.box)
        dataset = SourceDataset('fixture', ({'period': '2026-11', 'metric': 'balance', 'value': 13},),
            assessment=Assessment('complete'))
        with profile.box.invoke('command.observations.validate', inputs={'dataset': dataset}) as accepted:
            assert accepted.outcome == 'succeeded', accepted.diagnostics
            content = accepted.accepted_use('dataset')
        member = call(profile.box, 'operation.product.member', {
            'dataset': profile.box.evidence.bind(content), 'key': requirements.member_rules[0].key,
            'profile': representation, 'destination': 'objects'}, 'member')
        return requirements, member

    try:
        assert report['source_before_sha256'] == args.expected_source
        for dimension in dimensions:
            case_started = time.monotonic()
            case = {'status': 'failed', 'limit_name': 'max_' + dimension, 'configured_limit': 1,
                'observations': [], 'checks': {}, 'diagnostics': []}
            report['dimensions'][dimension] = case

            def check(name, value):
                case['checks'][name] = bool(value)
                assert value, dimension + ': ' + name

            with tempfile.TemporaryDirectory(prefix='stratbox-product-quota-') as temporary:
                directory = Path(temporary)
                with LocalProfile(directory/'profile', artifact_root=directory/'files',
                        limits=PersistentLimits(journal={'max_' + dimension: 1})) as profile:
                    journal, box, store = profile.journal, profile.box, profile.providers['filestore']
                    method = ('commit_acceptance' if dimension == 'product_editions'
                        else 'commit_product_transition' if dimension in {'product_slots', 'product_transitions'}
                        else 'register_product_delivery' if dimension == 'product_delivery_intents'
                        else 'record_product_delivery')
                    observe(journal, method, case['observations'])
                    product = build_product(box)
                    case['initial_counts'] = counters(journal)

                    if dimension == 'product_editions':
                        check('boundary_one_accepted', journal.usage()[dimension] == 1)
                        requirements, member = prepare_second_members(profile)
                        case['diagnostics'] = call(box, 'operation.product.build',
                            {'requirements': requirements, 'members': (member,)}, failed=True)
                        check('second_edition_absent', journal.usage()[dimension] == 1)
                        check('accepted_first_edition_unchanged', box.products.edition(product.reference).accepted_use == product.reference)
                    elif dimension == 'product_slots':
                        other = build_product(box, value=13, product_id='adhoc:quota.other-slot')
                        intent, publication = publish(profile, product, 'quota-publish')
                        check('boundary_one_accepted', journal.usage()[dimension] == 1)
                        other_before = box.products.current(other.scope.slot)
                        refused = transition(profile, other, 'quota-new-slot')
                        case['diagnostics'] = call(box, 'command.release.publish', {'intent': refused}, failed=True)
                        check('both_pointers_unchanged_after_refusal', box.products.current(product.scope.slot) == publication.current
                            and box.products.current(other.scope.slot) == other_before)
                        withdrawn = call(box, 'command.release.withdraw',
                            {'intent': transition(profile, product, 'quota-withdraw', 'withdraw')}, 'publication')
                        check('zero_slot_delta_mutation_allowed_at_limit', withdrawn.current.current is None
                            and journal.usage()[dimension] == 1)
                        check('tombstone_slot_capacity_is_not_erased', withdrawn.current.generation == 2)
                    elif dimension == 'product_transitions':
                        intent, publication = publish(profile, product, 'quota-publish')
                        check('boundary_one_accepted', journal.usage()[dimension] == 1)
                        refused = transition(profile, product, 'quota-withdraw', 'withdraw')
                        case['diagnostics'] = call(box, 'command.release.withdraw', {'intent': refused}, failed=True)
                        check('pointer_unchanged_after_refusal', box.products.current(product.scope.slot) == publication.current)
                        replay = call(box, 'command.release.publish', {'intent': intent}, 'publication')
                        check('exact_replay_at_limit_is_idempotent', replay == publication and journal.usage()[dimension] == 1)
                    else:
                        _, publication = publish(profile, product, 'quota-publish')
                        first = delivery(profile, product, 'quota-first')
                        completed = call(box, 'operation.delivery.deliver', {'intent': first}, 'delivery')
                        check('boundary_one_accepted', journal.usage()[dimension] == 1 and completed.outcome == 'confirmed')
                        second = delivery(profile, product, 'quota-second')
                        case['diagnostics'] = call(box, 'operation.delivery.deliver', {'intent': second}, failed=True)
                        check('publication_unchanged_after_refusal', box.products.current(product.scope.slot) == publication.current)
                        check('first_delivery_history_unchanged', box.products.delivery(first.delivery_id).receipt == completed)
                        check('quota_not_exceeded', journal.usage()[dimension] == 1)
                        if dimension == 'product_delivery_intents':
                            check('refused_intent_absent', box.products.delivery(second.delivery_id) is None)
                            check('no_member_effect_before_intent_admission',
                                all(not store.exists(member.destination) for member in second.members))
                        else:
                            pending = box.products.delivery(second.delivery_id)
                            check('admitted_intent_remains_pending', pending is not None and pending.receipt is None)
                            check('pending_root_survives_refused_outcome', journal._db.execute(
                                "SELECT count(*) FROM roots WHERE owner_type='product.delivery.pending' AND owner_id=?",
                                (second.delivery_id,)).fetchone()[0] == 1)
                            physical = []
                            for member in second.members:
                                effect_id = fingerprint(('product.delivery.member', second.identity, member.key.identity))
                                effect = profile.providers['effect_state'].get(effect_id)
                                physical.append(effect is not None and effect.status == 'confirmed'
                                    and store.inspect_file(member.destination).identity == member.artifact.byte_identity)
                            check('actual_member_success_is_retained_separately', all(physical))
                        replay = call(box, 'operation.delivery.deliver', {'intent': first}, 'delivery')
                        check('exact_replay_at_limit_is_idempotent', replay == completed and journal.usage()[dimension] == 1)

                    check('real_canonical_capacity_refusal_observed', bool(case['observations'])
                        and all(row['code'] == 'evidence.capacity_exhausted' for row in case['observations']))
                    check('refused_transaction_has_no_sqlite_prefix', all(row['complete_sqlite_unchanged']
                        and row['transaction_closed'] for row in case['observations']))
                    check('temporary_work_capacity_released', journal._work_reservations.entries == {}
                        and journal._settlement_allocated == {})
                    case['collection'] = journal.collect_objects(limit=1000, max_scan=10000, max_read_bytes=64*1024**2)
                    check('audit_row_quota_survives_collection', journal.usage()[dimension] == 1)
                    check('accepted_first_edition_survives_collection', box.products.edition(product.reference).accepted_use == product.reference)
                    journal.validate_integrity()
                    case['final_counts'] = counters(journal)
                    case['status'] = 'passed'
            case['duration_seconds'] = time.monotonic() - case_started
        report['status'] = 'passed'
    except Exception as error:
        report['failure'] = {'type': type(error).__name__, 'message': str(error), 'code': getattr(error, 'code', None)}
        report['status'] = 'failed'
    finally:
        report['source_after_sha256'] = source_digest(repository)
        report['source_sha256'] = report['source_after_sha256']
        report['build_after_identity'] = implementation_identity()
        report['source_unchanged'] = report['source_before_sha256'] == report['source_after_sha256'] == args.expected_source
        report['build_unchanged'] = report['build_before_identity'] == report['build_after_identity']
        report['probe_unchanged'] = report['probe_sha256'] == sha(Path(__file__))
        if not (report['source_unchanged'] and report['build_unchanged'] and report['probe_unchanged']):
            report['status'] = 'failed'
        report['duration_seconds'] = time.monotonic() - started
        report['finished_at'] = datetime.now(timezone.utc).isoformat()
        report['covered_dimensions'] = [key for key, case in report['dimensions'].items() if case['status'] == 'passed']
        report['all_five_dimensions_passed'] = set(report['covered_dimensions']) == set(DIMENSIONS)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
        print(json.dumps({key: report.get(key) for key in ('status', 'covered_dimensions', 'failure',
            'duration_seconds', 'source_after_sha256')}, sort_keys=True))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
