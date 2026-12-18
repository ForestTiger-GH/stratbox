"""Wave III exact commitments, verified proof closure and finite canonical reads."""
from dataclasses import replace
import sqlite3
import pytest

from stratbox.core.storage.evidence.store import StateEvidenceStore
from stratbox.core.storage.evidence.fact_stream import _record_bytes
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.codecs.identity import fingerprint


def member(name='one', **fields):
    return dict(accepted_value_id=name,value_identity='same-content',output_name='value',
        producer_action_id='source.validate',producer_authority='validation',**fields)


def commit(journal, name='one', **fields):
    return journal.acceptance.commit_acceptance(commit_id=name,run_id='run',scope_id='scope',
        command_id=name,records=(member(name,**fields),))


@pytest.mark.parametrize('durable',[False,True])
def test_large_proof_remains_one_record_and_small_event(tmp_path,durable):
    with (StateEvidenceStore.open(tmp_path/'ledger') if durable else StateEvidenceStore.memory()) as journal:
        uses=tuple(SourceUse(SourceCoordinate('source.'+str(i)),'input','observed') for i in range(4000))
        fact=commit(journal,source_uses=uses)
        assert len(_record_bytes(fact)) < 4096
        records=tuple(journal.evidence.acceptance_records(fact))
        assert len(records)==1 and records[0]['source_uses']==uses
        assert records[0]['accepted_use_ref']==AcceptedUseRef(journal.journal.stream_id,'one','same-content')
        assert journal.usage()['accepted_uses']==1
        assert journal.validate_integrity()['verified_objects']==journal.usage()['objects']
        assert records[0]['record_ref'].size < 4096


def test_equal_large_proof_sets_share_storage_across_distinct_occurrences():
    journal=StateEvidenceStore.memory()
    uses=tuple(SourceUse(SourceCoordinate('source.'+str(i)),'input','observed') for i in range(4000))
    first=commit(journal,'first',source_uses=uses,trusted_source_uses=uses)
    before=journal.usage()['object_bytes']
    second=commit(journal,'second',source_uses=uses,trusted_source_uses=uses)
    assert before > 1024**2
    assert journal.usage()['object_bytes']-before < 16384
    first_record=tuple(journal.evidence.acceptance_records(first))[0]
    second_record=tuple(journal.evidence.acceptance_records(second))[0]
    assert first_record['accepted_use_ref'] != second_record['accepted_use_ref']
    assert second_record['source_uses']==second_record['trusted_source_uses']==uses
    compact=journal.evidence.read_object(second_record['record_ref'])
    assert compact['proof_refs']['source_uses']==compact['proof_refs']['trusted_source_uses']
    with pytest.raises(ValueError,match='object_limit'):
        journal.evidence.accepted_record(second_record['accepted_use_ref'],max_bytes=second_record['record_ref'].size)


def test_every_output_is_committed_or_absent_and_idempotence_checks_exact_content(monkeypatch):
    journal=StateEvidenceStore.memory()
    original=journal._backend._insert_fact
    def interrupt(*args):
        raise OSError('before atomic commit')
    monkeypatch.setattr(journal._backend,'_insert_fact',interrupt)
    records=(member('a'),member('b'))
    with pytest.raises(OSError):
        journal.acceptance.commit_acceptance(commit_id='group',run_id='run',records=records)
    assert journal.usage()['accepted_uses']==0 and journal.journal.checkpoint().tail==0
    assert journal.acceptance.resolve_commit('group') is None
    assert journal.collect_objects()['objects_deleted']==5
    monkeypatch.setattr(journal._backend,'_insert_fact',original)
    fact=journal.acceptance.commit_acceptance(commit_id='group',run_id='run',records=records)
    assert journal.acceptance.commit_acceptance(commit_id='group',run_id='run',records=records)==fact
    assert journal.acceptance.resolve_commit('group',records=records,run_id='run')==fact
    with pytest.raises(ValueError,match='commit_conflict'):
        journal.acceptance.commit_acceptance(commit_id='group',run_id='other',records=records)
    assert journal.usage()['accepted_uses']==2 and journal.journal.checkpoint().tail==1


def test_equal_content_does_not_transfer_authority_between_accepted_occurrences():
    journal=StateEvidenceStore.memory()
    use=SourceUse(SourceCoordinate('source.a'),'input','verified')
    first=commit(journal,'trusted',source_uses=(use,),trusted_source_uses=(use,))
    second=commit(journal,'untrusted',source_uses=(use,))
    ref=tuple(journal.evidence.acceptance_records(first))[0]['accepted_use_ref']
    other=tuple(journal.evidence.acceptance_records(second))[0]['accepted_use_ref']
    assert journal.evidence.authority(AuthorityQuery('source_use',fingerprint(use),ref,use.coordinate)).authorized
    assert not journal.evidence.authority(AuthorityQuery('source_use',fingerprint(use),other)).authorized
    assert not journal.evidence.authority(AuthorityQuery('source_use',fingerprint(use))).authorized
    assert not journal.evidence.authority(AuthorityQuery('source_use',fingerprint(use),ref,SourceCoordinate('source.b'))).authorized
    assert not journal.evidence.authority(AuthorityQuery('source_use',fingerprint(use),ref,producer_action_id='another')).authorized


def test_forwarding_cannot_rebind_the_exact_occurrence_or_its_content():
    journal=StateEvidenceStore.memory()
    original=tuple(journal.evidence.acceptance_records(commit(journal)))[0]['accepted_use_ref']
    for overrides in ({'accepted_value_id':'forged'}, {'value_identity':'different'}):
        incoming={**member(), 'forwarded':True, 'accepted_use_ref':original, **overrides}
        with pytest.raises(ValueError,match='accepted_use_invalid'):
            journal.acceptance.commit_acceptance(commit_id='forged',run_id='run',records=(incoming,))
    assert journal.journal.checkpoint().tail==1 and journal.usage()['accepted_uses']==1


def test_fact_resolvers_reject_forged_envelopes_and_corrupted_objects(tmp_path):
    with StateEvidenceStore.open(tmp_path/'ledger') as journal:
        fact=commit(journal)
        with pytest.raises(ValueError,match='fact_conflict'):
            tuple(journal.evidence.acceptance_records(replace(fact,command_id='forged')))
        ref=fact.data['manifest_ref']
        path=journal.directory/'objects'/ref.digest
        path.write_bytes(b'x'*ref.size)
        with pytest.raises(ValueError,match='object_corrupt'):
            tuple(journal.evidence.acceptance_records(fact))
        with pytest.raises(ValueError,match='object_corrupt'):
            journal.validate_integrity()


def test_direct_and_reverse_edges_remain_indexed_and_cursor_bound():
    journal=StateEvidenceStore.memory()
    parent=tuple(journal.evidence.acceptance_records(commit(journal,'parent')))[0]['accepted_use_ref']
    children=[]
    for i in range(5):
        children.append(tuple(journal.evidence.acceptance_records(commit(journal,'child'+str(i),dependency_uses=(parent,))))[0]['accepted_use_ref'])
    page=journal.evidence.dependencies(parent,reverse=True,limit=2)
    assert len(page.edges)==2 and page.cursor
    next_page=journal.evidence.dependencies(parent,reverse=True,limit=2,cursor=page.cursor)
    assert len(next_page.edges)==2 and not set(page.edges)&set(next_page.edges)
    with pytest.raises(ValueError,match='cursor_invalid'):
        journal.evidence.dependencies(children[0],reverse=True,cursor=page.cursor)
    assert journal.evidence.dependencies(children[0]).edges[0].dependency==parent
    with pytest.raises(ValueError,match='retention_protected'):
        journal.retire_accepted((parent,))


def test_read_lease_protects_objects_through_explicit_retirement():
    journal=StateEvidenceStore.memory()
    fact=commit(journal)
    ref=tuple(journal.evidence.acceptance_records(fact))[0]['accepted_use_ref']
    journal.journal.register_consumer('projection')
    journal.journal.acknowledge('projection',journal.journal.read_page())
    journal.journal.prune(fact.sequence)
    with journal.acceptance.pin((fact.data['manifest_ref'],)):
        with pytest.raises(ValueError,match='retention_protected'):
            journal.retire_accepted((ref,))
        assert journal.collect_objects()['objects_deleted']==0
    journal.retire_accepted((ref,))
    journal.retire_group('one')
    assert journal.collect_objects()['objects_deleted']==4
    assert journal.evidence.authority(AuthorityQuery('validation_certificate','certificate',ref)).status=='retired'


def test_canonical_quota_rejects_atomic_group_without_partial_authority():
    journal=StateEvidenceStore.memory(max_accepted_uses=1)
    with pytest.raises(RuntimeError,match='capacity_exhausted'):
        journal.acceptance.commit_acceptance(commit_id='two',run_id='r',records=(member('a'),member('b')))
    assert journal.journal.checkpoint().tail==0 and journal.usage()['accepted_uses']==0


def test_page_byte_budget_is_real_and_preserves_contiguous_cursor():
    journal=StateEvidenceStore.memory()
    for index in range(10):
        journal.journal.append(kind='event',run_id='run',data={'index':index})
    first=journal.journal.read()[0]
    page=journal.journal.read_page(limit=10,max_bytes=2*len(_record_bytes(first)))
    assert len(page.facts)==2 and page.scanned_through==2 and page.has_more
    with pytest.raises(ValueError,match='page_limit'):
        journal.journal.read_page(max_bytes=1)


def echo_value(inputs, settings, context):
    return {'value':inputs['value']}


def test_scientific_payload_reconstructs_after_runtime_close_and_cold_reopen(tmp_path):
    from stratbox.actions.catalog import ActionCatalog,DomainCatalog,catalog_snapshot
    from stratbox.actions.model import CommandDefinition,MethodRef,PortContract
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.sdk import StrategyBox
    from decimal import Decimal
    dataset=SourceDataset('source.fixture',tuple({'id':index,'value':Decimal('12.50')} for index in range(3000)),
        source_uses=(SourceUse(SourceCoordinate('source.fixture'),'input','observed'),))
    command=CommandDefinition('command.fixture.persist',inputs={'value':PortContract('dataset',SourceDataset)},
        outputs={'value':PortContract('dataset',SourceDataset)},method=MethodRef(__name__+':echo_value'))
    snapshot=catalog_snapshot(actions=ActionCatalog({command.id:command}),domains=DomainCatalog({}))
    with StateEvidenceStore.open(tmp_path/'journal') as journal:
        with StrategyBox(snapshot=snapshot,store=journal) as box:
            result=box.invoke(command.id,inputs={'value':dataset})
            assert result.outcome=='succeeded',result.diagnostics
            ref=result.accepted_use('value')
            result.close()
            assert box.evidence.value(ref,max_bytes=4*1024**2).identity==dataset.identity
            assert journal.evidence.accepted_record(ref)['payload_durability']=='durable'
        assert not journal._backend._prepared
    with StateEvidenceStore.open(tmp_path/'journal') as journal:
        restored=journal.evidence.value(ref,max_bytes=4*1024**2)
        assert fingerprint(restored)==fingerprint(dataset)
        with pytest.raises(ValueError,match='object_limit'):
            journal.evidence.value(ref,max_bytes=100)
        journal.validate_integrity()


def test_transport_credentials_cannot_be_nested_inside_persisted_value_payloads():
    from stratbox.shared.data.materials.acquisition import RequestSpec
    journal=StateEvidenceStore.memory()
    request=RequestSpec('https://example.invalid/?private=value',headers={'Authorization':'private-value'})
    assert journal.acceptance.prepare_value({'nested':(request,)},lease_id='private') is None
    assert journal.usage()['objects']==0 and not journal._backend._prepared


def test_preparation_lease_deduplicates_equal_payload_roots():
    journal=StateEvidenceStore.memory()
    first=journal.acceptance.prepare_value(123,lease_id='worker')
    for _ in range(1001):
        assert journal.acceptance.prepare_value(123,lease_id='worker')==first
    assert len(journal._backend._prepared['worker'])==1
    assert journal.collect_objects()['objects_deleted']==0
    assert journal.acceptance.release_prepared('worker')
    assert journal.collect_objects()['objects_deleted']==1


def test_unbounded_group_iterables_are_refused_after_a_finite_prefix():
    from itertools import repeat
    journal=StateEvidenceStore.memory()
    with pytest.raises(ValueError,match='query_invalid'):
        journal.acceptance.commit_acceptance(commit_id='endless',run_id='run',records=repeat(member()))
    assert journal.journal.checkpoint().tail==0 and journal.usage()['objects']==0


def test_gc_obeys_mark_scan_budget_and_rejects_changed_orphan_bytes(tmp_path):
    with StateEvidenceStore.open(tmp_path/'journal') as journal:
        commit(journal)
        orphan=journal._backend.objects.put('value.payload',{'orphan':True})
        first=journal.collect_objects(limit=1,max_scan=1)
        assert first['objects_scanned']==1 and not first['scan_complete'] and first['objects_deleted']==0
        path=journal.directory/'objects'/orphan.digest
        path.write_bytes(b'x'*orphan.size)
        with pytest.raises(ValueError,match='object_corrupt'):
            for _ in range(10):
                journal.collect_objects(limit=1,max_scan=1)
        assert path.exists()


def test_reserved_commitments_cannot_be_forged_through_generic_append():
    journal=StateEvidenceStore.memory()
    for kind in ('acceptance.committed','output.reported','accepted.retired'):
        with pytest.raises(ValueError,match='reserved_event'):
            journal.journal.append(kind=kind,run_id='forged',data={})
    assert journal.journal.checkpoint().tail==0


def test_semantic_authority_index_tampering_is_detected_beyond_sqlite_integrity():
    journal=StateEvidenceStore.memory()
    use=SourceUse(SourceCoordinate('source.a'),'input','verified')
    fact=commit(journal,source_uses=(use,))
    ref=tuple(journal.evidence.acceptance_records(fact))[0]['accepted_use_ref']
    journal._backend._db.execute('INSERT INTO authority VALUES(?,?,?,?,?,?)',('one','source_use',fingerprint(use),fingerprint(use.coordinate),ref.value_identity,0))
    with pytest.raises(ValueError,match='ledger_corrupt'):
        journal.evidence.authority(AuthorityQuery('source_use',fingerprint(use),ref))
    with pytest.raises(ValueError,match='ledger_corrupt'):
        journal.validate_integrity()


@pytest.mark.parametrize('phase',['before_commit','after_commit'])
def test_process_exit_preserves_atomic_acceptance_and_reclaimable_staging(tmp_path,phase):
    import subprocess,sys
    program='''
import os,sys
from stratbox.core.storage.evidence.store import StateEvidenceStore
j=StateEvidenceStore.open(sys.argv[1])
if sys.argv[2]=='before_commit':
    def exit_before(*args):os._exit(71)
    j._backend._insert_fact=exit_before
j.acceptance.commit_acceptance(commit_id='group',run_id='run',records=(
    {'accepted_value_id':'a','value_identity':'v','producer_action_id':'p'},
    {'accepted_value_id':'b','value_identity':'v','producer_action_id':'p'}))
os._exit(72)
'''
    result=subprocess.run([sys.executable,'-c',program,str(tmp_path/'journal'),phase],timeout=30)
    assert result.returncode==(71 if phase=='before_commit' else 72)
    with StateEvidenceStore.open(tmp_path/'journal') as journal:
        assert journal.journal.checkpoint().tail==(0 if phase=='before_commit' else 1)
        assert journal.usage()['accepted_uses']==(0 if phase=='before_commit' else 2)
        if phase=='before_commit':
            assert journal.collect_objects()['objects_deleted']==5
        else:
            assert len(tuple(journal.evidence.acceptance_records(journal.journal.read()[0])))==2
            assert journal.collect_objects()['objects_deleted']==0
        journal.validate_integrity()


def test_checkpoint_and_active_reader_share_exact_pages_proofs_and_integrity(tmp_path):
    with StateEvidenceStore.open(tmp_path / 'active') as store:
        first = commit(store, 'parent')
        parent, = store.evidence.acceptance_records(first)
        ref = parent['accepted_use_ref']
        group = store.acceptance.commit_acceptance(
            commit_id='children', run_id='run',
            records=tuple(member(f'child-{index}', dependency_uses=(ref,)) for index in range(3)))
        first_page = store.evidence.acceptance_page(group, limit=1)
        edges = store.evidence.dependencies(ref, reverse=True, limit=1)
        report = store.validate_integrity()
        store.export_checkpoint(tmp_path / 'backup')
        with StateEvidenceStore.checkpoint_view(tmp_path / 'backup') as saved:
            assert saved.validate_integrity() == report
            for source in (store, saved):
                assert source.evidence.accepted_record(ref)['value_identity'] == 'same-content'
                assert source.evidence.acceptance_page(group, limit=1) == first_page
                assert source.evidence.dependencies(ref, reverse=True, limit=1) == edges
                page = source.evidence.acceptance_page(group, limit=1, cursor=first_page['next_cursor'])
                assert page['offset'] == 1 and page['entries'][0]['accepted_value_id'] == 'child-1'
                with pytest.raises(ValueError, match='page_limit'):
                    source.evidence.acceptance_page(group, max_bytes=1)
                with pytest.raises(ValueError, match='page_limit'):
                    source.evidence.dependencies(ref, reverse=True, max_bytes=1)


def test_partial_mark_restarts_after_a_new_group_and_preserves_every_live_member():
    with StateEvidenceStore.memory() as store:
        first = commit(store, 'before')
        assert not store.collect_objects(max_scan=1)['scan_complete']
        second = commit(store, 'after')
        for _ in range(100):
            step = store.collect_objects(max_scan=1)
            assert step['objects_deleted'] == 0
            if step['scan_complete']:
                break
        assert step['scan_complete']
        for fact, identity in ((first, 'before'), (second, 'after')):
            record, = store.evidence.acceptance_records(fact)
            assert record['accepted_value_id'] == identity
        assert store.validate_integrity()['tail'] == 2
