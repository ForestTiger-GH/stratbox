"""Explain paired body-identity differences without normalizing native evidence."""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

from verify_inputs import verify_frozen_inputs

ROOT=Path(__file__).resolve().parents[5]
WORK=Path(__file__).resolve().parent


def worker(repository):
    sys.path.insert(0,str(repository/'src'))
    from stratbox.shared.data.datasets.models import SourceDataset
    from stratbox.shared.data.source_context import SourceCoordinate,SourceUse
    from stratbox.shared.identity import ByteIdentity
    from stratbox.shared.data.codecs.identity import fingerprint
    from stratbox.shared.data.codecs.canonical import canonical_tree
    value=SourceDataset('fixture.large',tuple({'subject':str(i),'value':i}for i in range(8)),
        source_uses=(SourceUse(SourceCoordinate('fixture.source.0',material_identity=ByteIdentity.of(b'0')),
            'interpreted_source','domain_validated'),))
    return {'value_identity':fingerprint(value),'canonical':canonical_tree(value)}


def differences(a,b,path=''):
    if type(a)!=type(b):return [{'path':path,'baseline':a,'target':b}]
    if isinstance(a,dict):
        rows=[]
        for key in sorted(a.keys()|b.keys()):
            if key not in a or key not in b:rows.append({'path':path+'/'+str(key),'baseline':a.get(key),'target':b.get(key)})
            else:rows.extend(differences(a[key],b[key],path+'/'+str(key)))
        return rows
    if isinstance(a,list):
        if len(a)!=len(b):return [{'path':path,'baseline_length':len(a),'target_length':len(b)}]
        return [row for i,(left,right)in enumerate(zip(a,b))for row in differences(left,right,path+'/'+str(i))]
    return [] if a==b else [{'path':path,'baseline':a,'target':b}]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker',type=Path)
    parser.add_argument('--capture',type=Path,default=WORK/'evidence/final/state-paired-final.json')
    parser.add_argument('--source-sha256')
    parser.add_argument('--output',type=Path,default=WORK/'evidence/final/paired-metadata-review.json')
    args=parser.parse_args()
    if args.worker:
        print(json.dumps(worker(args.worker)));return
    capture=json.loads(args.capture.read_text())
    frozen=verify_frozen_inputs()
    assert args.source_sha256 == frozen['source_sha256']
    targets=[item for item in capture['samples'] if item['variant']=='target']
    assert len(capture['samples'])==36 and len(targets)==18
    assert all(item['outcome']=='passed'
        and item['executable_tree_sha256']==frozen['executable_tree_sha256']
        and item['implementation_identity']==frozen['build_identity'] for item in targets)
    raw=Path(capture['raw_directory']);models={};native={}
    for variant,repository in(('target',ROOT),('baseline',Path('/workspace/scratch/aa1669862b46/stratbox'))):
        process=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker',str(repository)],
            cwd=repository,env=dict(os.environ,PYTHONPATH=str(repository/'src')),capture_output=True,text=True,check=True)
        models[variant]=json.loads(process.stdout)
        native[variant]=json.loads((raw/f'W01-small-{variant}-measured-01.json').read_text())
        assert models[variant]['value_identity']==native[variant]['value_identity']
    delta=differences(models['baseline']['canonical'],models['target']['canonical'])
    result={'schema':'stratbox.wave-iv-paired-metadata-review/1','status':'delta_verified',
        'measured_target_source_commit':capture['variants']['target']['git_revision'],
        'measured_target_source_sha256':args.source_sha256 or capture.get('source_sha256'),
        'source_code_commit':frozen['source_commit'],
        'target_build_identity':frozen['build_identity'],
        'target_executable_tree_sha256':frozen['executable_tree_sha256'],
        'actual_native_git_revisions':sorted({item['git_revision']for item in targets}),
        'git_identity_limit':'Work-only checkpoint commits can change native Git HEAD without changing the frozen executable inputs. Native revisions remain unchanged and the code commit is recorded separately.',
        'models':models,'exact_canonical_differences':delta,
        'native_identity_reproduced':True,'script_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),
        'limits':['This is a pure constructor/canonical audit, not a new timing capture.',
            'Native full-value identity comparison remains false and its reports are unchanged.',
            'Any scoped cost comparison must acknowledge every verified metadata difference and recorded capture limitations.']}
    assert result['measured_target_source_sha256']
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':result['status'],'exact_canonical_differences':delta}))


if __name__=='__main__':main()
