"""Reconcile every pinned domain binding and collected baseline test node.

This qualification-only ledger preserves each native input hash. Dispositions
are explicitly reviewed below; a missing target is never accepted by a count.
Run from the repository after its frozen regression and catalog captures.
"""
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts.qualification_inventory import source_digest
from scripts.qualification_wave_ii_traceability import junit_cases


def load_inventory(path):
    summary = json.loads(path.read_text())
    evidence = path.parent / summary['full_evidence']['path']
    assert sha256(evidence.read_bytes()).hexdigest() == summary['full_evidence']['sha256']
    return json.loads(gzip.decompress(evidence.read_bytes()))


def nodes(path):
    return {line.strip() for line in path.read_text().splitlines()
        if line.startswith('tests/') and '::' in line}


def identity(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


RENAMED = {
    'tests/core_target/test_destination_fulfillment.py::test_explicit_publication_occurrence_can_repeat_a_conditional_transition':
        'tests/core_target/test_destination_fulfillment.py::test_explicit_materialization_occurrence_can_repeat_a_conditional_transition',
    'tests/core_target/test_named_materials.py::test_read_pack_commit_release_and_reconcile_remain_bounded':
        'tests/core_target/test_named_materials.py::test_read_pack_commit_materialize_and_reconcile_remain_bounded',
    'tests/core_target/test_selective_operations.py::test_archive_publish_streams_selected_members_and_requires_named_delivery':
        'tests/core_target/test_selective_operations.py::test_archive_retain_streams_selected_members_and_requires_named_delivery',
    'tests/unit/materials/test_material_admission.py::test_release_requires_runtime_confirmed_retention_and_rechecks_current_bytes':
        'tests/unit/materials/test_material_admission.py::test_product_binding_requires_exact_accepted_retention_and_rechecks_current_bytes',
}
REPLACED = {
    'tests/core_target/test_effect_evidence.py::test_publication_provider_identity_echo_must_match_the_sealed_owner[foreign.files-conflict]': (
        'tests/integration/standard_routes/test_product_fault_completion.py::test_managed_member_rejects_foreign_stream_scope_or_proof_realm_without_authority_transfer[physical-scope]',
        'tests/core_target/test_product_provider_grants.py::test_product_transition_grant_cannot_mutate_another_exact_edition'),
    'tests/core_target/test_effect_evidence.py::test_publication_provider_identity_echo_must_match_the_sealed_owner[qualified.files-confirmed]': (
        'tests/integration/standard_routes/test_product_delivery.py::test_real_delivery_verifies_files_marker_replay_and_recovery',
        'tests/core_target/test_product_provider_grants.py::test_delivery_record_grant_binds_exact_receipt_and_canonical_scope'),
}


def main():
    before = load_inventory(WORK/'baseline/inventory.json')
    after = load_inventory(WORK/'verification/inventory.json')
    source = source_digest(ROOT)
    problems = []
    if after['source']['source_after_sha256'] != source:
        problems.append('Target inventory belongs to another source tree.')
    old = {row['owner']: row['contract'] for row in before['domain_bindings']}
    new = {row['owner']: row['contract'] for row in after['domain_bindings']}
    bindings = []
    for owner, contract in sorted(old.items()):
        target = owner.replace('rosstat.kep2.monthly.xlsx.commands.', 'rosstat.kep2.monthly.commands.')
        changed = sorted(key for key in set(contract) | set(new.get(target, {}))
            if contract.get(key) != new.get(target, {}).get(key))
        if target != owner and target in new:
            disposition = 'merged_representation_profile'
            reason = 'The independently qualified KEP2 monthly content keeps explicit CSV/XLSX profiles in one ProductSpec; actual both-format routes qualify separately.'
        elif target in new and not changed:
            disposition, reason = 'retained_exact', 'The complete CommandSpec is unchanged.'
        elif owner == 'minfin.calculations.minfin.nwf.liquid_assets.commands.command.calculate.formula' and changed == ['direct_errors', 'method', 'semantic_rules']:
            disposition = 'strengthened_scientific_evaluation'
            reason = 'The unchanged arithmetic has a domain method that checks exact stock operands and records its declared scientific applicability proof; typed empty-operand refusal is explicit.'
        else:
            disposition, reason = 'unresolved', 'No reviewed exact disposition.'
            problems.append('Unresolved domain binding: ' + owner)
        bindings.append(dict(baseline=owner, target=target, disposition=disposition,
            reason=reason, changed_fields=changed, baseline_contract_sha256=identity(contract),
            target_contract_sha256=identity(new[target]) if target in new else None))
    added_bindings = sorted(new.keys()-old.keys())
    if added_bindings != ['rosstat.products.rosstat.kep2.monthly.commands.command.product.render']:
        problems.append('Unexpected added domain bindings.')

    old_nodes = nodes(WORK/'baseline/test-collection.txt')
    new_nodes = nodes(WORK/'verification/test-collection.txt')
    run_path = WORK/'verification/regression.json'
    run = json.loads(run_path.read_text())
    cases = junit_cases(WORK/'verification/pytest.xml') if (WORK/'verification/pytest.xml').exists() else {}
    if run.get('status') != 'passed' or set(cases) != new_nodes:
        problems.append('The complete target regression is not yet a reconciled passing native run.')
    test_rows = []
    for node in sorted(old_nodes):
        if node in new_nodes:
            disposition, targets, reason = 'retained_exact_node', (node,), 'The exact baseline node remains in the collected target suite.'
        elif node in RENAMED:
            disposition, targets, reason = 'renamed_physical_retention', (RENAMED[node],), 'The tested physical operation has explicit retention/materialization terminology and exact managed binding where appropriate.'
        elif node in REPLACED:
            disposition, targets = 'retired_external_publication_protocol', REPLACED[node]
            reason = 'Canonical publication has no external publication provider. Actual canonical grants and physical member delivery now prove the corresponding authority boundary.'
        else:
            disposition, targets, reason = 'unresolved', (), 'No reviewed exact successor test.'
            problems.append('Unresolved baseline test: '+node)
        for target in targets:
            if target not in new_nodes or target not in cases:
                problems.append('Missing collected/executed target: '+target)
            elif cases[target]['outcome'] not in ({'passed', 'skipped'} if target == node else {'passed'}):
                problems.append('Unsuccessful required target: '+target)
        test_rows.append(dict(baseline=node, disposition=disposition, targets=list(targets), reason=reason,
            execution=[dict(node=target, **cases.get(target, {'outcome':'not_executed'})) for target in targets]))
    native_paths = ('baseline/inventory.json', 'verification/inventory.json', 'baseline/test-collection.txt',
        'verification/test-collection.txt', 'verification/regression.json', 'verification/pytest.xml')
    report = dict(schema='stratbox.wave-v-baseline-reconciliation/1', status='passed' if not problems else 'incomplete',
        source_sha256=source, baseline_source_sha256=before['source']['source_after_sha256'],
        native_inputs={name:sha256((WORK/name).read_bytes()).hexdigest() for name in native_paths if (WORK/name).exists()},
        domain_bindings=bindings, added_domain_bindings=added_bindings, baseline_tests=test_rows,
        added_tests=sorted(new_nodes-old_nodes), problems=problems,
        counts=dict(baseline_bindings=len(old), target_bindings=len(new), binding_dispositions=dict(Counter(row['disposition'] for row in bindings)),
            baseline_nodes=len(old_nodes), target_nodes=len(new_nodes), test_dispositions=dict(Counter(row['disposition'] for row in test_rows)),
            added_nodes=len(new_nodes-old_nodes)),
        limits=['Exact retained test IDs establish migration accounting; their observed outcomes remain explicit.',
            'The seven opt-in scientific cases remain skipped when their original inputs are unavailable.',
            'The removed external publication protocol has explicit canonical and physical replacements, with no runtime alias.'])
    path = WORK/'verification/baseline-reconciliation.json'
    path.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('status','counts','problems')}))
    return bool(problems)


if __name__ == '__main__':
    raise SystemExit(main())
