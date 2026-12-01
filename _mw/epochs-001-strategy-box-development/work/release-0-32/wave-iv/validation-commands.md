# Final evidence reconciliation commands

These commands reconcile preserved local executions. They do not launch
GitHub Actions. The source manifest governs executable identity; Work-only
checkpoint commits may give native reports a different actual Git HEAD.

```bash
STRATBOX_REPOSITORY=/workspace/scratch/1d0fc95812a6/stratbox
STRATBOX_PYTHON=/workspace/scratch/aa1669862b46/venv/bin/python
STRATBOX_WORK="$STRATBOX_REPOSITORY/_mw/epochs-001-strategy-box-development/work/release-0-32/wave-iv"
STRATBOX_RUN=/workspace/scratch/1d0fc95812a6
export PYTHONPATH="$STRATBOX_REPOSITORY/src"
```

The final complete local regression used `pytest -vv -n6 --dist worksteal`
with JUnit output. Its exact collected nodes, complete transcript and XML are
preserved under `final-q42-impact-*` and bound by the final suite report.
The following reconciliation checks the complete frozen input set and the
exact collected/executed/skip sets:

```bash
"$STRATBOX_PYTHON" "$STRATBOX_WORK/summarize_execution.py" \
  --junit "$STRATBOX_RUN/final-q42-impact-pytest.xml" \
  --collected "$STRATBOX_RUN/final-q42-impact-collected.txt" \
  --log "$STRATBOX_RUN/final-q42-impact-pytest.log"
"$STRATBOX_PYTHON" "$STRATBOX_WORK/reconcile_test_inventory.py" \
  --junit "$STRATBOX_RUN/final-q42-impact-pytest.xml" \
  --collected "$STRATBOX_RUN/final-q42-impact-collected.txt"
```

The final cost capture used the unchanged worker with its default allocation
instrumentation, one warmup and five measured samples for each variant:

```bash
"$STRATBOX_PYTHON" "$STRATBOX_REPOSITORY/scripts/benchmark_state_evidence.py" \
  --baseline /workspace/scratch/aa1669862b46/stratbox \
  --case W01-small --case W02-ports-3 --case W03-sources-50 \
  --output "$STRATBOX_WORK/evidence/final/state-paired-impact-final.json"
```

The capture completed before cost reconciliation. Native files and false
full-identity comparison results remain unchanged:

```bash
"$STRATBOX_PYTHON" "$STRATBOX_WORK/compare_pair_metadata.py" \
  --capture "$STRATBOX_WORK/evidence/final/state-paired-impact-final.json" \
  --source-sha256 f3bee8d766e0be0f6517a8f1596b997829c5aec34bd9ab5f9980645f3f9e7087 \
  --output "$STRATBOX_WORK/evidence/final/state-paired-impact-final-metadata.json"
"$STRATBOX_PYTHON" "$STRATBOX_WORK/analyze_paired_costs.py" \
  --capture "$STRATBOX_WORK/evidence/final/state-paired-impact-final.json" \
  --metadata "$STRATBOX_WORK/evidence/final/state-paired-impact-final-metadata.json" \
  --output "$STRATBOX_WORK/evidence/final/state-paired-impact-final-analysis.json"
```

Reviewed native hashes, source manifests, exact deltas and bounded scope are
checked before criterion assembly:

```bash
"$STRATBOX_PYTHON" "$STRATBOX_WORK/collect_artifacts.py" \
  --inputs "$STRATBOX_WORK/artifact-inputs.json"
"$STRATBOX_PYTHON" "$STRATBOX_WORK/attach_cost_artifact.py"
"$STRATBOX_PYTHON" "$STRATBOX_WORK/assemble_traceability.py" \
  --junit "$STRATBOX_RUN/final-q42-impact-pytest.xml" \
  --collected "$STRATBOX_RUN/final-q42-impact-collected.txt" \
  --artifacts "$STRATBOX_WORK/artifact-definitions.json" \
  --claims "$STRATBOX_WORK/criterion-claims.json"
"$STRATBOX_PYTHON" "$STRATBOX_WORK/finalize_reporting.py"
"$STRATBOX_PYTHON" "$STRATBOX_WORK/validate_final_bundle.py"
```

`assemble_traceability.py` returns a nonzero status while formal cost rows
remain incomplete. That is the recorded open cost gate, not a failed
functional regression. No missing decision is converted to acceptance.
