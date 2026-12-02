"""Prepare immutable qualification blobs without changing Git refs or the index.

The GitHub connector performs uploads. This helper snapshots authorized files,
serves bounded reads from immutable Git objects, and records verified responses.
It neither creates a final publication tree nor interprets evidence outcomes.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
from datetime import datetime, timezone


WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[4]
CHECKPOINT = WORK / "verification" / "qualification-blob-transfer.json"
SOURCE_COMMIT = "b5e30a546d859b2d826262b4eae76e8694906ef3"
SOURCE_SHA256 = "4024ffc43a429948dcdb53ae812923d8a008a8a9950a17cfb643743bb2b35333"
PUBLISHED_PARENT = "19e9c313d10e8b8380c0ef4e8083c0ef68cc163d"
PUBLISHED_TREE = "46672b822a6a62eb10d4d278f079dd8870901115"
REPOSITORY = "ForestTiger-GH/stratbox"
COMPLETED_PREFIXES = (
    "baseline/",
    "owner-reviews/",
    "verification/attempts/",
    "verification/review-fragments/",
    "verification/product-core.samples/",
    "verification/comparable-costs-samples/",
)
COMPLETED_REPORTS = {
    "baseline-reconciliation.json",
    "comparable-costs.json",
    "cost-comparison.json",
    "cost-review.json",
    "github-object-transfer.json",
    "inventory.full.json.gz",
    "inventory.json",
    "migration.full.json.gz",
    "migration.json",
    "prepared-plans.full.json.gz",
    "prepared-plans.json",
    "product-core.json",
    "product-core.log",
    "product-delivery-pages.json",
    "product-quotas.json",
    "pytest.log",
    "pytest.xml",
    "regression.json",
    "release-fixture-import-failed.json",
    "release-portable-witnesses-failed.json",
    "release.json",
    "source-commits-4bdc94e5-b5e30a54.bundle",
    "source-freeze.full.json.gz",
    "source-freeze.json",
    "source-publication.json",
    "test-collection.txt",
}
EXPLICIT_DOCUMENTATION = ("docs/current-how/product-lifecycle.md",)


def now():
    return datetime.now(timezone.utc).isoformat()


def git(*args, data=None):
    return subprocess.check_output(["git", *args], cwd=ROOT, input=data)


def head_and_index():
    head = git("rev-parse", "HEAD").decode().strip()
    index = Path(git("rev-parse", "--git-path", "index").decode().strip())
    if not index.is_absolute():
        index = ROOT / index
    return head, hashlib.sha256(index.read_bytes()).hexdigest()


def load():
    if CHECKPOINT.exists():
        return json.loads(CHECKPOINT.read_text())
    return {
        "schema": "stratbox.github-qualification-blob-transfer/1",
        "repository": REPOSITORY,
        "created_at": now(),
        "status": "prepared",
        "publication_mode": "immutable_blob_preparation_only",
        "published_parent": PUBLISHED_PARENT,
        "published_parent_tree": PUBLISHED_TREE,
        "frozen_local_commit": SOURCE_COMMIT,
        "frozen_source_sha256": SOURCE_SHA256,
        "tree_created": False,
        "commit_created": False,
        "remote_ref_updated": False,
        "final_reuse_policy": "Reread every selected file and compare its Git blob SHA before constructing the final publication tree.",
        "evidence_status_policy": "Blob availability makes no claim about the verification or qualification status of its contents.",
        "files": {},
        "blobs": {},
    }


def save(report):
    report["updated_at"] = now()
    CHECKPOINT.parent.mkdir(exist_ok=True)
    temporary = CHECKPOINT.with_suffix(".json.pending")
    temporary.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    os.replace(temporary, CHECKPOINT)


def excluded(path):
    return (
        path == CHECKPOINT
        or path.name == "qualification-blob-transfer.json.pending"
        or any(part in {"__pycache__", ".pytest_cache", ".cache"} for part in path.parts)
        or path.suffix in {".pyc", ".pyo", ".db", ".sqlite", ".sqlite3"}
        or path.name.endswith((".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm", ".sqlite3-wal", ".sqlite3-shm"))
    )


def selected_files(*, all_final_work=False):
    selected = []
    for path in WORK.rglob("*"):
        if not path.is_file() or excluded(path):
            continue
        rel = path.relative_to(WORK).as_posix()
        scope = None
        if all_final_work:
            scope = "final_work_snapshot_requiring_owner_quiescence"
        elif "/" not in rel and path.suffix in {".md", ".json", ".py"}:
            scope = "mutable_work_snapshot"
        elif any(rel.startswith(prefix) for prefix in COMPLETED_PREFIXES):
            scope = "completed_capture"
        elif rel.startswith("verification/") and path.parent == WORK / "verification" and path.name in COMPLETED_REPORTS:
            scope = "completed_capture"
        if scope is not None:
            selected.append((path, scope))
    for relative in EXPLICIT_DOCUMENTATION:
        path = ROOT / relative
        if path.is_file():
            selected.append((path, "explicit_documentation_snapshot"))
    return sorted(selected, key=lambda row: row[0].as_posix())


def prepare(*, all_final_work=False):
    before = head_and_index()
    if before[0] != SOURCE_COMMIT:
        raise ValueError("The local source HEAD differs from the frozen source commit")
    report = load()
    known = set(git("ls-tree", "-r", "--format=%(objectname)", PUBLISHED_TREE).decode().splitlines())
    captured = now()
    changed = 0
    for path, scope in selected_files(all_final_work=all_final_work):
        stat_before = path.stat()
        raw = path.read_bytes()
        stat_after = path.stat()
        if (stat_before.st_ino, stat_before.st_size, stat_before.st_mtime_ns) != (stat_after.st_ino, stat_after.st_size, stat_after.st_mtime_ns):
            raise RuntimeError(f"File changed during snapshot: {path.relative_to(ROOT)}")
        expected = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        actual = git("hash-object", "-w", "--stdin", data=raw).decode().strip()
        if actual != expected:
            raise RuntimeError("Local Git blob identity mismatch")
        sha256 = hashlib.sha256(raw).hexdigest()
        relative = path.relative_to(ROOT).as_posix()
        prior = report["files"].get(relative)
        if prior is None or prior["git_blob_sha"] != actual:
            changed += 1
        report["files"][relative] = {
            "git_blob_sha": actual,
            "sha256": sha256,
            "bytes": len(raw),
            "mode": "100755" if stat_after.st_mode & 0o111 else "100644",
            "scope": scope,
            "captured_at": captured,
            "requires_final_rehash": True,
        }
        blob = report["blobs"].setdefault(actual, {"sha": actual, "sha256": sha256, "bytes": len(raw), "paths": []})
        if relative not in blob["paths"]:
            blob["paths"].append(relative)
        if actual in known and not blob.get("verified"):
            blob.update({"verified": True, "verification_kind": "present_in_exact_verified_published_tree", "verified_tree": PUBLISHED_TREE})
    after = head_and_index()
    if before != after:
        raise RuntimeError("HEAD or the working index changed during preparation")
    report["local_head_and_index_unchanged"] = True
    report["local_index_sha256"] = before[1]
    report["snapshot_at"] = captured
    report["selection_mode"] = "all_final_work_after_owner_quiescence" if all_final_work else "explicit_completed_scopes"
    report["status"] = "uploading_immutable_blobs" if any(not x.get("verified") for x in report["blobs"].values()) else "immutable_blobs_available"
    save(report)
    return summary(report) | {"new_or_changed_paths": changed}


def summary(report):
    return {
        "status": report["status"],
        "files": len(report["files"]),
        "unique_blobs": len(report["blobs"]),
        "verified_blobs": sum(bool(x.get("verified")) for x in report["blobs"].values()),
        "pending_blobs": sum(not x.get("verified") for x in report["blobs"].values()),
        "blob_bytes": sum(x["bytes"] for x in report["blobs"].values()),
        "pending_bytes": sum(x["bytes"] for x in report["blobs"].values() if not x.get("verified")),
        "remote_ref_updated": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "pending", "read", "record", "summary", "rehash"))
    parser.add_argument("--sha")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--length", type=int, default=32766)
    parser.add_argument("--records")
    parser.add_argument("--all-final-work", action="store_true",
        help="Snapshot every regular Work evidence file only after the owner confirms all captures and manifest writes are complete; caches, SQLite files and the changing transfer checkpoint remain excluded.")
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(all_final_work=args.all_final_work)
    else:
        report = load()
        if args.command == "pending":
            result = [{"sha": sha, "bytes": row["bytes"]} for sha, row in sorted(report["blobs"].items(), key=lambda pair: pair[1]["bytes"]) if not row.get("verified")]
        elif args.command == "summary":
            result = summary(report)
        elif args.command == "read":
            if args.sha not in report["blobs"] or args.offset < 0 or not 1 <= args.length <= 262144:
                raise ValueError("Invalid bounded immutable blob read")
            raw = git("cat-file", "blob", args.sha)
            print(base64.b64encode(raw[args.offset:args.offset + args.length]).decode())
            return
        elif args.command == "record":
            for record in json.loads(args.records):
                sha = record["sha"]
                if sha not in report["blobs"] or record["returned_sha"] != sha or record["is_error"] is not False:
                    raise ValueError("Connector response did not establish exact blob identity")
                report["blobs"][sha].update({"verified": True, "verification_kind": "github_create_blob_exact_sha", "returned_sha": sha, "verified_at": now()})
            report["status"] = "uploading_immutable_blobs" if any(not x.get("verified") for x in report["blobs"].values()) else "immutable_blobs_available"
            save(report)
            result = summary(report)
        else:
            changed = []
            for relative, expected in report["files"].items():
                path = ROOT / relative
                if not path.is_file():
                    changed.append({"path": relative, "status": "missing"})
                    continue
                raw = path.read_bytes()
                actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                if actual != expected["git_blob_sha"]:
                    changed.append({"path": relative, "status": "changed", "expected_sha": expected["git_blob_sha"], "actual_sha": actual})
            result = {"status": "unchanged" if not changed else "requires_new_snapshot", "changed_files": changed, "final_tree_created": False}
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
