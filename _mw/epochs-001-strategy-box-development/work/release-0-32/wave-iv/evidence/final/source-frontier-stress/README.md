# Source observation frontier stress evidence

These two functional probes exercise repeated source observations, qualified
content transitions and bounded currentness queries through the synthetic
trusted canonical-writer fixture. Each stream has 120 transitions and 127
source observations, including six same-content confirmations. The fixture
supplies typed source, acquisition, basis and qualification witnesses for two
controlled content identities. Live publisher archives and scientific content
validation have separate qualification scopes.

| Probe | Query allowance | Executed queries | Result |
|---|---:|---:|---|
| Default budget | 4 MiB, 10,000 scan units | 367 throughout 120 cycles | Explicit `proof_read_budget` begins at cycle 57; subsequent insufficient reads remain `unknown`. |
| Explicit reconstruction | 32 MiB, 10,000 scan units | 16 at cycles 57, 80, 100 and 120 | Eight complete `current`, four complete `stale`, and four expected unreconciled `unknown` assessments. |

The second probe creates a fresh equivalent history in an independent
`MemoryJournal`. It is not a retry in the first stream, and its queries cover
the declared checkpoints. Both streams happen to finish at sequence 374;
matching sequence numbers do not establish matching canonical cuts. At cycle
120, the explicit-budget final currentness query uses 8,858,452 bytes and 253
scan units. The default query limits remain unchanged.

The [manifest](manifest.json) records exact archived script and raw-report
SHA256 values, fixture hashes and the source/build/commit bridge. Both raw
reports record unchanged source digest `b7c606bb2b903b8e6c20a7668b89e335e7c9c487833b616f9228a8943af9101d`.
That digest matches the [frozen source manifest](../source-freeze-b7c.json) for
commit `d6935ed356b1b9b882dd04b506005bb38e32d2b8` and build
`stratbox:0.32.0:b6510008f0d6b8e6daf6a12157b93bbcfe23bc763b6d6ef1cad600067d058028`.
The probes recorded source digests at execution; the matching Git commit and
package build were connected during archival through that frozen manifest.

The [default script](default-4m-probe.py) and
[explicit reconstruction script](explicit-32m-reconstruction-probe.py) preserve
the verbatim Python bodies from their recorded executed heredocs, including
original scratch output paths. Their archived file hashes were calculated
after execution. Archival syntax-compiles the files and copies the original
[default report](default-4m-report.json) and
[explicit report](explicit-32m-reconstruction-report.json) byte for byte; it
does not rerun or rewrite either measurement.

To reproduce the original stdin execution in the recorded environment, run
from the repository root:

```bash
PYTHONPATH="$PWD/src" /workspace/scratch/aa1669862b46/venv/bin/python -u - < _mw/epochs-001-strategy-box-development/work/release-0-32/wave-iv/evidence/final/source-frontier-stress/default-4m-probe.py
PYTHONPATH="$PWD/src" /workspace/scratch/aa1669862b46/venv/bin/python -u - < _mw/epochs-001-strategy-box-development/work/release-0-32/wave-iv/evidence/final/source-frontier-stress/explicit-32m-reconstruction-probe.py
```

Another environment requires its own Python executable, dependencies and
output destinations. Preserve the archived originals when preparing that
adaptation. Both captures are single functional runs under concurrent work.
Their different query counts make total elapsed times unsuitable for a paired
performance comparison or an isolated latency guarantee.
