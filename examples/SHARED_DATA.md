# Shared and host-provided data directories

Use Python 3.11 or newer. A notebook has one data location. A local path opens a managed directory. An explicit `HostRoot` allows unrelated files in an existing host directory. Unknown contents of reserved directories still require explicit import. A host may pass an absolute `STRATBOX_DATA_ROOT` with `STRATBOX_LAUNCH=local` and `STRATBOX_HOME`. A missing required path stops startup.

```python
from pathlib import Path
from stratbox.sdk.space import DataSpace, HostRoot, SharedRoot

root = HostRoot(Path("/content"))
with DataSpace.open(root, mode="offline") as space:
    print(space.root)
```

Files in a hosted temporary session last only as long as that session. Choose persistent storage if needed. The host is responsible for a local filesystem with correct locking for the embedded catalog.

## Directory adapter

In a prepared kernel the launcher registers one resolver before starting the notebook. The resolver takes a frozen `RootRequest(task, action, run_id)`. The action is one of preview, run, open or resume. It returns an authorized `SharedRoot` for a shared client. A failed resolution must stop the request without switching to local storage.

```python
from stratbox.extensions import RootRequest, install_location_resolver
from stratbox.sdk.space import SharedRoot

# The host supplies approved_connection and local_state.
def resolve(request: RootRequest) -> SharedRoot:
    return SharedRoot(lambda: approved_connection(request), state=local_state,
                      publication="auto", roles=("wiki",), partial="never")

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
| `partial="sources"` | By default, partial runs may transfer complete groups in `originals`, `readables`, `technical` and `records`. They cannot publish products or seal a release. |
| `partial="never"` | Keep partial runs local, including their source files. |

To narrow an explicit transfer, supply `roles=("wiki",)` or `primary=True`. A transfer must include every public member of each selected edition. If a selection contains only one member of a pair, the SDK never silently adds its companion. Automatic publication skips the whole selection and returns the computation. Inspect `location.last.status == "skipped"` and `location.last.details["code"]` for `directory.incomplete_edition`, `directory.no_public_files` or `directory.partial_forbidden`. A skip creates no transfer attempt. Explicit publication rejects an incomplete selection. Tree mode preserves the data root hierarchy. Browser ZIP downloads retain their independent naming. Databases, temporary files and private evidence stay local.

Use `space.saved_runs(task, limit=10)` to list verified successful results by local receipt modification time, newest first. The list skips damaged receipts and conflicting data without restoring local projections. Use `space.open_result(task, run_id)` to open a known receipt. Neither operation publishes a result. In a notebook, `OPEN_RUN_ID` alone reopens a result. Set `RESUME_PUBLICATION = True` to request publication explicitly under the current policy. `PREFLIGHT_ONLY` suppresses publication.

The receiver checks content after closure. Unrelated bytes keep their existing name. The default conflict policy places the new version under a deterministic name. Set `conflict="stop"` to reject a conflict. The release manifest under `_registry/stratbox/releases` lists public files only after successful verification. Files may appear in a directory listing before the release is complete. Consumers should use verified manifests. They provide integrity checks within a trusted directory, and grant no authentication or protection against a malicious writer.

A `PublicationError` carries a report with a run ID, attempt, step, counts and restricted diagnostics. To reconcile the original journal, reopen the same run in the same scope and explicitly publish the same selection. A lost response requires proof before another send. Failed verification or uncertain absence never authorizes replacement. A confirmed transfer records observed delivery, without a remote durability guarantee. Inspect `location.reports()`, `location.releases()` and `location.inventory(name)` independently. Products stay available in their published folders. A published report does not stand in for the producer's execution receipt.

## Notebook admission and publication

The host grants access to the selected scope independently of publisher network policy. A preview or saved-run open never requests a write. Only a new run or explicit resume may create a release. A configured task writer must allow its primary output role. The confirmed report lists the sealed release, the primary paths and the mapping to actual destinations, including deterministic versions. A partial computation cannot produce a complete release.

A separate export grant (`STRATBOX_EXPORT=1`) allows the current verified selection to be packaged in a shared session. Leave it unset to disable this operation. Folder-level exports are reserved for local workspaces.

For an unmanaged input, supply a relative path under the selected incoming collection in `MANUAL_INPUTS` with value `None` and run a preview. Independently confirm the expected source, size and digest. Supply the tuple `(size, sha256)` for that same path and review again. The client accepts up to 32 files per request and 256 MiB per file. A changed input is rejected. Regional work consumes published data. Set replay before review. Reproduction has no external directory writer.

A host can provide an existing directory through `bind_local(path, check=...)`. The callback must return True while the grant is current. The directory identity is checked again on admission. `ObjectGrant.require` gates an individual resource operation by identity, revision, principal, operation and byte limit. Object-only authority cannot open a notebook tree.

## Selecting a launch file

1. An absolute `STRATBOX_SETTINGS_FILE` selects exactly that file.
2. Otherwise `~/keys/stratbox.env` wins, including when it is incomplete.
3. Otherwise look for a single physical file named `stratbox.env` or `filestore.env` in
   `~/keys`, `~`, `~/.stratbox` or `/keys`. Resolve ambiguity with an explicit path.

Use UTF-8, optional BOM, at most 64 KiB, one name=value per line and whole-line
comments starting with #. The optional STRATBOX_ prefix does not create a
second independent key. Each consumer checks duplicates in its own group.
A personal file must be a regular, single-link file owned by the kernel user
with mode `0600` or `0400`. Use a canonical absolute path without links. The
first directory in the report is the file's parent.

## Shared Jupyter

The default personal route applies only in a live shared Jupyter kernel,
for the exact `~/keys/stratbox.env` path without an overriding platform policy.
It assumes the host isolates the user's home. Use this route only where that
assumption holds. HOME and higher directories are checked for identity and
type. Their owners and modes are informational. A change to the chain during
the session stops work. The kernel user must own `keys`, with no group or
other writes. Mode `2755` is fine. A personal file with mode `0644` still
blocks reading. For your own verified file, run `chmod 600 -- "$HOME/keys/stratbox.env"`
in a terminal and restart the kernel. Leave the home directory unchanged.

The same binding covers the default private work directory only. Keep keys
and work state separate. An alternate work path retains strict parent checks.
Direct SDK selection, fallback paths and managed profiles retain the strict
model. It accepts a root-owned sticky temporary ancestor. Local and hosted
Colab launches use their own data roots and skip personal shared settings.

## Managed home directories

An installed policy takes priority. Invalid, stale or required but missing
permissions stop the affected launch. A notebook cannot establish isolation
from a group number, a mode, an environment flag or a setting in the file.

On a host with an isolated filesystem for each kernel user, an administrator
can install a per-user `/etc/stratbox/launch.json` before starting the kernel.
Check actual access rights, tenant isolation, group membership and ACLs before
approving this exception. This is an assertion by the host. The reader checks
the assertion against POSIX metadata. It cannot audit the backing filesystem.
The JSON file and all its ancestors must be owned by root, with no group or
other write access or symbolic links. Use a single readable regular file,
UTF-8, at most 8192 bytes. The following numbers are illustrative.

```json
{
  "uid": 1001,
  "isolated": true,
  "home": {"path": "/home/example", "owner": 2001, "group": 3001, "mode": "2775"}
}
```

The real and effective UID must agree and equal `uid`. Only the exact home,
owner, group and mode receive this exception. Other directories keep the
usual checks. An optional `file` object with the same four fields can authorize
a single platform-projected settings file after verifying its ACL. Provide at
least one of `home` and `file`. File modes are limited to `0400`, `0600`, `0440`
or `0640`. The last two require the explicit file grant. Mode `0644` always
fails. Unknown or repeated fields, a changed identity or a mismatched grant
stop the affected launch. When the host supplies Git access or local sources
directly, a managed profile may defer its separate file until profile validation.

Keep work state private and persistent. A host using the protected state
helper can set `STRATBOX_STATE_DIRECTORY` to an absolute, dedicated directory.
The default is `~/.stratbox-work`. Only the final directory is created. Its
mode must be `0700` or `2700` with the kernel user as owner. If the home
cannot be approved, place both settings and state under a trusted personal
parent outside that home and set both paths before starting the kernel.
Use separate siblings. Never put secrets in a data root. Check persistence
across a kernel restart and exclusive access from two processes on the host.

Use step 6 after a failure in steps 2, 3 or 4. It only displays the latest
in-memory checks. A preview or a saved run opened for reading needs no writer.
A new shared run requires automatic publication. A saved run may also resume
under manual publication. A read-only profile cannot publish. The review
checks the root and adapter methods without creating a test file. Verify
the publication receipt and primary paths after execution.
