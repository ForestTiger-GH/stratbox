"""Verify the explicit negative mapping boundary without relabeling its raw run."""
from __future__ import annotations

from hashlib import sha256
import inspect
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
WORK = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT/'src'), str(WORK)]
from verify_inputs import verify_frozen_inputs
from stratbox.core.execution.contracts import ExecutionSettings
from stratbox.core.execution.admission.plans import inspect_plan


def run():
    frozen = verify_frozen_inputs()
    path = WORK/'evidence/final/mapping-million-refusal.json'
    native = json.loads(path.read_text())
    canonical, source = native['storage_after']['canonical'], native['storage_after']['source']['logical_rows']
    settings = ExecutionSettings(**native['configuration']['execution'])
    object_limit = inspect.signature(inspect_plan).parameters['max_objects'].default
    checks = {
        'exact_final_package': native['implementation_identity'] == frozen['build_identity'],
        'exact_final_executable_tree': native['executable_tree_sha256'] == frozen['executable_tree_sha256'],
        'actual_million_mapping_rows': native['fixture']['carrier'] == 'source_dataset'
            and not native['fixture']['generated_output'] and native['scientific_input']['rows'] == 1000000,
        'specific_expected_admission_boundary': native['outcome'] == 'failed' and native['error']['code'] == 'admission.plan_objects',
        'original_object_limit_unchanged': object_limit == 1000000,
        'no_worker_invocation': native['worker']['calls'] == 0,
        'no_journal_fact_or_acceptance': native['journal_records']['count'] == canonical['accepted_uses'] == canonical['acceptance_groups'] == 0,
        'no_scientific_index_rows': all(source[name] == 0 for name in ('observations','representation_index','result_index','source_coordinates','source_links','current_pointers')),
        'no_basis_edge_or_authority_rows': canonical['basis_uses'] == canonical['edges'] == canonical['authority_rows'] == 0,
        'no_pending_or_reserved_obligation': all(canonical[name] == 0 for name in (
            'pending_projection_records','reserved_records','reserved_bytes','reserved_accepted_uses',
            'reserved_acceptance_groups','reserved_basis_uses','reserved_edges','reserved_authority_rows','work_reservations')),
        'no_projection_cursor_advance': native['source_applied_through'] == 0,
    }
    result = {'schema':'stratbox.wave-iv-mapping-boundary/1',
        'status':'passed' if all(checks.values()) else 'failed',
        'source_sha256':frozen['source_sha256'],'build_identity':frozen['build_identity'],
        'checks':checks,'native_outcome':native['outcome'],'native_code':native['error']['code'],
        'native_report':{'path':str(path.relative_to(WORK)),'sha256':sha256(path.read_bytes()).hexdigest()},
        'reproduction_harness_sha256':frozen['files']['scripts/benchmark_state_evidence.py'],
        'assessment_script_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
        'limits':{'plan_objects':object_limit,'plan_nodes':settings.max_plan_nodes,'max_plan_bytes':settings.max_plan_bytes,
            'max_retained_bytes':settings.max_retained_bytes},
        'observations':{'actual_input_rows':native['scientific_input']['rows'],
            'elapsed_seconds':native['elapsed_wall_ms']/1000,'peak_rss_bytes':native['peak_rss_bytes'],
            'allocation_tracking':native['allocation_tracking'],'worker_calls':native['worker']['calls']},
        'qualification':'Expected typed refusal before execution/acceptance; the million-row mapping workload did not succeed.',
        'scope':['The unchanged native worker attempted the real million-row mapping fixture and retained its failed attempted-positive outcome verbatim.',
            'This separate negative assessment verifies the specific finite admission boundary and absence of scientific partial state.',
            'Caller-side fixture construction and process RSS remain measured separately from logical runtime limits; no hard process-RSS ceiling is claimed.',
            'No speedup, successful mapping support, publisher science or equivalence with the successful numerical-array route is claimed.']}
    target=WORK/'evidence/final/mapping-boundary.json'
    target.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':result['status'],'checks':checks,'native_outcome':native['outcome']}))
    return result


if __name__=='__main__':
    raise SystemExit(run()['status']!='passed')
