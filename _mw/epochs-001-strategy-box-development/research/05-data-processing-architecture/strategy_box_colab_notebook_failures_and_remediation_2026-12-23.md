# Strategy Box notebook failures in Colab and the repair plan for Colab and Jupyter

2026-12-23 · Incident analysis and proposed changes · Analytical notebooks, CBR domain, catalog, SDK and release verification

Five of the eight distributed notebooks have saved failed Colab trials. Two enter workspace review and fail with `domain.lifecycle_rule_scope`. The CBR workbook service changes the parameter map of an already qualified alignment command. Its existing rule reference then describes a different command. Remove the redundant override in `src/stratbox/domains/cbr/common/service.py` and keep the lifecycle check strict. The other three trials stop one step earlier, when a check for whole package groups blocks selected tasks on six missing distribution checks across three packages. Select dependencies by the actual input, decoder and output writer. Installing the three packages alone would leave the catalog failure in place.

All five failures precede publisher access and calculation. Three other notebooks have no saved runtime evidence. Historical delivery, coverage and parsing failures warrant separate regression tests. This report uses saved outputs and static source inspection. The repairs and tests are proposals. No runtime, live publisher or hosted notebook was exercised during this investigation.

## Contents

1. Evidence and release identity — identify the tested code and distinguish active runs from older evidence.
2. Eight notebook dispositions — identify the first failing cell, selection and reachable work.
3. Catalog failure — trace the exception, account for the 40 affected declarations and specify the minimal change.
4. Dependency admission — select libraries by executed work and retain meaningful version checks.
5. Forms and RAR — make planning and execution respect the same available formats.
6. Review and diagnostics — preserve the primary failure, cleanup and rerun behavior.
7. Historical failures — turn older outcomes into targeted regression cases.
8. Implementation order and release — change owners, regenerate pinned clients and verify the actual delivery.
9. Acceptance matrix — reproduce failures, prove fixes and distinguish offline from live coverage.

## 1. Evidence and release identity

### 1.1 What was compared

| ID | Input | Finding and limit |
| --- | --- | --- |
| E1 | Eight active `.ipynb` documents | Inspected source, task settings, execution counts, errors, streams and stored results. All eight have 13 cells, including six code cells. Cell source matches the corresponding `examples/notebooks/` templates after joining source lines and trimming outer whitespace. Saved outputs and editor metadata were excluded from that comparison. |
| E2 | Five active documents with outputs | All select `QUICK_TEST = True`. Three stop at step 2 and two at step 3. No saved execution of steps 4–6 in these runs. No task result or diagnostic-cell rerun to inspect. |
| E3 | Three active documents without outputs | The saved copies match clean templates. Missing execution evidence cannot establish readiness, failure or prior execution followed by output clearing. |
| E4 | 88 earlier notebook copies across 12 archive groups | 49 contain output and 39 have no output. Five of the 49 contain notebook error outputs, including one interruption. More runs report failed or partial outcomes in ordinary output. The unit of counting is one saved file. |
| E5 | 96 documents in scope | Current and historical copies were counted separately. The review retained public task coordinates and normalized error classes. No raw notebook, workspace data, environment values, account identifiers or complete traces accompany this report. |

### 1.2 Which revision owns the defect

| ID | Revision | Significance |
| --- | --- | --- |
| R1 | `122772c63b79d5ab528e160f93ed20c7d7af8841` | Source selected by all eight notebooks. The two successful step-2 banners identify Stratbox `26.1222.2010`, Python `3.13.18` and automatic host policy. The three early failures do not establish those runtime versions independently. |
| R2 | `fa4a6d763533181a57c259928caadd67c26d1a18` | Audited `main` before this report. The 19-file difference from R1 covers notebook delivery, checks, generator and tests. No changes under `src/` or to `pyproject.toml`. The same runtime source explains both revisions. |

In this document numbered locations under `actions/`, `core/`, `domains/`, `sdk/` and `shared/` are relative to `src/stratbox/` at R1/R2. Other paths are repository-relative. Cell numbers refer to the displayed workflow. In this generator, steps 2 and 3 are physical cells 5 and 7, with IDs ending in `-05` and `-07`. Execution counters alone are unreliable after a rerun.

The first useful discriminator is the **earliest failed step**. Source bootstrap, package admission, construction of the catalog, publisher access, parsing, calculation and delivery are separate events. Downloading pinned application source in Colab does not establish access to a statistical publisher. The evidence does not justify changing credentials, HTTP settings, file paths, parallelism or the Python version to fix these five failures.

## 2. Eight notebook dispositions

### 2.1 Saved observations

The filenames below are the public templates in `examples/notebooks/`. Selection details come from the matching settings and `scripts/build_analytical_notebooks.py:840–874`. Step 2 emitted a user-facing `RuntimeError` for the combined dependency failure. Step 3 exposed a typed Stratbox exception.

| ID | Notebook and task | Trial request | First observed stop |
| --- | --- | --- | --- |
| N1 | `Stratbox_CBR_File_Archiver_Colab.ipynb` · `cbr_originals` | One corporate deposit workbook, `cbr.funding.dep_corp`, F03 | `cbr_originals-07`, `In[3]`. `StratboxValueError` with `domain.lifecycle_rule_scope` at `domains/lifecycle.py:180`. No acquisition. |
| N2 | `Stratbox_CBR_DBF_to_CSV_Colab.ipynb` · `dbf_csv` | Form 101, 2026-04-01 | `dbf_csv-07`, `In[3]`. Same exception and location. Step 2 also warned of unavailable compressed RAR support and continued. No DBF member was decoded. |
| N3 | `Stratbox_CBR_Escrow_Colab.ipynb` · `escrow_history` | Project finance escrow, issue 2026-06-01 | `escrow_history-05`, `In[2]`. `RUNTIME_DEPENDENCY_FAILED` for `XlsxWriter>=3.2` and `olefile>=0.47`. |
| N4 | `Stratbox_CBR_Industries_APK_Regions_Colab.ipynb` · `industry_apk` | Debt 2026-01-01 and issuance 2026-08-01 | `industry_apk-05`, `In[2]`. `RUNTIME_DEPENDENCY_FAILED` for `XlsxWriter>=3.2` and `olefile>=0.47`. |
| N5 | `Stratbox_CBR_Forms_Semantics_Colab.ipynb` · `banking_forms` | Form 101, registration number 1481, 2026-04-01 | `banking_forms-05`, `In[2]`. `RUNTIME_DEPENDENCY_FAILED` for `XlsxWriter>=3.2` and `dbfread>=2.0.7`. |
| N6 | `Stratbox_Rosstat_KEP_Indices_Colab.ipynb` · `kep2` | Local KEP2 workbook, e.g. `YYYY-MM.xlsx` | No saved output. Requires a valid input before extraction. Include only the existing route in compatibility checks. |
| N7 | `Stratbox_Frank_RG_Colab.ipynb` · `frank_rg` | User-supplied local files grouped by report family | No saved output. Verify the input inventory and archive on a controlled fixture. |
| N8 | `Stratbox_Regional_Mart.ipynb` · `regional_mart` | `ru-core-escrow`, sole online target `cbr.funding.funds_org` | No saved output. This deliberately limited trial can produce a partial edition. Full coverage needs a different input set. |

### 2.2 Consequences for triage

1. N1 and N2 fail inside the same default catalog construction despite different products, input formats and parallelism. A file-specific parser change cannot reach the failing instruction.
2. N3–N5 fail before opening the workspace. Bypassing the package check would expose the same default catalog path. That prediction follows from the shared code. Only step 2 failed in their saved outputs.
3. N6–N8 also use the default catalog on ordinary fresh review. N8 has a separate regional review branch. Its reopen branch returns early. Keep the distinction when testing.
4. The six missing checks represent `XlsxWriter` in three runs, `olefile` in two and `dbfread` in one. Each indicates that distribution metadata was unavailable to the active interpreter. The logs do not establish an incompatible installed version, a failed native import or a universal property of Colab.
5. Track RAR availability, publisher refusal, empty subject selection and incomplete editions separately.

## 3. Catalog failure in both workspace reviews

### 3.1 How a deposit workbook and a reporting form reach the same line

| ID | Trace and source owner | What happens |
| --- | --- | --- |
| C1 | `scripts/build_analytical_notebooks.py:772–796` | `review_with_status` starts a progress thread and calls `client.review` synchronously. Its `finally` stops the progress thread. The exception comes from review. |
| C2 | `sdk/notebook_client.py:432–481`, `sdk/notebook_tasks.py:84–96` | After state and directory checks, review calls `open_workspace` at line 465. This calls `DataSpace.open` at line 90. The message about checking input files covers more work than a directory check. |
| C3 | `sdk/space/api.py:45–54`, `sdk/space/session.py:193–200` | `SpaceSession` selects `catalog_snapshot()` at line 198 when the caller provides no snapshot. This precedes store setup and task-specific publication selection. `sdk/notebook_tasks.py:234–238` opens a space even for a fresh offline regional review. |
| C4 | `actions/catalog/__init__.py:6–8`, `actions/catalog/assembly.py:120–131`, `actions/catalog/domains.py:14–20,99–109` | The default snapshot loads all standard domains. CBR is first, before FNS, Minfin, Frank RG and Rosstat. The import needs a completed `DOMAIN` object. Importing the top-level package alone is a weak smoke test. |
| C5 | `domains/cbr/domain.py:34–61` | At module load, the series dictionary is built with `declare_survey(declare(record))`. The module calls `assemble_domain` at line 49. Individual series have already passed through lifecycle authoring. |
| C6 | `domains/lifecycle.py:144–189` | The saved location, line 180, checks a known rule's expected ID and the identity recalculated from its current command declaration. The same code at lines 158, 175, 185 and 188 covers different mismatches. The line number narrows this incident to the ID or identity test. |

A narrow trial selection changes the requested data work. It does not change the default catalog. Selecting a different bank, reducing `MAX_PARALLEL`, clearing local records, disabling the network or omitting the archive would leave C3–C6 intact. A custom reduced catalog could conceal broken standard definitions and change the available cross-domain routes.

### 3.2 Why the identity is stale

1. `domains/lifecycle.py:34–48,66–112` maps `command.observations.align` to `integrated_mapping`. `author_source` creates a lifecycle and `_commands` stores a `RuleRef` on the command and in the lifecycle's `qualification_rules`. For a series `S` the rule ID is `S.observations.align`.
2. `_rule_identity` uses the record ID, action ID, method, settings, applicability, **parameter contracts** and declaration identity. The last component covers lifecycle meaning plus record semantics, inputs and settings. Generated references are excluded from the lifecycle declaration identity to prevent recursion. See `actions/model/domains.py:66–71,103–128`.
3. For the 40 workbook series the authored alignment specialization has the default empty parameter mapping. The global command already accepts the shared selectors. The raw specialization and the effective callable schema are distinct.
4. `domains/cbr/common/service.py:57–78` copies the command map. Lines 70–71 replace the existing alignment specification with one carrying `parameter_contracts(('properties', 'languages', 'use'))`. The replacement carries over the previous `semantic_rules`. The lifecycle also retains the previous refs. The rule ID, method and source stay fixed. The parameter mapping has changed from empty to three entries.
5. The canonical mapping in `actions/model/immutable.py:128–145` distinguishes these values regardless of key order. At assembly the ID test still matches, while the recomputed identity corresponds to the new parameter mapping. Comparing only the two retained reference sets would miss the error because both are stale. The stronger check at line 180 correctly rejects the record.
6. `domains/cbr/common/surveys.py:16–33` and `domains/cbr/common/survey_roles.py:13–33` activate a different set of sources. They add decoding and validation without this alignment replacement. The failure does not establish a defect in the reporting-form parser or the project-finance escrow table.

### 3.3 Extent and first candidate

The following is a static census of the series in `domains/cbr/common/workbooks.py:49–93`, their manifests and constructors. It counts declarations subject to the same replacement. It does not count 40 runtime exceptions. Assembly stops on its first failing record.

| ID | Series codes | Count | Authored alignment owner under `domains/cbr/series/` |
| --- | --- | ---: | --- |
| W1 | C01, C03, C05, C09–C20, H01, H03, H04, H09–H11, F01–F09 | 30 | `_statistics.py:46–49` |
| W2 | C02, C04, C06, H02, H05–H08 | 8 | `_regional_issuance.py:68–71` |
| W3 | C07, C08 | 2 | `corporate_lending/debt_0105a.py:51–54` and `corporate_lending/issuance_0104a.py:51–54` |
| W4 | C01–C20, H01–H11, F01–F09 | 40 | All reach the unconditional alignment replacement. The physical decoder is added only for 36 layouts A, R or M. C17, C18, C07 and C08 still reach lines 70–71. |

The manifest ordering in `domains/cbr/domain.py:34–47` and `domains/cbr/series/funding/_manifest.py:12` makes `cbr.funding.budget_all` (F09) the first predicted affected workbook, ahead of the requested F03. See `domains/cbr/series/funding/budget_all.py:17–25` and the order-preserving copy in `actions/model/immutable.py:38–43`. This is a useful reproduction candidate. The captured exception itself does not name the failing record. The distinction between F07 (`cbr.funding.escrow_accounts`) and N3 (`cbr.project_finance.escrow`) also matters when assigning ownership.

**Regression boundary.** The one-commit comparison from `b21a8340752109ed691a19b852bf3f45dc12b3db` to `b76ad1e2ef02d6caa957f6604fec7eda3eb44d5c` shows exactly two added lines in `domains/cbr/common/service.py`, the replacement described in 3.2. The parent already declares the three parameters in the standard alignment action and already includes `spec.parameters` in the rule identity. The change is an ancestor of R1. This identifies the introduction of the conflicting write without assuming the entire parent release was healthy. Reversing the entire commit would also undo unrelated workbook and storage checks.

### 3.4 Minimal repair and proof that selectors survive

**Change only the redundant reassignment of `commands['command.observations.align']` at `domains/cbr/common/service.py:70–71` for the first repair.** Keep `spec` for the other declarations. Keep the final `replace(record, ...)`, decoder, extraction definitions, record profiles, `command.records.validate` and `command.observations.standardise`. Leave layouts, dates, source settings and statistical mappings intact.

| ID | Evidence | Required invariant |
| --- | --- | --- |
| A1 | `actions/commands/observations/align.py:23–32` declares `properties`, `languages` and `use`. `actions/model/parameter_profiles.py:11–17,177–178` supplies the exact same contracts to both callers. | All three remain visible even when the specialization contributes no extra parameters. Other standard parameters remain present. |
| A2 | `actions/catalog/assembly.py:82–92` builds the effective schema from the global definition. `actions/preparation/binding.py:116–121` starts runtime binding the same way. `actions/model/parameters.py:66–69` returns the left side for equal contracts. | Removing the identical second contribution preserves the accepted types and values. Assert the public schema and a real bound call, including an invalid type. |
| A3 | `actions/commands/observations/standardise.py:12–18` inherits `ALIGN.parameters`. `domains/cbr/methods/alignment/observations.py:9–16` dispatches `StatisticalTable` to `sheets.execute`. `domains/cbr/methods/alignment/sheets.py:177–187` reads `context.parameters` and selects full or partial evaluation. | Keep individual and full alignment working on a native table. Verify property subsets, language selection, intended use and idempotent application. |
| A4 | `sdk/machine.py:322,410` exposes effective parameters and raw specialization details at different points. | Document the expected disappearance of three duplicate **raw** entries. Consumers should read the effective schema for calls. Check introspection before any further deduplication. |
| A5 | `actions/catalog/validation.py:410–420` verifies producer membership and exact rule references. `actions/catalog/assembly.py:53–73` compiles routes, rules, statistics, contracts and transitions. | Verify a complete default snapshot and its derived projections after repairing the first failure. Reaching line 181 alone is insufficient. |

When a domain genuinely needs a narrower contract, finalize it in its source constructor **before** `author_source`. Re-author a changed declaration intentionally with its own profile and verify the new references. Keep assembly pure. Never silently regenerate every rule at import, drop parameters from the identity, clear references, suppress the exception or add notebook-specific exclusions. These shortcuts allow a rule for different statistical meaning to pass validation.

### 3.5 Smallest reproductions to run during implementation

Use a fresh interpreter with the selected source on the import path and existing test dependencies. The first probe needs no workspace, input file, publisher or catalog injection.

```python
from stratbox.actions.catalog import catalog_snapshot

snapshot = catalog_snapshot()
assert "cbr.funding.budget_all" in snapshot.domains.domains["cbr"].series
assert snapshot.identity
assert catalog_snapshot().identity == snapshot.identity
```

In a separate focused unit test, isolate the faulty transformation before full catalog assembly. Keep this as a test of the **unchanged** authored command where the service adds no narrower contract.

```python
from stratbox.domains.cbr.common.service import declare
from stratbox.domains.cbr.series.funding.budget_all import BUDGET_ALL

key = "command.observations.align"
before = BUDGET_ALL.commands[key]
after = declare(BUDGET_ALL).commands[key]
assert after.semantic_rules == before.semantic_rules
assert after.parameters == before.parameters
assert after == before
```

At R1 the second probe is expected to expose equal references but differing parameters. The first should reproduce the catalog failure. After the repair run both and iterate the equivalent checks across all W1–W3 definitions. Also construct a deliberately stale parameter-only replacement and require assembly to reject it. Both reproductions await execution.

## 4. Dependency admission by input, operation and writer

### 4.1 Why step 2 fails before choosing a file

`sdk/notebook_client.py:275–289` reads the request, records the selection and runs `_validate`. At lines 188–210 it projects the task into extras, calls `inspect_requirements`, then records all checks. The task catalog already handles local mode, some task options, the regional profile and reopening in `sdk/analytical/catalog.py:79–109`. The remaining selection is too coarse for actual execution.

| ID | Owner | Current behavior and consequence |
| --- | --- | --- |
| D1 | `pyproject.toml:10–23` | Python >=3.11. The `notebooks` extra supplies `packaging>=23`. The `excel` extra bundles `openpyxl>=3.1` with `XlsxWriter>=3.2`. `excel-legacy` bundles `xlrd>=2.0.2`, `xlwt>=1.3` and `olefile>=0.47`. `dbf` includes `dbfread>=2.0.7`. These are useful installation groups. |
| D2 | `sdk/analytical/catalog.py:11–16,147–271` | `EXTRA_MODULES` expands `excel` into both engines and `excel-legacy` into `xlrd` and `olefile`. It already omits `xlwt`. The task list selects groups even for single-issue trials. |
| D3 | `sdk/notebook_requirements.py:16–23,26–64,134–194` | `installation_extras` prepends `notebooks`. `inspect_requirements` creates a check per selected group member, reads the active source or installed metadata, resolves markers and constraints and checks prerequisites. Only the RAR branch currently reduces severity for a mixed choice. |
| D4 | `core/runtime/dependencies.py:68–109` | `distribution(name)` raises `PackageNotFoundError` before module lookup, origin validation or import. The mapped reason is `missing_distribution`. A bare module copied into the working directory is neither necessary nor an appropriate remedy. |
| D5 | `sdk/notebook_diagnostics.py:62–92` and `scripts/build_analytical_notebooks.py:694–758` | Failed checks clear readiness. One failure receives a specific code, multiple failures produce `RUNTIME_DEPENDENCY_FAILED`. Colab prints a suggested command from failed rows. The hint follows the overbroad selection, so it also recommends packages that can be irrelevant to the trial. |

The earlier archived revision `1fdc2e8` already has both Excel engines and the same legacy and DBF groups in `sdk/analytical/catalog.py:11–14`. Its `sdk/notebook_client.py:109–121` and `sdk/notebook_requirements.py:59–81` checked groups before the newer combined error presentation. The broad groups predate the short trial settings.

Retain the aggregate report. Losing the second failing row would just create another restart. Change the set of checks that can block the selected work.

### 4.2 What actually consumes the disputed libraries

| ID | Evidence in the selected execution path | Admission implication |
| --- | --- | --- |
| D6 | `domains/cbr/series/project_finance/escrow.py:17` declares XLSX and HTML. `sdk/analytical/history/naming.py:8–10,33–40` distinguishes those carriers. `domains/cbr/methods/tables/project_finance/parser.py:18` uses openpyxl. `domains/cbr/methods/rendering/products.py:42–49,100,134–137` calls `domains/cbr/products/project_finance/workbook.py:10–15` with pandas and openpyxl. | For the managed escrow XLSX product keep the dataframe stack and openpyxl. Historical HTML does not imply a legacy Excel container. No direct XlsxWriter or OLE requirement follows from this route. |
| D7 | `domains/cbr/series/corporate_lending/debt_0105a.py:13–16` and `issuance_0104a.py:13–16` declare XLSX. Their parsers at `domains/cbr/methods/tables/corporate_lending/{debt,issuance}/parser.py:13–16` use OOXML and openpyxl. `sdk/analytical/history/industry.py:197–231` selects `cbr.industries.workbook`. `domains/cbr/methods/rendering/industries.py:3,16,43` and `industry_records.py:27–31,52–56` use openpyxl. | N4 selects two independent histories. Keep their calendars separate. No legacy Excel gate and no XlsxWriter gate for these histories. |
| D8 | `domains/cbr/methods/rendering/products.py:124–133` builds selected form sheets with pandas. `domains/cbr/products/reporting_forms/output.py:131–151` constructs and saves an openpyxl workbook. `sdk/analytical/forms/appearance.py:8–17` and `sdk/space/results/reuse.py:108–119` read version metadata for cache keys and tolerate a missing XlsxWriter distribution. | Keep the actual writer and its inputs. Reading a nullable version for reuse does not require successful import of the package. Avoid changing reuse identities during this incident fix. |
| D9 | `actions/commands/dbf/decode.py:11–17` dispatches through `core/commands/decoding.py:21–22` to `core/formats/dbf.py:142–161`. `core/formats/dbf_lossless.py:120,252–259` supplies the stream reader. `domains/cbr/methods/tables/reporting_forms/extraction.py:13–15` accepts `DbfEvidence`. `sdk/space/acquisition/dbf.py:136–168` restores verified CSV plus companion evidence. | Test both paths for managed form 101 with `dbfread` unavailable. Block only a path that calls the separate `core/formats/dbf.py:39–51` helper using `core/formats/dbf_bytes.py:20–24`. |
| D10 | `sdk/analytical/forms/dbf_delivery.py:134–142` submits `command.dbf.export_csv`. `core/formats/tabular_export.py:8,43–64` uses the internal `DBFReader`. | N2 generates a technical CSV and preservation evidence. It does not need a workbook writer or the separate convenience reader. Test lossless restoration, including field widths and encoding. |
| D11 | `core/formats/spreadsheets/workbook_input.py:67–95` requests `olefile` on the OLE branch. `core/materials/inspection.py:91–100` treats an unavailable compound reader as an inspection finding. | Require OLE support when selected legacy decoding actually needs it. Keep optional inspection separate from mandatory decoding. An unexpected container must first pass the source format contract. |
| D12 | `domains/rosstat/methods/rendering/monthly.py:31–34,62,124` uses openpyxl. `actions/products/regional_mart/periods/workbooks.py:263–267,385` uses XlsxWriter. `actions/products/regional_mart/pilot/excel.py:27–32,72–88` writes with XlsxWriter and verifies via openpyxl. | N6 and N8 have different writer requirements despite sharing the `excel` group. Preserve XlsxWriter for the regional product, including its short trial. |
| D13 | `domains/cbr/products/corporate_lending/sors/rendering.py:13,65–79` uses XlsxWriter for optional SORS workbook rendering. `sdk/analytical/sors.py:68–122` handles a records edition separately. | Retain the dependency for that renderer. N4 is a different product. Do not introduce an XLSX requirement for a records-only calculation just because the renderer exists. |

Verify imports, method resolution, execution and serialization with the disputed packages absent. Defer any unrelated renderer imports until use. If a selected branch still needs a package, add a reproducer and declare the requirement there.

### 4.3 Target matrix for the eight clients

Every row keeps the notebook bootstrap and its `packaging` check. `HTTP` below means `requests` and `urllib3` when the data request permits remote work. Source bootstrap is independent. `Dataframe` means NumPy and pandas. Installation groups can remain available.

| ID | Current groups beyond `notebooks` in ordinary online mode | Mandatory for the selected work | Conditional or excluded from this request |
| --- | --- | --- | --- |
| N1 | `http` | HTTP for online acquisition | Stored originals and ZIP transfer alone need no workbook decoder. |
| N2 | `http, rar` | HTTP if needed, internal DBF reader, ZIP support for ZIP members | Compressed RAR only for a branch that must unpack it. Preserve technical products and valid local alternatives. |
| N3 | `http, dataframe, excel, excel-legacy` | HTTP if needed, dataframe, openpyxl for the workbook | Remove unconditional `xlsxwriter`, `xlrd` and `olefile`. `records_only=True` reads compatible local records, disables source and record writes, still builds the XLSX. |
| N4 | `http, dataframe, excel, excel-legacy` | HTTP if needed, dataframe, openpyxl | Remove the same three unconditional checks for declared OOXML histories. Keep independent debt and issuance outcomes. |
| N5 | `http, dataframe, excel, dbf, rar` | HTTP if needed, dataframe, openpyxl, applicable internal DBF or retained evidence path | Drop unconditional `xlsxwriter` and `dbfread` once D8–D9 pass. Apply N2's archive rule. |
| N6 | `excel` | openpyxl for local XLSX processing | Do not require XlsxWriter or HTTP. The missing input message should name the required month or filename. |
| N7 | None | Local inventory, family checks, ZIP delivery | Preserve the minimal dependency set. Do not add a spreadsheet dependency for transporting files. |
| N8 | `http, dataframe, excel, excel-legacy, rar` for the period profile | XlsxWriter for the selected edition, dataframe and openpyxl for applicable preparation and checks, HTTP for selected online targets | Select legacy and archive readers by actual preparation inputs. The pilot has separate rules. A limited online target does not remove local inputs from scope. |

`sdk/analytical/history/escrow.py:82–118,182–184` separates `save_originals`, `save_records` and `records_only`. In particular, excluding the source from storage is different from excluding the source from acquisition. Keep the distinction in planning, dependency selection and test assertions. An existing-result reopen should follow its own path without requesting the original production stack.

### 4.4 Concrete SDK change

1. **Define one projection in `sdk/analytical/catalog.py`.** Preserve `TaskSpec.installation_extras` for packaging. Add a request-level projection that returns ordered, deduplicated requirements with fields for group, module, distribution, purpose, necessity and applicable branch. Use a small immutable tuple or dataclass. Model actual operations such as OOXML read, openpyxl write, regional write, legacy workbook decode, internal DBF read and compressed RAR extraction. Avoid a new execution framework.
2. **Resolve in two passes.** Before opening a workspace, evaluate task, mode, network policy, profile, options, reopen, source formats and requested product. Check only unconditional needs and known alternatives. During review, refine unknown formats from the permitted inventory or listing. If the carrier is only established after acquisition, check the selected decoder before its first use. Reuse the inspected material. Never fetch an asset twice to select a library.
3. **Implement module-level inspection in `sdk/notebook_requirements.py`.** Let a request-specific entry point project selected rows through the existing `_requirements` and `_check_module` functions. Keep the full-extra inspector for explicit inventory checks. Reject unknown pairs and preserve markers, project association, constraints, origin and loaded-version checks, bootstrap failures and prerequisite ordering. Do not duplicate version constants in task definitions.
4. **Preserve failure semantics.** Missing mandatory requirements block the affected work. A check deferred until input selection must be resolved before execution of that branch. Unused modules need no import. An alternative with no capable reader is unavailable with a reason. Independent proven branches may continue under the task's partial-result policy. A blocked prerequisite cannot yield a false ready status.
5. **Use the same decision everywhere.** Connect `sdk/notebook_client.py:_validate` and `review`, `sdk/notebook_diagnostics.py:record_requirements`, the generated client and the separate startup checks. Include resolved task options in admission invalidation. Changing mode, profile, formats, selection or reopening must invalidate the previous plan when relevant. Report the package, minimum version, reason and the exact operation needing it.
6. **Keep environments under user control.** The Colab suggestion at `scripts/build_analytical_notebooks.py:748–755` should mention only actionable mandatory packages. Give a separate instruction for a loaded-version conflict or failed origin check. Never install packages automatically. Jupyter should use the existing approved kernel and give a precise missing-capability report offline.

## 5. Reporting forms and compressed RAR availability

### 5.1 A warning that can become a real execution failure

Only N2 saved the compressed-RAR warning. The next step ran and failed in catalog assembly. The text confirms reduced capability. It does not distinguish an absent Python package, a missing extractor, a failed fixture, a timeout or a restricted subprocess. N5 stopped during package admission, so no successful RAR capability can be inferred for it.

`sdk/notebook_client.py:206–210` currently makes a RAR check mandatory when the selected preference set is exactly `{'rar'}`. `sdk/notebook_requirements.py:188–194,238–268` can mark a failure optional and tests a known compressed RAR5 member in a bounded subprocess. `core/formats/archives/members.py:225–265` distinguishes the reader from its system extractor. Preserve that probe and its bounded failure reasons. A successful import alone does not demonstrate decompression.

The default order remains `('rar', 'zip', 'dbf')` in `sdk/analytical/forms/reporting_forms_originals.py:21–28`. The optional warning does not by itself alter that order. In `sdk/analytical/forms/exports.py:514–545` a known asset is used as selected, and an unresolved coordinate can take the first preferred format. Lines 209–234 advance alternatives on `http.not_found`. `sdk/analytical/forms/banking.py:139–164` likewise fixes a known format and changes a direct candidate on a missing response. A successfully received compressed RAR can therefore fail later, even though setup mentioned ZIP and DBF. A published alternative for this exact issue has not been demonstrated by the saved run.

### 5.2 One decision per form, date and revision

Introduce a shared selection helper in `sdk/analytical/forms/`, for example `format_selection.py`. Inputs are ordered allowed formats, required effects, verified local evidence, published or otherwise authorized candidates, reader status, source revision and policy. Return a decision with chosen evidence, whether extraction is required, remaining permitted alternatives and a reason per exclusion. Keep requested preferences separate from the resolved decision. Do not silently rewrite the user's options or discard an issue from expected coverage.

| ID | Situation | Required behavior |
| --- | --- | --- |
| F1 | An exact verified product, accepted observation set or complete technical CSV and companion can satisfy the request | Check the allowed reuse policy, digest, selected subjects, edition and effects first. Use the existing evidence without reopening an archive. A new request to persist the original still needs proof of that original. |
| F2 | Local ZIP or direct DBF admitted, compressed RAR unavailable | Accept the usable carrier if it matches the coordinate and policy. No reader probe is necessary for an explicit ZIP/DBF-only choice. Preserve local conflict and supersession errors. |
| F3 | Several equivalent authorized online carriers exist | Preserve the user's order among capable alternatives. Prefer a usable ZIP or DBF when the higher-ranked RAR requires an unavailable decoder. Record the exclusion. Keep exact source and member provenance. |
| F4 | Only compressed RAR can provide the requested rows | Report a missing extraction capability for that coordinate before needless work when known. If compression becomes known only on inspection, fail that branch there. Never label the issue unpublished, empty or successfully converted. |
| F5 | RAR-only preference but an already verified local result suffices | Defer the hard extractor requirement until the plan establishes that it must unpack a RAR. Do not add ZIP or DBF outside the user's allowed selection. Retain the current hard failure for a genuinely required extraction. |
| F6 | Copying an archive as bytes, reading a stored member, or unpacking a compressed member | Model these separately. Byte retention needs no extractor. Member access still needs a capable reader and all inventory checks. Permit a stored member only when the reader actually supports it. |
| F7 | 403, corrupted archive, changed digest, ambiguous issue or rejected manual input | Keep the original refusal or integrity failure. Do not turn it into a missing-format fallback, silently use an older revision or manufacture a mirror. A 404 can trigger only the already permitted alternative policy. |

Apply the helper consistently in `sdk/space/planning/review.py:190–261`, `sdk/analytical/forms/inputs.py:176–230`, `managed_dbf.py:141–173`, `exports.py` and `banking.py` in the same forms package. Use the same result for review and execution, revalidating evidence when it changes. Preserve the conversion and integrity checks in `sdk/space/acquisition/dbf.py:136–168`. Deduplicate probes by runtime and reader state within a review. Re-evaluate after a changed kernel or changed capability. A different carrier may have a different digest and cannot borrow provenance from another one.

## 6. Review, diagnostics and recovery

### 6.1 Identify the component that failed

The current message covers an entire workspace check. In `sdk/notebook_client.py:432–481`, the review marks a general plan stage, calls the opener, then handles launch and storage exceptions specifically. A domain exception is re-raised after cleanup. `shared/errors/definitions/domain.py:15` describes `domain.lifecycle_rule_scope` without a schema for the record or command. The displayed exception therefore offers little guidance beyond its code.

| ID | Owner | Proposed change |
| --- | --- | --- |
| G1 | `domains/lifecycle.py:144–189` and `shared/errors/definitions/domain.py` | Keep the typed code and declare a bounded context schema. Distinguish publication conflict, missing unclassified rule, wrong rule ID, stale identity, conflicting definition and lifecycle reference-set mismatch. Include only validated identifiers for domain, record, command and rule where available. Do not serialize settings, locals or full exception objects. |
| G2 | `sdk/notebook_client.py:review` | Mark an explicit catalog phase before the default space opens. Use the standard cached snapshot already needed by that path, or record the phase at its actual creation. Avoid a second assembly and preserve any explicit snapshot and reopen semantics. Record the exact safe failure category before cleanup. |
| G3 | `sdk/notebook_client.py:182–185,304–371,432–502` | Preserve existing state guards, idle checks, reset, close and lease release. Ensure any failed review clears readiness, result references and pending transfers. Keep the primary diagnostic through cleanup and prevent a later Run All cell from replacing it with a generic review error. |
| G4 | `scripts/build_analytical_notebooks.py:767–833` and `sdk/notebook_diagnostics.py` | Keep the progress worker's `finally`. On a failed step 3, steps 4–5 should direct the user to the saved reason. Step 6 must work after either step 2 or step 3 using stored data only. It must not open a connection, read settings, rebuild the catalog or retry execution. |
| G5 | `sdk/notebook_tasks.py:159–195,254–293` | Label workspace review, task preflight, discovery and execution separately. Actual task preflight can occur in step 4, with optional discovery. Step 3 alone cannot certify that a specific issue will be downloadable or decodable. |
| G6 | `sdk/notebook.py:156–188` and task result views | Preserve execution outcome, numerical coverage, publication status, retained artifact verification and delivery as separate observations. Show counts of requested, reused, completed, failed and unattempted coordinates. A saved product may have incomplete coverage. |

On an internal catalog failure, the short message should identify the stage and public error code, state that statistical processing did not start and direct the operator to a corrected source revision. On a missing required package, identify the consuming operation and whether a different existing kernel or a restart is appropriate. On an unusable archive, identify the form, issue and supported local choices.

### 6.2 Colab restarts and offline Jupyter

In `scripts/build_analytical_notebooks.py:276–296,323` an existing source directory is accepted only with the matching in-memory `_STRATBOX_HOSTED_TREE` marker and tree digest. A kernel restart can discard that marker while retaining the directory. Re-running the suggested sequence can then lead to `SOURCE_INCOMPATIBLE`. This risk follows from source inspection.

1. For a first online trial, use a fresh hosted runtime, one notebook per session, and run in order. Automatic public source retrieval is conditional on a supported online mode, automatic HTTP policy and no preview, reopen or publication resume. An empty offline runtime cannot fetch the source.
2. Where a package is genuinely required, show the next safe recovery step. If a restart loses the marker, re-establish verified source in a fresh temporary location through the normal pinned bootstrap when policy allows. Alternatively explain the clean-runtime or verified local-source route. Avoid trusting an existing directory merely because its name contains the revision. Preserve data independently of runtime source.
3. For an isolated Jupyter trial, start from an available trusted source tree and existing kernel. Keep the trial preview default. Set both `RUN_MODE` and `NETWORK` to `"offline"` for the disconnected case. Review local inputs and switch `PREFLIGHT_ONLY` off only for an allowed execution. Preview controls execution and publication. Network permission is a separate setting.
4. An operator can run diagnostic cell 6 in the same live kernel after a failure, even if Run All stopped. Keep executed copies private. A saved output cannot restore a lost interpreter state.

## 7. Historical failures and what to retest

A completed cell can report a failed task. This review includes streams, outcome summaries and diagnostics. Repeated codes may describe the same event. Keep file counts, explicit request counts and textual occurrences separate.

### 7.1 Publisher access and incomplete delivery

Ten of the 88 older files contain `http.forbidden`, a rendered HTTP 403 indication or its older `http.status_403` spelling. In the archived `cbr_originals` run pinned to `1fdc2e8`, the summary explicitly reports **four refused responses and zero requests skipped after denials**, with a partial outcome. In the earlier `03bc303` set, refusals also appear in forms, technical export, industry, escrow and regional outcomes. Other copies show successful or partial runs. The evidence cannot establish why the publisher refused a request or predict its availability now.

| ID | Distinction to keep | Implementation and test direction |
| --- | --- | --- |
| H1 | An actual 403 versus a suspended request that was never sent | Preserve `core/materials/acquisition.py:142–149,170–186` and `sdk/notebook.py:162–181`. Count transport responses once even when several logical requests consume them. Report skipped work separately. Reuse an accepted local copy when permitted and show that freshness is unconfirmed. |
| H2 | A 404, server error, failed discovery index or incomplete calendar | Keep issue-specific absence separate from index availability. A failure to list publications cannot close a window. Do not equate an unauthorized response with missing data. Preserve bounded retries only where the existing policy permits them. |
| H3 | Some verified files versus an empty or corrupt result | Preserve independent successes where partial delivery is permitted, itemize gaps and fail when no required result survives. A corrupt local input remains a processing failure. A successful export of one date does not certify all requested dates. |

Exercise `tests/integration/space/test_cbr_access.py:40–89`, `test_dbf_availability.py:43–110` and `test_history_index_outage.py:23–151` in the same directory. Reproduce with deterministic provider responses and counters first. A subsequent live check should use one approved public target. Respect publisher controls and record any refusal.

### 7.2 Data interpretation, evidence and publication

| ID | Earlier evidence | Correct next action and boundary |
| --- | --- | --- |
| H4 | `cbr.escrow_table_unresolved` in an older partial escrow run at `f34551c` | `domains/cbr/methods/materials/project_finance.py:27–44` can emit the code during HTML capture. `domains/cbr/methods/tables/project_finance/extraction.py:79–96` can emit it when no valid table survives. Record carrier, issue, capture stage, candidate count and a bounded header-rejection reason. Check caption date, merged headings, shifted columns, duplicates and the XLSX path independently. Recover the exact authorized issue before changing a parser. |
| H5 | `forms.no_selected_observations` in an older run also reporting refusals | `sdk/analytical/forms/banking.py:307–339` already distinguishes publisher unavailability, issue processing failure, missing selection and strict coverage. Regress all four. An absent bank after a successful decode and an unavailable source require different messages. |
| H6 | 27 textual occurrences of `cbr.form_flow_period_required` in one old forms output | Trace issue, form, period rule and interval. `domains/cbr/common/issues.py:50–108` scopes the standard year-to-date derivation to eligible form 102 dates. `domains/cbr/methods/interpretation/reporting_forms.py:33–62,131–146` distinguishes measures. Test year boundaries and explicit intervals. Do not extend 102 rules to 803 or use this historical finding to reinterpret the active 101 trial. |
| H7 | `source_state.capacity_exhausted` in the old forms output | `core/storage/source_state/errors.py:5–11` exposes dimension, current, required, projected and limit. Surface these bounded quantities. Test retention and rollback under a small quota before considering any limit change. No evidence supports deleting history. |
| H8 | `source.evidence_required` in earlier industry and escrow notebooks | At `actions/model/contracts.py:148–150` the guard can require typed material semantics. Reproduce the passage of material identity, issue, provenance and accepted references through local import, producer output and cold replay. Fix a missing producer handoff if reproduced. Keep the guard. |
| H9 | `journal.publication_failed` in an earlier KEP run | `core/execution/acceptance/engine.py:279–285` distinguishes failed and unknown acceptance and preserves cause references. Verify the journal limit, primary failure and physical effect independently before retry. A missing receipt cannot justify a blind second publication. This calls for shared infrastructure regression checks only. |
| H10 | A historical `internal.error` and one `KeyboardInterrupt` | Preserve a bounded stage and cause reference for internal errors. Test cancellation, cleanup and resumable evidence separately. The saved classes are insufficient to assign a new parser defect or a duration limit. |

Use `tests/integration/standard_routes/test_escrow_historical_html.py:53–155`, `tests/integration/space/test_banking_forms_reuse.py:142–245,313–342,377–426`, `tests/core_target/test_source_state_retention.py`, `tests/core_target/test_journal_diagnostic_failure.py` and `tests/integration/standard_routes/test_product_publication_failures.py` as existing anchors. Open a product change for an older symptom only after a failing current fixture or reproducible current run identifies the responsible layer.

## 8. Implementation order and delivery of the fixed revision

### 8.1 Proposed sequence of small changes

| ID | Dependency and owner | Implementation boundary | Completion evidence |
| --- | --- | --- | --- |
| P0 | Baseline, before fixes | Add the two probes in 3.5, a parameter-only mutation test and the N3–N5 missing-distribution fixtures. Use sanitized synthetic inputs. Capture R1 failures in isolated processes so a failing import cannot prevent other diagnostics. | A saved baseline distinguishes step-2 admission from step-3 catalog failure. The mutation test still rejects stale meaning. |
| P1 | P0, CBR workbook service | Remove the two conflicting lines identified in 3.4. Keep lifecycle and producer validation unchanged. Extend workbook activation, effective schema and cold-route tests. | The default snapshot, CBR domain and all other domains load. Forty services retain valid references. Public alignment selectors work through real binding. |
| P2 | P0, SDK task metadata and requirement inspection | Implement section 4's projection. Preserve full installation groups, mandatory origin and version checks, and independent errors. Add absent-module and positive-control fixtures for genuine writers. | N3–N5 can reach workspace review in their minimal supported environments. N8 still reports a missing required XlsxWriter. |
| P3 | P1–P2, forms planning and acquisition | Share the decision in section 5 across technical conversion and statistical forms. Reuse accepted evidence before requiring a decoder. Preserve source, effect and format restrictions. | Review and execution agree for ZIP, direct DBF, mixed, RAR-only, retained and damaged inputs. No futile extra transfers or silent scope reduction. |
| P4 | P1–P3, error registry, client and generator | Separate catalog, data access, preflight, processing and delivery diagnostics. Retain the first failed stage, close resources and adjust restart guidance. | Step 6 explains every injected failure without performing I/O. No stale result or write after failed setup. A corrected retry succeeds in a clean session. |
| P5 | P1–P4, integration fixtures | Exercise N1–N8 and H1–H10 against the repaired revision. Extend the existing tests at the actual failing owner where needed. Keep historical cases separate from the five startup incidents. | Each route has a verified output or an expected bounded negative result. List any remaining unavailable historical input explicitly. |
| P6 | P5, client release | Commit the tested runtime and generator first. Generate the trial set with that immutable commit. Validate clean clients, refresh the separate checks, compare archive members and test the delivered copies. | Eight clean clients, one matching trial ZIP and six separately identified check notebooks all refer to the approved source. Record offline and hosted results independently. |

Start with P1. P2 can proceed independently in isolated dependency tests. Both are needed before evaluating the five data routes.

### 8.2 Why a core commit alone cannot repair the distributed notebooks

The notebook's settings contain `REVISION`. `scripts/build_analytical_notebooks.py:573,836–837` embeds and verifies the expected pin in the startup code. Lines 917–937 embed it again in `metadata.stratbox.revision`. A saved copy targeting R1 keeps asking for R1 even after `main` moves. Editing just the settings value breaks the agreement between those locations. Regenerate the files from the same builder, preserve the filenames, and replace trial copies with the newly qualified set while preserving private logs separately.

The existing `examples/notebooks/Stratbox_Notebooks_26.1223.zip` is a client artifact. The next delivery should contain only the eight clean notebook members. Do not package executed copies, logs or installed libraries. The generator can write the ZIP from the same files at `scripts/build_analytical_notebooks.py:1059–1069`. Check each extracted member byte-for-byte against its corresponding file, and record the archive digest for the new version.

### 8.3 Close two release verification gaps

1. **Trial versus standard clients.** `scripts/build_analytical_notebooks.py:933–965,1072–1081` defaults to `trial=False`. `scripts/package_analytical_release.py:86–101` calls the builder without a variant and compares notebook JSON and the README. A trial set intentionally differs. Add an explicit validated variant parameter to the comparison and its callers. Compare to the regenerated **same** variant. Test that passing the other variant fails. Keep `scripts/release_qualification.py:22–73` checks for clean metadata, IDs, empty outputs, null counts and one revision. Do not solve the mismatch by dropping the comparison.
2. **Actual notebook execution.** `tests/integration/notebook_tasks/test_build_analytical_notebooks.py:105–166` verifies bounded settings and reversibility. That test executes the settings cell. Existing deeper tests exercise other fixture selections. For example, the banking assertion at lines 648–655 uses form 135, while N5 requests 101. Add an isolated run of each exact trial configuration through the real review, task and result cells. Inject data providers or fixture inputs at the public boundary, keeping catalog construction and dependency inspection real. Check both the generated files and the extracted ZIP copies.

The separate `examples/notebooks/checks/00_Start_Here.ipynb` uses `installation_extras(key, local=not HOSTED)` and a combined `inspect_requirements(groups)` before its catalog and offline-space probes. Treat this as a broad inventory until it uses the same task and profile projection. Present required, optional and deferred capabilities per task. The combined inventory must not prevent a minimal offline catalog check. Refresh its source revision and the other five check notebooks in `examples/notebooks/checks/`. Keep those examples outside the eight-client ZIP. Their success cannot replace an execution of N1–N8.

## 9. Acceptance matrix for the repaired release

All checks below are pending implementation and execution. Record revision, variant, interpreter, admission decisions, first failed stage, selection, transport counts, outputs and coverage. Use synthetic fixtures or authorized public inputs. Keep detailed logs private.

### 9.1 Catalog and admission invariants

| ID | Test setup | Required result | Existing anchor or proposed addition |
| --- | --- | --- | --- |
| T01 | Start a new process, import the CBR domain, build the full standard snapshot, open and close a temporary offline data space. Repeat in another process. | All five domains, all compiled routes and all producers validate. Same inputs give a stable identity. No network request or injected substitute snapshot. | `tests/unit/domains/test_lifecycle_passports.py` and a new cold-process integration test. |
| T02 | Enumerate 65 CBR series in 12 families, including all 40 workbook bindings. Compare pre-service and final alignment specs. | 40 correct alignments, 36 workbook decoders, four explicit exceptions to decoder activation. Preserve survey coverage and record profiles. | `tests/unit/cbr_catalog/test_source_bindings.py:14–24`, `test_workbook_activation.py:6–34`. |
| T03 | Change just one parameter contract after authoring. Also change settings, lifecycle scope, producer and rule target independently. | Stale commands fail with the right reason. A legitimate re-authored change gets a new identity. A retargeted rule cannot pass. | `tests/unit/domains/test_authored_lifecycle.py:39–52`, `test_catalog_rule_closure.py`. |
| T04 | Exercise effective schema lookup, bound `standardise` and `align`, quantity-only and full evaluation, a second pass and an invalid selector type. | All selectors remain callable. Existing worksheet fixture keeps native `1250.5`, aligned `1.2505`, date `2026-06-30` and share `0.1`. Repeat alignment keeps the same result identity. Invalid types fail. | Extend `tests/integration/standard_routes/test_cbr_worksheet_goals.py:69–106` from direct evaluation to public bound calls. |
| T05 | Remove metadata and block imports of `xlsxwriter`, `olefile` and `dbfread` in a clean fixture process for N3–N5. Also test absence of `xlrd` for OOXML. | Selected clients finish verified fixture work. No accidental import occurs in discovery, catalog construction, rendering or verification. Check behavior against both source and installed metadata branches where supported. | `tests/integration/notebook_tasks/test_kernel_requirements.py:15–60` and new request-specific cases. |
| T06 | Remove openpyxl for a required writer, XlsxWriter for N8, the required reader for an admitted legacy workbook or `dbfread` for its actual helper. | The relevant operation fails explicitly. Unrelated paths remain usable. A blocked prerequisite cannot be reported as ready. | `tests/integration/notebook_tasks/test_dependency_report.py:67–197`. |
| T07 | Simulate missing metadata, wrong version, stale loaded module, shadowed origin, failed import, broken project metadata and two independent missing mandatory libraries. | Preserve distinct reasons, safe suggested action and all independent failures. Step 6 works with no reread. No automatic installation. | Same dependency tests plus `test_generated_notebook_cells.py:389,700`. |
| T08 | Change formats, profile, online policy, options or reopening after review. Attempt to run without re-review, then repeat review. | Refuse stale execution. Recompute the applicable requirements once for the new selection. Reopen verified results without the production reader and writer stack. | `sdk/notebook_client.py:304–357,438–449,491–503` and generated cell tests. |

### 9.2 Product-level tests using the actual trial settings

| ID | Positive fixture | Failure or repeat check | Required evidence |
| --- | --- | --- | --- |
| N1 | Serve one F03 workbook from a controlled provider. Select only `cbr.funding.dep_corp`. | Repeat with reuse, explicit validation and a 304. Separately return 403. | One initial payload, exact bytes in `originals`, unchanged reference after 304, explicit refusal on 403. No unrelated downloads or fabricated records. |
| N2 | Form 101 dated 2026-04-01, direct DBF and ZIP variants. Include leading zeros and a decimal token. | Test F1–F7, corrupt companion, no reader, two dates with one refusal and a completely denied run. | Technical CSV paired with `.preservation.json`. Field ordering, encoding, values such as `001` and `0001.20` and member digest survive. No empty successful bundle. |
| N3 | Escrow 2026-06-01 with controlled XLSX. Repeat with all four combinations of `save_originals` and `save_records`. | Where records were saved, remove source access and rebuild with `records_only=True`. Also test no compatible record and a historical HTML fixture. | One requested issue. Only requested retained layers, a verified Wiki book and matching figures from record replay. No source fetch or original reconstruction during replay. |
| N4 | Debt 2026-01-01 and issuance 2026-08-01, each with published total and calculated APK. | Run each family alone and both together, then deny one requested issue. | For a complete fixture expect four family/measure books. Check published versus derived provenance and distinct dates. Retained derived tables belong in `records`, formatted outputs in `wiki`. Preserve only qualified successes when partial delivery is permitted. |
| N5 | Form 101, 2026-04-01, registration 1481 plus a control subject. Run from raw DBF, ZIP and the verified N2 technical pair. | Try absent subject, all downloads refused, invalid local material and a conflicting newer edition. Add 135 reuse and 102 flow tests separately. | Verify selected subject, issue and values in the resulting workbook. No control-subject leakage. No second archive request on verified local replay. Distinguish the H5 states. |
| N6 | Load a known existing local KEP2 monthly fixture and repeat review after supplying it. | Missing month, missing file and XlsxWriter absent. | Correct month, declared workbook and requested optional outputs or a useful input message. No network request or domain redesign. |
| N7 | Provide two versions of an allowed local report family with archive-only cleanup. | Repeat after removing the requested family, with unrelated files still present. | Correct inventory, selected bytes and archive contents. Original files unchanged. No unexpected publisher access or destructive cleanup. |
| N8 | Run the exact short profile and sole online target, then run a separate complete offline fixture. | Missing regional writer, denied target, locally available inputs and an incomplete period. | At most the approved online target is queried for data. Limited coverage is disclosed. Verify actual books, edition, periods and input coverage. Only the complete fixture can establish full output coverage. |

Use `tests/integration/notebook_tasks/test_build_analytical_notebooks.py:249–321,446–506,574–680,684–733,857–923` for existing fixtures and product assertions. Keep fixture values separate from real publisher figures. Add matching 101 data for N5. In `tests/integration/space/test_banking_forms_reuse.py:328–339` a 135 technical pair already satisfies a later RAR preference with no HTTP calls. Exercise the same principle through the notebook admission layer, where a strict early RAR probe can currently preempt it.

### 9.3 Runtime, failure and delivery checks

| ID | Exercise | Release condition |
| --- | --- | --- |
| T09 | Inject a catalog error after a previous good review. Continue executing remaining cells, then run diagnostics twice. | Original code and stage retained. No work starts, no stale files offered, workspace closed, progress stopped, lease released, zero additional I/O from diagnostics. |
| T10 | Run the eight trial clients in separate clean interpreter processes. Cover supported Python 3.11, 3.12 and 3.13 kernels, including the observed 3.13.18 environment when available. | Record actual versions tested. A test of settings or a simulated Colab flag is labeled as such. A hosted run is recorded only when actually executed in Colab. |
| T11 | Cold hosted bootstrap, same-session repeat, lost marker with retained files, modified tree and unavailable bootstrap network. | Only the intended pinned public source is admitted. No trust based on the directory name. Explain recovery distinctly from dependency, domain and publisher errors. |
| T12 | Disconnected Jupyter preview and execution from available sources with network forbidden. Include local records, technical evidence, absent inputs and an existing result. | No attempted external calls or installer. Preview produces no task publication or download. Local execution uses only approved inputs. Reopen verifies existing output without recomputation. |
| T13 | Run H1–H10 with fixture failures, cancellation and repeated execution. | A refused response, local pause, failed parser, incomplete data, unknown publication and interrupted work remain distinguishable. Confirmed effects survive a failed report or retry without duplication. |
| T14 | Build the regular and trial variants separately, compare the released notebook JSON, extract the ZIP, rerun the delivered trial set and validate the separate checks. | Exactly eight distinct trial tasks. Matching pin in all locations, clean cells, no outputs or private material, exact member bytes. A mixed revision, modified cell or wrong generator variant is rejected. |
| T15 | After deterministic checks, perform a bounded hosted trial with an available public source and record its actual result. | Report source bootstrap, catalog readiness, remote availability, processing, coverage and delivery separately. An HTTP refusal can verify error handling but cannot qualify a successful online data route. |

Existing isolation and lifecycle checks include `tests/integration/notebook_tasks/test_generated_notebook_cells.py:158,389,412,511,530,561,619,700` and `test_source_delivery.py:12–48`. Run affected tests in a cold environment before the full suite. Representative local commands for the future implementation follow.

```bash
python -m pytest -q tests/unit/domains/test_authored_lifecycle.py tests/unit/domains/test_catalog_rule_closure.py tests/unit/domains/test_lifecycle_passports.py
python -m pytest -q tests/unit/cbr_catalog tests/integration/standard_routes/test_cbr_worksheet_goals.py
python -m pytest -q tests/integration/notebook_tasks tests/integration/space/test_banking_forms_reuse.py tests/integration/space/test_dbf_availability.py
python -m pytest -q tests/integration/space/test_cbr_access.py tests/integration/space/test_history_index_outage.py tests/integration/standard_routes/test_escrow_historical_html.py
python scripts/check_release_integrity.py
python scripts/check_internal_imports.py
python -m pytest -q
```

### 9.4 Decision rule for closing the incident

Close the two startup defects when the repaired default catalog passes positive and negative checks, all five exact requests get past their former failure points in the intended environment, and genuinely missing capabilities still block only the work that needs them. Qualify product behavior separately with the eight fixture runs and the delivered ZIP. Report live access and isolated Jupyter verification independently. Until those executions are recorded, the established result is the diagnosis and repair plan, with external availability and end-to-end execution still open.
