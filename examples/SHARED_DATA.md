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

In a prepared kernel the launcher registers one resolver before starting the notebook. The notebook passes `SHARED_DIRECTORY` as a string, without local path conversion. An empty string selects the configured host default. The resolver returns a `SharedRoot` or raises an error. A failed resolution must stop the request without switching to local storage.

```python
from stratbox.sdk.notebook import install_location_resolver
from stratbox.sdk.space import SharedRoot

# The host supplies approved_connection and local_state.
def resolve(raw: str) -> SharedRoot:
    return SharedRoot(lambda: approved_connection(raw), state=local_state,
                      publication="manual", roles=("wiki",), partial="never")

install_location_resolver(resolve)
```

Keep state in a private persistent local folder outside any data root. Each call to `connect()` supplies a context manager whose value provides the following operations.

| Member | Required behavior |
|---|---|
| `scope_id` | Stable, non-secret identity bound to resolved root and access scope. Changing the resource, profile, or principal must change the identity. |
| `check_root()` | Check an existing permitted root. Never create it implicitly. |
| `stat(path)`, `listdir(path)` | Relative paths only. Return FileStat or None for verified absence. Raise on denied or ambiguous access. Return child names for listing. |
| `open_read(path)` | Context manager returning a bounded binary reader. |
| `ensure_parent(path)` | Create only safe descendants. Check unexpected existing objects and links. |
| `write_new(path, chunks)` | No replacement. Require exclusive creation for concurrent writers or an externally enforced single writer. Fail on unsupported guarantees. |
| `check_writer()` | Optional capability check before transmission. Credentials and location mapping stay with the host. |

With `create=True` and `intake=True` (the defaults), opening a space restores verified source editions into a cache for this scope. Pass `intake=False` to skip this step. The SDK still checks the root and allows an explicit `location.refresh(space)`. The source policy still governs publisher requests. An offline publisher policy allows access to the selected directory. A missing directory stops the request. For untracked originals, inspect `location.candidates(folder)` and use `with location.review_originals(space, target, paths) as plan` to review their binding. Call `space.import_originals(plan)` inside that block only after review.

## Publication and recovery

Set the policy when constructing `SharedRoot`, before calling `run`, `submit` or `resume_batch`. A later call cannot retract an earlier transfer.

| Setting | Effect |
|---|---|
| `publication="auto"` | By default, publish eligible outputs when a managed run completes. |
| `publication="manual"` | Publish only on an explicit `location.publish(space, result)` call. |
| `publication="never"` | Keep all outputs local. Explicit publication raises `PermissionError`. The external directory can be read-only. |
| `roles=None` | Allow all four public roles. A nonempty collection such as `("wiki",)` restricts both automatic and explicit transfers. |
| `partial="sources"` | By default, partial runs may transfer complete groups in `originals`, `readables` and `records`. They cannot publish products or seal a release. |
| `partial="never"` | Keep partial runs local, including their source files. |

To narrow an explicit transfer, supply `roles=("wiki",)` or `primary=True`. A transfer must include every public member of each selected edition. If a selection contains only one member of a pair, the SDK never silently adds its companion. Automatic publication skips the whole selection and returns the computation. Inspect `location.last.status == "skipped"` and `location.last.details["code"]` for `directory.incomplete_edition`, `directory.no_public_files` or `directory.partial_forbidden`. A skip creates no transfer attempt. Explicit publication rejects an incomplete selection. Tree mode preserves the data root hierarchy. Browser ZIP downloads retain their independent naming. Databases, temporary files and private evidence stay local.

Use `space.saved_runs(task, limit=10)` to list verified successful results by local receipt modification time, newest first. The list skips damaged receipts and conflicting data without restoring local projections. Use `space.open_result(task, run_id)` to open a known receipt. Neither operation publishes a result. In a notebook, `OPEN_RUN_ID` alone reopens a result. Set `RESUME_PUBLICATION = True` to request publication explicitly under the current policy. `PREFLIGHT_ONLY` suppresses publication.

The receiver checks content after closure. Unrelated bytes keep their existing name. The default conflict policy places the new version under a deterministic name. Set `conflict="stop"` to reject a conflict. The release manifest under `_registry/stratbox/releases` lists public files only after successful verification. Files may appear in a directory listing before the release is complete. Consumers should use verified manifests. They provide integrity checks within a trusted directory, and grant no authentication or protection against a malicious writer.

A `PublicationError` carries a report with a run ID, attempt, step, counts and restricted diagnostics. To reconcile the original journal, reopen the same run in the same scope and explicitly publish the same selection. A lost response requires proof before another send. Failed verification or uncertain absence never authorizes replacement. A confirmed transfer records observed delivery, without a remote durability guarantee. Inspect `location.reports()`, `location.releases()` and `location.inventory(name)` independently. Products stay available in their published folders. A published report does not stand in for the producer's execution receipt.
