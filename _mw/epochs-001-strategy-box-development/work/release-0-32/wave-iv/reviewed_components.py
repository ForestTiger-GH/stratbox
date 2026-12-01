"""Validate root-approved functional reviews without transferring old timings."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from verify_inputs import ROOT, WORK, verify_entry

COMPONENT_APPROVAL = '151d949954df65a8038dd4e7421a739068d7f94fce2aafc80cb7a6dee78cb890'
RETAINED_APPROVAL = '7aca26410c531fd02961ae96ec85622cdb0cbff18b2d364e6c44a16eddedc4c0'
_VERIFIED = {}


def require(value, reason):
    if not value:
        raise ValueError(reason)


def reference(ref, base=WORK):
    path = Path(ref['path'])
    if not path.is_absolute():
        path = (WORK if str(path).startswith('evidence/') else base) / path
    normalized = {'path': str(path.resolve().relative_to(WORK.resolve())), 'sha256': ref['sha256']}
    actual = verify_entry(normalized)
    _VERIFIED[normalized['path']] = normalized
    return actual, normalized


def read(ref, base=WORK):
    path, normalized = reference(ref, base)
    return json.loads(path.read_text()), normalized


def delta(original, final):
    return {name: (original['files'].get(name), final['files'].get(name))
        for name in set(original['files']) | set(final['files'])
        if original['files'].get(name) != final['files'].get(name)}


def approved(report, item, frozen, digest, schema):
    require(sha256((WORK/item['path']).read_bytes()).hexdigest() == digest,
        'The review bytes differ from the explicitly approved dossier.')
    require(report['schema'] == schema and report['status'] == 'passed' and report['reviewed'] is True,
        'The functional review is incomplete or unreviewed.')
    require(report['source_sha256'] == frozen['source_sha256'] and report['build_identity'] == frozen['build_identity'],
        'The approved review addresses another final package.')
    decision = report['root_decision']
    require(decision['status'] == 'accepted_scoped_functional_evidence' and decision['reviewer'] == 'root'
        and decision.get('decision'), 'The explicit scoped root decision is absent.')


def component(report, item, frozen):
    _VERIFIED.clear()
    approved(report, item, frozen, COMPONENT_APPROVAL, 'stratbox.wave-iv-final-component-evidence-review/1')
    base = (WORK/item['path']).parent
    old, _ = read(report['source_manifests']['original'], base)
    current, _ = read(report['source_manifests']['final'], base)
    previous, _ = read(report['source_manifests']['previous_final'], base)
    require(current == frozen and old['source_sha256'] == report['original_source_sha256'], 'Component source manifests differ.')
    described = {name: (row['original_sha256'], row['final_sha256'])
        for name, row in report['all_changed_executable_or_test_files'].items()}
    require(described == delta(old, frozen), 'Component review omits a changed executable input.')
    described_impact = {name: (row['previous_sha256'], row['final_sha256'])
        for name, row in report['impact_delta_review']['exact_changed_files'].items()}
    require(described_impact == delta(previous, frozen) and report['impact_delta_review']['timing_memory_transfer'] is False,
        'The previous adoption-to-final impact delta or its scope differs.')
    for name, row in report['storage_owner_hash_review'].items():
        require((row['original_sha256'], row['final_sha256']) == (old['files'].get(name), frozen['files'].get(name)),
            'A reviewed storage owner hash differs.')
        require(row['byte_identical'] == (row['original_sha256'] == row['final_sha256']), 'Storage identity was overstated.')
    available = {row['component']: row for row in report['component_dispositions']}
    selected = available[item['component']]
    require(selected.get('eligible_support') and selected.get('not_transferred'), 'The selected functional scope lacks limits.')
    adoption = report['fresh_small_adoption']
    smoke, _ = read({'path': adoption['report'], 'sha256': adoption['report_sha256']}, base)
    reference({'path': adoption['script'], 'sha256': adoption['script_sha256']}, base)
    require(smoke['status'] == 'passed' and smoke['source_before_sha256'] == smoke['source_after_sha256'] == previous['source_sha256'],
        'The predecessor functional adoption is missing or source-mixed.')
    require(smoke['forbidden_helper_calls'] == {'quantity_derivation': 0, 'scientific_result_witness': 0}, 'Adoption entered an excluded new path.')
    pure = available['pure_calendar_and_coverage']
    algorithm, _ = read(pure['original_artifact'], base)
    require(algorithm['status'] == 'passed' and algorithm['source_unchanged'] is True
        and algorithm['source_sha256'] == old['source_sha256'] and len(algorithm['samples']) == 42, 'Original pure matrix is incomplete.')
    for name, row in pure['same_owner_and_harness_hashes'].items():
        require(row['original_sha256'] == row['final_sha256'] == old['files'].get(name) == frozen['files'].get(name), 'Pure owner or harness changed.')
    for sample in algorithm['samples']:
        reference({'path': 'lifecycle-algorithms-samples/' + sample['path'], 'sha256': sample['sha256']}, base)
        require(sample['status'] == 'passed' and sample['source_sha256'] == old['source_sha256'], 'A pure native sample differs.')
    capture, _ = read(available['basis_and_generic_dependency_impact']['original_capture'], base)
    require(capture['source_sha256'] == old['source_sha256'] and len(capture['files_sha256']) == 19, 'The original storage capture census differs.')
    storage_base = base/'storage-scale-b7c'
    for name, digest in capture['files_sha256'].items():
        native, _ = read({'path': name, 'sha256': digest}, storage_base)
        if 'source_digest' in native:
            require(native['source_digest'] == old['source_sha256'], 'An original storage source identity differs.')
    legacy = available['legacy_currentness_recovery_and_source_frontier']
    stress, _ = read(legacy['original_source_stress']['manifest'], base)
    require(stress['source_sha256'] == old['source_sha256'], 'Source120 original identity differs.')
    for ref in legacy['original_source_stress']['raw_code_and_reports']:
        reference(ref, base)
    full, _ = read({'path': 'full-suite.json',
        'sha256': sha256((base/'full-suite.json').read_bytes()).hexdigest()}, base)
    require(full['status'] == 'passed' and full['source_sha256'] == frozen['source_sha256'], 'Fresh final regression is incomplete.')
    return {'algorithm': 'root_reviewed_component_functional_support',
        'original_identity': old['source_sha256'], 'target_identity': frozen['source_sha256'],
        'component': item['component'], 'approved_review_sha256': COMPONENT_APPROVAL,
        'validation_helper_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'scope': selected['eligible_support'], 'not_transferred': selected['not_transferred'],
        'timing_memory_physical_storage_transfer': False, 'supporting_reports': list(_VERIFIED.values())}


def retained(report, item, frozen):
    _VERIFIED.clear()
    approved(report, item, frozen, RETAINED_APPROVAL, 'stratbox.wave-iv-retained-scale-structural-review/1')
    current, _ = read(report['source_manifest'])
    require(current == frozen, 'The retained review final manifest differs.')
    originals = [read(ref)[0] for ref in report['original_manifests']]
    for original, field in zip(originals, ('changed_inputs_from_b7', 'changed_inputs_from_ad9')):
        described = {row['path']: (row['original_sha256'], row['final_sha256']) for row in report[field]}
        require(described == delta(original, frozen), 'Retained review omits an exact source delta.')
    require(report['harness_sha256'] == frozen['files']['scripts/benchmark_state_evidence.py']
        and all(original['files']['scripts/benchmark_state_evidence.py'] == report['harness_sha256'] for original in originals), 'Retained worker changed.')
    for ref in report['native_inputs']:
        reference(ref)
    counts, native_sources = Counter(), Counter()
    identities = {original['executable_tree_sha256']: original for original in originals}
    require(len(report['native_samples']) == report['successful_native_samples'] == 67, 'Retained native sample census differs.')
    for sample in report['native_samples']:
        actual, _ = read(sample)
        original = identities[sample['source_executable_tree_sha256']]
        require(actual['outcome'] == sample['outcome'] == 'passed'
            and actual['fixture'] == sample['fixture']
            and actual['executable_tree_sha256'] == original['executable_tree_sha256']
            and actual['implementation_identity'] == original['build_identity'], 'An exact retained native sample differs.')
        counts[actual['fixture']['name']] += 1
        native_sources[original['source_sha256']] += 1
    require(native_sources[originals[0]['source_sha256']] == report['b7_samples'] == 60
        and native_sources[originals[1]['source_sha256']] == report['ad9_samples'] == 7
        and dict(counts) == report['sample_counts'],
        'Retained workload repetitions or native source counts differ.')
    for name in report['required_final_evidence']:
        actual, _ = read({'path': name, 'sha256': sha256((WORK/name).read_bytes()).hexdigest()})
        require(actual['status'] == 'passed', 'Required fresh retained adoption is incomplete.')
        if 'source_sha256' in actual:
            require(actual['source_sha256'] == frozen['source_sha256'], 'Fresh retained adoption source differs.')
        else:
            require(actual['variants']['target']['executable_tree_sha256'] == frozen['executable_tree_sha256'], 'Fresh paired tree differs.')
    return {'algorithm': 'root_reviewed_retained_structure', 'target_identity': frozen['source_sha256'],
        'approved_review_sha256': RETAINED_APPROVAL,
        'validation_helper_sha256': sha256(Path(__file__).read_bytes()).hexdigest(), 'scope': report['reviewed_scope'],
        'original_source_identities': [original['source_sha256'] for original in originals],
        'not_transferred': report['not_transferred'], 'timing_memory_physical_storage_transfer': False, 'supporting_reports': list(_VERIFIED.values())}


def mapping(report, item, frozen):
    review, _ = read({'path': item['review_path'], 'sha256': RETAINED_APPROVAL})
    retained(review, {'path': item['review_path']}, frozen)
    reference({'path': item['review_path'], 'sha256': RETAINED_APPROVAL})
    old = next(read(ref)[0] for ref in review['original_manifests']
        if read(ref)[0]['source_sha256'] == report['source_sha256'])
    native, _ = read(report['native_report'])
    require(report['status'] == 'passed' and all(report['checks'].values()) and report['native_outcome'] == 'failed'
        and native['outcome'] == 'failed' and native['error']['code'] == report['native_code'] == 'admission.plan_objects', 'Mapping negative boundary differs.')
    require(native['fixture']['observations'] == 1000000 and native['executable_tree_sha256'] == old['executable_tree_sha256'], 'Mapping native fixture or source differs.')
    owner = 'src/stratbox/core/execution/admission/plans.py'
    require(old['files'][owner] == frozen['files'][owner], 'The mapping admission owner changed.')
    require(report['reproduction_harness_sha256'] == frozen['files']['scripts/benchmark_state_evidence.py'], 'Mapping harness changed.')
    require(report['limits']['plan_objects'] == 1000000 and report['observations']['worker_calls'] == 0, 'Mapping admission limit or execution boundary differs.')
    return {'algorithm': 'root_reviewed_expected_negative_boundary', 'target_identity': frozen['source_sha256'],
        'original_identity': report['source_sha256'], 'native_outcome': 'failed',
        'approved_review_sha256': RETAINED_APPROVAL,
        'validation_helper_sha256': sha256(Path(__file__).read_bytes()).hexdigest(), 'timing_memory_physical_storage_transfer': False,
        'scope': 'Original million-mapping admission refusal; no successful workload, final timing or final RSS claim.',
        'supporting_reports': list(_VERIFIED.values())}
