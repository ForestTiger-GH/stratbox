# Current provider discovery and source activation

**Choose how the Python session will find its provider before asking it to look.** Even an automatic lookup that returns `None` can prevent a later explicit choice in the same interpreter. If a launch has already failed, use the existing call history and error first. Calling the discovery function to investigate can change the state you need to understand.

This guide covers the public Python interface in Stratbox `26.1229.1437`, revision `eb5e6550`. It follows the source definitions for ordinary sequential calls in one trusted, unmodified interpreter. The examples describe expected behavior. They cannot establish which package is deployed or what an external provider actually did.

## Contents

1. Check the imported core and the interface generation.
2. Count source packages, candidate hosts and installed declarations.
3. Choose the active path for an application or recognize a notebook launch.
4. Distinguish two empty results that affect the next call differently.
5. Find the last successful step of activation.
6. Recover after a conflict or a change of source.

## 1. Which interface is available?

In a fresh interpreter prepared for the intended core, check the loaded copy before creating a runtime. In a notebook that already ran its startup cells, first consult §3. These checks do not request a provider lookup.

```python
import stratbox
from stratbox import extensions

print(stratbox.__version__, stratbox.__file__)
print(extensions.GENERATION, sorted(extensions.CAPABILITIES))
```

For the source route, the file should resolve to the intended project's `src/stratbox/__init__.py`. Two copies can report the same version. Inspect the path locally. If the copy is wrong, stop and use §6.

This core advertises generation **2**. The labels are `binding`, `delivery`, `directory`, `history`, `http`, `launch_policy`, `notebook`, `notebook_home`, `secrets`, `settings` and `styles`. Check the subset the caller actually requires. This example uses the imports above.

```python
generation = extensions.require_interface(2, ("directory", "history", "binding"))
```

The expected result is the integer `2`. A different generation or another type such as `2.0` or `True` fails with `interface.generation`. A missing label or a string in place of a collection fails with `interface.capabilities`. Use `("history",)` for just one. An empty tuple checks the generation alone.

The labels describe interfaces. Some names in the module load their implementations only when accessed. A successful generation check can precede a failed import, an absent service or a refused operation. It grants no approval to load an extension.

## 2. Which candidates count?

A **package** supplies Python code and possibly resources. A **host package** here is a supplemental package with the source marker `_stratbox_runtime.py`. A **factory** is a callable that can supply a group of service offers. This use of “host” concerns the Python environment. It does not imply a running server that accepts other users' jobs.

### Trusted source checkout

For a fictitious package `stratbox_sample`, use one location. The examples start at the common workspace containing the core project `stratbox/`.

| Layout | Package directory |
| --- | --- |
| Adjacent checkout | `stratbox-sample/src/stratbox_sample/` |
| Package inside the core source directory | `stratbox/src/stratbox_sample/` |
| Checkout inside the core source directory | `stratbox/src/stratbox-sample/src/stratbox_sample/` |

The package needs a regular `__init__.py`. Keep paths free of symbolic links. The usual direct names start with `stratbox_` followed by a lowercase letter, then lowercase letters, digits or underscores. The checkout convention uses hyphens and the corresponding package name uses underscores. The scan recognizes matching names at the supported locations. An unrelated neighboring directory is insufficient.

Two copies of the same package in recognized locations cause a duplicate failure even if its contents are identical. Several different plain packages can coexist. Only one can supply the host marker. With one host and one plain package, both names can be returned. This does not mean both were imported. The marked module needs callable `activate` and `create_providers` attributes.

### Automatic discovery

When no explicit choice was made, automatic discovery checks installed entry points in group `stratbox.runtime` with name `default`. It also looks for `stratbox_*/_stratbox_runtime.py` immediately under the directory containing the imported core package. This scan does not enumerate all the adjacent and nested checkouts in the table.

| What the lookup sees | Expected result, assuming otherwise valid declarations |
| --- | --- |
| No matching entry and no marker | A cached `None` |
| One installed entry | A descriptor with `installed=True` and no source origin if there is no matching marker |
| Two installed entries naming the very same factory | `provider.binding_conflict` before combining them with source candidates |
| A marker alone at the expected origin | A descriptor with `installed=False` and the package initializer as its origin |
| One installed entry and a marker naming the same factory | One candidate if the package origin agrees. The descriptor keeps `installed=True` and records the initializer. |
| Two distinct candidates or an inconsistent package origin | `provider.binding_conflict` |

For the sample, the marker contributes the value `stratbox_sample._stratbox_runtime:create_providers`. An installed name pointing to a different callable in the same package can still conflict. A malformed single value can instead give `provider.configuration_invalid`. Finding a descriptor is separate from loading its factory and obtaining a service.

## 3. Which path is active?

**For a Python application using the source layout**, confirm the intended checkout and review the packages before activation. In a fresh interpreter after §1, the following is an actual activation for a caller requiring the source host. It can import and run extension code. Use it only as part of the authorized startup, before creating the first runtime. Do not use it as an inspection command.

```python
package_names = extensions.activate_sources(require_host=True)
```

On success the return value is a sorted tuple of recognized package names. A missing required host or multiple marked hosts cause a refusal. If the application permits no host, the default `require_host=False` still activates a host when one is present. With none present it explicitly selects **no automatic factory**. Installed entries will not fill that gap in this interpreter.

**For an application relying on automatic discovery**, leave source activation out of that path. Resolving a service can perform the first lookup. An explicit supplied service can also bypass discovery. A working operation on one role cannot prove what a later role will select.

**For a notebook using the source launcher**, let startup make the choice. Avoid adding a separate activation or discovery cell. The following distinctions apply to the launcher's `open_source` path once its initial checks pass.

| Existing startup path | What the launcher selects |
| --- | --- |
| Hosted notebook | Local directory binding with automatic factory discovery suppressed. Skip source activation. |
| Explicit local launch | Local binding with automatic factory discovery suppressed. A hosted launch combined with this setting is a conflict. |
| Source launch using a host package | Requires one marked host. The launcher can apply settings before activation. |

The launcher first requires `notebook`, `http`, `directory`, `history`, `binding` and `notebook_home`. It checks the imported core and any applicable build restrictions. The route with pinned source commits also checks the checkouts and actual bound source. It cannot be combined with the hosted or explicit local alternative. Without pinned commits the launcher records a guard over the selected package contents and core project metadata. An error in these checks is different from the absence of a provider offer.

## 4. Why did an empty lookup block startup?

Compare two launch histories. Read them as alternatives. Running them in sequence changes the example.

| Order in a fresh interpreter | Result of `discover_provider_factory()` | Would a subsequent `bind_source_factory(None, None)` succeed? |
| --- | --- | --- |
| First explicitly select no factory with `bind_source_factory(None, None)`, then inquire | `None` without automatic lookup | Yes. It repeats the same selection. |
| First inquire automatically with no candidate available | `None` from the automatic lookup | No. The completed lookup already holds a cache entry. |
| First inquire automatically and find a candidate | A cached descriptor | No. The same restriction applies even if the caller now wants to select the discovered source explicitly. |
| First bind a valid marked source explicitly | A descriptor pointing to its marker | No. The request would replace a selected factory. |

An explicit source choice supplies its factory value and exact origin. A repeated equal choice can pass subject to the source checks. A different choice fails. With an explicit source the origin points to the marker itself. In the automatic table it can point to the package initializer. Match the launch mode before comparing these paths.

A first automatic lookup that **raises** before returning has not populated an empty result cache. The conflicting declarations or invalid origin may still be there. An exception later in activation can leave a choice in place. If only `None` survives without the earlier calls, the first two histories are indistinguishable from that result alone.

## 5. How far did activation get?

For the first explicit source activation, identify the latest step supported by the original evidence.

| Stage | What can already be true |
| --- | --- |
| Layout check | A missing initializer, duplicate package, unexpected link or wrong host count can stop the attempt before the host is imported by this path. |
| Identity check | The selection includes each supplemental package's name, location and content digest. An already loaded copy from another directory can prevent entry. |
| Source binding | A temporary import finder exposes the chosen packages. If binding raises, the new finder is removed. An earlier automatic lookup can still be cached. |
| Import and activation | The choice and finder have been retained before the marked module is imported, its interface checked and `activate()` called. A failure here can leave the interpreter bound and the hook partly executed. |
| First use of a service | Loading the selected factory, creating a valid `Providers` group, selecting a role and satisfying its policy can each fail after startup. |

Repeating activation with the same package set can call the marked module's hook again. Repeating the same binding therefore says nothing about whether activation effects occurred once. A changed resource even in a plain supplemental package can invalidate the saved identity. Moving identical files changes the path. Bytecode and ordinary cache entries are excluded from the content comparison. A file outside the packages need not affect their identity. A notebook guard can separately check project metadata.

When a role is omitted, the current policy can allow a local default. A required role, a pinned selection or a required guarantee can rule it out. A role explicitly set to `None` is disabled. A factory returning an invalid group can fail initialization. None of these cases establishes that the requested read or delivery took place.

## 6. Recovery after a conflict

1. **Keep the original evidence.** Record the version, which checkout was intended and which was loaded, launch mode, package and marker counts, first lookup or activation, last completed step, error code and phase if available. Keep paths and sensitive settings local. Record unknowns where the history is missing.
2. **Find the failing operation.** A discovery conflict calls for checking duplicate declarations, origin and call order. A conflict at service attachment can instead mean that a service already claimed the activation. A policy conflict can concern two incompatible selections. The code `provider.binding_conflict` alone cannot distinguish them.
3. **Account for outstanding work.** Preserve run references and any effect receipts. If activation or delivery may already have run, establish its outcome with the responsible service before repeating it. A missing reply leaves the effect open. When a client is still active, follow its normal shutdown procedure after protecting the work.
4. **Prepare the intended source once.** For a changed or ambiguous selection, correct the authorized workspace or launch choice and start a fresh interpreter or notebook kernel. Recheck §1 and use the single appropriate route in §3. Restarting with the same duplicate declarations can produce the same refusal. Restarting does not undo a previous write.
5. **Check the specific service separately.** Confirm the required role, actual operation, resource and access scope. If the desired analytical action is missing from an already available SDK client, investigate its catalogue separately.

If launch stopped before provider selection, [check the existing settings binding](03-Current-launch-settings.md#1-identify-the-existing-selection-without-changing-it). An empty file search and an empty provider lookup affect different choices.

## Related reading

- [Finding an action in the current SDK](../../01-Stratbox/01-Discovery-and-preparation/01-Current-action-discovery.md) explains why an operation may be absent from a page.
- [Work counts and execution evidence](../../01-Stratbox/05-Execution-and-evidence/01-Current-work-accounting.md) distinguishes a new call from a saved or shared result.
- [Local publication and uncertain returns](../../01-Stratbox/04-Integration-and-calculation/01-Current-quarterly-workflows.md#6-local-publication-and-uncertain-returns) covers a write whose result is still uncertain.
