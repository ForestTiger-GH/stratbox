"""Compact SDK pages and deliberate wire schemas never resolve rich proof."""
from dataclasses import replace
from datetime import datetime, timezone
import json
from types import SimpleNamespace

import pytest

from stratbox.core.execution.results import RunResult
from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.source_state.projection import SourceStateIndex
from stratbox.core.storage.source_state import MemorySourceState
from stratbox.sdk.evidence_models import AcceptancePage, EvidenceSummary
from stratbox.sdk.machine import (acceptance_page_view, dependency_page_view, evidence_summary_view,
    journal_page_view, maintenance_report_view, result_view, source_state_page_view)
from stratbox.sdk.state import EvidenceAPI
from stratbox.shared.data.journal import JournalFact, JournalPage
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.state_evidence import AcceptedUseRef, DependencyEdge, DependencyPage


def group(journal, count=3, *, source_count=4000, commit_id='group'):
    uses = tuple(SourceUse(SourceCoordinate('source.' + str(number))) for number in range(source_count))
    records = tuple({'accepted_value_id': f'{commit_id}.{number}', 'value_identity': f'value.{number}',
        'producer_action_id': 'command.fixture', 'producer_authority': 'none', 'data_stage': 'raw',
        'output_name': f'output.{number}', 'source_uses': uses} for number in range(count))
    return journal.acceptance.commit_acceptance(commit_id=commit_id, records=records, run_id='run')


def api(journal):
    return EvidenceAPI(SimpleNamespace(session=SimpleNamespace(evidence=journal.evidence)))


def wire(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':')).encode()


def test_acceptance_summary_page_never_expands_shared_large_proofs(monkeypatch):
    journal = StateEvidenceStore.memory()
    fact = group(journal)
    original = journal._backend.objects.get
    reads = []
    def read(reference, **options):
        assert not reference.kind.startswith('proof.'), 'A compact page expanded scientific proof'
        reads.append(reference)
        return original(reference, **options)
    monkeypatch.setattr(journal._backend.objects, 'get', read)
    page = api(journal).acceptance(fact, limit=1, scan_limit=1, max_bytes=65536)
    assert isinstance(page, AcceptancePage) and isinstance(page.entries[0], EvidenceSummary)
    assert page.total == 3 and page.scanned == 1 and page.bytes_used <= 65536
    assert not page.complete and page.has_more and page.next_cursor
    assert page.entries[0].proof_refs and page.entries[0].accepted_use_ref.accepted_value_id == 'group.0'
    assert all(ref.kind in {'acceptance.manifest', 'acceptance.manifest.chunk', 'accepted.record'} for ref in reads)
    summary = api(journal).summary(page.entries[0].accepted_use_ref)
    view = evidence_summary_view(summary)
    assert view['proof_resolved'] is False and view['proof_member_counts'] is None
    assert 'source_uses' not in view and 'source_uses' in view['proof_refs']
    assert page.entries[0].record_ref == summary.record_ref


def test_continuation_seeks_leaf_without_reading_skipped_records(monkeypatch):
    journal = StateEvidenceStore.memory()
    fact = group(journal, count=130, source_count=0)
    first = api(journal).acceptance(fact, limit=128, max_bytes=512 * 1024)
    expected = journal.evidence.accepted_summary(AcceptedUseRef(journal.journal.stream_id, 'group.128', 'value.128'))['record_ref']
    original, reads = journal._backend.objects.get, []
    def read(reference, **options):
        reads.append(reference)
        return original(reference, **options)
    monkeypatch.setattr(journal._backend.objects, 'get', read)
    second = api(journal).acceptance(fact, limit=1, scan_limit=1, cursor=first.next_cursor, max_bytes=65536)
    assert second.offset == 128 and [ref for ref in reads if ref.kind == 'accepted.record'] == [expected]
    assert len(reads) == 3 and not second.complete
    final = api(journal).acceptance(fact, cursor=second.next_cursor, max_bytes=65536)
    assert final.offset == 129 and not final.has_more and not final.complete
    assert acceptance_page_view(final)['complete'] is False


def test_acceptance_cursor_binding_and_read_budget_fail_before_extra_hydration(monkeypatch):
    journal = StateEvidenceStore.memory()
    fact = group(journal, source_count=0)
    first = api(journal).acceptance(fact, limit=1)
    other = group(journal, source_count=0, commit_id='other')
    with pytest.raises(ValueError, match='evidence.cursor_invalid'):
        api(journal).acceptance(other, cursor=first.next_cursor)
    with pytest.raises(ValueError, match='evidence.cursor_invalid'):
        api(journal).acceptance(fact, cursor=first.next_cursor + 'forged')
    original, reads = journal._backend.objects.get, []
    def read(reference, **options):
        reads.append(reference)
        return original(reference, **options)
    monkeypatch.setattr(journal._backend.objects, 'get', read)
    with pytest.raises(ValueError, match='evidence.page_limit'):
        api(journal).acceptance(fact, max_bytes=1)
    assert reads == []
    page = api(journal).acceptance(fact, limit=1, max_bytes=4096)
    assert sum(ref.size for ref in reads) <= page.bytes_used <= 4096


def test_source_view_keeps_horizon_counts_and_bounded_display_without_raw_reference_paths():
    journal = StateEvidenceStore.memory()
    fact = group(journal, count=1, source_count=20)
    with MemorySourceState() as state:
        SourceStateIndex(state).advance(journal.journal, evidence=journal.evidence, reconcile_capacity=journal.capacity.reconcile_projection_capacity)
        reference = api(journal).acceptance(fact).entries[0].accepted_use_ref
        page = state.links(reference)
        class PrivateRepresentation:
            def __repr__(self):
                raise AssertionError('Physical representation must not be traversed')
        page = replace(page, results=(replace(page.results[0], retained_reference=PrivateRepresentation()),))
        view = source_state_page_view(page, limit=2, max_bytes=16384)
        assert view['horizon'] == page.checkpoint.applied_through
        assert view['results'][0]['source_link_count'] == 20
        assert view['results'][0]['retained_representation'] is True
        assert len(view['matching_links']) == 2 and not view['complete']
        assert view['view_pages']['matching_links']['next_offset'] == 2
        assert len(wire(view)) <= 16384 and 'PrivateRepresentation' not in str(view)


def test_result_machine_view_preserves_closed_metadata_without_opening_runtime_bodies():
    class PrivateBody:
        def __repr__(self):
            raise AssertionError('A result summary must not inspect its body')
    binding = SimpleNamespace(intent_id='intent', plan_identity='plan', catalog_identity='catalog', binding_id='binding')
    refs = tuple(AcceptedUseRef('stream', str(index), str(index)) for index in range(10000))
    result = RunResult(run_id='run', action_id='operation.fixture', binding=binding, error_catalog=None,
        outcome='succeeded', outputs={'items': PrivateBody()}, diagnostics=(), scopes={}, effects={}, effect_ids=(),
        unresolved_effect_ids=(), resources={}, failure_refs=(), diagnostics_omitted_count=0,
        accepted_keys=(), accepted_uses={'items': refs}, release=lambda: None)
    before = result_view(result, detail_limit=2, max_bytes=4096)
    result.close()
    after = result_view(result, detail_limit=2, max_bytes=4096)
    assert before['runtime_values'] == 'owned' and after['runtime_values'] == 'released'
    assert before['outputs'] == after['outputs']
    assert after['outputs'][0]['total'] == 10000 and after['outputs'][0]['next_offset'] == 2
    assert not after['complete'] and after['values_included'] is False and len(wire(after)) <= 4096


def test_dependency_view_requires_known_page_origin_before_claiming_complete():
    edge = DependencyEdge(AcceptedUseRef('stream', 'child', 'value'), AcceptedUseRef('stream', 'parent', 'input'))
    page = DependencyPage('stream', (edge,), None, 9, 1, 100)
    assert not dependency_page_view(page)['complete']
    assert not dependency_page_view(page, starts_cursor='prior-page')['complete']
    view = dependency_page_view(page, starts_cursor=None)
    assert view['complete'] and view['horizon'] == 9 and view['total'] is None
    assert view['edges'][0]['dependency']['accepted_value_id'] == 'parent'


def test_journal_view_excludes_arbitrary_fact_details_and_exposes_certified_selection():
    fact = JournalFact(1, 'scope.completed', 'run', '', None, None, None, None,
        {'request': {'Authorization': 'secret-token'}, 'large_body': b'x' * 1000000,
            'units': 10000}, datetime.now(timezone.utc), 'stream')
    page = JournalPage('stream', 0, 1, (fact,), 1, filters={'run_id': 'run'})
    view = journal_page_view(page, max_bytes=4096)
    assert view['facts'][0]['counts']['units'] == 10000
    assert view['facts'][0]['details_included'] is False and not view['global_acknowledgement']
    assert b'secret-token' not in wire(view) and b'large_body' not in wire(view)
    assert len(wire(view)) <= 4096


def test_maintenance_view_excludes_provider_paths_and_unrelated_owner_metadata():
    class PrivateValue:
        def __repr__(self):
            raise AssertionError('Private owner metadata must not be traversed')
    report = {'through': 10, 'projection': (), 'remaining_work': False, 'remaining_projection_backlog': 0,
        'before': PrivateValue(), 'usage': {'ledger': {'objects': 20, 'object_bytes': 300},
            'physical': {'volumes': ({'roots': ('/private/credential-path',)},), 'wal_bytes': 42},
            'private': PrivateValue()}, 'pending_obligations': {'unknown_effects': 1, 'notifications': 2}}
    view = maintenance_report_view(report, max_bytes=4096)
    assert view['physical_bytes']['wal_bytes'] == 42
    assert view['canonical_usage']['objects'] == 20
    assert view['pending_obligations'] == {'unknown_effects': 1, 'notifications': 2}
    assert b'/private' not in wire(view) and len(wire(view)) <= 4096


def test_machine_page_byte_truncation_retains_identity_and_explicit_resumption():
    journal = StateEvidenceStore.memory()
    fact = group(journal, count=10, source_count=1)
    page = api(journal).acceptance(fact)
    view = acceptance_page_view(page, max_bytes=4096)
    assert view['commit_id'] == 'group' and view['manifest_ref']['digest'] == page.manifest_ref.digest
    assert not view['complete'] and view['view_truncated'] and len(view['entries']) < 10
    assert view['view_pages']['entries']['next_offset'] == len(view['entries'])
    assert len(wire(view)) <= 4096
    with pytest.raises(ValueError, match='page_limit'):
        acceptance_page_view(page, max_bytes=256)
