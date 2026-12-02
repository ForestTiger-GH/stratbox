"""A killed worker retains observations separately from committed truth."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep


def progress_module():
    path = Path(__file__).resolve().parents[2] / 'scripts' / 'benchmark_progress.py'
    spec = importlib.util.spec_from_file_location('fixture_progress', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_killed_worker_keeps_phase_and_cold_inspection_excludes_uncommitted_rows(tmp_path):
    module = progress_module()
    child = '''
import importlib.util,sqlite3,sys,time
from pathlib import Path
from types import SimpleNamespace
spec=importlib.util.spec_from_file_location('progress',sys.argv[1])
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
root=Path(sys.argv[2]);profile=root/'profile';profile.mkdir()
report={'calls':[],'case':{'name':'killed-fixture'},'source_before_sha256':'exact-source',
 'harness_sources':{'fixture':'exact-harness'},'allocation_tracking':False}
meter=SimpleNamespace(phase='uncommitted-write',counts={})
db=sqlite3.connect(profile/'state.sqlite');db.execute('PRAGMA journal_mode=WAL')
db.execute('CREATE TABLE facts(sequence INTEGER)');db.execute('INSERT INTO facts VALUES(1)');db.commit()
db.execute('INSERT INTO facts VALUES(2)')
with module.WorkerProgress(root/'progress.json',report=report,meter=meter,profile_root=profile,interval=.02):
 (root/'ready').write_text('ready')
 time.sleep(20)
'''
    worker = subprocess.Popen([sys.executable, '-c', child, module.__file__, str(tmp_path)])
    try:
        deadline = monotonic() + 10
        while not (tmp_path / 'ready').exists() and monotonic() < deadline:
            if worker.poll() is not None:
                raise AssertionError('The fixture exited before its measurement checkpoint.')
            sleep(.02)
        assert (tmp_path / 'ready').exists()
        worker.kill()
        worker.wait(timeout=5)
        observed = json.loads((tmp_path / 'progress.json').read_text())
        assert observed['phase'] == 'uncommitted-write'
        assert observed['completed_action_calls'] == 0
        assert observed['canonical_commit_claim'] is False
        assert observed['source_sha256'] == 'exact-source'
        committed = module.cold_prefix(tmp_path / 'profile')['databases']['state.sqlite']
        assert committed['facts'] == committed['committed_fact_sequence'] == 1
    finally:
        if worker.poll() is None:
            worker.kill()
            worker.wait(timeout=5)
