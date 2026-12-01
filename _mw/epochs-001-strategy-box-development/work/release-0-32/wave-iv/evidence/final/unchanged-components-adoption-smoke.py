"""Small final-source adoption checks for earlier no-supersession fixtures.

This is a functional smoke, not a rerun of the earlier scale measurements.
"""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
import json
import platform
import subprocess
import sys

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'src'), str(ROOT)]
from qualification_inventory import source_digest
import benchmark_lifecycle_evidence as fixture
from benchmark_data_lifecycle import workload
from stratbox.shared.build import implementation_identity
from stratbox.core.observability.journal import MemoryJournal, SQLiteJournal
from stratbox.shared.data.lifecycle import BasisQuery, CurrentnessRequest, ImpactRequest
from stratbox.shared.data.datasets import calculations
from stratbox.core.storage.evidence import result_relations
from tests.core_target.lifecycle.test_source_change_evidence import observe, transition, current, SCOPE as SOURCE_SCOPE
from tempfile import TemporaryDirectory

fixture._imports()
FINAL = ROOT / '_mw/epochs-001-strategy-box-development/work/release-0-32/wave-iv/evidence/final'
FROZEN = json.loads((FINAL / 'source-freeze.json').read_text())
BEFORE = source_digest(ROOT)
SCRIPT_HASH = sha256(Path(__file__).read_bytes()).hexdigest()
assert BEFORE == FROZEN['source_sha256'] == 'f257192ba1abc2be85f515adc4f26bcdcbde99101e567a0eb402d8de368d30d2'
assert implementation_identity() == FROZEN['build_identity']
checks = {}
calls = {'quantity_derivation': 0, 'scientific_result_witness': 0}


def forbidden_quantity(*args, **kwargs):
    calls['quantity_derivation'] += 1
    raise AssertionError('The earlier fixture unexpectedly called quantity derivation.')


def forbidden_scientific_result(*args, **kwargs):
    calls['scientific_result_witness'] += 1
    raise AssertionError('The earlier fixture unexpectedly required a scientific result relation.')


quantity_before = calculations._qualified_derived
science_before = result_relations.scientific_witness
calculations._qualified_derived = forbidden_quantity
result_relations.scientific_witness = forbidden_scientific_result
try:
    checks['pure_calendar_100'] = workload('calendar', 100)
    checks['pure_coverage_100'] = workload('coverage', 100)
    with TemporaryDirectory(prefix='stratbox-adoption-smoke-') as temporary:
        path = Path(temporary) / 'journal'
        with SQLiteJournal(path) as journal, fixture.sdk(journal) as box:
            old, old_record = fixture.seed(box, journal)
            children = [fixture.commit_node(journal, 'child' + str(i), (old,)) for i in range(8)]
            prior = None
            for i in range(100):
                prior = fixture.commit_node(journal, 'unrelated' + str(i), () if prior is None else (prior,))
            new, new_record = fixture.seed(box, journal, edition='v2', label='new-reference')
            changed = fixture.observed_change(journal, old_record, new, new_record)
            basis = journal.basis_uses(BasisQuery(accepted_use=old, limit=20, scan_limit=20, max_bytes=1024**2))
            assert basis.complete and len(basis.records) == 3
            assert all(item.accepted_use == old for item in basis.records)
            assert not journal._db.execute("SELECT 1 FROM change_observations WHERE subject_kind='data'").fetchone()
        with SQLiteJournal.checkpoint_view(path) as journal:
            cut = journal.knowledge_cut()
            old_state = journal.currentness(CurrentnessRequest(old, fixture._scope(), cut,
                datetime.now(timezone.utc), max_scan=100, max_bytes=4*1024**2))
            new_state = journal.currentness(CurrentnessRequest(new, fixture._scope(), cut,
                datetime.now(timezone.utc), max_scan=100, max_bytes=4*1024**2))
            assert old_state.status == 'stale' and old_state.complete and old_state.successor is None
            assert new_state.status == 'current' and new_state.complete and new_state.successor is None
            reverse = journal.dependencies(old, reverse=True, limit=20, scan_limit=20, max_bytes=65536)
            assert reverse.cursor is None and len(reverse.edges) == 8 and reverse.scanned == 8
            impact = journal.impact(ImpactRequest(changed.change.change_id, cut, max_nodes=20,
                max_edges=100, max_depth=10, max_bytes=4*1024**2))
            assert impact.complete and {item.accepted_use for item in impact.affected} == {old, *children}
            checks['provider_cold_legacy_reference'] = {
                'unrelated_nodes': 100, 'scientific_result_relation_rows': 0,
                'old_status': old_state.status, 'new_status': new_state.status,
                'old_scanned': old_state.scanned, 'new_scanned': new_state.scanned,
                'reverse_edges': len(reverse.edges), 'impact_members': len(impact.affected),
                'basis_members': len(basis.records), 'query_complete': True,
            }
    cycles = fixture.cycles_case(3)
    assert all(item['hot_facts'] == 0 and item['active_uses'] == 1 for item in cycles['observations'])
    checks['persistent_three_cycles'] = {
        'cycles': cycles['cycles'], 'cold_reopens': cycles['cold_reopens'],
        'hot_facts': [item['hot_facts'] for item in cycles['observations']],
        'active_uses': [item['active_uses'] for item in cycles['observations']],
        'projection_hot_records': [item['projection_hot_records'] for item in cycles['observations']],
    }
    recovery = fixture.quota_recovery_case(1)
    checks['quota_recovery'] = {key: recovery[key] for key in (
        'basis_quota_refusal', 'quota_atomicity', 'lost_ack_resolved', 'same_commit_not_duplicated')}
    assert recovery['recovered_impact']['outcome'] == 'complete'
    with MemoryJournal() as journal:
        a = observe(journal, 'old-a', b'A', 1)
        b = observe(journal, 'new-b', b'B', 2)
        assert current(journal, a[0]).status == 'unknown'
        journal.observe_change(transition(journal, a, b, 'a-to-b'))
        assert current(journal, a[0]).status == 'stale' and current(journal, b[0]).status == 'current'
        again = observe(journal, 'fresh-a', b'A', 3)
        assert current(journal, b[0]).status == 'unknown'
        journal.observe_change(transition(journal, b, again, 'b-to-fresh-a'))
        assert current(journal, again[0]).status == 'current' and current(journal, b[0]).status == 'stale'
        limited = journal.currentness(CurrentnessRequest(again[0], SOURCE_SCOPE, journal.knowledge_cut(),
            datetime.now(timezone.utc), max_scan=1, max_bytes=128))
        assert limited.status == 'unknown' and not limited.complete
        assert limited.scanned <= 1 and limited.bytes_used <= 128
        checks['three_source_observations'] = {
            'observations': 3, 'transitions': 2, 'newest_current': True,
            'prior_opposite_stale': True, 'unreconciled_observation_unknown': True,
            'explicit_small_budget_unknown': True,
        }
finally:
    calculations._qualified_derived = quantity_before
    result_relations.scientific_witness = science_before

AFTER = source_digest(ROOT)
assert BEFORE == AFTER and sha256(Path(__file__).read_bytes()).hexdigest() == SCRIPT_HASH
assert calls == {'quantity_derivation': 0, 'scientific_result_witness': 0}
report = {
    'schema': 'stratbox.wave-iv-unchanged-components-adoption-smoke/1',
    'status': 'passed', 'source_before_sha256': BEFORE, 'source_after_sha256': AFTER,
    'source_commit': FROZEN['source_commit'], 'build_identity': implementation_identity(),
    'script_sha256': SCRIPT_HASH, 'python': platform.python_version(),
    'checks': checks, 'forbidden_helper_calls': calls,
    'limits': [
        'One small functional adoption check on the final source; no original scale workload was rerun.',
        'The 100 unrelated nodes and three source cycles do not substitute for the earlier 10,000-node or 120-cycle measurements.',
        'Temporary in-process guards prove these routes do not call quantity derivation or scientific-result witness validation.',
        'No runtime/RSS/SLA transfer or fresh scale timing is claimed.',
    ],
}
output = FINAL / 'unchanged-components-adoption-smoke.json'
output.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
