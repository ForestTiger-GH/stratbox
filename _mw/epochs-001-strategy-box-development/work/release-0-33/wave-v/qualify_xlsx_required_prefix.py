"""Measure the required 100k-observation XLSX prefix with full numerical readback.

This separate single-attempt Work probe reuses the frozen product benchmark's
Fixture, instrumentation and ordinary Actions. It does not attempt managed
assembly, publication or delivery, and cannot replace their native outcomes.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import signal
import sys


def required_prefix(fixture):
    f = fixture
    with f.phase('prework_metrics'):
        f.report['storage_before'] = benchmark.storage(f.profile)
        f.report['physical_before'] = benchmark.physical(f.root)
    content = f.content()
    view = f.action('view', 'command.view.prepare',
        {'dataset': f.box.evidence.bind(content)}, refs=('view',))
    represented = f.action('render', 'command.product.render',
        {'view': f.box.evidence.bind(view.references['view'])},
        parameters={'format': 'xlsx'}, ports=('product',), refs=('product',))
    retained = f.action('retention', 'command.artifact.commit', {
        'material': f.box.evidence.bind(represented.references['product']),
        'destination': 'retained',
    }, ports=('reference',), refs=('reference',))
    reference = retained.outputs['reference']
    f.report['representation_identity'] = asdict(represented.outputs['product'].identity)
    f.report['retained_identity'] = asdict(reference.identity)
    if reference.identity != represented.outputs['product'].identity:
        raise AssertionError('The retained reference differs from the accepted XLSX representation.')
    with f.phase('physical_readback'):
        if f.store.inspect_file(reference.location).identity != reference.identity:
            raise AssertionError('The retained physical XLSX bytes differ from the actual receipt.')
    from openpyxl import load_workbook
    with f.phase('xlsx_numeric_readback'), f.store.open_read(reference.location) as source:
        workbook = load_workbook(source, read_only=True, data_only=True)
        try:
            if workbook.sheetnames != ['observations']:
                raise AssertionError('The retained XLSX sheet structure differs from the selected fixture.')
            rows = workbook['observations'].iter_rows(values_only=True)
            if next(rows) != ('period', 'metric', 'subject', 'value'):
                raise AssertionError('The retained XLSX columns differ from the selected fixture.')
            row_count = 0
            for index, row in enumerate(rows):
                if row != ('2026-11', 'fixture.value', str(index), index):
                    raise AssertionError('A retained XLSX numerical cell differs from the original observations.')
                row_count += 1
            if row_count != f.case.rows:
                raise AssertionError('The retained XLSX row count differs from the original observations.')
            f.report['xlsx_numeric_readback'] = {
                'rows': row_count, 'cells': 4 * row_count, 'all_selected_cells_equal': True,
            }
        finally:
            workbook.close()
    from stratbox.shared.data.codecs.identity import fingerprint
    proof_budget = f.journal.max_value_bytes
    remaining = proof_budget
    proof_reads = []
    with f.phase('canonical_proof_readback'):
        for label, accepted in (
            ('content', content), ('view', view.references['view']),
            ('representation', represented.references['product']),
            ('retained_reference', retained.references['reference']),
        ):
            declared = f.journal.value_size(accepted, max_bytes=4 * 1024**2)
            if declared > remaining:
                raise benchmark.RouteRefusal('exact_canonical_proof_readback', 'failed', ('evidence.object_limit',))
            restored = f.journal.value(accepted, max_bytes=remaining)
            try:
                if fingerprint(restored) != accepted.value_identity:
                    raise AssertionError('The retained canonical payload differs from the exact accepted reference.')
                proof_reads.append({'role': label, 'accepted_use': asdict(accepted),
                    'decoded_bytes': declared, 'exact_identity_verified': True})
            finally:
                del restored
            remaining -= declared
    after = benchmark.storage(f.profile)
    maximum_fact_bytes = f.report['configuration']['journal']['max_record_bytes']
    if after['largest_fact_bytes'] > maximum_fact_bytes:
        raise AssertionError('A journal fact exceeded the unchanged recorded fact-size limit.')
    f.report['canonical_proof_readback'] = {
        'read_budget_bytes': proof_budget, 'used_decoded_bytes': proof_budget - remaining,
        'budget_source': 'One global explicit read ceiling equal to the existing journal max_value_bytes; no profile or managed proof limit was changed.',
        'metadata_read_budget_bytes': 4 * 1024**2, 'values': proof_reads,
        'all_exact_payloads_available': True,
    }
    f.report['bounded_facts'] = {
        'largest_fact_bytes': after['largest_fact_bytes'],
        'recorded_max_record_bytes': maximum_fact_bytes, 'within_recorded_limit': True,
    }
    usage = f.journal.usage()
    managed = {name: usage.get(name, 0) for name in (
        'product_editions', 'product_slots', 'product_transitions',
        'product_delivery_intents', 'product_delivery_outcomes',
    )}
    if any(managed.values()):
        raise AssertionError('The required one-shot prefix created managed obligations.')
    f.report['guarantees'] = {
        'exact_retained_bytes': True, 'all_selected_numerical_cells_equal': True,
        'managed_records': managed, 'zero_managed_records': True,
        'bounded_journal_facts': True, 'full_exact_prefix_proof_available': True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', type=Path, required=True)
    parser.add_argument('--freeze', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    repository, output = args.repository.resolve(), args.output.resolve()
    if output.exists():
        raise FileExistsError('Native evidence already exists; choose a fresh output path.')
    sys.path.insert(0, str(repository/'scripts'))
    global benchmark
    import benchmark_product_lifecycle as benchmark
    script_path = Path(__file__).resolve()
    script_before = sha256(script_path.read_bytes()).hexdigest()
    freeze_body = args.freeze.resolve().read_bytes()
    freeze, freeze_digest = json.loads(freeze_body), sha256(freeze_body).hexdigest()
    case = benchmark.Case(
        'xlsx-observations-100000-required-prefix', 'PL-B03', 'one_shot',
        rows=100000, format='xlsx', samples=1, warmups=0, timeout=600,
        sampling_reason='Separate required-prefix scope: one fresh native attempt, no statistical latency claim.',
    )
    original_execute = benchmark.execute
    benchmark.execute = required_prefix
    def timed_out(*_):
        raise benchmark.SampleTimeout()
    previous_alarm = signal.signal(signal.SIGALRM, timed_out)
    previous_term = signal.signal(signal.SIGTERM, timed_out)
    signal.setitimer(signal.ITIMER_REAL, case.timeout)
    try:
        report = benchmark.run_sample(repository, case, 'current', allocations=False)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_alarm)
        signal.signal(signal.SIGTERM, previous_term)
        benchmark.execute = original_execute
    issues = []
    if not (report['source_unchanged'] and report['source_before_sha256'] == freeze['source_sha256']
            and report['commit'] == freeze['commit']
            and report['build_identity'] == freeze['build_identity']):
        issues.append('The captured source/build differs from the selected unchanged freeze.')
    if sha256(script_path.read_bytes()).hexdigest() != script_before:
        issues.append('The supplemental Work probe changed during capture.')
    if sha256(args.freeze.resolve().read_bytes()).hexdigest() != freeze_digest:
        issues.append('The selected source-freeze artifact changed during capture.')
    completed = (report['outcome'] == 'completed'
                 and report.get('xlsx_numeric_readback') == {
                     'rows': 100000, 'cells': 400000, 'all_selected_cells_equal': True,
                 }
                 and report.get('guarantees', {}).get('zero_managed_records') is True
                 and report.get('canonical_proof_readback', {}).get('all_exact_payloads_available') is True
                 and report.get('bounded_facts', {}).get('within_recorded_limit') is True)
    report.update(
        schema='stratbox.product-xlsx-required-prefix-probe/1',
        status='passed' if completed and not issues else 'incomplete',
        qualification_scope='PL-B03 required formation/view/XLSX rendering/retention/full numerical readback only.',
        managed_scope='The optional managed attempt is a separate native report; its outcome is not promoted.',
        measured_samples=1, warmups=0,
        source_freeze={'path': str(args.freeze.resolve()), 'sha256': freeze_digest},
        supplemental_harness={'path': str(script_path), 'sha256': script_before},
        command=[sys.executable, *sys.argv],
        validation_issues=issues,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        json.dump(report, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
    print(json.dumps({key: report.get(key) for key in (
        'status', 'outcome', 'end_to_end_ms', 'rss_peak_bytes', 'xlsx_numeric_readback',
        'source_unchanged', 'validation_issues',
    )}, sort_keys=True), flush=True)
    return int(report['status'] != 'passed')


if __name__ == '__main__':
    raise SystemExit(main())
