"""Wave III exact commitments, verified proof closure and finite canonical reads."""
from dataclasses import replace
import sqlite3
import pytest

from stratbox.core.observability.journal import MemoryJournal, SQLiteJournal
from stratbox.core.observability.journal.stream import _record_bytes
from stratbox.shared.data.state_evidence import AcceptedUseRef, AuthorityQuery
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.data.codecs.identity import fingerprint


def member(name='one', **fields):
    return dict(accepted_value_id=name,value_identity='same-content',output_name='value',
        producer_action_id='source.validate',producer_authority='validation',**fields)


def commit(journal, name='one', **fields):
    return journal.commit_acceptance(commit_id=name,run_id='run',scope_id='scope',
        command_id=name,records=(member(name,**fields),))


@pytest.mark.parametrize('durable',[False,True])
def test_large_proof_remains_one_record_and_small_event(tmp_path,durable):
    with (SQLiteJournal(tmp_path/'ledger') if durable else MemoryJournal()) as journal:
        uses=tuple(SourceUse(SourceCoordinate('source.'+str(i)),'input','observed') for i in range(4000))
        fact=commit(journal,source_uses=uses)
        assert len(_record_bytes(fact)) < 4096
        records=tuple(journal.acceptance_records(fact))
        assert len(records)==1 and records[0]['source_uses']==uses
        assert records[0]['accepted_use_ref']==AcceptedUseRef(journal.stream_id,'one','same-content')
        assert journal.usage()['accepted_uses']==1
        assert journal.validate_integrity()['verified_objects']==journal.usage()['objects']
        assert records[0]['record_ref'].size < 4096


def test_equal_large_proof_sets_share_storage_across_distinct_occurrences():
    journal=MemoryJournal()
    uses=tuple(SourceUse(SourceCoordinate('source.'+str(i)),'input','observed') for i in range(4000))
    first=commit(journal,'first',source_uses=uses,trusted_source_uses=uses)
    before=journal.usage()['object_bytes']
    second=commit(journal,'second',source_uses=uses,trusted_source_uses=uses)
    assert before > 1024**2
    assert journal.usage()['object_bytes']-before < 16384
    first_record=tuple(journal.acceptance_records(first))[0]
    second_record=tuple(journal.acceptance_records(second))[0]
    assert first_record['accepted_use_ref'] != second_record['accepted_use_ref']
    assert second_record['source_uses']==second_record['trusted_source_uses']==uses
    compact=journal.read_object(second_record['record_ref'])
    assert compact['proof_refs']['source_uses']==compact['proof_refs']['trusted_source_uses']
    with pytest.raises(ValueError,match='object_limit'):
        journal.accepted_record(second_record['accepted_use_ref'],max_bytes=second_record['record_ref'].size)


def test_every_output_is_committed_or_absent_and_idempotence_checks_exact_content(monkeypatch):
    journal=MemoryJournal()
    original=journal._insert_fact
    def interrupt(*args):
        raise OSError('before atomic commit')
    monkeypatch.setattr(journal,'_insert_fact',interrupt)
    records=(member('a'),member('b'))
    with pytest.raises(OSError):
        journal.commit_acceptance(commit_id='group',run_id='run',records=records)
    assert journal.usage()['accepted_uses']==0 and journal.checkpoint().tail==0
    assert journal.resolve_commit('group') is None
    assert journal.collect_objects()['objects_deleted']==5
    monkeypatch.setattr(journal,'_insert_fact',original)
    fact=journal.commit_acceptance(commit_id='group',run_id='run',records=records)
    assert journal.commit_acceptance(commit_id='group',run_id='run',records=records)==fact
    assert journal.resolve_commit('group',records=records,run_id='run')==fact
    with pytest.raises(ValueError,match='commit_conflict'):
        journal.commit_acceptance(commit_id='group',run_id='other',records=records)
    assert journal.usage()['accepted_uses']==2 and journal.checkpoint().tail==1


def test_equal_content_does_not_transfer_authority_between_accepted_occurrences():
    journal=MemoryJournal()
    use=SourceUse(SourceCoordinate('source.a'),'input','verified')
    first=commit(journal,'trusted',source_uses=(use,),trusted_source_uses=(use,))
    second=commit(journal,'untrusted',source_uses=(use,))
    ref=tuple(journal.acceptance_records(first))[0]['accepted_use_ref']
    other=tuple(journal.acceptance_records(second))[0]['accepted_use_ref']
    assert journal.authority(AuthorityQuery('source_use',fingerprint(use),ref,use.coordinate)).authorized
    assert not journal.authority(AuthorityQuery('source_use',fingerprint(use),other)).authorized
    assert not journal.authority(AuthorityQuery('source_use',fingerprint(use))).authorized
    assert not journal.authority(AuthorityQuery('source_use',fingerprint(use),ref,SourceCoordinate('source.b'))).authorized
    assert not journal.authority(AuthorityQuery('source_use',fingerprint(use),ref,producer_action_id='another')).authorized


def test_forwarding_cannot_rebind_the_exact_occurrence_or_its_content():
    journal=MemoryJournal()
    original=tuple(journal.acceptance_records(commit(journal)))[0]['accepted_use_ref']
    for overrides in ({'accepted_value_id':'forged'}, {'value_identity':'different'}):
        incoming={**member(), 'forwarded':True, 'accepted_use_ref':original, **overrides}
        with pytest.raises(ValueError,match='accepted_use_invalid'):
            journal.commit_acceptance(commit_id='forged',run_id='run',records=(incoming,))
    assert journal.checkpoint().tail==1 and journal.usage()['accepted_uses']==1


def test_fact_resolvers_reject_forged_envelopes_and_corrupted_objects(tmp_path):
    with SQLiteJournal(tmp_path/'ledger') as journal:
        fact=commit(journal)
        with pytest.raises(ValueError,match='fact_conflict'):
            tuple(journal.acceptance_records(replace(fact,command_id='forged')))
        ref=fact.data['manifest_ref']
        path=journal.directory/'objects'/ref.digest
        path.write_bytes(b'x'*ref.size)
        with pytest.raises(ValueError,match='object_corrupt'):
            tuple(journal.acceptance_records(fact))
        with pytest.raises(ValueError,match='object_corrupt'):
            journal.validate_integrity()


def test_direct_and_reverse_edges_remain_indexed_and_cursor_bound():
    journal=MemoryJournal()
    parent=tuple(journal.acceptance_records(commit(journal,'parent')))[0]['accepted_use_ref']
    children=[]
    for i in range(5):
        children.append(tuple(journal.acceptance_records(commit(journal,'child'+str(i),dependency_uses=(parent,))))[0]['accepted_use_ref'])
    page=journal.dependencies(parent,reverse=True,limit=2)
    assert len(page.edges)==2 and page.cursor
    next_page=journal.dependencies(parent,reverse=True,limit=2,cursor=page.cursor)
    assert len(next_page.edges)==2 and not set(page.edges)&set(next_page.edges)
    with pytest.raises(ValueError,match='cursor_invalid'):
        journal.dependencies(children[0],reverse=True,cursor=page.cursor)
    assert journal.dependencies(children[0]).edges[0].dependency==parent
    with pytest.raises(ValueError,match='retention_protected'):
        journal.retire_accepted((parent,))


def test_read_lease_protects_objects_through_explicit_retirement():
    journal=MemoryJournal()
    fact=commit(journal)
    ref=tuple(journal.acceptance_records(fact))[0]['accepted_use_ref']
    journal.register_consumer('projection')
    journal.acknowledge('projection',journal.read_page())
    journal.prune(fact.sequence)
    with journal.pin((fact.data['manifest_ref'],)):
        with pytest.raises(ValueError,match='retention_protected'):
            journal.retire_accepted((ref,))
        assert journal.collect_objects()['objects_deleted']==0
    journal.retire_accepted((ref,))
    journal.retire_group('one')
    assert journal.collect_objects()['objects_deleted']==4
    assert journal.authority(AuthorityQuery('validation_certificate','certificate',ref)).status=='retired'


def test_canonical_quota_rejects_atomic_group_without_partial_authority():
    journal=MemoryJournal(max_accepted_uses=1)
    with pytest.raises(RuntimeError,match='capacity_exhausted'):
        journal.commit_acceptance(commit_id='two',run_id='r',records=(member('a'),member('b')))
    assert journal.checkpoint().tail==0 and journal.usage()['accepted_uses']==0


def test_page_byte_budget_is_real_and_preserves_contiguous_cursor():
    journal=MemoryJournal()
    for index in range(10):
        journal.append(kind='event',run_id='run',data={'index':index})
    first=journal.read()[0]
    page=journal.read_page(limit=10,max_bytes=2*len(_record_bytes(first)))
    assert len(page.facts)==2 and page.scanned_through==2 and page.has_more
    with pytest.raises(ValueError,match='page_limit'):
        journal.read_page(max_bytes=1)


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
    with SQLiteJournal(tmp_path/'journal') as journal:
        with StrategyBox(snapshot=snapshot,journal=journal) as box:
            result=box.invoke(command.id,inputs={'value':dataset})
            assert result.outcome=='succeeded',result.diagnostics
            ref=result.accepted_use('value')
            result.close()
            assert box.evidence.value(ref,max_bytes=4*1024**2).identity==dataset.identity
            assert journal.accepted_record(ref)['payload_durability']=='durable'
        assert not journal._prepared
    with SQLiteJournal(tmp_path/'journal') as journal:
        restored=journal.value(ref,max_bytes=4*1024**2)
        assert fingerprint(restored)==fingerprint(dataset)
        with pytest.raises(ValueError,match='object_limit'):
            journal.value(ref,max_bytes=100)
        journal.validate_integrity()


def test_transport_credentials_cannot_be_nested_inside_persisted_value_payloads():
    from stratbox.shared.data.materials.acquisition import RequestSpec
    journal=MemoryJournal()
    request=RequestSpec('https://example.invalid/?private=value',headers={'Authorization':'private-value'})
    assert journal.prepare_value({'nested':(request,)},lease_id='private') is None
    assert journal.usage()['objects']==0 and not journal._prepared


def test_preparation_lease_deduplicates_equal_payload_roots():
    journal=MemoryJournal()
    first=journal.prepare_value(123,lease_id='worker')
    for _ in range(1001):
        assert journal.prepare_value(123,lease_id='worker')==first
    assert len(journal._prepared['worker'])==1
    assert journal.collect_objects()['objects_deleted']==0
    assert journal.release_prepared('worker')
    assert journal.collect_objects()['objects_deleted']==1


def test_unbounded_group_iterables_are_refused_after_a_finite_prefix():
    from itertools import repeat
    journal=MemoryJournal()
    with pytest.raises(ValueError,match='query_invalid'):
        journal.commit_acceptance(commit_id='endless',run_id='run',records=repeat(member()))
    assert journal.checkpoint().tail==0 and journal.usage()['objects']==0


def test_gc_obeys_mark_scan_budget_and_rejects_changed_orphan_bytes(tmp_path):
    with SQLiteJournal(tmp_path/'journal') as journal:
        commit(journal)
        orphan=journal.objects.put('value.payload',{'orphan':True})
        first=journal.collect_objects(limit=1,max_scan=1)
        assert first['objects_scanned']==1 and not first['scan_complete'] and first['objects_deleted']==0
        path=journal.directory/'objects'/orphan.digest
        path.write_bytes(b'x'*orphan.size)
        with pytest.raises(ValueError,match='object_corrupt'):
            for _ in range(10):
                journal.collect_objects(limit=1,max_scan=1)
        assert path.exists()


def test_reserved_commitments_cannot_be_forged_through_generic_append():
    journal=MemoryJournal()
    for kind in ('acceptance.committed','output.reported','accepted.retired'):
        with pytest.raises(ValueError,match='reserved_event'):
            journal.append(kind=kind,run_id='forged',data={})
    assert journal.checkpoint().tail==0


def test_semantic_authority_index_tampering_is_detected_beyond_sqlite_integrity():
    journal=MemoryJournal()
    use=SourceUse(SourceCoordinate('source.a'),'input','verified')
    fact=commit(journal,source_uses=(use,))
    ref=tuple(journal.acceptance_records(fact))[0]['accepted_use_ref']
    journal._db.execute('INSERT INTO authority VALUES(?,?,?,?,?,?)',('one','source_use',fingerprint(use),fingerprint(use.coordinate),ref.value_identity,0))
    with pytest.raises(ValueError,match='ledger_corrupt'):
        journal.authority(AuthorityQuery('source_use',fingerprint(use),ref))
    with pytest.raises(ValueError,match='ledger_corrupt'):
        journal.validate_integrity()


@pytest.mark.parametrize('phase',['before_commit','after_commit'])
def test_process_exit_preserves_atomic_acceptance_and_reclaimable_staging(tmp_path,phase):
    import subprocess,sys
    program='''
import os,sys
from stratbox.core.observability.journal import SQLiteJournal
j=SQLiteJournal(sys.argv[1])
if sys.argv[2]=='before_commit':
    def exit_before(*args):os._exit(71)
    j._insert_fact=exit_before
j.commit_acceptance(commit_id='group',run_id='run',records=(
    {'accepted_value_id':'a','value_identity':'v','producer_action_id':'p'},
    {'accepted_value_id':'b','value_identity':'v','producer_action_id':'p'}))
os._exit(72)
'''
    result=subprocess.run([sys.executable,'-c',program,str(tmp_path/'journal'),phase],timeout=30)
    assert result.returncode==(71 if phase=='before_commit' else 72)
    with SQLiteJournal(tmp_path/'journal') as journal:
        assert journal.checkpoint().tail==(0 if phase=='before_commit' else 1)
        assert journal.usage()['accepted_uses']==(0 if phase=='before_commit' else 2)
        if phase=='before_commit':
            assert journal.collect_objects()['objects_deleted']==5
        else:
            assert len(tuple(journal.acceptance_records(journal.read()[0])))==2
            assert journal.collect_objects()['objects_deleted']==0
        journal.validate_integrity()
