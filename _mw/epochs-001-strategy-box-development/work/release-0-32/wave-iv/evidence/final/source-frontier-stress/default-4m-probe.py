from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from time import perf_counter
from collections import Counter
import json,sys
sys.path.insert(0,'scripts')
from qualification_inventory import source_digest
from tests.core_target.lifecycle.test_source_change_evidence import observe, transition, NOW, SCOPE
from stratbox.core.observability.journal import MemoryJournal
from stratbox.shared.data.lifecycle import CurrentnessRequest

repository=Path.cwd()
source_before=source_digest(repository)
started=perf_counter()
report={'scope':'synthetic trusted-writer typed source/acquisition witnesses; source-frontier functional and default-budget probe',
 'source_digest_before':source_before,'currentness_limits':{'max_bytes':4*1024**2,'max_scan':10000},
 'requested_cycles':120,'cycles_completed':0,'queries':[],'admission_refusal':None,'first_budget_limit':None,
 'timings_scope':'one descriptive functional probe; no isolated-SLA or paired-regression claim'}

with MemoryJournal() as journal:
    clock=1
    previous=observe(journal,'cycle-000',b'A',clock)
    def assess(reference,cycle,role,expected):
        begin=perf_counter()
        outcome=journal.currentness(CurrentnessRequest(reference,SCOPE,journal.knowledge_cut(),NOW+timedelta(days=1)))
        row={'cycle':cycle,'role':role,'expected':expected,'status':outcome.status,'complete':outcome.complete,
             'reasons':list(outcome.reasons),'scanned':outcome.scanned,'bytes_used':outcome.bytes_used,
             'seconds':perf_counter()-begin}
        report['queries'].append(row)
        if outcome.status=='unknown' and outcome.reasons==('proof_read_budget',):
            if report['first_budget_limit'] is None: report['first_budget_limit']=row
        elif outcome.status!=expected:
            raise AssertionError(row)
        return outcome
    assess(previous[0],0,'initial','current')
    for cycle in range(1,121):
        clock+=1
        content=b'B' if cycle%2 else b'A'
        candidate=observe(journal,f'cycle-{cycle:03d}',content,clock)
        assess(previous[0],cycle,'fresh-opposite-before-event','unknown')
        event=replace(transition(journal,previous,candidate,f'change-{cycle:03d}'),
            observed_at=NOW+timedelta(seconds=clock+1))
        begin=perf_counter()
        try:
            journal.observe_change(event)
        except Exception as error:
            report['admission_refusal']={'cycle':cycle,'type':type(error).__name__,'code':getattr(error,'code',str(error)),
                                        'seconds':perf_counter()-begin}
            print('admission refusal',report['admission_refusal'],flush=True)
            break
        assess(candidate[0],cycle,'newest-after-event','current')
        assess(previous[0],cycle,'prior-opposite-after-event','stale')
        previous=candidate
        report['cycles_completed']=cycle
        if cycle%20==0:
            clock+=1
            confirmation=observe(journal,f'confirmation-{cycle:03d}',content,clock)
            assess(previous[0],cycle,'fresh-same-byte-confirmation','current')
            previous=confirmation
            print('completed',cycle,'cycles','first_budget_limit',report['first_budget_limit'] and report['first_budget_limit']['cycle'],flush=True)
    report['canonical_cut_sequence']=journal.knowledge_cut().sequence
    report['accepted_source_observations']=clock
report['elapsed_seconds']=perf_counter()-started
report['source_digest_after']=source_digest(repository)
report['source_unchanged']=source_before==report['source_digest_after']
report['status']=('source_changed' if not report['source_unchanged'] else 'admission_refused' if report['admission_refusal'] else
                  'bounded_budget_limit' if report['first_budget_limit'] else 'passed')
report['query_status_counts']=dict(Counter(row['status'] for row in report['queries']))
report['query_reason_counts']=dict(Counter(reason for row in report['queries'] for reason in row['reasons']))
report['max_query_bytes_used']=max(row['bytes_used'] for row in report['queries'])
report['max_query_scanned']=max(row['scanned'] for row in report['queries'])
path=Path('/workspace/scratch/1d0fc95812a6/source-frontier-120-review.json')
path.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({key:value for key,value in report.items() if key!='queries'},indent=2),flush=True)
print('raw_report',path,flush=True)
