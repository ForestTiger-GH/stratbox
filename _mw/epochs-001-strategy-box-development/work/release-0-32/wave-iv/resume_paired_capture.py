"""Resume only absent paired workers after the controller was interrupted."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[5]
WORK=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT/'scripts'),str(WORK)]
from benchmark_state_evidence import _summary,_tree_identity
from verify_inputs import verify_frozen_inputs


def main():
    frozen=verify_frozen_inputs()
    raw=WORK/'evidence/final/state-paired-final-samples'
    matrix=json.loads((raw/'matrix.json').read_text())
    original={p.name:sha256(p.read_bytes()).hexdigest() for p in raw.glob('*.json') if p.name!='matrix.json'}
    assert len(original)==34
    script=ROOT/'scripts/benchmark_state_evidence.py'
    script_sha=sha256(script.read_bytes()).hexdigest()
    assert script_sha==frozen['files']['scripts/benchmark_state_evidence.py']
    baseline=Path(matrix['variants']['baseline']['repository'])
    assert _tree_identity(ROOT)==matrix['variants']['target']['executable_tree_sha256']
    assert _tree_identity(baseline)==matrix['variants']['baseline']['executable_tree_sha256']
    fixture=next(row for row in matrix['fixtures'] if row['name']=='W03-sources-50')
    for index in (4,5):
        output=raw/f'W03-sources-50-baseline-measured-{index:02d}.json'
        assert not output.exists()
        command=[sys.executable,str(script),'--worker','--repository',str(baseline),'--variant','baseline',
            '--fixture',json.dumps(fixture),'--output',str(output),'--sample-role','measured','--sample-index',str(index)]
        print(json.dumps({'case':fixture['name'],'variant':'baseline','index':index,'phase':'resuming_missing_worker'}),flush=True)
        with output.with_suffix('.resume.log').open('x') as stream:
            completed=subprocess.run(command,cwd=baseline,env=dict(os.environ,PYTHONPATH=str(baseline/'src')),
                stdout=stream,stderr=subprocess.STDOUT)
        assert completed.returncode==0 and output.exists()
        item=json.loads(output.read_text());assert item['outcome']=='passed'
        print(json.dumps({'index':index,'outcome':item['outcome'],'elapsed_wall_ms':item['elapsed_wall_ms']}),flush=True)
    assert all(sha256((raw/name).read_bytes()).hexdigest()==digest for name,digest in original.items())
    samples=[]
    for fixture in matrix['fixtures']:
        for variant in ('target','baseline'):
            for index in range(fixture['warmups']+fixture['repetitions']):
                role='warmup' if index<fixture['warmups'] else 'measured'
                path=raw/f"{fixture['name']}-{variant}-{role}-{index:02d}.json"
                item=json.loads(path.read_text());assert item['outcome']=='passed'
                assert item['executable_tree_sha256']==matrix['variants'][variant]['executable_tree_sha256']
                item.update(sample_role=role,sample_index=index,raw_path=str(path),raw_sha256=sha256(path.read_bytes()).hexdigest())
                samples.append(item)
    assert len(samples)==36
    verify_frozen_inputs()
    assert _tree_identity(baseline)==matrix['variants']['baseline']['executable_tree_sha256']
    summary,comparisons=_summary(samples)
    resumption={'schema':'stratbox.wave-iv-capture-resumption/1','source_sha256':frozen['source_sha256'],
        'status':'missing_workers_completed','recorded_at':datetime.now(timezone.utc).isoformat(),
        'reason':'The original controller session was unavailable after an execution-environment interruption; sample04 had an empty interrupted log and no JSON result. Only absent04/05 baseline workers were run.',
        'preexisting_sample_sha256':original,'resumed_samples':['W03-sources-50-baseline-measured-04.json','W03-sources-50-baseline-measured-05.json'],
        'native_worker_sha256':script_sha,'resumption_script_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
        'limitations':['The36-sample capture was interrupted between baseline samples. Exact code/settings/science identities are verified; an uninterrupted single-host session is not established by this repair.',
            'Any timing threshold decision must retain this interruption rather than claiming an unbroken quiet measurement session.']}
    result={**matrix,'status':'passed','source_sha256':frozen['source_sha256'],'completed_at':datetime.now(timezone.utc).isoformat(),
        'samples':samples,'summary':summary,'comparisons':comparisons,'source_trees_unchanged':True,
        'qualification':'selected_cases','capture_resumption':resumption,
        'measurement_notes':matrix['measurement_notes']+resumption['limitations']}
    (WORK/'evidence/final/state-paired-final.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    (WORK/'evidence/final/paired-resumption.json').write_text(json.dumps(resumption,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':result['status'],'samples':len(samples),'comparisons':comparisons}),flush=True)


if __name__=='__main__':main()
