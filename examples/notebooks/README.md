# Stratbox analytical notebooks

Target core revision: `c64158c68505ac68db5b946d10ec2bc4e6668e75`.

## [Regional mart](Stratbox_Regional_Mart.ipynb)

Open a clean notebook in Python 3.11+ with the required libraries available. In Jupyter use a trusted Git source configured by the host. A blank `SHARED_DIRECTORY` selects the shared default. To override it, enter a directory in your private copy. Choose Run All. Use one session per task. Hosted Colab can fetch the pinned public sources on a fresh online run. Leave the address blank there. Use `NETWORK="cbr"` for Bank of Russia access, `"offline"` for local data only or `"registered"` for all supported publishers. In Colab set `ARCHIVE_FOLDER` to an optional Tabularium checkout or a folder of historical CSVs. Use `NETWORK_TARGETS` to retry named sources while keeping all eligible local inputs. Set `COVERAGE_ZIP = True` for a verified three-book ZIP with coverage.json. Use `PREFLIGHT_ONLY` to review the plan without importing those files. Monthly, quarterly and annual books share a snapshot. Flows require complete periods. The final sheets cover SMEs. The last cell can rebuild the snapshot offline.

## Source and calculation notebooks

Open one notebook in Google Colab or local Jupyter, adjust Settings, and run the cells in order. `MAX_PARALLEL` defaults to 4, or 12 for the original workbook archiver. Reduce it on a constrained host. A preflight summary precedes execution. The notebook reports HTTP 403 responses separately from local skips. After repeated denials, check access before retrying or provide local data. Colab raises on failed runs after diagnostics. Partial deliveries remain available. The optional STRATBOX_DATA_ROOT sets the local Colab root. Set `PREFLIGHT_ONLY = True` to skip processing and downloads. For source clients, `DISCOVER = True` allows publisher index requests during preflight. `REUSE = "missing"` fills gaps. Choose `"validate"` to check current publisher data. `FILE_PREVIEW_LIMIT` limits displayed paths without changing delivery or download selection. `EXTRACTED_NAMING = "dated"` distinguishes repeated extracted DBF filenames across dates. `SHOW_PROGRESS` enables live progress. `PROGRESS_DETAIL` accepts `compact`, `standard` or `detailed`. `PROGRESS_POLL_SECONDS` controls the display refresh interval.

| Task | Notebook | Required inputs | Products | Mode details |
| --- | --- | --- | --- | --- |
| `frank_rg` | [Stratbox_Frank_RG_Colab.ipynb](Stratbox_Frank_RG_Colab.ipynb) | Registered source folders by report family | Selected original reports, selection report and optional CSV | All modes use local files. `expected_families=None` selects all 14 families. Supply a tuple of exact family IDs for a subset |
| `cbr_originals` | [Stratbox_CBR_File_Archiver_Colab.ipynb](Stratbox_CBR_File_Archiver_Colab.ipynb) | Fixed catalog workbook URLs or retained copies. For one source, set `source_ids=("cbr.funding.dep_corp",)` | Original workbooks and collection report | Use validate to recheck available files. Offline and rebuild use local inputs |
| `escrow_history` | [Stratbox_CBR_Escrow_Colab.ipynb](Stratbox_CBR_Escrow_Colab.ipynb) | Publisher, retained copies or local workbooks by issue. For example, select `issues=("2026-06-01",)` | Ten-sheet XLSX | Index discovery gives an observed inventory. Explicit issues give a fixed selection. Offline and rebuild use local or retained inputs |
| `industry_apk` | [Stratbox_CBR_Industries_APK_Regions_Colab.ipynb](Stratbox_CBR_Industries_APK_Regions_Colab.ipynb) | Publisher, retained copies or local workbooks by series. Set dates per series in `issues` for a fixed comparison | APK and total debt and issuance books | Offline and rebuild use local or retained inputs |
| `kep2` | [Stratbox_Rosstat_KEP_Indices_Colab.ipynb](Stratbox_Rosstat_KEP_Indices_Colab.ipynb) | Local KEP2 XLSX. Use YYYY-MM.xlsx or set `issue` for KEP2.xlsx | Monthly XLSX and optional CSV | Specify the issue for replay. Set `ORIGINAL_NAMING="month"` to publish the workbook as YYYY-MM.xlsx |
| `dbf_csv` | [Stratbox_CBR_DBF_to_CSV_Colab.ipynb](Stratbox_CBR_DBF_to_CSV_Colab.ipynb) | Publisher index, retained copies or local RAR, ZIP or DBF files. Use the displayed source folder | Readable CSV files with preservation sidecars and a collection report | `dates_override=("2026-04-01",)` replaces the bounds and `form_codes=("101",)` selects one form. With index discovery, set `probe_missing_selected_forms=True` to check every selected form and date |
| `banking_forms` | [Stratbox_CBR_Forms_Semantics_Colab.ipynb](Stratbox_CBR_Forms_Semantics_Colab.ipynb) | Publisher, retained copies or local form files. For `135-20261101.dbf`, set form `135` and both date bounds to `2026-11-01` | Form-specific XLSX books and forms report | Offline and rebuild use local or retained inputs. Use `subjects_by_form` for exact namespaced registrations. Export forms 134 and 803 through DBF to CSV |

`update` follows the selected reuse policy. `refresh` requests originals again. `offline` and `rebuild` use explicit or retained originals without network access. A compressed RAR requires an external extractor. The banking notebooks test that capability and allow ZIP and direct DBF inputs when it is unavailable. The DBF client keeps verified CSV pairs across access gaps by default. Use `allow_partial=False` for closed, complete coverage. Keep `strict=True` to block invalid conversions. Use ISO dates for date filters. Discovery can leave the coverage denominator unknown.

Set `OPEN_RUN_ID = None` for a new run, or enter a saved Run ID in Settings to reopen it. Opening uses the original task and data root. Results shows execution, coverage and delivery independently, with measured work and currently verified files. Use the displayed paths for manual download if a browser transfer fails.

Opening verifies a saved run without publishing it or starting a replay. To publish a saved run, set `RESUME_PUBLICATION = True` with its exact `OPEN_RUN_ID` and review the workspace again. The shared location must allow publication. `PREFLIGHT_ONLY = True` skips publication and downloads. Reset both run settings before starting a new calculation.

## One data root and optional downloads

Jupyter requires the selected shared folder. Working copies and journals are private to the user and task. Check publication status, Run ID and `PUBLISHED_PATHS` before closing. A preview or a local calculation alone does not confirm delivery. Keep addresses out of distributed notebooks.

Colab uses `/content`. Jupyter publishes into the selected shared folder. Workspace previews source folders under `originals/`. For a manual delivery, create the required folder if absent and put the files directly inside it before Run. Online deliveries create their own folders and keep publisher filenames by default.

`ORIGINAL_NAMING="original"` keeps the supplied name. For dated publications, choose `year`, `month` or `day` for `YYYY`, `YYYY-MM` or `YYYY-MM-DD`. The `prefix-year`, `prefix-month` and `prefix-day` presets use a source-specific prefix. For example, `ORIGINAL_NAMING="prefix-month"` and `ORIGINAL_PREFIX="escrow"` publish `escrow-2022-07.xlsx`. Choose a precision that separates issues and use the default source-specific prefix when several series share one folder. Date presets require a publication date of the requested precision. For a per-source choice, set `ORIGINAL_NAMING = {"cbr.project_finance.escrow": "month"}`. Other sources keep their names. Manual uploads stay in place.

The task routes publisher bytes to `originals/`, technical conversions to `readables/`, source-specific tables to `records/` and finished products to `wiki/`. Escrow records use `records/russia/authorities/cbr/project-finance/YYYY/YYYY-MM-DD.csv` regardless of the workbook naming preset. The `_registry/` folder holds registries. The `universe/` folder is for the integrated database. Colab storage is temporary.

Set `DOWNLOAD_ZIP` to package the saved selection. For a folder, set `ZIP_FOLDER` to its relative path. Use `ZIP_MEMBER_IDS` for a subset of the full relative paths in that folder. Use `KEEP_OPEN=True` to inspect `workspace.folder(ZIP_FOLDER).members` interactively. After the transfer finishes, call `download_session.close()`. Use `close_workspace()` after an interactive run. The default releases the root automatically.

## Save and reopen a Colab run in another session

1. Wait for tasks and downloads to finish. Close any interactive workspace. Record the task, run ID, core revision and absolute `DATA_ROOT`.
2. Save the complete closed data root including hidden state and registries to durable storage outside the space. Verify file checksums. A product download alone cannot restore the run.
3. Restore the complete root in a fresh session and set `DATA_ROOT` to its location. Use the matching source tree, set `OPEN_RUN_ID` and run the cells in order. Compare the ID and the checksums of the verified products.
