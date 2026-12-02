"""Bind the unchanged native cost comparison to the source-digest convention.

This derived review does not run a workload, rewrite a measurement, or accept a
cost flag. Native cost captures hash the executable/test/script tree; the main
qualification inventory hashes package source. Both exact identities are
verified here before the comparison is used by the requirement manifest.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def bind(work):
    repository = Path(subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], cwd=work, text=True).strip())
    sys.path[:0] = [str(repository / "scripts"), str(repository / "src")]
    from qualification_inventory import source_digest

    comparator = load_module("wave_v_cost_review_comparator", work / "compare_costs.py")
    comparison_path = work / "verification/cost-comparison.json"
    comparison = read(comparison_path)
    freeze = read(work / "verification/source-freeze.json")
    regression = read(work / "verification/regression.json")
    release = read(work / "verification/release.json")
    baseline = read(work / "baseline/regression.json")
    target_build = comparison["captures"]["target"]["build"]
    baseline_build = comparison["captures"]["baseline"]["build"]
    baseline_repository = Path(baseline_build["repository"])

    # Revalidate the preserved original reports, samples, logs, configuration,
    # scientific identities, source manifests, and exact comparison rules.
    repeated = comparator.build_report(SimpleNamespace(
        work=work, baseline_report=None, target_report=None,
        baseline_repository=baseline_repository, target_repository=repository,
        historical_decision=None, handoff=None,
    ))
    source = source_digest(repository)
    checks = {
        "original_comparison_passed": comparison["status"] == "passed",
        "native_inputs_revalidated": repeated["status"] == "passed",
        "no_native_measurement_issues": not repeated["measurement_issues"],
        "same_comparison_rows": repeated["rows"] == comparison["rows"],
        "same_comparability": repeated["comparability"] == comparison["comparability"],
        "same_open_flags": repeated["flags"] == comparison["flags"],
        "same_inherited_flags": repeated["inherited_wave_iv_flags"] == comparison["inherited_wave_iv_flags"],
        "same_review_observations": repeated["review_observations"] == comparison["review_observations"],
        "exact_target_source": source == freeze["source_sha256"]
            == regression["source_before_sha256"] == regression["source_after_sha256"],
        "exact_target_commit": target_build["git_revision"] == freeze["commit"] == regression["commit"],
        "exact_target_build": target_build["implementation_identity"]
            == freeze["build_identity"] == release["source_build_identity"],
        "exact_baseline_source": source_digest(baseline_repository) == baseline["source_sha256"],
        "exact_baseline_commit": baseline_build["git_revision"] == baseline["source_commit"],
        "unchanged_comparator": digest(work / "compare_costs.py")
            == comparison["analysis_script"]["sha256"],
    }
    native_paths = (
        "verification/cost-comparison.json", "verification/comparable-costs.json",
        "baseline/comparable-costs.json", "verification/source-freeze.json",
        "verification/regression.json", "verification/release.json",
        "baseline/regression.json", "compare_costs.py",
    )
    return {
        "schema": "stratbox.wave-v-cost-review-binding/1",
        "role": "derived_source_binding_and_cost_review",
        "status": "passed" if all(checks.values()) else "incomplete",
        "source_sha256": source,
        "baseline_source_sha256": baseline["source_sha256"],
        "target_executable_tree_sha256": target_build["executable_tree_sha256"],
        "baseline_executable_tree_sha256": baseline_build["executable_tree_sha256"],
        "target_commit": target_build["git_revision"],
        "build_identity": target_build["implementation_identity"],
        "checks": checks,
        "native_artifacts": [{"path": name, "sha256": digest(work / name)} for name in native_paths],
        "reproducer": {"path": Path(__file__).name, "sha256": digest(Path(__file__))},
        "measurement_policy": {"paired_cases": 3, "warmups_per_variant_per_case": 1,
            "measured_samples_per_variant_per_case": 5,
            "allocation_tracking": True, "new_workloads_executed_by_this_review": 0},
        "qualification_status": comparison["qualification_status"],
        "open_cost_decision_count": comparison["open_cost_decision_count"],
        "new_open_flag_ids": [item["id"] for item in comparison["flags"]],
        "inherited_open_flag_ids": [item["id"] for item in comparison["inherited_wave_iv_flags"]],
        "release_owner_decisions": comparison["release_owner_decisions"],
        "limitations": [
            "This passed state verifies the source binding and native measurement comparison, not acceptance of its costs.",
            "The 27 new storage flags are overlapping views of three workloads; they are not 27 independent regressions.",
            "All native open flags and the five inherited owner decisions remain open.",
            "The preserved native comparison is authoritative for medians, ranges, settings and attribution limits.",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    work = args.work.resolve()
    output = args.output or work / "verification/cost-review.json"
    if output.exists():
        raise FileExistsError(output)
    result = bind(work)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "failed_checks": [
        name for name, value in result["checks"].items() if not value],
        "open_cost_decision_count": result["open_cost_decision_count"], "output": str(output)}))
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
