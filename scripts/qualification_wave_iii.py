"""Finite offline State & Evidence qualification, including an actual 10,000 Map.

Measures the 15,000-observation / 50 and 4,000-source cases with a 4 KiB derived
row cap. The journal defaults to 16 KiB; --journal-record-bytes 1048576 repeats
the original 1 MiB stress envelope. No remote workflow or live source runs.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
import platform
import sys
import tempfile
from time import perf_counter


def echo(inputs, settings, context):
    return {'value': inputs['value']}


def qualify(repository, *, map_items=10000, journal_record_bytes=16384):
    sys.path.insert(0,str(repository/'src'))
    sys.modules['wave_iii_fixture']=sys.modules[__name__]
    from stratbox.actions.catalog import ActionCatalog, DomainCatalog, catalog_snapshot
    from stratbox.actions.model import CommandDefinition, MethodRef, PortContract, ReuseContract, OperationDefinition, GraphBody, OutputRef, MapCall
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.core.runtime.source_projection import advance_source_state
    from stratbox.core.storage.evidence.fact_stream import _record_bytes
    from stratbox.core.storage.evidence.store import StateEvidenceStore
    from stratbox.core.storage.source_state import SQLiteSourceState
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.source_context import SourceCoordinate,SourceUse
    from stratbox.shared.data.processing import SourceStateKey
    from stratbox.shared.identity import ByteIdentity
    from stratbox.shared.build import implementation_identity
    from stratbox.sdk import StrategyBox
    from stratbox import __version__
    number=PortContract('integer',int)
    forward=CommandDefinition('command.fixture.evidence',inputs={'value':PortContract('dataset',SourceDataset)},
        outputs={'value':PortContract('dataset',SourceDataset)},method=MethodRef('wave_iii_fixture:echo'),
        action_stage='calculate',data_stages={'value':'observations'},reuse=ReuseContract(shareable=False,completed=False))
    simple=CommandDefinition('command.fixture.echo',inputs={'value':number},outputs={'value':number},
        method=MethodRef('wave_iii_fixture:echo'),reuse=ReuseContract(shareable=False,completed=False))
    mapped=OperationDefinition('operation.fixture.map',outputs={'items':PortContract('items',tuple)},
        body=GraphBody((MapCall('map',simple.id,tuple(range(map_items)),item_input='value',output_port='value',
            window=4,max_items=max(1,map_items)),),{'items':OutputRef('map','items')}))
    snapshot=catalog_snapshot(actions=ActionCatalog({item.id:item for item in (forward,simple,mapped)}),domains=DomainCatalog({}))
    report={'schema':'stratbox.wave-iii-qualification/1','version':__version__,'python':platform.python_version(),
        'implementation_identity':implementation_identity(),
        'journal_record_limit':journal_record_bytes,'source_row_limit':4096,'cases':{}}
    rows=tuple({'subject':str(index),'value':index} for index in range(15000))
    for count in (50,4000):
        print(json.dumps({'case':'sources_'+str(count),'phase':'starting'}),flush=True)
        uses=tuple(SourceUse(SourceCoordinate('fixture.source.'+str(index),material_identity=ByteIdentity.of(str(index).encode())),
            'interpreted_source','domain_validated') for index in range(count))
        dataset=SourceDataset('fixture.large',rows,source_uses=uses)
        with tempfile.TemporaryDirectory(prefix='stratbox-wave-iii-') as directory:
            root=Path(directory)
            with StateEvidenceStore.open(root/'journal',max_record_bytes=journal_record_bytes) as store, SQLiteSourceState(root/'state.sqlite',max_record_bytes=4096) as state:
                journal = store.journal
                started=perf_counter()
                with StrategyBox(snapshot=snapshot,store=store,providers={'source_state':state},build_identity='wave-iii-qualification') as box:
                    with box.invoke(forward.id,inputs={'value':dataset}) as result:
                        assert result.outcome=='succeeded',result.diagnostics
                        assert result.outputs['value'].identity==dataset.identity
                        ref=result.accepted_use('value')
                execution=perf_counter()-started
                started=perf_counter()
                checkpoint=advance_source_state(state, journal, store.evidence,
                    store.capacity.reconcile_projection_capacity, max_pages=20, page_limit=128)
                projection=perf_counter()-started
                facts=journal.read(limit=1000)
                largest=max(len(_record_bytes(fact)) for fact in facts)
                accepted=[fact for fact in facts if fact.kind=='acceptance.committed']
                assert len(accepted)==1 and largest<=4096
                page=state.read((SourceStateKey('fixture.source.0'),),stream_id=journal.stream_id,limit=10)
                assert len(page.results)==1 and page.results[0].source_link_count==count
                assert len(page.matching_links)==1 and page.results[0].accepted_use_ref==ref
                assert store.evidence.accepted_record(ref)['source_uses']==uses
                sizes=state.storage_usage()
                store.validate_integrity();state.validate_integrity()
                case={'observations':len(rows),'source_uses':count,'logical_results':len(page.results),
                    'source_link_count':page.results[0].source_link_count,'source_row_limit':state.max_record_bytes,
                    'journal_record_limit':journal_record_bytes,
                    'largest_journal_record_bytes':largest,'acceptance_record_bytes':len(_record_bytes(accepted[0])),
                    'execution_seconds':execution,'projection_seconds':projection,'projection':sizes,
                    'canonical':store.usage(),'applied_through':checkpoint.applied_through}
                report['cases']['sources_'+str(count)]=case
                print(json.dumps({'case':'sources_'+str(count),'status':'passed','event_bytes':case['acceptance_record_bytes']}),flush=True)
    if map_items:
        print(json.dumps({'case':'map_'+str(map_items),'phase':'starting'}),flush=True)
        store=StateEvidenceStore.memory(capacity=150000,max_record_bytes=journal_record_bytes,
            max_bytes=256*1024**2,max_objects_bytes=512*1024**2,
            max_objects=200000,max_accepted_uses=30000)
        settings=ExecutionSettings(max_accepted_values=25000,event_capacity=150000,max_plan_nodes=40000,
            max_plan_bytes=256*1024**2,max_admitted_plan_bytes=512*1024**2)
        started=perf_counter()
        journal = store.journal
        with store, StrategyBox(snapshot=snapshot,store=store,settings=settings,build_identity='wave-iii-map') as box:
            with box.invoke(mapped.id) as result:
                assert result.outcome=='succeeded',result.diagnostics
                assert result.outputs['items']==tuple(range(map_items))
                counts=Counter();largest=0;aggregate=[];after=0
                while True:
                    page=journal.read_page(after=after,limit=1000)
                    for fact in page.facts:
                        counts[fact.kind]+=1
                        largest=max(largest,len(_record_bytes(fact)))
                        if fact.kind in {'map.completed','collection.completed'}:
                            aggregate.append({'kind':fact.kind,'bytes':len(_record_bytes(fact)),
                                'members':len(store.evidence.resolve_fact(fact).data.get('statuses',{}))})
                    after=page.scanned_through
                    if not page.has_more:break
                assert largest<=4096,(largest,counts)
                report['cases']['map_'+str(map_items)]={'items':map_items,'outcome':result.outcome,
                    'seconds':perf_counter()-started,'journal_records':sum(counts.values()),
                    'largest_journal_record_bytes':largest,'event_kinds':dict(counts),'aggregate':aggregate,
                    'canonical':store.usage()}
        print(json.dumps({'case':'map_'+str(map_items),'status':'passed','seconds':perf_counter()-started}),flush=True)
    report['status']='passed'
    report['limitations']=['Offline finite Linux qualification; no live source or notebook claims.',
        'Process crash tests qualify interruption, not storage hardware power-loss behavior.',
        'Single cooperating writer on a local filesystem; separate memory and durable guarantees.']
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--map-items',type=int,default=10000)
    parser.add_argument('--journal-record-bytes',type=int,default=16384,
        help='Declared hard fact cap; use 1048576 for the original stress envelope.')
    args=parser.parse_args()
    if not 0<=args.map_items<=10000:parser.error('map-items must be within 0..10000')
    if not 4096<=args.journal_record_bytes<=1048576:
        parser.error('journal-record-bytes must be within 4096..1048576')
    report=qualify(Path(__file__).resolve().parents[1],map_items=args.map_items,
        journal_record_bytes=args.journal_record_bytes)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
