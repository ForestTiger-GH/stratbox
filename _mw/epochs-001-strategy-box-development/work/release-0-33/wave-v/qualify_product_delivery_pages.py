"""Native SDK qualification of real delivery pages on one frozen source tree."""
from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time


EXPECTED_SOURCE = '4024ffc43a429948dcdb53ae812923d8a008a8a9950a17cfb643743bb2b35333'
DEFAULT_REPOSITORY = Path('/workspace/scratch/b8e898e3e59c/stratbox')


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, default=DEFAULT_REPOSITORY)
    parser.add_argument('--output', type=Path, default=Path('/tmp/product-delivery-pages.json'))
    parser.add_argument('--expected-source', default=EXPECTED_SOURCE)
    args = parser.parse_args(argv)
    repository = args.repository.resolve()
    sys.path[:0] = [str(repository/'src'), str(repository/'tests'), str(repository/'scripts')]
    from qualification_inventory import source_digest
    from product_lifecycle_helpers import build_product
    import stratbox
    from stratbox.core.materials.references import provider_scope
    from stratbox.sdk.profile import LocalProfile
    from stratbox.shared.build import implementation_identity
    from stratbox.shared.data.codecs.canonical import canonical_tree
    from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember, ProductDeliveryQuery
    from stratbox.shared.errors import StratboxValueError

    report = {'schema': 'stratbox.wave-v-delivery-page-qualification/1', 'status': 'failed',
        'requirements': ['PL-Q64', 'PL-I29'], 'qualification_kind': 'native_functional',
        'is_frozen_pytest_node': False, 'measurement': False,
        'started_at': datetime.now(timezone.utc).isoformat(),
        'source_before_sha256': source_digest(repository),
        'build_before_identity': implementation_identity(),
        'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repository, text=True).strip(),
        'probe_sha256': sha(Path(__file__)), 'fixture_helper_sha256': sha(repository/'tests/product_lifecycle_helpers.py'),
        'loaded_package': str(Path(stratbox.__file__).resolve()),
        'checks': {}, 'refusals': {}, 'pages': [], 'counts': {},
        'limitations': ['Controlled local SDK profile with retained CSV bytes; no external publisher or transport qualification.',
            'This is separate native functional evidence, not an added frozen pytest node or a scale measurement.']}
    started = time.monotonic()

    def check(name, condition, observed=None):
        report['checks'][name] = {'passed': bool(condition), 'observed': observed}
        assert condition, name + ': ' + repr(observed)

    def call(box, action, inputs, port):
        with box.invoke(action, inputs=inputs) as result:
            assert result.outcome == 'succeeded', (action, result.diagnostics)
            return result.output(port)

    def publish(profile, product, identity):
        return call(profile.box, 'operation.release.publish', {
            'edition': profile.box.evidence.bind(product.reference),
            'expected_token': profile.box.products.current(product.scope.slot),
            'transition_id': identity, 'reason': 'Native frozen delivery pagination qualification.',
            'evaluated_at': datetime.now(timezone.utc)}, 'publication')

    def deliver(profile, product, identity):
        store = profile.providers['filestore']
        members = tuple(DeliveryMember(member.key, member.artifact,
            f'deliveries/{identity}/member-{index}.csv',
            provider_scope(store, f'deliveries/{identity}/member-{index}.csv'))
            for index, member in enumerate(product.edition.manifest.members))
        intent = DeliveryIntent(identity, product.reference, product.requirements.expectation, members,
            provider_scope(store, 'deliveries'), 'deliveries',
            expected=profile.box.products.current(product.scope.slot),
            evaluated_at=datetime.now(timezone.utc), knowledge_cut=profile.box.evidence.knowledge_cut())
        receipt = call(profile.box, 'operation.delivery.deliver', {'intent': intent}, 'delivery')
        assert receipt.outcome == 'confirmed' and all(member.status == 'confirmed' for member in receipt.members)
        for member in intent.members:
            assert store.inspect_file(member.destination).identity == member.artifact.byte_identity
        return intent, receipt

    def readonly(profile, name, operation):
        before_cut, before_usage = profile.box.evidence.knowledge_cut(), profile.journal.usage()
        try:
            return operation()
        finally:
            check(name + '.read_only_cut', profile.box.evidence.knowledge_cut() == before_cut)
            check(name + '.read_only_usage', profile.journal.usage() == before_usage)

    def refusal(profile, name, code, operation):
        try:
            readonly(profile, name, operation)
        except StratboxValueError as error:
            report['refusals'][name] = error.code
            check(name + '.exact_code', error.code == code, error.code)
        else:
            raise AssertionError(name + ': expected typed refusal ' + code)

    def describe(page):
        return {'ids': [record.delivery_intent.delivery_id for record in page.records],
            'cut': canonical_tree(page.knowledge_cut), 'complete': page.complete,
            'cursor_present': page.cursor is not None, 'scanned': page.scanned, 'bytes_used': page.bytes_used}

    try:
        check('exact_frozen_source_before', report['source_before_sha256'] == args.expected_source)
        check('source_checkout_import', Path(stratbox.__file__).resolve().is_relative_to(repository/'src'))
        with tempfile.TemporaryDirectory(prefix='stratbox-delivery-pages-') as temporary:
            directory = Path(temporary)
            with LocalProfile(directory/'profile', artifact_root=directory/'files') as profile:
                product = build_product(profile.box, product_id='adhoc:native.delivery-pages')
                unrelated = build_product(profile.box, value=13, product_id='adhoc:native.other-delivery')
                publication = publish(profile, product, 'native-pages-publish')
                other_publication = publish(profile, unrelated, 'native-other-publish')
                initial_ids = ['native-pages-01', 'native-pages-02', 'native-pages-03']
                delivered = []
                delivered.append(deliver(profile, product, initial_ids[0]))
                delivered.append(deliver(profile, unrelated, 'native-other-01'))
                delivered.append(deliver(profile, product, initial_ids[1]))
                delivered.append(deliver(profile, product, initial_ids[2]))
                query = ProductDeliveryQuery(edition=product.reference, limit=1, scan_limit=100, max_bytes=4*1024**2)
                first = readonly(profile, 'first_page', lambda: profile.box.products.deliveries(query))
                check('nonempty_limit_one', len(first.records) == 1 and not first.complete and first.cursor is not None)
                check('first_exact_edition', first.records[0].delivery_intent.edition == product.reference)
                old_cut = first.knowledge_cut
                report['pages'].append(describe(first))
                later_id = 'native-pages-04'
                delivered.append(deliver(profile, product, later_id))
                check('later_delivery_advances_canonical_cut', profile.box.evidence.knowledge_cut().sequence > old_cut.sequence)
                expected_current_cut = profile.box.evidence.knowledge_cut()
                identifiers = [first.records[0].delivery_intent.delivery_id]
                page = first
                while page.cursor is not None:
                    assert len(report['pages']) <= len(initial_ids)
                    page = readonly(profile, 'continuation_' + str(len(report['pages'])),
                        lambda: profile.box.products.deliveries(replace(query, cursor=page.cursor)))
                    check('page_' + str(len(report['pages'])) + '.same_cut', page.knowledge_cut == old_cut)
                    check('page_' + str(len(report['pages'])) + '.bounded',
                        len(page.records) <= query.limit and page.scanned <= query.scan_limit and page.bytes_used <= query.max_bytes)
                    identifiers.extend(record.delivery_intent.delivery_id for record in page.records)
                    report['pages'].append(describe(page))
                check('earlier_ids_exactly_once', identifiers == initial_ids and len(set(identifiers)) == 3, identifiers)
                check('later_and_other_editions_excluded', later_id not in identifiers and 'native-other-01' not in identifiers)
                check('continuation_is_read_only', profile.box.evidence.knowledge_cut() == expected_current_cut)

                current = readonly(profile, 'current_page', lambda: profile.box.products.deliveries(
                    ProductDeliveryQuery(edition=product.reference)))
                check('new_query_sees_later_delivery', [row.delivery_intent.delivery_id for row in current.records]
                    == [*initial_ids, later_id] and current.complete)
                unfiltered = readonly(profile, 'old_unfiltered', lambda: profile.box.products.deliveries(
                    ProductDeliveryQuery(cut=old_cut)))
                check('old_unfiltered_cut_is_exact', [row.delivery_intent.delivery_id for row in unfiltered.records]
                    == [initial_ids[0], 'native-other-01', *initial_ids[1:]] and unfiltered.complete)
                refusal(profile, 'cursor_filter_change', 'evidence.cursor_invalid',
                    lambda: profile.box.products.deliveries(replace(query, edition=None, cursor=first.cursor)))
                refusal(profile, 'cursor_tamper', 'evidence.cursor_invalid',
                    lambda: profile.box.products.deliveries(replace(query, cursor=first.cursor + 'tampered')))
                refusal(profile, 'proof_byte_limit', 'evidence.page_limit',
                    lambda: profile.box.products.deliveries(replace(query, cut=old_cut, max_bytes=1)))
                refusal(profile, 'proof_scan_limit', 'evidence.scan_limit',
                    lambda: profile.box.products.deliveries(replace(query, cut=old_cut, scan_limit=1)))

                scan_query = replace(query, cut=old_cut, limit=100, scan_limit=2)
                scanned_ids, scan_pages = [], []
                while True:
                    scanned_page = readonly(profile, 'scan_page_' + str(len(scan_pages)),
                        lambda: profile.box.products.deliveries(scan_query))
                    check('scan_page_' + str(len(scan_pages)) + '.bound', scanned_page.scanned <= 2)
                    scanned_ids.extend(row.delivery_intent.delivery_id for row in scanned_page.records)
                    scan_pages.append(describe(scanned_page))
                    if scanned_page.complete:
                        break
                    assert len(scan_pages) <= len(initial_ids)
                    scan_query = replace(scan_query, cursor=scanned_page.cursor)
                check('scan_bound_continuation_exact', scanned_ids == initial_ids and len(scan_pages) == 3)
                report['scan_pages'] = scan_pages
                bytes_page = readonly(profile, 'bounded_bytes_page', lambda: profile.box.products.deliveries(
                    replace(query, cut=old_cut, limit=100, max_bytes=first.bytes_used)))
                check('byte_bound_is_incomplete', len(bytes_page.records) == 1 and not bytes_page.complete
                    and bytes_page.cursor is not None and bytes_page.bytes_used <= first.bytes_used)
                report['byte_limited_page'] = describe(bytes_page)

                first_view = readonly(profile, 'machine_first_page', lambda: profile.box.describe_product(
                    first, limit=1, max_bytes=16384))
                current_view = readonly(profile, 'machine_complete_source_truncated_view',
                    lambda: profile.box.describe_product(current, limit=1, max_bytes=16384))
                check('query_completeness_preserved', first_view['source_complete'] is False
                    and first_view['query_cursor'] == first.cursor and first_view['complete'] is False)
                check('display_truncation_is_separate', current_view['source_complete'] is True
                    and current_view['view_truncated'] is True and current_view['complete'] is False
                    and current_view['view_pages']['records']['next_offset'] == 1)
                encoded = json.dumps(current_view, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode()
                forbidden = [str(directory), 'deliveries/', product.member.artifact.reference.location]
                forbidden.extend(member.destination for intent, _ in delivered for member in intent.members)
                check('machine_projection_safe_and_bounded', len(encoded) <= 16384
                    and all(value.encode() not in encoded for value in forbidden), {'bytes': len(encoded)})
                refusal(profile, 'machine_byte_limit', 'evidence.page_limit',
                    lambda: profile.box.describe_product(current, limit=1, max_bytes=256))
                report['machine_view'] = current_view
                check('publication_unchanged', profile.box.products.current(product.scope.slot) == publication.current
                    and profile.box.products.current(unrelated.scope.slot) == other_publication.current)
                profile.journal.validate_integrity()
                report['counts'] = {name: profile.journal.usage()[name] for name in (
                    'product_editions', 'product_transitions', 'product_delivery_intents', 'product_delivery_outcomes')}
                report['counts'].update(actual_file_writes=len(delivered), exact_filtered_earlier_deliveries=len(initial_ids),
                    fixed_cut_pages=len(report['pages']), scan_limited_pages=len(scan_pages),
                    typed_refusals=len(report['refusals']))
                check('actual_canonical_counts', report['counts']['product_editions'] == 2
                    and report['counts']['product_transitions'] == 2
                    and report['counts']['product_delivery_intents'] == 5
                    and report['counts']['product_delivery_outcomes'] == 5)
                report['edition'] = canonical_tree(product.reference)
                report['fixed_cut'] = canonical_tree(old_cut)
                report['final_cut'] = canonical_tree(profile.box.evidence.knowledge_cut())
                report['actual_delivery_ids'] = [intent.delivery_id for intent, _ in delivered]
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
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
        print(json.dumps({key: report[key] for key in ('status', 'source_before_sha256', 'source_after_sha256',
            'build_before_identity', 'build_after_identity', 'counts', 'duration_seconds')}, sort_keys=True))
    return report['status'] != 'passed'


if __name__ == '__main__':
    raise SystemExit(main())
