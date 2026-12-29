# Install and invoke Stratbox

Stratbox requires Python 3.11 or later. Install the package into the interpreter that runs the caller. Register the prepared interpreter with Jupyter before distributing notebooks. The base package imports domain and standard command metadata without optional numerical or workbook engines.

```sh
python -m pip install 'stratbox[http,dataframe,excel]'
```

Select extras for the actual work. `http` supplies Requests transport; `dataframe` supplies pandas/numpy; `excel`, `excel-legacy` and `excel-binary` supply workbook engines; `dbf`, `rar`, `pdf` and `documents` supply additional formats. `sors-restoration` supplies the coupled numerical solver dependencies. A provider satisfying a neutral interface can replace a built-in environment service.

## A prepared Jupyter kernel

Install from an approved index or build a dedicated environment from the checked-out project.
For all eight clients run these commands once in that environment.

```sh
python -m pip install '.[notebooks,http,dataframe,excel,excel-legacy,dbf,rar]' ipykernel
python -m pip check
python -m ipykernel install --user --name stratbox --display-name "Stratbox (Python 3.11+)"
```

Install a working extractor if compressed RAR inputs are required. Open one clean notebook,
select the kernel, set a persistent data root and use Run All. A normal installation
by name requires no adjacent files. Download [individual clients](../../examples/notebooks)
without forwarding a saved execution history.

A launcher can set `STRATBOX_HOST_POLICY` to `offline`, `routed_only` or `auto`.
An explicit value also disables hosted provisioning. The interpreter owner can bind
`STRATBOX_APPROVED_BUILD` to the exact value of
`stratbox.shared.build.implementation_identity()` established during qualification.
An unapproved build stops before the data root opens. The launcher owns these settings.
Use platform controls for restrictions on arbitrary Python programs.

## Invoke a scenario

```python
from pathlib import Path
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material

original = Material(Path('statistics.json').read_bytes(), 'application/json', 'fns.sme')
with StrategyBox() as box:
    result = box.invoke('scenario.series.refresh', target='fns.sme',
        inputs={'material': original, 'issue': '2026-11-10'})
    if result.outcome != 'succeeded':
        raise RuntimeError(result.diagnostics)
    dataset = result.output('dataset')
    print(dataset.source_id, len(dataset.rows), dataset.identity)
    result.close()
```

An explicitly supplied input selects the corresponding entrance. It does not require acquisition. The same scenario can observe and acquire a source when those steps are requested. Runtime settings, providers and destinations remain application configuration.

Use [source routes](../current-how/independent-domain-data-routes.md) for scientific scope, [SDK execution](../current-how/action-session.md) for concurrency and result lifetime, and the [offline CLI example](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/examples/source_route.py) for arbitrary supplied source files.

From a checkout, install `-e '.[test]' build` and run `python scripts/local_release_check.py`. The command checks ownership and links, runs the complete local test suite, builds wheel/source archives and verifies isolated installed imports and exact packaged resources.
