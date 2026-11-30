"""Bind reviewed Wave III decisions to exact completed evidence.

This Work-only reviewer neither runs product code nor promotes an unfinished
measurement. Static trace refresh may be followed by this script to restore the
explicit reviewed decisions. Final acceptance additionally requires the complete
paired matrix, the independent regression review and the release owner's flag.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import runpy
import subprocess


OWNER = Path(__file__).resolve().parent
REPOSITORY = OWNER.parents[4]
RULES = runpy.run_path(str(OWNER / 'refresh_traceability.py'))
_spec = importlib.util.spec_from_file_location('executed_review', OWNER / 'review_execution_trace.py')
EXECUTED = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EXECUTED)


def read(path):
    return json.loads(path.read_text())


def digest(path):
    raw = path.read_bytes()
    return {'name': path.name, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}


def write(name, value):
    (OWNER / name).write_text(json.dumps(value, indent=2) + '\n')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--package', default='release-check-final-05')
    parser.add_argument('--accept-reviewed-performance', action='store_true',
        help='Release owner acceptance of the complete reviewed costs, never threshold clearance.')
    args = parser.parse_args()
    source = args.evidence.resolve()
    freeze = read(source / 'source-freeze-04.json')
    bridge = EXECUTED.reviewed_equivalence(source / 'test-only-equivalence-03-04.json', freeze)
    executed = read(source / 'executed-trace-final-04.json')
    nodes = read(OWNER / 'acceptance-nodes-final-04.json')
    dispositions = read(OWNER / 'test-dispositions-final-04.json')
    require(executed['status'] == 'passed_test_coverage_review' and not executed['failures'],
        'The complete exact executed-node review must pass first')
    require(executed['frozen_source'] == freeze, 'Executed trace must retain the exact final freeze')
    require(executed['counts']['collected'] == executed['counts']['executed'] == 2850,
        'Unexpected final collection size')
    require(executed['counts']['passed'] == 2843 and executed['counts']['skipped'] == 7,
        'Unexpected final execution outcomes')
    roles = {}

    def stored_record(name, expected_sha256=None):
        """Copy complete original bytes and bind a portable Work-relative path."""
        relative = Path(name)
        require(not relative.is_absolute() and '..' not in relative.parts,
            'Evidence names must stay inside the captured directory')
        origin = source / relative
        raw = origin.read_bytes()
        original_sha256 = hashlib.sha256(raw).hexdigest()
        if expected_sha256 is not None:
            require(original_sha256 == expected_sha256, f'Original evidence changed: {name}')
        stage = 'baseline' if 'baseline' in relative.name and 'disposition' not in relative.name else 'development'
        if relative.parts[0].endswith('-samples') and 'baseline' in relative.parts[0]:
            stage = 'baseline'
        saved = OWNER / 'evidence' / stage / relative
        compressed = relative.suffix in {'.xml', '.log'}
        content = gzip.compress(raw, mtime=0) if compressed else raw
        if compressed:
            saved = saved.with_suffix(saved.suffix + '.gz')
        saved.parent.mkdir(parents=True, exist_ok=True)
        if saved.exists():
            require(saved.read_bytes() == content, f'Existing immutable evidence differs: {saved.name}')
        else:
            saved.write_bytes(content)
        return {'name': name, 'path': saved.relative_to(OWNER).as_posix(),
            'bytes': len(content), 'sha256': hashlib.sha256(content).hexdigest(),
            'original_bytes': len(raw), 'original_sha256': original_sha256,
            'storage_encoding': 'gzip' if compressed else 'identity'}

    def role(key, files, criterion, *, validator=None, required=True):
        missing = [name for name in files if not (source / name).is_file()]
        if missing:
            require(not required, f'{key}: missing completed evidence {missing}')
            roles[key] = {'status': 'pending', 'criterion': criterion, 'missing': missing,
                'evidence': []}
            return None
        data = [read(source / name) if name.endswith('.json') else None for name in files]
        if validator:
            validator(data)
        roles[key] = {'status': 'passed', 'criterion': criterion,
            'evidence': [digest(source / name) for name in files]}
        return data

    def capture(name):
        if name.startswith('structures-'):
            data = read(source / name)
            expected = bridge['before']['executable_tree_sha256']
            require(data.get('exit_code') == 0 and data.get('source_trees_unchanged') is True
                and data.get('implementation_unchanged') is True
                and data['before']['executable_tree_sha256'] == data['after']['executable_tree_sha256'] == expected
                and data['before']['implementation_identity'] == data['after']['implementation_identity'] == freeze['implementation_identity'],
                f'Unqualified structural capture: {name}')
            # These fixtures execute the frozen scripts/src tree, without reading
            # examples. Their wrapper records source_trees_unchanged explicitly.
        else:
            exact_final = name in {'pytest-wave-iii-final-04.capture.json', args.package + '.capture.json'}
            require(EXECUTED.qualified_capture(source / name, freeze,
                equivalence=None if exact_final else bridge),
                f'Unqualified or still-running capture: {name}')

    role('full_regression', ['pytest-wave-iii-final-04.xml', 'pytest-wave-iii-final-04.log',
        'pytest-wave-iii-final-04.capture.json'],
        '2843 passed, 7 exact inherited optional skips; 2850 collected cases executed, zero failures/errors.')
    capture('pytest-wave-iii-final-04.capture.json')
    role('trace_review', ['executed-trace-final-04.json', 'test-only-equivalence-03-04.json'],
        'All 78 exact acceptance mappings and all 1561 baseline function dispositions have executed evidence; the sole test synchronization change is independently bounded by file hashes.')
    role('collection', ['collect-current-final-03.log', 'collect-current-final-03.capture.json'],
        '2850 unique collected node IDs equal complete final04 execution; collection03 admitted only by the exact reviewed bridge.')
    capture('collect-current-final-03.capture.json')
    role('baseline_inventory', ['inventory-baseline-qualified-final.json',
        'inventory-baseline-qualified-final.full.json.gz'],
        'Exact baseline commit/build inventory and 168 resolved locators preserved; supplemented locator capture never rewrites the initial inventory.')
    role('baseline_regression', ['pytest-baseline.xml', 'pytest-baseline-subprocess-correction.xml'],
        'Original 2496 pass/3 fail/7 skip retained; only the 3 contaminated subprocess cases passed a separate explicit baseline-PYTHONPATH correction.')
    role('baseline_limits', ['limits-baseline.json'],
        'Original finite limit outcomes and baseline owner settings are retained without target reinterpretation.',
        validator=lambda data: require(data[0]['status'] == 'passed' and data[0]['source_unchanged'], 'Baseline limits changed'))
    role('contracts', ['inventory-final-03.json', 'inventory-final-03.full.json.gz',
        'contracts-wave-iii-final-03.json', 'contracts-wave-iii-final-03.full.json.gz',
        'contracts-wave-iii-final-03.capture.json'],
        '105 actions, 1012 bindings, 5 domains, 114 portable types, 2149 errors and 168 locators have exact reviewed dispositions; zero unresolved changes.',
        validator=lambda data: require(data[0]['counts']['violations'] == 0 and data[2]['status'] == 'passed'
            and not data[2]['unresolved'], 'Contract review incomplete'))
    capture('contracts-wave-iii-final-03.capture.json')
    role('prepared_plans', ['prepared-plans-final-03.json', 'prepared-plans-final-03.full.json.gz',
        'prepared-plans-final-03.capture.json'],
        'All 53 fixtures and 37 composites prepare in both versions; 981 baseline source blobs verified; every one of 344 added default-capability differences reviewed explicitly.')
    # The generic prepared comparator deliberately retains exit 1. The exact
    # semantic reviewer above, not an exit-code rewrite, disposes those changes.
    role('event_audit', ['event-contracts-final-03.json', 'event-contracts-final-03.capture.json'],
        'All 24 event families, 28 target emitters, 83 literals and 24 read/ack sites have growing-field and owner dispositions; zero retired production consumers.',
        validator=lambda data: require(data[0]['status'] == 'passed_static_review' and not data[0]['violations'], 'Event audit incomplete'))
    capture('event-contracts-final-03.capture.json')
    role('source_growth', ['source-state-growth-final-03.json', 'source-state-growth-final-03.capture.json'],
        'Fixed 15000-row body ×1/10/50/100/1000/4000 uses: one exact result and N links; facts1022B, summaries2221–2230B; every undersized quota rolls back state/cursor/ack.',
        validator=lambda data: require(data[0]['status'] == 'passed' and all(data[0]['checks'].values()), 'Source growth failed'))
    capture('source-state-growth-final-03.capture.json')
    role('original_limits', ['original-limits-target-final-03.json', 'original-limits-target-final-03.capture.json'],
        'Original 1MiB journal/4KiB row limits: 15000 observations ×50/4000 uses complete, with exact science and1610B acceptance facts.',
        validator=lambda data: require(data[0]['status'] == 'passed' and data[0]['journal_record_limit'] == 1048576
            and data[0]['source_row_limit'] == 4096, 'Original limits not reproduced'))
    capture('original-limits-target-final-03.capture.json')
    role('persistent_profile', ['profile-120-final-03.json', 'profile-120-final-03.capture.json'],
        '120 cycles, 121 maintenance/cursor checks, 13 prunes and cold restart; all11 checks pass, strict restored seed equality and effect fencing retained.',
        validator=lambda data: require(data[0]['status'] == 'passed' and all(data[0]['checks'].values())
            and data[0]['workload']['cycles'] == 120, 'Persistent profile incomplete'))
    capture('profile-120-final-03.capture.json')
    structures = []
    for family in ('map', 'repeat', 'dispatch', 'collect'):
        prefix = 'structures-' + family + '-final-03'
        structures.extend(prefix + suffix for suffix in ('.json', '.capture.json', '.log', '.time.json', '.time.txt'))
        case = read(source / (prefix + '.json'))['case']
        require(case['status'] == 'passed' and case['members'] == 10000, f'{family} actual scale incomplete')
        require(case['largest_journal_record_bytes'] <= 4096, f'{family} compact fact exceeded target')
        require(case['output_identity'] == case['expected_identity'], f'{family} scientific mismatch')
        if family == 'repeat':
            require(case['direct_bindings_checked'] == 10000 and case['canonical']['edges'] == 9999,
                'Repeat must prove every exact direct predecessor, not merely final scalar equality')
        require(case['canonical']['work_reservations'] == 0, f'{family} leaked work reservation')
        capture(prefix + '.capture.json')
    role('structures', structures,
        'Map10000 actual accepted children; Repeat10000 passes with9999 direct edges; Dispatch10000 alternatives/one selected execution; Collect10000 members. Future projection charges remain separately durable, never misreported as transient reservation leaks.')

    package_files = [args.package + '.json', args.package + '.capture.json',
        'package-documentation-refresh-04-05.json']
    package = role('package', package_files,
        'Wheel built from sdist and independently installed sdist: all16 release steps, exact module origins, contract smoke and all18 explicitly scoped example entries per installation; corrected current cutover README metadata.', required=False)
    if package and 'finished_at' in package[0]:
        report = package[0]
        require(report['result'] == 'passed' and report['source_unchanged'], 'Package gate failed')
        require(len(report['steps']) == 16 and all(step['exit_code'] == 0 for step in report['steps']), 'Package steps incomplete')
        for key in ('installed_example_catalog', 'sdist_installed_example_catalog'):
            catalog = report[key]
            require(catalog['status'] == 'passed' and len(catalog['cases']) == 18
                and not catalog['missing_examples'] and not catalog['unexpected_examples'], 'Installed example catalog incomplete')
        capture(args.package + '.capture.json')
    elif package:
        roles['package']['status'] = 'pending'
        roles['package']['reason'] = 'Final metadata capture has started but has not completed.'

    matrix_files = ['benchmark-state-final.json', 'benchmark-state-target-final-03.json',
        'benchmark-state-target-final-03.capture.json', 'performance-review-final-03.json',
        'performance-review-final-03.md']
    matrix = role('benchmark_matrix', matrix_files,
        '134 matched raw samples:66 ordinary+1 numeric-array baseline and67 target; five ordinary measured repetitions, exact science/settings, positive million-array run, two excluded failed mapping-route attempts and explicit >15% investigations.', required=False)
    if matrix:
        require(matrix[0]['status'] == 'passed', 'Paired matrix is not passed')
        require(matrix[0]['qualification'] == 'full_paired_matrix'
            and matrix[0]['source_trees_unchanged'] is True
            and len(matrix[0]['samples']) == 134
            and matrix[0]['sample_counts'] == {'warmup': 22, 'measured': 112},
            'Complete raw matched matrix and stated warmups are required')
        require(len(matrix[0]['scientific_parity']) == 12
            and all(item['exact_values_coverage_and_source_sequence_equal'] is True
                for item in matrix[0]['scientific_parity'])
            and len(matrix[0]['retained_mapping_row_attempts']) == 2,
            'Scientific parity and both excluded mapping-row attempts must remain explicit')
        target_samples = [item for item in matrix[0]['samples'] if item['variant'] == 'target']
        require(len(target_samples) == 67 and all(item['outcome'] == 'passed'
            and item['executable_tree_sha256'] == bridge['before']['executable_tree_sha256']
            for item in target_samples), 'Every mandatory target sample must complete on the runtime03 tree')
        review = matrix[3]
        require(review['schema'] == 'stratbox.performance-regression-review/1'
            and review['stage'] == 'complete', 'Performance review is provisional')
        require(len(review['cases']) == 12 and all(case['complete_required_repetitions'] for case in review['cases']),
            'Mandatory performance repetitions incomplete')
        require(all(case['semantic_parity'] and all(case['semantic_parity'].values()) for case in review['cases']),
            'A performance recommendation cannot override a scientific mismatch')
        require(review['paired_matrix']['sha256'] == digest(source / matrix_files[0])['sha256'],
            'Performance review refers to different paired measurements')
        require(review['reviewer_recommendation']['status'] == 'accept_documented_costs'
            and review['reviewer_recommendation']['threshold_cleared'] is False,
            'Regressions require a substantive retained disposition, not threshold erasure')
        capture('benchmark-state-target-final-03.capture.json')
        roles['benchmark_matrix']['performance_review'] = review['reviewer_recommendation']
        if not args.accept_reviewed_performance:
            roles['benchmark_matrix']['status'] = 'pending_release_owner_acceptance'
    roles['documentation'] = {'status': roles['package']['status'],
        'criterion': 'Current guides state epoch2/recoveryv3, exact session-only distinction, all finite budgets and historical fixture limits. Package05 carries the corrected primary README navigation.',
        'evidence': roles['package']['evidence']}
    def accepted_costs(data):
        receipt = data[0]
        review = read(source / 'performance-review-final-03.json')['reviewer_recommendation']
        require(receipt['schema'] == 'stratbox.release-cost-acceptance/1'
            and receipt['status'] == 'accepted_documented_costs'
            and receipt['threshold_cleared'] is False
            and receipt['paired_matrix_sha256'] == digest(source / 'benchmark-state-final.json')['sha256']
            and receipt['performance_review_sha256'] == digest(source / 'performance-review-final-03.json')['sha256']
            and receipt['time_regression_cases'] == review['time_regression_cases']
            and receipt['allocation_regression_cases'] == review['allocation_regression_cases']
            and receipt['limits'] == review['limitations']
            and all(receipt['final_main_identity'][key] == freeze[key]
                for key in ('executable_tree_sha256', 'implementation_identity', 'examples_tree_sha256')),
            'Release owner acceptance must bind the exact reviewed costs, flags, limits and final identity')
    role('release_owner_acceptance', ['release-owner-cost-acceptance-final-04.json'],
        'The release owner explicitly accepts the documented costs and all five timing/two allocation investigations, bound to exact matrix, review and final product hashes; no threshold clearance or optimality claim.',
        validator=accepted_costs, required=False)
    role('freeze_manifest', ['source-freeze-03.json', 'source-freeze-04.json', 'test-only-equivalence-03-04.json',
        'final-test-integration-04.json', 'final-main-identity-04.json'],
        'Runtime03 and final04 differ in one reviewed test handshake; all production, harness, examples and pyproject hashes remain identical. The correction was copied into main only after every runtime03 capture completed; the portable verifier reconstructed both scoped hashes.',
        validator=lambda data: require(data[3]['status'] == 'integrated'
            and data[3]['before_sha256'] == bridge['differences'][0]['before_sha256']
            and data[3]['after_sha256'] == bridge['differences'][0]['after_sha256']
            and data[4]['status'] == 'passed'
            and data[4]['executable_tree_sha256'] == freeze['executable_tree_sha256']
            and data[4]['implementation_identity'] == freeze['implementation_identity']
            and data[4]['examples_tree_sha256'] == freeze['examples_tree_sha256']
            and data[4]['test_bridge']['status'] == 'verified', 'Final main integration lacks exact provenance'))
    roles['decision'] = {'status': 'passed' if args.accept_reviewed_performance and roles['benchmark_matrix']['status'] == 'passed'
        and roles['package']['status'] == 'passed' and roles['release_owner_acceptance']['status'] == 'passed' else 'pending',
        'criterion': 'Release owner accepts all completed evidence and explicitly documented performance costs after final unchanged-tree verification.',
        'evidence': roles['release_owner_acceptance']['evidence']}
    if args.accept_reviewed_performance:
        require(roles['decision']['status'] == 'passed', 'Final acceptance cannot bypass missing roles')
        names = subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard'],
            cwd=REPOSITORY, text=True).splitlines()
        actual = hashlib.sha256()
        for name in sorted(set(names)):
            path = REPOSITORY / name
            if path.is_file() and (name.startswith(('src/', 'scripts/', 'tests/')) or name == 'pyproject.toml'):
                actual.update(name.encode() + b'\0')
                actual.update(path.read_bytes())
        require(actual.hexdigest() == freeze['executable_tree_sha256'],
            'Final main tree does not yet equal the complete qualified final04 tree')
        roles['freeze_manifest']['final_main_executable_tree_sha256'] = actual.hexdigest()
        examples = hashlib.sha256()
        for path in sorted((REPOSITORY / 'examples').rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts:
                examples.update(path.relative_to(REPOSITORY).as_posix().encode() + b'\0')
                examples.update(path.read_bytes())
        require(examples.hexdigest() == freeze['examples_tree_sha256'], 'Final main examples changed')
        metadata = read(source / 'package-documentation-refresh-04-05.json')
        readmes = [item for item in metadata['changed_files'] if item['path'] == 'README.md']
        require(len(readmes) == 1 and digest(REPOSITORY / 'README.md')['sha256'] == readmes[0]['after_sha256'],
            'Final primary README differs from the explicitly rebuilt package metadata')
        roles['freeze_manifest']['final_main_examples_tree_sha256'] = examples.hexdigest()
        roles['freeze_manifest']['final_main_readme_sha256'] = readmes[0]['after_sha256']

    # Resolve every admitted role to self-contained saved bytes before deriving
    # stage decisions. Original and compressed hashes have distinct meanings.
    for reviewed in roles.values():
        if reviewed['status'] in {'passed', 'pending_release_owner_acceptance'}:
            reviewed['evidence'] = [stored_record(item['name'], item['sha256']) for item in reviewed['evidence']]

    extra_roles = {'Q27': ['structures'], 'Q29': ['source_growth', 'original_limits', 'benchmark_matrix'],
        'Q30': ['source_growth', 'original_limits', 'benchmark_matrix'], 'Q35': ['source_growth'],
        'Q55': ['persistent_profile'], 'Q75': ['contracts', 'prepared_plans', 'event_audit'],
        'Q77': ['package', 'documentation'], 'Q78': ['trace_review']}
    checks = {}
    evidence_checks = {check['id']: check for check in executed['checks']}
    for check in nodes['checks']:
        key = check['id']
        proof = evidence_checks[key]
        needed = ['full_regression', 'trace_review'] + extra_roles.get(key, [])
        pending = [name for name in needed if roles[name]['status'] != 'passed']
        require(proof['status'] == 'mapped_tests_passed', f'{key} mapped tests not passed')
        checks[key] = {**check, 'status': 'pending_supplementary_evidence' if pending else 'passed',
            'test_status': 'passed', 'executed_case_count': len(proof['executed_cases']),
            'evidence_roles': needed, 'pending_roles': pending,
            'review': check.get('review_note') or check['requirement'],
            'executed_evidence': 'executed-trace-final-04.json'}
    checks['Q72']['review'] = ('Available offline SORS numerical/proof fixtures passed. The exact seven optional real-input skips remain skips. '
        'The installed CLI correctly refuses its incomplete source bundle; successful strict-kernel and crosswalk/product entrances have separate evidence.')
    checks['Q77']['review'] = ('Each installation executes all 18 declared example scopes: 17 successful offline routes plus the SORS expected source-admission refusal and two successful admitted numerical/product subroutes. '
        'The two selective examples execute their exported functions with exact fixtures. All 168 locators resolve/signature-bind; this does not claim execution of all 168 methods.')
    plan = read(OWNER / 'step-review-plan.json')
    steps = []
    for planned in plan['steps']:
        pending = [name for name in planned['evidence_roles'] if roles[name]['status'] != 'passed']
        pending_checks = [key for key in planned['checks'] if checks[key]['status'] != 'passed']
        steps.append({**planned, 'status': 'passed' if not pending and not pending_checks else 'pending',
            'pending_roles': pending, 'pending_checks': pending_checks,
            'evidence': [item for name in planned['evidence_roles'] for item in roles[name]['evidence']]})
    stages = []
    for key, (title, requirements, owners) in RULES['STAGES'].items():
        owned = [step for step in steps if step['id'].startswith(key + '.')]
        covered = sorted({check for step in owned for check in step['checks']})
        stages.append({'id': key, 'title': title, 'owners': owners, 'steps': owned,
            'acceptance_checks': covered, 'gate': 'G' + key[1:],
            'gate_status': 'passed' if all(step['status'] == 'passed' for step in owned) else 'pending',
            'passed_steps': sum(step['status'] == 'passed' for step in owned)})
    invariants = {}
    for key, meaning in RULES['INVARIANTS'].items():
        covered = [check['id'] for check in checks.values() if key in check['invariants']]
        pending = [name for name in covered if checks[name]['status'] != 'passed']
        invariants[key] = {'meaning': meaning, 'checks': covered,
            'status': 'pending_supplementary_evidence' if pending else 'passed', 'pending_checks': pending}
    invariant_reviews = {
        'I01': 'Canonical accepted/evidence ownership stays in the ledger. Memory and SQLite source projections replay the same exact rows and never replace the canonical authority query.',
        'I02': 'Shared physical proof/payload bytes retain distinct accepted-use IDs, producer occurrences, source-use positions and logical consumer leases; the executed multiport/reuse regressions check this directly.',
        'I03': 'Equal-value decoys, different parent components, detached validators, changed HTTP scope and redirected representations all fail to acquire another occurrence\'s authority. Structural ordinal views remain provenance-only.',
        'I04': 'The full required group, fact, roots and canonical rows share one transaction. Failed later members, before-COMMIT interruption and reserved cancellation produce the specified whole-group outcomes.',
        'I05': 'Missing/corrupt objects, archive gaps, damaged children and forged recovery seeds fail explicitly. Recovery declares external dependencies and validates every retained derived row against the exact canonical owner.',
        'I06': 'Failed diagnostics and identityless session-only output records create no reusable source authority. Stable accepted identity, portable body availability, current pointer and external-effect confirmation have separate fields and owners.',
        'I07': 'Source-growth/original-limit captures and actual large structural workloads keep growing scientific bodies, source lists and memberships outside compact facts. Repeated benchmark cases retain their independently measured limits.',
        'I08': 'One result and N compact links preserve duplicate-use provenance. Six source-growth cases show bounded summary size and linear explicit normalized metadata; no per-coordinate Assessment or payload copy is stored.',
        'I09': 'Recorded producer epochs and immutable envelopes select replay meaning. Unsupported epochs, malformed accepted claims, invalid witness geometry and foreign stream/binding combinations reject before qualified reliance.',
        'I10': 'Rows, current folds, quotas and checkpoints commit together. Filtered or partial pages cannot certify global progress; bound-owner acknowledgement follows the durable applied cut, including crash/restart overlap.',
        'I11': 'Exact commitment retries return the same group without duplicate claims. Changed content under an existing identity fails; repeated projection, retirement and interrupted sweep preserve exact counts.',
        'I12': 'Canonical roots include historical groups, exact dependencies, observations, readers, prepared leases and external obligations. Incomplete marking or unavailable evidence blocks sweep; interruption before/after unlink recovers exact usage.',
        'I13': 'Prepared closure publication verifies bytes and holds independent logical leases before commitment. Ephemeral planning caches grant no root; authorized collection is an explicit miss, while unexpected damage remains an error.',
        'I14': 'Effect certainty survives journal failure. Lost acknowledgement remains unknown until exact lookup-only reconciliation; post-cut suffix loss fences transfer instead of authorizing an external retry.',
        'I15': 'Required groups expose no accepted prefix, but earlier independent groups and eligible partial outputs retain their exact facts, findings and references when later work fails or is cancelled.',
        'I16': 'Source, acceptance, dependency and machine views expose finite item/byte/scan bounds and honest horizon/completeness. Compact notification reads share one whole-prepare budget; cold indexed queries avoid full rich-proof hydration.',
        'I17': 'Blocked callbacks, full optional queues and observer errors cannot revoke committed success or stall coordinator completion. Durable subscribers use their own certified cursor obligations.',
        'I18': 'Public machine summaries and diagnostics disclose bounded safe fields. Nested transport credentials, raw paths, exception messages/locals and arbitrary runtime bodies are excluded from those views; explicit canonical object reads retain their separate contract.',
        'I19': 'Current selection preserves source issue/material/basis/role dimensions and committed tie order. Old revisions, neutral vintages and exact graph predecessors remain addressable across new methods, restart and retained representation changes.',
        'I20': 'Local writer locks, recovery namespace fences and destination markers prevent competing live owners. Independent verification precedes promotion; interrupted transfers resume only at the bound destination with monotonic obligations.',
        'I21': 'Finite service, object, accepted-use, edge, authority, ledger and future-projection budgets are charged before commitment. Separate settlement room permits exact retained-obligation reconciliation under ordinary pressure; terminal reservations and WAL/disk accounting have executed negative vectors.',
        'I22': 'Explicit result and reader pins protect runtime references through sealing, cancellation and maintenance. Closing a result releases its lease without erasing independently retained canonical evidence.',
        'I23': 'All original actions/bindings have explicit scientific and provider dispositions. Neutral architecture/import checks pass, and installed examples use public target contracts without backend-specific logic entering domain methods.',
        'I24': 'Epoch-one/unmarked owners and recovery v2 reject before current writes or sidecars. The current guide requires fresh epoch-two storage and ordinary re-admission, preserving old external obligations with their old owner.',
        'I25': 'Exact scalar/IEEE/decimal/time/index semantics, all carrier variants and available domain proof fixtures pass. Paired measurements preserve the original scientific fixture, coverage and source sequence; unavailable historical sets and refused million-row mapping carriers remain explicit scope limits.',
    }
    for key, value in invariants.items():
        value['review'] = invariant_reviews[key]
    pg_roles = {'P-G1': ['structures', 'source_growth', 'original_limits'],
        'P-G2': ['baseline_limits', 'original_limits', 'benchmark_matrix'],
        'P-G3': ['source_growth', 'original_limits'], 'P-G4': ['source_growth', 'benchmark_matrix'],
        'P-G5': ['full_regression', 'benchmark_matrix'], 'P-G6': ['structures'],
        'P-G7': ['full_regression', 'persistent_profile'], 'P-G8': ['full_regression', 'source_growth'],
        'P-G9': ['full_regression', 'source_growth'], 'P-G10': ['full_regression', 'contracts', 'benchmark_matrix']}
    pg_checks = {'P-G1': ['Q27', 'Q29', 'Q30'], 'P-G2': ['Q29', 'Q30'], 'P-G3': ['Q29', 'Q30', 'Q31'],
        'P-G4': ['Q29', 'Q30', 'Q31'], 'P-G5': ['Q02', 'Q73', 'Q76'], 'P-G6': ['Q27'],
        'P-G7': ['Q45', 'Q46', 'Q47', 'Q48', 'Q49', 'Q50', 'Q51', 'Q54'],
        'P-G8': ['Q07', 'Q35', 'Q55', 'Q56', 'Q57'], 'P-G9': ['Q38', 'Q42', 'Q76'],
        'P-G10': ['Q11', 'Q65', 'Q66', 'Q67', 'Q68', 'Q69', 'Q70', 'Q71', 'Q72', 'Q73', 'Q74']}
    performance = {key: {'criterion': criterion, 'checks': pg_checks[key], 'evidence_roles': pg_roles[key],
        'status': 'passed' if all(roles[name]['status'] == 'passed' for name in pg_roles[key]) else 'pending_supplementary_evidence'}
        for key, criterion in RULES['PERFORMANCE'].items()}
    pg_review = {
        'P-G1': 'Actual 10,000-member structural facts remain at most 1,635 bytes; fixed-source growth facts 1,022 bytes and original-limit acceptance facts 1,610 bytes. Increasing scientific payload or link count never enters the compact event.',
        'P-G2': 'The original 1 MiB journal/4 KiB source fixture is separately reproduced. Matched repeated cases keep 16 KiB journal/4 KiB source ceilings and identical one-worker plan/value settings. A baseline refusal is retained, not used in a speed ratio.',
        'P-G3': 'All six growth cases have exactly one accepted result and N exact links, including distinct uses at duplicate coordinates. Scalar summary counts and references retain the original evidence dimensions.',
        'P-G4': 'Result summaries stay 2,221–2,230 bytes while one to 4,000 uses grow compact normalized rows from 5 to 12,002. Repeated matrix measurements add logical/physical storage and call counts without replacing exact scientific equality.',
        'P-G5': 'Final instrumented tests prove one full payload encoding per exact sealed generation, shared proof planning across 3/10 ports and separate consumers, fresh leases and distinct accepted IDs. Mutable proof carriers disable reuse; public/integrity/recovery reads reverify. Repeated benchmark counters remain separate evidence.',
        'P-G6': 'Map actually commits 10,000 accepted child results, with a 687-byte aggregate fact and 1,623-byte maximum fact under recorded finite plan/storage settings. Repeat/Dispatch/Collect additionally retain their actual distinct semantics.',
        'P-G7': 'Final exact dependency, live-result, lease, retirement, missing-root and restart regressions pass. The 120-cycle profile independently checks archive/prune, verified recovery and strict restored projection equality.',
        'P-G8': 'All deliberately insufficient projection quotas leave state/cursor/ack unchanged. Concurrent last-slot, durable backlog, object/value and settlement-pool tests pass; confirmed or unknown external obligations retain their original meaning.',
        'P-G9': 'Cold authority queries over 4,000 uses and 10,000 Assessment items read one exact witness path (two queries: six objects, <300 KiB). Huge-proof acceptance/notification summaries forbid rich-body reads; dependency pages charge 2,048 post-horizon candidates and avoid temporary sorts.',
        'P-G10': 'Exact value/source-sequence/coverage comparison, all portable carrier variants, literal multi-issue histories and strict domain proof assertions are preserved. Mapping-row million inputs remain refused; only the separately named numeric-array carrier qualifies its positive million-row route.',
    }
    for key, value in performance.items():
        value['review'] = pg_review[key]
    final = read(OWNER / 'final-decision.json')
    final.update(updated_at=datetime.now(timezone.utc).isoformat(),
        status='qualified' if roles['decision']['status'] == 'passed' else 'qualification_open_for_final_measurement_review',
        frozen_source=freeze, checks=checks, stage_gates={stage['gate']: stage for stage in stages},
        invariants=invariants, performance_gates=performance, evidence_roles=roles,
        counts={'steps': len(steps), 'steps_passed': sum(step['status'] == 'passed' for step in steps),
            'checks': len(checks), 'checks_passed': sum(check['status'] == 'passed' for check in checks.values()),
            'mapped_test_cases': executed['counts'], 'invariants': len(invariants), 'performance_gates': len(performance)},
        pending_roles=[name for name, value in roles.items() if value['status'] != 'passed'])
    for finding in final['blocking_findings']:
        finding['status'] = 'resolved_and_executed_in_final04'
        finding['final_evidence'] = ['executed-trace-final-04.json']
        if finding['id'] in {'repeat-predecessor-reference-loss', 'structural-member-original-reference-loss'}:
            finding['final_evidence'] += ['structures-repeat-final-03.json', 'structures-map-final-03.json', 'structures-dispatch-final-03.json']
        if finding['id'] == 'maintained-excel-examples-retired-api':
            finding['final_evidence'] += ['release-check-final-04.json', args.package + '.json']
    # The historical wording is kept as the finding's original diagnosis, with
    # resolution and exact executed evidence now separate and unambiguous.
    final['decision_note'] = ('All implementation findings have executed final04 regressions; all four actual 10,000-member structural captures pass. '
        'Runtime03 retains its original exact identity and is admitted solely by the reviewed one-test bridge. '
        + ('Every mandatory evidence role is complete and the release owner accepts the documented costs. '
            if roles['decision']['status'] == 'passed' else 'Overall closure waits only for the explicitly listed pending roles. ')
        + 'Performance costs and failed mapping-row attempts remain visible.')
    final['final_reviewer'] = digest(Path(__file__))
    group_roles = {'final_inventory': 'contracts', 'prepared_plans': 'prepared_plans',
        'source_growth': 'source_growth', 'original_limits': 'original_limits',
        'full_regression': 'full_regression', 'repeated_benchmarks': 'benchmark_matrix',
        'maximum_structures': 'structures', 'persistent_profile': 'persistent_profile', 'packaging': 'package'}
    for group in final['required_capture_groups']:
        reviewed = roles[group_roles[group['id']]]
        group['status'] = reviewed['status']
        if reviewed['evidence']:
            group['expected_paths'] = [item['name'] for item in reviewed['evidence']]
        if group['id'] == 'packaging':
            group['expected_paths'] = package_files
        group['reviewed_criterion'] = reviewed['criterion']
    captured = {item['name']: item for item in final['captured_evidence']}
    for name, reviewed in roles.items():
        if reviewed['status'] != 'passed':
            continue
        for item in reviewed['evidence']:
            captured[item['name']] = {**item, 'role': name,
                'qualification': 'Reviewed completed evidence; runtime03 is admitted only by the exact one-test bridge where applicable.'}
    final['captured_evidence'] = list(captured.values())
    for item in final['captured_evidence']:
        original_hash = item.get('original_sha256', item['sha256'])
        item.update(stored_record(item['name'], original_hash))
    write('final-decision.json', final)
    write('step-decisions.json', {'schema': 'stratbox.wave-iii-step-decisions/1',
        'updated_at': final['updated_at'], 'status': final['status'], 'steps': steps})
    write('test-dispositions.json', {**dispositions, 'status': 'executed_and_reviewed',
        'items': executed['baseline_test_dispositions'],
        'execution_counts': executed['counts']['disposition_status'],
        'execution_evidence': next(item for item in roles['trace_review']['evidence']
            if item['name'] == 'executed-trace-final-04.json')})
    schema = read(OWNER / 'schema-dispositions.json')
    implementation = REPOSITORY / 'src/stratbox/shared/data/processing/state.py'
    declared = {node.name: [field.target.id for field in node.body
        if isinstance(field, ast.AnnAssign) and isinstance(field.target, ast.Name)]
        for node in ast.parse(implementation.read_text()).body if isinstance(node, ast.ClassDef)}
    require(len(schema['fields']) == schema['baseline_fields'] == 48,
        'Every baseline source-state field needs an explicit disposition')
    require(all(declared.get(name) == fields for name, fields in schema['new_type_fields'].items()),
        'The reviewed source schema differs from the current implementation')
    schema.update(status='reviewed_and_executed',
        implementation={'path': implementation.relative_to(REPOSITORY).as_posix(), **digest(implementation)},
        execution_evidence=next(item for item in roles['trace_review']['evidence']
            if item['name'] == 'executed-trace-final-04.json'),
        executed_acceptance_checks=[f'Q{index:02}' for index in range(28, 45)],
        scope='Every field has a reviewed normalized/canonical owner; the final source projection, exact authority, page and recovery regressions passed. Repeated matrix costs remain a separate release criterion.')
    write('schema-dispositions.json', schema)
    trace = read(OWNER / 'traceability.json')
    trace.update(updated_at=final['updated_at'], status=final['status'], frozen_target=freeze,
        stages=stages, checks=list(checks.values()),
        invariants=[{'id': key, **value} for key, value in invariants.items()],
        performance_gates=[{'id': key, **value} for key, value in performance.items()],
        qualification_equivalence=final['qualification_equivalence'], reviewed_evidence_roles=roles,
        decision_owner='final-decision.json')
    admitted_files = {}
    for name, reviewed in roles.items():
        if reviewed['status'] == 'passed':
            for item in reviewed['evidence']:
                admitted_files.setdefault(item['name'], []).append(name)
    for item in trace['evidence']:
        if item['name'] in admitted_files:
            item['qualification'] = 'reviewed_final_evidence'
            item['reviewed_roles'] = admitted_files[item['name']]
        elif roles['benchmark_matrix']['status'] == 'passed' and item['name'].startswith('benchmark-state-target-final-03-samples/'):
            item['qualification'] = 'reviewed_final_matrix_sample_or_log'
            item['reviewed_roles'] = ['benchmark_matrix']
            item['scope'] = 'Its exact role is retained: measured samples qualify comparisons; warmups are excluded from timing/allocation aggregates.'
    write('traceability.json', trace)
    (OWNER / 'stage-gates.md').write_text('# Wave III implementation and qualification gates\n\n'
        'Every one of the 67 steps below has a specific evidence requirement and an explicit decision. '
        'All implementation regressions passed the complete final04 suite. Runtime captures retain their runtime03 identity under the exact reviewed test-only bridge. '
        + ('All 67 steps and all nine stage gates passed within the documented qualification scope.\n\n'
            if roles['decision']['status'] == 'passed' else
            'A pending status identifies the remaining measurement or final decision; it does not mean the implementation is absent.\n\n')
        + '\n\n'.join('## ' + stage['id'] + ' — ' + stage['title'] + '\n\n'
            + '**' + stage['gate'] + ': ' + stage['gate_status'] + '**; '
            + str(stage['passed_steps']) + '/' + str(len(stage['steps'])) + ' steps passed.\n\n'
            + 'Owners: ' + ', '.join('`' + owner + '`' for owner in stage['owners']) + '.\n\n'
            + '| Step | Required result | Decision | Evidence roles |\n|---|---|---|---|\n'
            + '\n'.join('| ' + step['id'] + ' | ' + step['requirement'] + ' | ' + step['status']
                + ('; waiting: ' + ', '.join(step['pending_roles'] + step['pending_checks']) if step['status'] != 'passed' else '')
                + ' | ' + ', '.join(step['evidence_roles']) + ' |' for step in stage['steps'])
            + '\n\nReviewed acceptance checks: ' + ', '.join(stage['acceptance_checks']) + '.' for stage in stages)
        + '\n\nExact evidence file names, byte lengths and SHA-256 values for each role are in `final-decision.json`; '
        'every step also carries those references in `step-decisions.json`.\n')
    (OWNER / 'acceptance-matrix.md').write_text('# Wave III acceptance matrix\n\n'
        'All 78 exact test mappings passed in the complete final04 suite. This matrix separately records supplemental workload, package and measurement decisions; '
        'a static reference alone never establishes a pass. Exact expanded pytest cases are retained in `evidence/development/executed-trace-final-04.json`.\n\n'
        '| Check | Required property | Decision | Exact executable fixtures | Additional reviewed scope |\n|---|---|---|---|---|\n'
        + '\n'.join('| ' + check['id'] + ' | ' + check['requirement'] + ' | ' + check['status']
            + ('; waiting: ' + ', '.join(check['pending_roles']) if check['pending_roles'] else '')
            + ' | ' + '; '.join('`' + node + '`' for node in check['test_nodes'])
            + ' | ' + check['review'] + ' |' for check in checks.values()) + '\n')
    print(json.dumps({'status': final['status'], 'counts': final['counts'],
        'pending_roles': final['pending_roles'], 'stages': {s['gate']: s['gate_status'] for s in stages}}, indent=2))


if __name__ == '__main__':
    main()
