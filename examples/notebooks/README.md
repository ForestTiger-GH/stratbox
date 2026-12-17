# Analytical notebooks

All eight clients pin [the same Stratbox revision](https://github.com/ForestTiger-GH/stratbox/commit/f34551c2e73af490e87064817b7bc48951f689e2). The notebooks contain no outputs. Open a fresh runtime, review Settings and execute the cells in order. Jupyter uses the installed package by default. Colab can install the pinned revision online. For offline installation, supply a matching wheel and its dependencies.

| Task | Colab | Jupyter |
| --- | --- | --- |
| Regional workbooks | [Open in Colab](https://colab.research.google.com/github/ForestTiger-GH/stratbox/blob/main/examples/notebooks/Stratbox_Regional_Mart.ipynb) | [Stratbox_Regional_Mart.ipynb](Stratbox_Regional_Mart.ipynb) |
| CBR escrow history | [Open in Colab](https://colab.research.google.com/github/ForestTiger-GH/stratbox/blob/main/examples/notebooks/Stratbox_CBR_Escrow_Colab.ipynb) | [Stratbox_CBR_Escrow_Colab.ipynb](Stratbox_CBR_Escrow_Colab.ipynb) |
| CBR banking forms | [Open in Colab](https://colab.research.google.com/github/ForestTiger-GH/stratbox/blob/main/examples/notebooks/Stratbox_CBR_Forms_Semantics_Colab.ipynb) | [Stratbox_CBR_Forms_Semantics_Colab.ipynb](Stratbox_CBR_Forms_Semantics_Colab.ipynb) |
| CBR DBF to CSV | [Open in Colab](https://colab.research.google.com/github/ForestTiger-GH/stratbox/blob/main/examples/notebooks/Stratbox_CBR_DBF_to_CSV_Colab.ipynb) | [Stratbox_CBR_DBF_to_CSV_Colab.ipynb](Stratbox_CBR_DBF_to_CSV_Colab.ipynb) |
| CBR industries and agriculture | [Open in Colab](https://colab.research.google.com/github/ForestTiger-GH/stratbox/blob/main/examples/notebooks/Stratbox_CBR_Industries_APK_Regions_Colab.ipynb) | [Stratbox_CBR_Industries_APK_Regions_Colab.ipynb](Stratbox_CBR_Industries_APK_Regions_Colab.ipynb) |
| CBR original workbooks | [Open in Colab](https://colab.research.google.com/github/ForestTiger-GH/stratbox/blob/main/examples/notebooks/Stratbox_CBR_File_Archiver_Colab.ipynb) | [Stratbox_CBR_File_Archiver_Colab.ipynb](Stratbox_CBR_File_Archiver_Colab.ipynb) |
| Rosstat KEP2 | [Open in Colab](https://colab.research.google.com/github/ForestTiger-GH/stratbox/blob/main/examples/notebooks/Stratbox_Rosstat_KEP_Indices_Colab.ipynb) | [Stratbox_Rosstat_KEP_Indices_Colab.ipynb](Stratbox_Rosstat_KEP_Indices_Colab.ipynb) |
| Frank RG reports | [Open in Colab](https://colab.research.google.com/github/ForestTiger-GH/stratbox/blob/main/examples/notebooks/Stratbox_Frank_RG_Colab.ipynb) | [Stratbox_Frank_RG_Colab.ipynb](Stratbox_Frank_RG_Colab.ipynb) |

## Share a data root

The local wheel installer reads a sibling `release.json` when present. Check the printed version and origin in every session.
A preview closes the root. Rerun Workspace before running a task. After processing and downloading, call `close_workspace()` before opening the same directory in another kernel. The regional notebook manages its own context.

## Check the result

- Use `PREFLIGHT_ONLY = True` to inspect the plan. A preview cannot confirm publisher access or a successful build.
- A 403 indicates an access refusal. A locally suspended request contributes to the separate skip count. Check access from the runtime before retrying. Keep the same data root to reuse verified inputs. Choose `NETWORK = "offline"` for local work.
- For a regional retry set `NETWORK_TARGETS` to the required source identifiers. Local inputs remain available. `COVERAGE_ZIP = True` exports the verified books and coverage report together.
- Check the coverage and verified files of every partial delivery. For the regional workbooks, inspect `result.manifest["rejected"]` for excluded originals.
- The DBF client uses `strict=True` to protect conversion quality and `allow_partial=True` to keep verified pairs across gaps. Set `allow_partial=False` for a closed and complete selection.
- Colab reports failed, cancelled and unresolved runs as errors after displaying diagnostics. The variable `result` remains available for inspection when a run receipt was created.

## Preserve results

Colab runtime storage is temporary. Keep the [entire closed space](../../docs/current-how/notebook-task-routes.md#51-move-completed-state-between-sessions) including the hidden state and registries. A product download contains only the selected outputs. Choose an existing local data root in Settings or through the `STRATBOX_DATA_ROOT` environment variable.

See [data reuse](../../docs/current-how/data-reuse.md) and [regional coverage](../../docs/current-how/regional-mart.md) for the selection rules. The generation script is [build_analytical_notebooks.py](../../scripts/build_analytical_notebooks.py).
