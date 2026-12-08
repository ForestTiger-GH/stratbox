"""Reproducible synthetic canonical lifecycle scale and recovery probes.

Scientific seeds and change evidence execute an authored local SDK validator.
Graph nodes use the actual canonical trusted-writer protocol with verified tuple
payloads, actual pure fixture computation, exact accepted dependencies and typed
basis manifests. Structural nodes carry no scientific claims or authority.
These probes qualify canonical indexes, impact, retention and recovery, rather
than publisher science or end-to-end execution throughput. New-feature scales
are unpaired and measured once by default, without tracemalloc on large cases.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import resource
import statistics
import subprocess
import sys
import tempfile
from time import perf_counter
import traceback
import tracemalloc
from dataclasses import replace

REPOSITORY = Path(__file__).resolve().parents[1]
METHOD_ALIAS = 'lifecycle_evidence_fixture'
BUILD = 'synthetic-lifecycle-evidence/1'
SOURCE = 'fixture.lifecycle.synthetic'


def validated_fixture(inputs, settings, context):
    """Validate a controlled exact integer sum and consume its fixture references."""
    from stratbox.shared.data.assessment import Assessment
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.history import make_validation_certificate
    from stratbox.shared.data.processing.basis import BasisKey, BasisUse
    from stratbox.shared.data.qualifications import ScopeRef
    count, edition, label = inputs['references'], inputs['edition'], inputs['label']
    if type(count) is not int or not 1 <= count <= 4000 or not isinstance(edition, str):
        raise ValueError('The synthetic fixture selector is invalid.')
    total = 0
    for ordinal in range(count):
        # Each immutable descriptor is actually consumed by the computation.
        descriptor = ('synthetic-reference', ordinal, edition)
        context.use(BasisUse('reference', BasisKey('reference', f'fixture.reference.{ordinal}'),
            fingerprint(descriptor), 'actual_fixture_lookup', ScopeRef('source', SOURCE)))
        total += ordinal
    assert total == count * (count - 1) // 2
    dataset = SourceDataset(SOURCE, ({'period':'2026-01','metric':'fixture.sum',
        'subject':label,'value':total},), {'unit':'count','synthetic':True,'edition':edition},
        issue_id=label, assessment=Assessment('complete'))
    certificate = make_validation_certificate(dataset, rule_id='fixture.exact_integer_sum',
        method_identity=context.method_identity, build_identity=context.build_identity)
    return {'dataset':replace(dataset, validation_certificates=(certificate,))}


def _imports():
    sys.path.insert(0,str(REPOSITORY/'src'))
    sys.modules[METHOD_ALIAS]=sys.modules[__name__]


def _scope():
    from stratbox.shared.data.qualifications import ScopeRef
    return ScopeRef('source',SOURCE)


@contextmanager
def sdk(store, state=None):
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog
    from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract
    from stratbox.actions.model.binding import LogicalOutputPolicy
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.sdk import StrategyBox
    definition=CommandDefinition('command.fixture.lifecycle_validate',
        inputs={'references':PortContract('fixture.integer',int),
            'edition':PortContract('fixture.edition',str),'label':PortContract('fixture.label',str)},
        outputs={'dataset':PortContract('fixture.dataset',SourceDataset)},
        method=MethodRef(METHOD_ALIAS+':validated_fixture'),
        qualification_producers=frozenset({'valid_observations'}),
        logical_output=LogicalOutputPolicy(authority='validation'),
        data_stages={'dataset':'observations'},
        reuse=ReuseContract(shareable=False,completed=False))
    with StrategyBox(catalog=ActionCatalog({definition.id:definition}),domains=DomainCatalog({}),
            store=store,providers={'source_state':state},
            build_identity=BUILD,settings=ExecutionSettings(
                run_limits={'seconds':600},max_accepted_values=20000)) as box:
        yield box


def seed(box, store, *, edition='v1', count=1, label='seed'):
    with box.invoke('command.fixture.lifecycle_validate',inputs={
            'references':count,'edition':edition,'label':label}) as result:
        assert result.outcome=='succeeded',result.diagnostic_codes
        dataset=result.output('dataset')
        assert dataset.rows[0]['value']==count*(count-1)//2 and dataset.semantics['synthetic']
        ref=result.accepted_use('dataset')
        record=store.evidence.accepted_record(ref)
        assert record['producer_authority']=='validation' and record['qualification_claims']
        assert all(claim.subject.accepted_use==ref for claim in record['qualification_claims'])
        assert len([use for use in record['basis_uses'] if use.kind=='reference'])==count
        return ref,record


def observed_change(store, old_record, evidence_ref, evidence_record, *, change_id='change'):
    from stratbox.shared.data.lifecycle import ChangeObservation
    before=next(use for use in old_record['basis_uses'] if use.kind=='reference')
    after=next(use for use in evidence_record['basis_uses'] if use.subject_key==before.subject_key)
    receipt=next(item for item in evidence_record['change_receipts'] if item[0]==after.subject_key)
    value=ChangeObservation(change_id,'reference_changed',before.subject_key,before.relevant_scope,
        before.exact_identity,after.exact_identity,evidence_ref,datetime.now(timezone.utc),receipt[2])
    return store.lifecycle.observe_change(value)


def synthetic_node_body(label, parents):
    """Pure structural computation; every exact operand identity enters its body."""
    return ('synthetic-canonical-node',label,tuple((ref.accepted_value_id,ref.value_identity) for ref in parents))


def node_candidate(store, label, parents=()):
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.processing.basis import BasisKey, BasisUse, BasisManifest
    cut=store.evidence.knowledge_cut()
    body=synthetic_node_body(label,parents)
    uses=(BasisUse('method',BasisKey('method','fixture.synthetic_node_body'),
        fingerprint(('synthetic_node_body',BUILD)),'actual_fixture_computation',_scope()),
        *(BasisUse('data',BasisKey('data',ref.accepted_value_id),ref.value_identity,
            'exact_operand',_scope(),ref) for ref in parents))
    payload=store.acceptance.prepare_value(body,lease_id='fixture:'+label)
    assert payload is not None
    record=dict(accepted_value_id=label,value_identity=fingerprint(body),output_name='value',
        producer_action_id='command.fixture.synthetic_canonical_writer',producer_authority='none',
        value_payload_ref=payload,basis_manifest=BasisManifest(uses,BUILD),basis_complete=True,
        basis_cut=cut,dependency_uses=tuple(parents),qualification_claims=(),
        value_kind='builtins:tuple',synthetic_fixture=True)
    return record,body


def commit_node(store,label,parents=()):
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    record,body=node_candidate(store,label,parents)
    try:
        fact=store.acceptance.commit_acceptance(commit_id='fixture:'+label,run_id='synthetic-structure',records=(record,))
    finally:
        store.acceptance.release_prepared('fixture:'+label)
    ref=AcceptedUseRef(store.journal.stream_id,label,record['value_identity'])
    assert fact.data['accepted_count']==1
    assert store.evidence.accepted_summary(ref)['producer_authority']=='none'
    return ref


def metrics(store):
    db = store._backend._db
    names=('facts','acceptance_groups','accepted_uses','authority','edges','basis_uses',
        'change_observations','roots')
    sql={name:db.execute('SELECT count(*) FROM '+name).fetchone()[0] for name in names}
    largest=db.execute('SELECT coalesce(max(size),0) FROM facts').fetchone()[0]
    return {'sql_rows':sql,'canonical':store.usage(),'largest_fact_bytes':largest,
        'ledger_pages':db.execute('PRAGMA page_count').fetchone()[0],
        'page_size':db.execute('PRAGMA page_size').fetchone()[0]}


def memory_store(**limits):
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    return StateEvidenceStore.memory(capacity=100000,max_bytes=128*1024**2,max_objects=150000,
        max_accepted_uses=20000,max_acceptance_groups=20000,max_edges=100000,
        max_objects_bytes=512*1024**2,**limits)


def impact_pages(store, change_id, *, page_nodes, expected, max_depth=1000):
    from stratbox.shared.data.lifecycle import ImpactRequest
    request=ImpactRequest(change_id,store.evidence.knowledge_cut(),max_nodes=page_nodes,max_edges=100000,
        max_depth=max_depth,max_bytes=64*1024**2)
    found,scans,bytes_used,pages=set(),0,0,[]
    for _ in range(1000):
        started=perf_counter();page=store.evidence.impact(request)
        refs={item.accepted_use for item in page.affected}
        assert not refs & found
        found.update(refs);scans+=page.scanned;bytes_used+=page.bytes_used
        pages.append({'seconds':perf_counter()-started,'members':len(refs),'scanned':page.scanned,
            'bytes_used':page.bytes_used,'complete':page.complete,'reason':page.reason,
            'cursor_bytes':len(page.cursor or '')})
        assert found<=expected
        if page.complete:
            assert found==expected
            return {'outcome':'complete','pages':pages,'found':len(found),'expected':len(expected),
                'scanned':scans,'proof_and_result_bytes':bytes_used}
        if page.cursor is None:
            assert page.reason in {'frontier_limit','visited_limit','depth_limit','continuation_limit'}
            return {'outcome':'bounded_refusal','pages':pages,'found':len(found),'expected':len(expected),
                'scanned':scans,'proof_and_result_bytes':bytes_used,'refusal':page.reason}
        request=replace(request,cursor=page.cursor)
    raise AssertionError('The finite impact continuation did not terminate.')


def basis_case(size):
    from stratbox.shared.data.lifecycle import BasisQuery
    with memory_store() as store,sdk(store) as box:
        started=perf_counter();first,a=seed(box,store,count=size,label='fixed')
        first_seconds=perf_counter()-started;before=metrics(store)
        started=perf_counter();second,b=seed(box,store,count=size,label='fixed')
        second_seconds=perf_counter()-started;after=metrics(store)
        assert first!=second and first.value_identity==second.value_identity
        assert a['qualification_claims'][0].proof_ref==b['qualification_claims'][0].proof_ref
        assert after['sql_rows']['basis_uses']==2*(size+2)
        cursor=None;items=[];scans=read_bytes=0
        while True:
            page=store.evidence.basis_uses(BasisQuery(accepted_use=second,limit=128,scan_limit=256,
                max_bytes=8*1024**2,cursor=cursor))
            items.extend(page.records);scans+=page.scanned;read_bytes+=page.bytes_used
            if page.complete:break
            cursor=page.cursor
        assert len(items)==size+2 and len({item.ordinal for item in items})==size+2
        assert after['largest_fact_bytes']<=16384
        return {'size':size,'first_seconds':first_seconds,'second_seconds':second_seconds,
            'distinct_exact_occurrences':True,'equal_scientific_identity':True,'shared_qualification_payload':True,
            'incremental_object_bytes':after['canonical']['object_bytes']-before['canonical']['object_bytes'],
            'basis_query_scanned':scans,'basis_query_bytes':read_bytes,'metrics':after}


def graph_case(family,size):
    with memory_store() as store,sdk(store) as box:
        root,old=seed(box,store)
        refs=[root];start=perf_counter()
        if family=='fanout':
            refs.extend(commit_node(store,'n'+str(i),(root,)) for i in range(size))
        elif family=='depth':
            for i in range(size):refs.append(commit_node(store,'n'+str(i),(refs[-1],)))
        else:
            left=commit_node(store,'left',(root,));right=commit_node(store,'right',(root,))
            end=commit_node(store,'end',(left,right));refs.extend((left,right,end))
        setup_seconds=perf_counter()-start
        evidence,new=seed(box,store,edition='v2',label='change-proof')
        event=observed_change(store,old,evidence,new)
        expected=set(refs)
        full=impact_pages(store,event.change.change_id,page_nodes=10000,expected=expected)
        if len(expected)<=10000:assert full['outcome']=='complete'
        else:assert full['outcome']=='bounded_refusal'
        continuation=None
        if size<=1000 or family=='diamond':
            continuation=impact_pages(store,event.change.change_id,page_nodes=32 if size<=100 else 128,
                expected=expected)
            assert continuation['outcome']=='complete'
        return {'family':family,'size':size,'setup_seconds':setup_seconds,'full':full,
            'bounded_continuation':continuation,'metrics':metrics(store)}


def cycles_case(size):
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.shared.data.lifecycle import CurrentnessRequest
    from stratbox.core.storage.source_state import SQLiteSourceState, SourceStateRetention
    with tempfile.TemporaryDirectory(prefix='stratbox-lifecycle-cycles-') as temporary:
        path=Path(temporary)/'journal';old_ref=old_record=None;cycles=[];reopens=0
        for offset in range(0,size,20):
            with (StateEvidenceStore.open(path) as store,
                    SQLiteSourceState(Path(temporary)/'source-state.sqlite') as state,
                    sdk(store,state=state) as box):
                reopens+=1
                if 'source-state' not in store.journal.checkpoint().consumers:store.journal.register_consumer('source-state')
                for ordinal in range(offset,min(offset+20,size)):
                    ref,record=seed(box,store,edition='v'+str(ordinal),label='cycle'+str(ordinal))
                    if old_ref is not None:
                        observed_change(store,old_record,ref,record,change_id='change'+str(ordinal))
                    decision=store.evidence.currentness(CurrentnessRequest(ref,_scope(),store.evidence.knowledge_cut(),datetime.now(timezone.utc)))
                    assert decision.status=='current'
                    box.state.advance(max_pages=32)
                    if old_ref is not None:
                        commit_id=store.evidence.accepted_fact(old_ref).data['commit_id']
                        with box.session.admission_pause(timeout=30):
                            assert store.retire_accepted((old_ref,))==1
                            box.session.invalidate_accepted_uses((old_ref,))
                        box.state.advance(max_pages=32)
                    tail=store.evidence.knowledge_cut().sequence
                    report=state.maintain(stream_id=store.journal.stream_id,policy=SourceStateRetention(tail,'discard',
                        protected_accepted_ids=(ref.accepted_value_id,),
                        retire_current_accepted_ids=() if old_ref is None else (old_ref.accepted_value_id,)))
                    assert not report.has_more
                    store.journal.archive(tail);store.journal.prune(tail)
                    if old_ref is not None:assert store.retire_group(commit_id)
                    again=store.evidence.currentness(CurrentnessRequest(ref,_scope(),store.evidence.knowledge_cut(),datetime.now(timezone.utc)))
                    assert again.status=='current'
                    cycles.append({'cycle':ordinal,'current_scanned':again.scanned,'current_proof_bytes':again.bytes_used,
                        'hot_facts':store.usage()['records'],'active_uses':store.usage()['accepted_uses'],
                        'projection_hot_records':state.storage_usage()['hot_records']})
                    old_ref,old_record=ref,record
                if offset+20>=size:
                    store.validate_integrity();final=metrics(store)
        assert all(item['hot_facts']==0 and item['active_uses']==1 for item in cycles)
        assert max(item['projection_hot_records'] for item in cycles)<=cycles[0]['projection_hot_records']+4, cycles
        return {'cycles':size,'cold_reopens':reopens,'observations':cycles,'metrics':final,
            'retained_history':'Canonical change and basis proof history remains retained and grows linearly.'}


def cold_case(size):
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.shared.data.lifecycle import BasisQuery
    from stratbox.shared.data.processing.basis import BasisKey
    with tempfile.TemporaryDirectory(prefix='stratbox-lifecycle-cold-') as temporary:
        path=Path(temporary)/'journal'
        with StateEvidenceStore.open(path,max_accepted_uses=20000,max_acceptance_groups=20000,
                max_objects=150000) as store,sdk(store) as box:
            root,record=seed(box,store)
            for index in range(size):commit_node(store,'unrelated'+str(index))
            before=metrics(store)
        opened=perf_counter()
        with StateEvidenceStore.checkpoint_view(path) as store:
            open_seconds=perf_counter()-opened;latencies=[];scans=[];proof_bytes=[]
            query=BasisQuery(BasisKey('reference','fixture.reference.0'),limit=2,scan_limit=2)
            for _ in range(20):
                started=perf_counter();page=store.evidence.basis_uses(query);latencies.append(perf_counter()-started)
                assert page.complete and len(page.records)==1 and page.records[0].accepted_use==root
                scans.append(page.scanned);proof_bytes.append(page.bytes_used)
            explain=[tuple(row) for row in store._backend._db.execute('EXPLAIN QUERY PLAN SELECT * FROM basis_uses '
                'WHERE subject_kind=? AND subject_key=? ORDER BY sequence,accepted_id,ordinal LIMIT 3',
                ('reference','fixture.reference.0'))]
            assert all(scan==1 for scan in scans)
            assert any('INDEX' in row[3] for row in explain)
        return {'unrelated_records':size,'cold_open_seconds':open_seconds,'query_repetitions':20,
            'first_cold_query_seconds':latencies[0],'subsequent_warm_p50_seconds':statistics.median(latencies[1:]),
            'query_seconds':latencies,'scanned':scans,'proof_bytes':proof_bytes,
            'sqlite_query_plan':explain,'metrics':before}


def quota_recovery_case(size):
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.shared.data.state_evidence import AcceptedUseRef
    from stratbox.shared.data.lifecycle import CurrentnessRequest
    from stratbox.shared.errors import StratboxRuntimeError, StratboxValueError
    with memory_store(max_basis_uses=3) as limited,sdk(limited) as box:
        root,record=seed(box,limited);before=metrics(limited)
        try:commit_node(limited,'refused',(root,))
        except StratboxRuntimeError as error:assert error.code=='evidence.capacity_exhausted';quota=error.code
        else:raise AssertionError('A canonical basis quota was bypassed.')
        after=metrics(limited)
        for name in ('accepted_uses','basis_uses','edges','facts'):
            assert before['sql_rows'][name]==after['sql_rows'][name]
    with tempfile.TemporaryDirectory(prefix='stratbox-lifecycle-recovery-') as temporary:
        path=Path(temporary)/'live';saved=Path(temporary)/'saved'
        with StateEvidenceStore.open(path) as live,sdk(live) as box:
            root,old=seed(box,live);refs=[root]
            for index in range(10):refs.append(commit_node(live,'chain'+str(index),(refs[-1],)))
            evidence,new=seed(box,live,edition='v2',label='change-proof')
            event=observed_change(live,old,evidence,new)
            record,body=node_candidate(live,'lost-ack',(refs[-1],))
            expected=dict(commit_id='fixture:lost-ack',run_id='synthetic-structure',records=(record,))
            def publish_without_ack():
                live.acceptance.commit_acceptance(**expected)
                raise OSError('synthetic acknowledgement lost after canonical commitment')
            try:publish_without_ack()
            except OSError as error:
                assert str(error)=='synthetic acknowledgement lost after canonical commitment'
            else:raise AssertionError('The lost acknowledgement fault was not injected.')
            lost_ack=True
            resolved=live.acceptance.resolve_commit(expected['commit_id'],records=expected['records'],run_id=expected['run_id'])
            assert resolved is not None and live.acceptance.commit_acceptance(**expected)==resolved
            live.acceptance.release_prepared('fixture:lost-ack')
            lost=AcceptedUseRef(live.journal.stream_id,'lost-ack',record['value_identity'])
            assert live.evidence.value(lost)==body
            refs.append(lost)
            try:live.export_checkpoint(Path(temporary)/'refused',max_bytes=1)
            except StratboxValueError as error:assert error.code=='journal.checkpoint_size_limit'
            else:raise AssertionError('Recovery byte quota was bypassed.')
            assert not (Path(temporary)/'refused').exists()
            checkpoint=live.export_checkpoint(saved);saved_tail=live.evidence.knowledge_cut().sequence
            extra=commit_node(live,'suffix',(lost,));refs.append(extra)
            with StateEvidenceStore.open(saved) as recovered:
                assert recovered.import_suffix(live,after=saved_tail)==live.evidence.knowledge_cut().sequence
                assert recovered.evidence.value(lost)==body
                state=recovered.evidence.currentness(CurrentnessRequest(root,_scope(),recovered.evidence.knowledge_cut(),datetime.now(timezone.utc)))
                assert state.status=='stale'
                impact=impact_pages(recovered,event.change.change_id,page_nodes=4,expected=set(refs))
                assert impact['outcome']=='complete'
                integrity=recovered.validate_integrity();result=metrics(recovered)
            return {'basis_quota_refusal':quota,'quota_atomicity':True,'lost_ack_resolved':lost_ack,
                'same_commit_not_duplicated':True,'checkpoint_tail':checkpoint['checkpoint'].tail,
                'suffix_tail':live.evidence.knowledge_cut().sequence,'restored_integrity':integrity,
                'recovered_impact':impact,'metrics':result}


MATRIX=(*(('basis',size) for size in (1,50,1000,4000)),
    *(('fanout',size) for size in (100,1000,10000)),
    *(('depth',size) for size in (10,100,1000)),('diamond',4),('cycles',120),
    ('cold',1000),('cold',10000),('quota-recovery',1))


def worker(family,size,trace_memory):
    _imports()
    from stratbox import __version__
    from stratbox.shared.build import implementation_identity
    from qualification_inventory import source_digest
    source_before=source_digest(REPOSITORY)
    script_before=sha256(Path(__file__).read_bytes()).hexdigest()
    identity_before=implementation_identity()
    if trace_memory:tracemalloc.start()
    started=perf_counter();rss_before=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if family=='basis':result=basis_case(size)
    elif family in {'fanout','depth','diamond'}:result=graph_case(family,size)
    elif family=='cycles':result=cycles_case(size)
    elif family=='cold':result=cold_case(size)
    else:result=quota_recovery_case(size)
    seconds=perf_counter()-started
    allocation=tracemalloc.get_traced_memory()[1] if trace_memory else None
    if trace_memory:tracemalloc.stop()
    assert source_digest(REPOSITORY)==source_before, 'The executable source changed during measurement.'
    assert sha256(Path(__file__).read_bytes()).hexdigest()==script_before, 'The benchmark changed during measurement.'
    return {'schema':'stratbox.lifecycle-evidence-benchmark/1','status':'passed','family':family,'size':size,
        'version':__version__,'python':platform.python_version(),'source_digest':source_before,
        'implementation_identity':identity_before,
        'script_sha256':script_before,
        'measurement':{'seconds':seconds,'rss_before_kib':rss_before,
            'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'tracemalloc_peak_bytes':allocation,'tracemalloc_enabled':trace_memory,
            'measured_iterations':1,'warmups':0,'comparison':'unpaired_new_feature_structural_probe'},
        'scope':'Synthetic SDK-qualified seed and change; claimless trusted-writer canonical graph nodes. No publisher science or external effect.',
        'source_state_projection':'persistent_and_maintained' if family=='cycles' else 'explicitly_disabled_canonical_owner_probe',
        'result':result}


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as stream:
        json.dump(value,stream,indent=2,sort_keys=True,default=str);stream.write('\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',choices=tuple(sorted({family for family,_ in MATRIX})))
    parser.add_argument('--size',type=int,default=1)
    parser.add_argument('--matrix',action='store_true')
    parser.add_argument('--trace-memory',action='store_true',help='Opt-in Python allocation tracing; off for the large matrix.')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.matrix:
        if args.case:parser.error('Select --matrix or --case.')
        directory=args.output.parent/(args.output.stem+'-samples');samples=[]
        for family,size in MATRIX:
            path=directory/(family+'-'+str(size)+'.json')
            command=[sys.executable,str(Path(__file__).resolve()),'--case',family,'--size',str(size),'--output',str(path)]
            if args.trace_memory:command.append('--trace-memory')
            completed=subprocess.run(command,cwd=REPOSITORY,text=True,capture_output=True)
            if not path.exists():
                write(path,{'status':'worker_failed','returncode':completed.returncode,'stderr':completed.stderr[-16000:]})
            value=json.loads(path.read_text());samples.append({'family':family,'size':size,'path':str(path),
                'status':value['status'],'measurement':value.get('measurement')})
            print(json.dumps(samples[-1]),flush=True)
        write(args.output,{'schema':'stratbox.lifecycle-evidence-matrix/1',
            'status':'passed' if all(row['status']=='passed' for row in samples) else 'failed',
            'iterations_per_case':1,'warmups':0,'samples':samples,
            'scope':'Unpaired synthetic canonical lifecycle structural evidence; bounded refusals remain explicit.'})
        return 0 if all(row['status']=='passed' for row in samples) else 1
    if not args.case or not 1<=args.size<=10000:parser.error('A --case and size within1..10000 are required.')
    try:value=worker(args.case,args.size,args.trace_memory)
    except BaseException as error:
        value={'schema':'stratbox.lifecycle-evidence-benchmark/1','status':'failed','family':args.case,
            'size':args.size,'error_type':type(error).__name__,'error':str(error),'traceback':traceback.format_exc()}
    write(args.output,value)
    print(json.dumps({key:value.get(key) for key in ('status','family','size','measurement','error')}),flush=True)
    return 0 if value['status']=='passed' else 1


if __name__=='__main__':raise SystemExit(main())
