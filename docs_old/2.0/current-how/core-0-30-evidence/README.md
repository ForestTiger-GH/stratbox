# Functional Core qualification evidence

This directory holds the independently captured 0.29 baseline, current 0.30
qualification and explicit owner/contract dispositions. The accompanying
qualification document defines the executed scope and its operational limits.

Large inventories and complete plan comparisons retain their full JSON in
deterministic gzip companions. Each readable summary gives the companion's
SHA-256, uncompressed SHA-256 and byte counts. Static references, actual executed
tests, elapsed samples and reviewed limitations remain distinct evidence.

Use the scripts in the repository to regenerate captures against the named
baseline checkout and one interpreter. A stored pass describes its recorded
source identity; subsequent source edits require the relevant gates again.

## Reproduction basis

Use a clean checkout of baseline commit
`164dc3a471e99655c299970f8f4243b48ce69ce5`, the recorded target executable
checkpoint, and one Python environment with the dependency versions in
`environment.json`. The current checkout supplies the same qualification
scripts for both revisions. Choose local paths for `QUALIFY_PYTHON`,
`BASELINE_CHECKOUT` and `EVIDENCE_ROOT`; run the commands below from the target
checkout root. The scripts explicitly select the source checkout, including
when the environment also contains an editable baseline installation.

The [publication basis](publication-basis.json) maps the six original local
capture commits to their published equivalents by exact full-tree and source
identity. Fetch the published checkpoint chain before reproducing a capture;
each equivalent tree contains the captured source, tests, scripts and evidence.
The [original commit records](original-commit-records.json) preserve the exact
commit payloads. In record order, decode each `raw_commit_base64`, verify its
`raw_commit_sha256`, and pass the decoded bytes to
`git hash-object -w -t commit --stdin`. Require each returned ID to equal
`original_commit`. The original checkpoint chain is then locally addressable
with its captured commit identities and the fetched shared trees. This procedure
has been checked for all six records; the publication mapping leaves the
recorded measurements and runtime qualification unchanged.

```bash
"$QUALIFY_PYTHON" scripts/qualification_wave_ii.py \
  --repository "$BASELINE_CHECKOUT" --runtime \
  --output "$EVIDENCE_ROOT/inventory-baseline.json"
"$QUALIFY_PYTHON" scripts/qualification_wave_ii.py --runtime --check \
  --output "$EVIDENCE_ROOT/inventory-current.json"
"$QUALIFY_PYTHON" scripts/qualification_wave_ii_migration.py \
  --baseline "$BASELINE_CHECKOUT" \
  --mapping docs/current-how/core-0-30-evidence/reviewed-migrations.json \
  --state-mapping docs/current-how/core-0-30-evidence/reviewed-state-migrations.json \
  --output "$EVIDENCE_ROOT/migration.json"
"$QUALIFY_PYTHON" scripts/qualification_wave_ii_contracts.py \
  --baseline "$EVIDENCE_ROOT/inventory-baseline.json" \
  --current "$EVIDENCE_ROOT/inventory-current.json" \
  --output "$EVIDENCE_ROOT/contracts.json"
"$QUALIFY_PYTHON" scripts/compare_prepared_plans.py \
  --baseline "$BASELINE_CHECKOUT" \
  --baseline-ref 164dc3a471e99655c299970f8f4243b48ce69ce5 \
  --output "$EVIDENCE_ROOT/prepared-plans.json"
```

The baseline deliberately has target-rule boundary findings. Its runtime
contracts and actual baseline tests are qualified independently. The target
must have zero boundary, retired-consumer and runtime-contract violations.

Run the full test collection and installed qualification against the same
frozen source. The different worker scheduling only distributes tests; full
suite elapsed time is functional evidence rather than benchmark throughput.

```bash
"$QUALIFY_PYTHON" -m pytest -q -n 4 --maxschedchunk=1 \
  --junitxml="$EVIDENCE_ROOT/pytest-current.xml"
"$QUALIFY_PYTHON" scripts/local_release_check.py --skip-pytest \
  --report "$EVIDENCE_ROOT/release.json"
"$QUALIFY_PYTHON" scripts/probe_wave_ii_limits.py \
  --output "$EVIDENCE_ROOT/limits-current.json"
```

`capture-basis.json` binds the runtime captures to the full-test checkpoint by
exact Git source/script trees. Between those two checkpoints, only the
event/controlled-clock scheduling fixture changes. The later benchmark-only
acquisition barrier correction has its own replacement manifest and paired
recapture. Each report retains its original runtime commit and build identity.

`sdist-installation.json` additionally records a real installation from the
source archive. To repeat it, create an isolated checkout of the recorded
runtime commit, build its source archive with `python -m build --sdist
--no-isolation`, then install that archive with `pip install --no-deps
--no-build-isolation --target` into a temporary destination. From a directory
outside either checkout, run that checkout's existing
`scripts/installed_contract_smoke.py` with `python -I -B` and the installation
directory as its argument. Its build identity must equal the independently
recorded source/wheel build identity. Preserve the result JSON and archive
digest; generated package and temporary installation directories are disposable.

The cross-revision profile fixture has its own
[reproduction procedure](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/qualification_fixtures/wave_ii/README.md).
Use a fresh profile directory for each repeat. Preserve only the sanitized
result and reproduction scripts in the public evidence package.

## Measurement discipline

Run baseline and target measurements sequentially in a quiet interval. Keep
source, dependency versions, fixture parameters and admission budgets fixed.
The actual 10,000-item execution is a separate heavy case with its sample-count
limitation recorded explicitly. The ordinary runtime driver repeats 19 cases;
the format driver repeats two pipelines; the preserved metadata/identity driver
repeats 28 cases. Each of those 49 cases has one warmup, five timings and one
separate allocation repetition. Together with the heavy actual map, these are
50 distinct comparisons. The heavy pair retains one loaded execution per
revision, without a warmup or tracemalloc repetition; its elapsed/RSS values
are completion observations rather than a controlled repeated speedup estimate.

For the baseline, add `--repository "$BASELINE_CHECKOUT"` to each command and
use separate output names. Omitting that option selects the target checkout.

```bash
"$QUALIFY_PYTHON" scripts/benchmark_wave_ii.py --samples 5 \
  --exclude-case PERF02_map_10000 \
  --output "$EVIDENCE_ROOT/performance-runtime-current.json"
"$QUALIFY_PYTHON" scripts/benchmark_wave_ii.py --samples 5 --heavy-samples 1 \
  --case PERF02_map_10000 \
  --output "$EVIDENCE_ROOT/performance-map10000-current.json"
"$QUALIFY_PYTHON" scripts/benchmark_wave_ii_formats.py --samples 5 \
  --output "$EVIDENCE_ROOT/performance-formats-current.json"
"$QUALIFY_PYTHON" scripts/benchmark_wave_i_closure.py --samples 5 \
  --output "$EVIDENCE_ROOT/performance-contracts-current.json"
```

`compare_wave_ii_performance.py` accepts repeated `--baseline` and `--current`
arguments for these four captures and an explicit `--review` JSON document.
It retains all samples and observations, blocks missing/failed workloads and
changed exact fixture results, and flags median-time or peak Python-allocation
increases above 15%. The review records absolute differences, observed spread,
supported mechanism evidence, accepted costs and the heavy-case limitation.
The comparator also rejects extra physical work, extra owned identity traversals
and live owned values after result closure. Retained traced bytes at operation
return are a separate pre-collection observation. The allocation-only probe
records one additional before/after-collection observation per carrier and
revision; it replaces no original sample and establishes no universal leak bound.

`benchmark-row-replacement.json` preserves the failed original acquisition row
and both complete original runtime captures. Its correction waits for three
committed follower-join facts before releasing the held provider. The same
corrected case is recaptured on both revisions; the 18 other runtime rows remain
unchanged. The manifest binds the original/corrected driver and report hashes
and the explicit row substitution. The comparator consumes those derived runtime
reports together with the format, metadata and heavy-map captures.

The final traceability invocation supplies the full JUnit file plus the actual
independent reports through `--gate NAME=PATH`. Gate names are `baseline`,
`architecture`, `inventory`, `migration`, `contracts`, `plans`, `release`,
`full_suite`, `performance`, `cutover`, `limits`, `documentation` and
`scope_limits`. Architecture and inventory may reference the same combined
capture. Full-suite, documentation and scope records include their substantive
review evidence; a filename or a collected test alone establishes no pass.

`documentation.json` records the maintained Markdown scope, local link/anchor
results, closed wording findings, current ownership/qualification review and
SHA-256 evidence. It hashes the reviewed documents and supporting captures,
while the aggregate traceability report references it; the documentation gate
therefore does not hash the aggregate report back into itself.
