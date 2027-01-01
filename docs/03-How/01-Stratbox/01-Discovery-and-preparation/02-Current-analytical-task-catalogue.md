# Finding an analytical task and checking its options

**Look up the task, then choose the caller.** For `escrow_history`, a standalone workspace offers a ZIP by default. A data space prepares an XLSX workbook even when the caller supplied a valid ZIP choice. A Windows form has its own controls and library version.

This guide describes the Python definitions in Stratbox `26.1229.1437` at `8dd5bc5f`. It covers local inspection and optional preparation in an existing data space. The examples stop before preflight or submission. They describe the expected results from these definitions. Check the copy loaded in your process before using the counts or interpreting a saved choice.

## Contents

1. Find a task when action search gives no answer.
2. Read the eight entries and choose a set of parameters.
3. Check what survives in a managed plan.
4. Distinguish the regional pilot from a period edition.
5. Match a Windows choice to the correct library.
6. Stop safely and decide what still needs checking.

## 1. Find a task when action search gives no answer

Start in a Python environment that already has the library. Run the first two lines separately if the import path is in doubt.

```python
import stratbox
print(stratbox.__version__, stratbox.__file__)

from stratbox.sdk.analytical.machine import analytical_task_catalog

entries = analytical_task_catalog()
tasks = {item["id"]: item for item in entries}
print(len(entries), len(tasks))
for name, item in tasks.items():
    print(name, item["output"], item["coverage"])
```

Expect `8 8`. The function returns a tuple of dictionaries in one call. It does not need a workspace, an output directory or an open connection. Use the module path shown for this revision. The shorter `stratbox.sdk` import exposes other facilities but does not export this function. If import or catalogue construction fails, resolve the [library and environment](../04-Integration-and-calculation/01-Current-quarterly-workflows.md#12-preview-and-invoke-through-the-sdk) first. There is no valid empty search result in that case.

Use `tasks.get("escrow_history")` for an exact name. A missing key after a successful call means this task list has no such spelling. For example, `scenario.regional_mart.pilot` is an **action** associated with a task. Find the task under `regional_mart`. To inspect an action itself, use [action discovery](01-Current-action-discovery.md). Its 192 standard definitions have four kinds. Passing `kind="analytical_task"` to `StrategyBox.discover` fails with `sdk.kind_invalid`.

### Why seven example roles can lead to eight functions

In the source example `notebook_tasks.py`, `task_request` builds one primitive request. It returns before preparation and execution. Caller parameters override matching defaults. Only `target=None` keeps the listed target. Read the actual request before attributing a result. The example helpers are source routes. Check [which copy you have](05-Current-library-copy.md) before assuming they are installed.

| Example role | Primitive action and default target, if present | Function to look for in the task examples |
| --- | --- | --- |
| `frank_rg` | `scenario.series.refresh` for `frg.express.portfolios` | `preview_frank_directory` then `apply_frank_directory` |
| `banking_forms` | `scenario.series.refresh` for `cbr.reporting_forms.f101` | `export_banking_forms` |
| `cbr_originals` | `scenario.archive.originals` | `archive_original_sources` |
| `dbf_csv` | `operation.dbf.export_csv` | `export_dbf_batch` |
| `kep2` | `scenario.kep2.render` for `rosstat.kep2.monthly` | `run_kep2_task` |
| `industry_apk` | `scenario.analysis.prepare` for `cbr.corporate_lending.debt_apk` | `export_industry_histories` |
| `escrow_history` | `operation.observations.history` for `cbr.project_finance.escrow` | `export_escrow_history` |

Two roles share a refresh action, leaving six distinct actions. The directory route has two functions, bringing the function count to eight. The SDK's eighth **task** is `regional_mart`, with no role in this map. One successful refresh of form 101 cannot confirm a request for forms 101 and 102. For a managed task also check the [output role and directory permission](../06-Edition-and-delivery/05-Current-shared-publication.md#1-check-what-the-sender-could-publish).

For the two Frank RG functions, [inspect the proposed file changes](../02-Collection-and-decoding/03-Current-Frank-RG-archives.md#can-a-different-revision-of-the-same-issue-be-removed) before relying on a choice of report. The example helper can propose a move with its default options.

Follow the example result to the [originals and DBF archives](../06-Edition-and-delivery/06-Current-selected-archives.md), [banking form workbooks](../08-Recipient-verification/01-Current-banking-form-results.md#did-the-example-receive-every-original), [escrow history](../08-Recipient-verification/04-Current-escrow-history.md#which-issue-did-the-example-reuse) or [monthly KEP2 sheet](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#which-kep2-rows-survived-the-monthly-sheet).

## 2. Read the eight entries and choose a set of parameters

The output column is a classification. The coverage column tells you which population to investigate in a result. Neither reports which files you already have.

| Task ID | Output | Coverage | First choice to check |
| --- | --- | --- | --- |
| `cbr_originals` | `originals` | `source_assets` | Select source IDs. Even though a ZIP filename is checked on both routes, managed collection can return a report and counts without producing the standalone ZIP. |
| `frank_rg` | `originals` | `report_inventory` | A standalone request names an input directory. Managed intake supplies it and requires `archive_only`. |
| `dbf_csv` | `technical` | `form_issue_members` | Choose issues and source formats for file conversion. Saving originals or DBF files as publication roles requires a data space. |
| `banking_forms` | `wiki` | `form_issue_subjects` | Choose distinct codes from 101, 102, 123, 135, 802 and 805. Saving models or originals requires a data space. Managed output forces `zip_output=False`. |
| `industry_apk` | `wiki` | `source_periods` | Key explicit issues by selected family, `debt` or `issuance`. Managed output forces `zip_output=False`. |
| `escrow_history` | `wiki` | `source_layouts` | Check the issue list, geographic basis and chosen output together. See §3. |
| `kep2` | `wiki` | `indicator_formats` | Standalone input requires an XLSX file. Supply a `YYYY-MM` issue or use that filename stem. The managed route resolves the source. |
| `regional_mart` | `wiki` | `regional_edition` | Select the calculation before interpreting the dates. See §4. |

Read the outer `parameters` for a standalone `AnalyticalWorkspace`. For a managed task start with `managed["parameters"]` and check `managed["forced"]`. Each field describes its type, default and scope. Check optional `required` and `choices` entries. Scope describes the role of a field, such as content, presentation, execution or transfer. Some fields apply only in combination.

```python
escrow = tasks["escrow_history"]
standalone = escrow["parameters"]
managed = escrow["managed"]
fields = managed["parameters"]
print(standalone["output_format"])
print(managed["forced"])
print(sorted(standalone.keys() - fields.keys()))
print(sorted(fields.keys() - standalone.keys()))
```

Each side lists 13 fields. The first difference is `original_inputs`, `output_format`, `source_inputs`. The second is `records_only`, `save_originals`, `save_records`. The space controls the input addresses and fixes the format. A form generated from the count alone could offer the wrong three controls.

For environment questions, `installation_extras` names package groups, `local_extras` projects them for offline mode and `optional_dependencies` names modules from declared groups. The managed requirement check can add `packaging` and skip the legacy Excel group for history. Reading a list gives no evidence that the modules are installed or that a file can be opened.

## 3. Check what survives in a managed plan

This optional example assumes `space` is an **already open**, authorized local `DataSpace` with the standard products. If you have only the catalogue, use the expected results below and skip the calls. Opening a space can create directories and write routing information even when the data root exists.

```python
implicit = space.prepare("escrow_history")
archive = space.prepare("escrow_history", output_format="zip")
book = space.prepare("escrow_history", output_format="xlsx")
print(dict(archive.arguments))
print(implicit.digest == archive.digest == book.digest)

extra = space.prepare("escrow_history", include_originals_in_zip=True)
print(dict(extra.arguments))
print(extra.digest == book.digest)
```

Expect `{'output_format': 'xlsx'}` and `True` for the first pair of prints. The managed route validates the supplied choice and then fixes the format before calculating the digest. From that plan alone you cannot recover whether the caller asked for ZIP.

The extra plan retains `include_originals_in_zip=True` alongside the fixed format. Expect `False` for the last comparison. The additional argument changes the input to the digest. The workbook route has no ZIP to receive the originals. Keep the requested choices if you need to explain substitutions later.

For an existing result, [check the dated escrow measures and the selected territories](../08-Recipient-verification/04-Current-escrow-history.md). A ten-sheet workbook can satisfy different numbers of obligations on different dates.

### Where a choice can fail

| Request on the same task | What to expect | Next check |
| --- | --- | --- |
| `output_format="csv"` | Preparation raises `ValueError` with `Invalid output_format.` | Fix the choice. Only a valid supplied format can be replaced in this example. |
| `original_inputs=None` | Preparation refuses the address key even with an empty value. | Omit the key. Check how the authorized space selects inputs. |
| `regions_mode="custom"` alone | The choice can pass preparation. The calculation rejects an empty selection if reached. | Supply a sequence of distinct published region names. |
| `records_only=True` with a nonempty `accepted_issues` | Preparation refuses the additional input. | Choose one basis for the history. Check the available managed records separately. |
| `records_only=True`, `save_originals=True`, `save_records=True` | All three can appear in the plan. The records-only calculation switches both saves off. | Do not count on new originals or records from that calculation. |

For these simple task requests the digest represents the task and its logical arguments. Preparation leaves many omitted defaults out of the argument list. A plan also carries `binding`, `catalog_identity` and `placement_identity`. A reopened session has a new binding even at the same root. An old plan can fail with `space.binding_changed`. Prepare again in the intended session after reviewing the choices. To change one field, start from the task name and the full intended selection. A prepared plan cannot take amendments.

## 4. Distinguish the regional pilot from a period edition

```python
regional = tasks["regional_mart"]
periods = regional["managed"]
print(regional["action"]["id"], regional["modes"])
print(periods["default_profile"], sorted(periods["profiles"]))
print(periods["modes"])
```

| Question | Standalone pilot | Managed period edition |
| --- | --- | --- |
| What did I find? | `scenario.regional_mart.pilot` with profile `regional-mart-pilot-1` | Default `ru-macro` for a new selection. Other period profiles are `ru-core` and `ru-core-escrow`. |
| What modes are advertised? | `offline` | `update`, `offline`, `refresh`, `rebuild` |
| Which inputs matter? | Escrow balances, small and medium enterprise counts and territorial office counts | The listed targets are the union for that profile. The calendar narrows the active set. Both extended profiles include project finance. `ru-macro` also includes industry. |
| What do I supply? | `data_root`, `date_from` and `date_to` are required. You can select geography. | The space supplies the root. Choose the profile and period controls. The period parameter list has no geography selector. |
| Is partial delivery allowed by default? | `False` | `True` |

There is a separate **managed pilot** path. Although the period list omits the pilot, an explicit `profile="regional-mart-pilot-1"` switches preparation to the pilot fields. Both dates are required. The space supplies the root. Missing either date yields `Both pilot dates are required.` Using the same task name and getting three workbooks would still leave the calculation ambiguous.

### Why can the same plan cover another month?

In the open space from §3, `dict(space.prepare("regional_mart").arguments)` is empty. The period calculation resolves the calendar later. For a fresh selection without a snapshot, the default `as_of` is the current date at UTC+03. The default `date_to` is the last day of the preceding month.

| Date used for selection | Default last month end | Is June included? |
| --- | --- | --- |
| 30 June 2026 | 31 May 2026 | No |
| 1 July 2026 | 30 June 2026 | Yes |

To compare two editions, check the resolved profile, `as_of`, end date and selected inputs. An explicit end must be a closed month end between 31 December 2019 and 31 December 2199. A supplied start may be 31 December 2019 or 1 January 2020. Both retain the December comparison. An ISO date such as `2026-01-01` can pass initial parsing as a start and still fail the period rule.

For replay, a compatible pinned regional input snapshot supplies omitted profile and calendar values. The territory registry must match. Changing that profile or calendar, or adding an external archive folder, conflicts with the pin. A fresh request for the same dates can select a different revision of an input.

## 5. Match a Windows choice to the correct library

Strategy Box Windows `0.2.1` at `152986be` specifies Stratbox `26.1221.2053`. Use the earlier core at `e16defe2` for this comparison. Its analytical catalogue also lists eight tasks. The Windows execution client uses a separate `analytical_task` branch to read them. The full local operation list uses three of them for forms, plus a separate diagnostic operation.

| Windows scenario ID | Analytical task |
| --- | --- |
| `scenario.atomic.cbr_file_collector.collect` | `cbr_originals` |
| `scenario.atomic.escrow.history.export` | `escrow_history` |
| `scenario.atomic.regional.mart.build` | `regional_mart` |

The earlier regional descriptor refers to `scenario.regional_mart.build`. The later one refers to `scenario.regional_mart.pilot`. Use the Windows scenario ID above to look for a case. In the escrow form, the refresh control selects a mode. Sending `refresh` as a task parameter instead fails the Windows parameter check. Selecting offline originals conflicts with refresh. The three managed escrow switches in §2 are absent from this earlier task definition.

For a [Windows escrow request](../../04-Desktop/04-Local-history-and-restart/01-Current-local-continuity.md#2-offline-escrow-history-and-early-refusal), check the visible output choice, mode and destination. The form uses the standalone contract. Do not apply a later managed substitution to explain a ZIP selected there. These version comparisons establish no compatibility for a mixed installation.

## 6. Stop safely and decide what still needs checking

If you only needed names and fields, stop at the catalogue. If you also prepared a plan, compare its arguments with your intended selection. A refused preparation can be corrected without searching for a run created by that call. A prepared plan reserves no edition and establishes no input availability.

- **Before a new run**, identify the selected source revisions, required coverage, allowed access and expected outputs. A data-space preflight can inspect local holdings. With `discover=True` it can also contact publication indexes. That is a separate access decision.
- **After an attempted run**, keep the original run ID and evidence. Both `run` and `submit` can start work. A standalone workspace can create state and an output directory before a task rejects an argument. An existing receipt can also be reused on some managed paths. Check the [retained result](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md) or [Desktop case](../../04-Desktop/04-Local-history-and-restart/01-Current-local-continuity.md) before repeating work.

## Related reading

- [Verify a Frank RG directory archive](../02-Collection-and-decoding/03-Current-Frank-RG-archives.md).
- [Interpret a banking form result](../08-Recipient-verification/01-Current-banking-form-results.md).
- [Check a particular product edition](../06-Edition-and-delivery/01-Current-product-editions.md).
