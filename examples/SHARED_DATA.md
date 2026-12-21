# Shared and host-provided data directories

Use Python 3.11 or newer. A notebook has one data location. A local path opens a managed directory. An explicit `HostRoot` allows unrelated files in an existing host directory. Unknown contents of reserved directories still require explicit import. A host may pass an absolute `STRATBOX_DATA_ROOT` with `STRATBOX_HOST_DIRECTORY=1`. A missing required path stops startup.

```python
from pathlib import Path
from stratbox.sdk.space import DataSpace, HostRoot, SharedRoot

root = HostRoot(Path("/content"))
with DataSpace.open(root, mode="offline") as space:
    print(space.root)
```

Files in a hosted temporary session last only as long as that session. Choose persistent storage if needed. The host is responsible for a local filesystem with correct locking for the embedded catalog.

## Directory adapter

Set `DATA_ROOT_RESOLVER` to a host function that accepts the original address plus `DATA_ROOT_OPTIONS` before local path processing. Return a `SharedRoot(connect, state=local_state)` for a remote directory. Keep state in a private persistent local folder outside any data root. The adapter returns a context manager whose value provides the following operations.

| Member | Required behavior |
|---|---|
| `scope_id` | Stable, non-secret identity bound to resolved root and access scope. Changing the resource, profile, or principal must change the identity. |
| `check_root()` | Check an existing permitted root. Never create it implicitly. |
| `stat(path)`, `listdir(path)` | Relative paths only. Return FileStat or None for verified absence. Raise on denied or ambiguous access. Return child names for listing. |
| `open_read(path)` | Context manager returning a bounded binary reader. |
| `ensure_parent(path)` | Create only safe descendants. Check unexpected existing objects and links. |
| `write_new(path, chunks)` | No replacement. Require exclusive creation for concurrent writers or an externally enforced single writer. Fail on unsupported guarantees. |
| `check_writer()` | Optional capability check before transmission. Credentials and location mapping stay with the host. |

The SDK restores verified editions into a cache for this scope when opening a writable session. The source policy still governs publisher requests. An offline publisher policy allows access to the selected directory. A missing directory stops the request. For untracked originals, inspect `location.candidates(folder)` and use `with location.review_originals(space, target, paths) as plan` to review their binding. Call `space.import_originals(plan)` inside that block only after review.

## Publication and recovery

Managed run and submit publish visible data files as part of completion. To publish an existing run, call `location.publish(space, result)`. Select a subset with `roles=("wiki",)` or `primary=True`. A source edition must be complete. Tree mode preserves the data root hierarchy. Browser ZIP downloads retain their independent naming. Open databases, transient files and private receipts stay local. A partial task can transfer confirmed source material but cannot advance a complete release.

The receiver checks content after closure. Unrelated bytes keep their existing name. The default conflict policy places the new version under a deterministic name. Set `conflict="stop"` to reject a conflict. The release manifest under `_registry/stratbox/releases` lists public files only after successful verification. Files may appear in a directory listing before the release is complete. Consumers should use verified manifests. They provide integrity checks within a trusted directory, and grant no authentication or protection against a malicious writer.

A `PublicationError` carries a report with a run ID, attempt, step, counts and restricted diagnostics. Reopen the same run in the same scope to reconcile the original journal. A lost response requires proof before another send. Failed verification or uncertain absence never authorizes replacement. A confirmed transfer records observed delivery, without a remote durability guarantee. Inspect `location.reports()`, `location.releases()` and `location.inventory(name)` independently. Products stay available in their published folders. A published report does not stand in for the producer's execution receipt.
