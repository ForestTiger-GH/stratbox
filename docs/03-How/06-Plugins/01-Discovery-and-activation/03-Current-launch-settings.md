# Which launch settings can this provider use?

**Check the existing selection before looking for another file.** The launch may have deferred selection, bound a search that found nothing, or read a file that lacks the requested field. Only the last case establishes a file read. Repeating startup can obscure the original failure.

This guide covers generation 2 of the public Python interface in Stratbox `26.1229.1437`, including the shared notebook source route and the direct SDK on a supported POSIX host. It describes the checks in that edition. Host isolation, actual access and approval of the running build require separate evidence.

## Contents

1. Identify the existing selection without changing it.
2. Explain why this file won.
3. Distinguish an unreadable file from a missing field.
4. Decide whether an earlier value can still be used.
5. Recover without exposing values or repeating effects.

## 1. Identify the existing selection without changing it

Start with the first failed stage, the selected launch mode and the [loaded interface](01-Current-provider-discovery.md#1-which-interface-is-available). In a notebook read the existing diagnostics first. In the intended interpreter an authorized reader can classify the SDK binding without resolving another path, reading fields or requesting provider discovery.

```python
from stratbox import extensions as api

api.require_interface(2, {"settings"})
binding = api.selected_settings()
if binding is None:
    print("No SDK selection recorded")
elif binding[0] is None:
    print("Search completed without a file")
else:
    print("File selected, validity still to check")
```

Keep the descriptor intact and local. No SDK selection may mean startup failed before binding, the host deferred selection, or this is a different interpreter. A bound empty search counts as a choice. The SDK will reject binding a different descriptor over it. A file selection still needs permission, validation and a successful read of the intended group.

The shared source launcher passes an available selection to the SDK before [activating the host](01-Current-provider-discovery.md#3-which-path-is-active). A managed launch supplied with the code source can defer settings to the profile check. Local and hosted Colab launches use their own data roots. Eight notebooks using the same launch reader do not supply eight independent confirmations of access.

## 2. Explain why this file won

For the ordinary resolver, check policy first. An invalid installed policy can stop the launch before a file is selected. Then apply this order.

1. An explicit `STRATBOX_SETTINGS_FILE` or caller path chooses exactly one file. Conflicting explicit choices, a relative path, parent traversal or a missing explicit file stop this route.
2. Otherwise the preferred `~/keys/stratbox.env` wins when found. Missing fields or invalid permissions there cannot be repaired by a second candidate.
3. Only in its absence consider the remaining combinations of `stratbox.env` and `filestore.env` in `~/keys`, the home directory, `~/.stratbox` and `/keys`. None found means an empty search. Two different physical files give `CONFIG_AMBIGUOUS`. Inspection errors can stop the search earlier.

Physical identity here uses device and inode. Two names for one file can count once at selection and still fail the single-link requirement at read time. Never combine fields from fallback files.

## 3. Distinguish an unreadable file from a missing field

Check the first reported stage. Directory level one is the file's parent. Several checks may have failed together.

| Evidence | Decision |
| --- | --- |
| `CONFIG_POLICY_INVALID`, `CONFIG_POLICY_REQUIRED` or `CONFIG_POLICY_MISMATCH` | Ask the host owner to check the installed assertion, current identity and exact grant. A flag supplied by a caller cannot create the assertion. |
| `CONFIG_OWNER`, `CONFIG_DIRECTORY_PERMISSIONS` or `CONFIG_FILE_PERMISSIONS` | Locate the failed level in the report. An acceptable file mode cannot repair a different directory or owner. |
| `CONFIG_TOO_LARGE` or `CONFIG_ENCODING` | The limit is 65,536 bytes including an optional UTF-8 byte order mark. Invalid UTF-8 or an embedded zero byte stops the read. |
| `CONFIG_INVALID_LINE` or `CONFIG_DUPLICATE_KEY` | Check the reported line locally. Distinguish assignment syntax from the rules applied only to requested keys. |
| A successful read followed by a missing parameter | Check which group was requested and what the next consumer requires. A valid file can provide none of those fields. |

The personal file must be regular, single-link, owned by the kernel user and have mode `0400` or `0600`. The ordinary parent checks examine owner and write permissions. A root-owned sticky ancestor outside the home itself has a specific write exception. An exact host grant for the home does not extend to another directory or file. The file modes `0440` and `0640` require an explicit matching file grant. Mode `0644` fails even then.

Only the recognized live shared notebook route using the preferred personal file can treat home and higher ownership and modes as informational under the host's isolation assumption. Type and identity checks remain. The immediate `keys` directory must belong to the user and exclude group and other writes. Changing the kernel, using an alternate path or calling the direct SDK resolver can change the applicable checks. Keep policy and host permissions with their owner.

For a field example, suppose an authorized file contains three invented assignments.

```text
VIEW="small=wide"
LIMIT=2
STRATBOX_LIMIT=3
```

A reader asking only for `VIEW` gets `small=wide`. A reader asking for `LIMIT` encounters a duplicate. The reader removes one exact `STRATBOX_` prefix before comparison. It splits at the first equals sign, trims surrounding whitespace and removes matching outer quotes for selected values. Blank lines and whole-line comments are ignored. An inline `#` remains part of the value. A line with no equals sign or an invalid name can block **both** readers. A quote error in a syntactically valid assignment matters only to the group selecting it.

## 4. Decide whether an earlier value can still be used

Keep the original descriptor. For an authorized managed consumer that requires a real file, first reject an absent or empty selection. Request both capabilities. Revalidate before using a cached value. If a fresh read is authorized, request only the consumer's own fields.

```python
api.require_interface(2, {"settings", "launch_policy"})
if binding is None or binding[0] is None:
    raise ValueError("A selected file is required")
api.validate_settings(binding, managed=True)
values = api.read_settings(binding, {"VIEW"}, managed=True)
if "VIEW" not in values:
    raise ValueError("Required field is absent")
```

The example uses a fictional field and does not print its value. Validation compares an existing module binding and checks the selected file. It cannot certify the field syntax or the contents of a cache. Direct reading checks the supplied file. Use the bound descriptor and keep any cached result tied to that descriptor, field group and applicable policy. An empty search can return an empty mapping without validating a file.

The reader checks the file and ancestor identities, context and policy again. Changing a file in place, replacing it with identical bytes, switching a kernel or changing an approved directory can invalidate the original choice. The work directory has its own check. Its leaf belongs to the kernel user with mode `0700` or `2700`. Keep it separate from settings. Only the final directory may be created by the helper. Preserve the supplied guard on recovery and access. A valid workspace grants no directory publication right.

## 5. Recover without exposing values or repeating effects

Keep the first stage, public error code, affected level and intended task. Leave paths, descriptors, input lines, values and raw exceptions out of shared diagnostics. The [notebook diagnostic cell](../../01-Stratbox/05-Execution-and-evidence/04-Current-notebook-steps.md#4-understand-file-offers-and-diagnostics-in-cells-5-and-6) reads the recorded report. It cannot retest a corrected file.

On `CONFIG_CHANGED` or `STATE_CHANGED`, preserve any active work and reconcile [earlier shared effects](../../01-Stratbox/06-Edition-and-delivery/05-Current-shared-publication.md#3-locate-a-lost-reply). Resolve the changed selection or grant with its owner. Start a fresh authorized kernel for a different binding and repeat the environment and workspace checks. If settings pass and a provider operation is still unavailable, [check the requested operation](02-Current-provider-operation-checks.md#2-what-does-the-operation-row-say) before submitting work.
