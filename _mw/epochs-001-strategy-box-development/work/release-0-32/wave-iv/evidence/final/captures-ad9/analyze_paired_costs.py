"""Report scoped paired costs and preserve open release-owner decisions."""
from __future__ import annotations
from hashlib import sha256
import json
from pathlib import Path
import statistics

WORK=Path(__file__).resolve().parent


def main():
    source=WORK/'evidence/final/state-paired-final.json'
    native=json.loads(source.read_text())
    metadata=json.loads((WORK/'evidence/final/paired-metadata-review.json').read_text())
    expected_delta=[
        {'path':'/value/fields/assessment/fields/status','baseline':'complete','target':'unknown'},
        {'path':'/value/fields/assessment/schema','baseline':1,'target':2},
    ]
    assert metadata['exact_canonical_differences']==expected_delta and metadata['native_identity_reproduced']
    rows=[];flags=[]
    for name in sorted({item['fixture']['name']for item in native['samples']}):
        variants={variant:[item for item in native['samples']if item['fixture']['name']==name
            and item['variant']==variant and item['sample_role']=='measured']for variant in('target','baseline')}
        assert all(len(items)==5 and all(item['outcome']=='passed'for item in items)for items in variants.values())
        all_items=variants['target']+variants['baseline']
        assert len({item['scientific_input']['sha256']for item in all_items})==1
        assert len({item['source_use_sequence_identity']for item in all_items})==1
        assert all(item['configuration']['execution']==all_items[0]['configuration']['execution']
            and item['configuration']['journal']==all_items[0]['configuration']['journal']
            and item['configuration']['source_state']==all_items[0]['configuration']['source_state']
            for item in all_items)
        row={'case':name,'measured_samples_per_variant':5,'warmups_per_variant':1,
            'numeric_rows_and_source_use_identity_equal':True,
            'full_value_identity_equal':False,'known_metadata_delta':expected_delta,
            'metrics':{}}
        paths={'core_pipeline_wall_ms':('core_pipeline_wall_ms',),
            'elapsed_wall_ms':('elapsed_wall_ms',),'peak_rss_bytes':('peak_rss_bytes',),
            'peak_python_allocated_bytes':('python_allocation','peak_bytes'),
            'tracemalloc_metadata_bytes':('python_allocation','tracer_memory_bytes')}
        def value(item,path):
            for part in path:item=item[part]
            return item
        for key,path in paths.items():
            target=[value(item,path)for item in variants['target']]
            baseline=[value(item,path)for item in variants['baseline']]
            median_target=statistics.median(target);median_base=statistics.median(baseline)
            metric={'target_median':median_target,'baseline_median':median_base,
                'target_range':[min(target),max(target)],'baseline_range':[min(baseline),max(baseline)],
                'target_to_baseline_ratio':median_target/median_base,
                'increase_percent':(median_target/median_base-1)*100}
            row['metrics'][key]=metric
            if metric['target_to_baseline_ratio']>1.15:
                flags.append({'case':name,'metric':key,**metric,'status':'open_release_owner_decision',
                    'observed_absolute_median_increase':median_target-median_base,
                    'metric_scope':'tracer instrumentation' if key=='tracemalloc_metadata_bytes' else 'observed complete workload or process resource metric',
                    'cost_scope':'Final880 emit/retain/index pipeline with stronger default uncertainty and lifecycle evidence; this report does not attribute the increment to an unmeasured individual function.',
                    'mitigation':'Keep the explicit bounded profile and exact proof/index obligations. Any optimization or scoped acceptance requires a separate recorded decision; scientific guarantees and quotas are unchanged.'})
        rows.append(row)
    report={'schema':'stratbox.wave-iv-performance-cost-review/1','status':'open_release_owner_decision',
        'measured_source_sha256':native['source_sha256'],
        'measured_source_commit':'880873cd0da1b7d8f0c6161dc035432a84e36f2d',
        'native_full_identity_comparator':native['comparisons'],'native_reports_unchanged':True,
        'scoped_comparison_basis':'Exact numeric-row and source-use identities, identical explicit workload/resource settings, with the two reviewed stronger-assessment metadata differences retained.',
        'capture_interruption':native['capture_resumption']['limitations'],
        'rows':rows,'flags':flags,'release_owner_decisions':[],
        'source_report':{'path':str(source.relative_to(WORK)),'sha256':sha256(source.read_bytes()).hexdigest()},
        'metadata_review':{'path':'evidence/final/paired-metadata-review.json','sha256':sha256((WORK/'evidence/final/paired-metadata-review.json').read_bytes()).hexdigest()},
        'analysis_script_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
        'limits':['This is a scoped empirical comparison; native full-body comparability remains false.',
            'The final two baseline measurements followed an execution-environment interruption. This is not an uninterrupted-session or final operational SLA claim.',
            'Any later result-supersession source batch requires a reviewed affected-path disposition; these measurements keep their actual880/ad9 source.',
            'Every over15percent flag and methodological scope decision stays open until explicitly resolved; no owner exception is inferred.']}
    (WORK/'evidence/final/performance-review.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':report['status'],'flag_count':len(flags),'flags':[{'case':f['case'],'metric':f['metric'],'increase_percent':f['increase_percent']}for f in flags]}))


if __name__=='__main__':main()
