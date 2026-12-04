"""Build the seven Colab clients against one exact public source revision."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from runpy import run_path
import textwrap
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


DEFAULT_PARALLELISM = run_path(str(
    Path(__file__).resolve().parents[1] / 'src/stratbox/shared/execution.py'
))['DEFAULT_PARALLELISM']

TASKS = {
    'frank_rg': (
        'Stratbox_Frank_RG_Colab.ipynb', 'Frank RG report archive', '', False,
        'Place report files in one directory and set `input_dir`. The default preserves the input files.', '''
        "input_dir": str(BASE_DIR),
        "cleanup_mode": "archive_only",  # archive_only, copy_latest, rename_remove_old
        "confirmation": None,  # Exact preview code required for rename_remove_old
        "zip_compression": "stored",  # stored or deflated
        "include_report_in_zip": True,
        "show_catalog": True,
        "max_files": 1000,
        "max_archive_gib": 16,
        '''),
    'cbr_originals': (
        'Stratbox_CBR_File_Archiver_Colab.ipynb', 'Bank of Russia original workbooks', 'http', False,
        'Collect selected original workbooks into one ZIP. `None` selects the fixed workbook URLs in the catalog.', '''
        "source_ids": None,  # Or a tuple of exact catalog source IDs
        "allow_partial": True,
        "archive_filename": "CBR Collected Files.zip",
        '''),
    'escrow_history': (
        'Stratbox_CBR_Escrow_Colab.ipynb', 'Bank of Russia escrow history',
        'http,dataframe,excel,excel-legacy', False,
        'Export ten escrow measures across territories. Empty date bounds select available history.', '''
        "date_from": None,  # For example "2025-01-01"
        "date_to": None,
        "regions_mode": "latest",  # latest or custom
        "custom_regions": (),  # Exact territory labels from the publications
        "revision_policy": "reject",
        "output_format": "zip",  # zip or xlsx
        "include_originals_in_zip": True,
        "output_basename": "Escrow Accounts",
        "allow_partial": True,
        '''),
    'industry_apk': (
        'Stratbox_CBR_Industries_APK_Regions_Colab.ipynb', 'Bank of Russia industry and APK histories',
        'http,dataframe,excel,excel-legacy', False,
        'Export debt and issuance workbooks. Originals for both families are collected before extraction.', '''
        "date_from": "2019-02-01",
        "date_to": None,
        "series": ("debt", "issuance"),
        "industry_codes": ("apk", "total"),
        "include_metadata": False,
        "geography_policy": "latest",  # latest, strict or as_of
        "geography_date": None,  # YYYY-MM-DD for as_of
        "revision_policy": "reject",
        "allow_missing_values": True,
        "zip_output": True,
        "archive_filename": "CBR_Industries_APK_Total.zip",
        '''),
    'kep2': (
        'Stratbox_Rosstat_KEP_Indices_Colab.ipynb', 'Rosstat KEP2 monthly indices', 'excel', False,
        'Upload a KEP2 workbook and set `source`. A filename such as `2026-09.xlsx` supplies the issue month.', '''
        "source": str(BASE_DIR / "2026-09.xlsx"),
        "issue": None,
        "output_filename": "rosstat_output.xlsx",
        "include_evidence": True,
        "include_metadata": True,
        "include_csv": False,
        '''),
    'dbf_csv': (
        'Stratbox_CBR_DBF_to_CSV_Colab.ipynb', 'Bank of Russia DBF to CSV', 'http,rar', True,
        'Export technical CSV and field descriptions. `form_codes=None` selects discovered numeric forms.', '''
        "date_from": "2023-01-01",
        "date_to": "2028-01-01",
        "dates_override": None,  # For example ("2026-11-01", "2026-10-01")
        "form_codes": None,  # For example ("101", "102", "802")
        "probe_missing_selected_forms": False,
        "format_preference": ("rar", "zip", "dbf"),
        "series_dir_name": "regulatory-reporting",
        "include_year_dir": True,
        "default_text_encoding": "cp866",
        "encoding_overrides": {},  # Keys: (form, YYYY-MM-DD, DBF member name)
        "strict": True,
        "keep_source_archives": False,
        "zip_compression": "deflated",
        "originals_dir": None,
        '''),
    'banking_forms': (
        'Stratbox_CBR_Forms_Semantics_Colab.ipynb', 'Bank of Russia banking form histories',
        'http,dataframe,excel,dbf,rar', True,
        'Export analytical workbooks by form. Each form keeps its publication calendar and subject namespace.', '''
        "form_codes": ("101", "102", "123", "135", "802", "805"),
        "date_from": "2024-01-01",
        "date_to": None,
        "banks": None,  # For example ((1481, "Selected bank"),)
        "banking_groups": None,
        "subjects_by_form": None,  # Exact subject selections when form populations differ
        "allow_partial": True,
        "format_preference": ("rar", "zip", "dbf"),
        "probe_missing_selected_forms": True,
        "originals_dir": None,  # Original filenames such as 135-20261101.rar
        "index": None,  # Optional saved publisher index HTML
        "zip_output": True,
        '''),
}

SETTINGS = '''
from pathlib import Path

BASE_DIR = Path("/content") if Path("/content").is_dir() else Path.cwd()
WORK_DIR = BASE_DIR / ".stratbox"
OUTPUT_DIR = BASE_DIR / "Stratbox Results"
RUN_MODE = "update"  # update, rebuild, refresh or offline
MAX_PARALLEL = {parallelism}
AUTO_DOWNLOAD = True
SHOW_PROGRESS = True
LOCAL_WHEEL = None  # Optional path to an explicitly selected local Stratbox wheel

OPTIONS = {{
{options}
}}
'''

INSTALL = '''
from importlib.metadata import distribution
import json
import subprocess
import sys

EXTRAS = {extras!r}
REVISION = {revision!r}
package = "stratbox" + (f"[{{EXTRAS}}]" if EXTRAS else "")
if LOCAL_WHEEL is None:
    package = f"{{package}} @ git+https://github.com/ForestTiger-GH/stratbox.git@{{REVISION}}"
else:
    package = f"{{package}} @ {{Path(LOCAL_WHEEL).expanduser().resolve().as_uri()}}"
pip_install = [sys.executable, "-m", "pip", "install", "-q"]
subprocess.run([*pip_install, "--upgrade", package], check=True)
if LOCAL_WHEEL is None:
    provenance = json.loads(distribution("stratbox").read_text("direct_url.json") or "{{}}")
    if provenance.get("vcs_info", {{}}).get("commit_id") != REVISION:
        subprocess.run([*pip_install, "--force-reinstall", "--no-deps", package], check=True)
    provenance = json.loads(distribution("stratbox").read_text("direct_url.json") or "{{}}")
    if provenance.get("vcs_info", {{}}).get("commit_id") != REVISION:
        raise RuntimeError("Installed Stratbox does not match the requested source revision.")
'''

RAR_SETUP = '''

import shutil

extractors = ("unrar", "unar")
if not any(shutil.which(extractor) for extractor in extractors):
    if Path("/content").is_dir():
        subprocess.run(["apt-get", "-qq", "update"], check=True)
        try:
            subprocess.run(["apt-get", "-qq", "install", "-y", "unrar"], check=True)
        except subprocess.CalledProcessError:
            subprocess.run(["apt-get", "-qq", "install", "-y", "unar"], check=True)
    else:
        print("Install unrar or unar to read compressed RAR originals.")
'''

ENVIRONMENT = '''
from collections import Counter
from threading import Lock
from time import monotonic

from stratbox.sdk.analytical import AnalyticalWorkspace

workspace = AnalyticalWorkspace(
    WORK_DIR, output_root=OUTPUT_DIR, mode=RUN_MODE, parallelism=MAX_PARALLEL)
finished = Counter()
active = {}
last_progress = None
progress_lock = Lock()


def progress(fact):
    global last_progress
    name = fact.command_id or "SDK"
    with progress_lock:
        if fact.kind == "work.started":
            active[fact.physical_work_id] = name
        elif fact.kind in {"work.finished", "work.reused", "work.consumer_finished"}:
            if fact.kind == "work.finished":
                active.pop(fact.physical_work_id, None)
            finished[name] += 1
        else:
            return
        now = monotonic()
        if last_progress is None or now - last_progress >= 5:
            current = ", ".join(sorted(set(active.values()) | {name}))
            print(f"Actions: {current} | completed events: {sum(finished.values())}", flush=True)
            last_progress = now
'''

RESULTS = '''
from IPython.display import FileLink, display

manifest = result.manifest
coverage = manifest["coverage"]
print("Execution:", result.outcome)
print("Coverage:", manifest["outcome"]["coverage"])
print(f"Processed {coverage['processed']} of {coverage['expected']} | "
      f"missing {coverage['missing']} | failed {coverage['failed']}")
if manifest["failure"]:
    print(manifest["failure"]["message"])
if manifest["journal"].get("source_state_failure"):
    print("Saved source index update:", manifest["journal"]["source_state_failure"]["message"])
if manifest["journal"]["diagnostic_counts"]:
    print("Diagnostics:", manifest["journal"]["diagnostic_counts"])
    causes = [item for item in manifest["diagnostics"] if not item.get("cause_refs")]
    for item in causes[:3]:
        location, context = item.get("location", {}), item.get("context", {})
        scope = " | ".join(str(value) for value in (
            location.get("action_id"), context.get("source_ref"), context.get("issue_ref")) if value)
        print(f"{item['code']} | {scope} | {item.get('safe_message', '')}")
for key, unit in list((key, unit) for key, unit in coverage["units"].items()
                      if unit["status"] != "processed")[:5]:
    print(f"{key} | {unit['status']}")
if manifest["metrics"].get("phase") == "awaiting_confirmation":
    print("Confirmation code:", manifest["metrics"]["confirmation"])

concurrency = manifest["parallelism"]
print("Configured workers:", concurrency["configured_workers"],
      "| observed active worker peak:", concurrency["peak_active_workers"])
print("HTTP request peak:", concurrency["peak_active_downloads"],
      "| measurement:", concurrency["http_measurement"],
      "| scope:", concurrency["http_measurement_scope"])
print("Phase elapsed seconds:", {name: value for name, value in manifest["timing"].items()
                                 if name.endswith("_seconds")})
print("Owned value high-water bytes:", manifest["resources"]["values"].get("peak_owned_bytes"))
memory = manifest["resources"]["process_memory_after"]
print("Process RSS high-water bytes:", memory["peak_rss_bytes"], "| scope:", memory["scope"])

primary = result.files()
files_to_show = (*result.files(role=None), result.manifest_path)
try:
    from google.colab import files as colab_files
except ImportError:
    colab_files = None
for path in dict.fromkeys(files_to_show):
    if colab_files is None and path.is_relative_to(Path.cwd()):
        display(FileLink(str(path.relative_to(Path.cwd()))))
    else:
        print(path)
if AUTO_DOWNLOAD and colab_files is not None:
    selected = primary or result.files(role="workbook") or result.files(role="report")
    for path in selected or (result.manifest_path,):
        colab_files.download(str(path))
'''


def _cell(kind, source, identifier):
    source = textwrap.dedent(source).strip() + '\n'
    if kind == 'code':
        compile(source, identifier, 'exec')
    cell = {'cell_type': kind, 'id': identifier, 'metadata': {}, 'source': source.splitlines(True)}
    if kind == 'code':
        cell.update(execution_count=None, outputs=[])
    return cell


def build(output, *, revision, archive=None):
    """Write portable notebook JSON, with no executed output or mutable pin."""
    if re.fullmatch(r'[0-9a-f]{40}', revision) is None:
        raise ValueError('Supply the complete lowercase 40-character source commit.')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    paths = []
    for task, (filename, title, extras, rar, description, options) in TASKS.items():
        options = textwrap.indent(textwrap.dedent(options).strip(), '    ')
        sources = (
            ('markdown', f'# {title}\n\n{description}'),
            ('markdown', '## 1. Settings'),
            ('code', SETTINGS.format(options=options, parallelism=DEFAULT_PARALLELISM)),
            ('markdown', '## 2. Install'),
            ('code', INSTALL.format(extras=extras, revision=revision) + (RAR_SETUP if rar else '')),
            ('markdown', '## 3. Workspace'),
            ('code', ENVIRONMENT),
            ('markdown', '## 4. Run'),
            ('code', f'result = workspace.run({task!r}, observe=progress if SHOW_PROGRESS else None, **OPTIONS)'),
            ('markdown', '## 5. Results'),
            ('code', RESULTS),
        )
        notebook = {
            'nbformat': 4, 'nbformat_minor': 5,
            'metadata': {
                'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'},
                'language_info': {'name': 'python'}, 'colab': {'provenance': []},
                'stratbox': {'task': task, 'revision': revision, 'default_parallelism': DEFAULT_PARALLELISM},
            },
            'cells': [_cell(kind, source, f'{task}-{index:02}')
                      for index, (kind, source) in enumerate(sources, start=1)],
        }
        path = output / filename
        path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        paths.append(path)
    readme = output / 'README.md'
    readme.write_text(
        '# Stratbox analytical notebooks\n\n'
        f'Source revision: `{revision}`.\n\n'
        'Open one notebook in Google Colab, adjust its first settings cell, and run the cells in order. '
        f'`MAX_PARALLEL = {DEFAULT_PARALLELISM}` controls the shared executor, standard resource capacities, '
        'the default HTTP transport and analytical admission. A smaller value is useful on a constrained host. '
        'The result manifest separates configured capacity from observed concurrency and coverage.\n\n'
        'Retain the workspace directory between sessions to reuse accepted data. Colab local storage is temporary; '
        'choose a persistent mounted WORK_DIR when reuse across runtimes is required. '
        'Use a fresh Python runtime after changing the installed Stratbox revision.\n\n'
        '| Task | Notebook |\n| --- | --- |\n' +
        ''.join(f'| `{task}` | [{values[0]}]({values[0]}) |\n' for task, values in TASKS.items()) +
        '\n`update` uses retained inputs and checks publishers; `refresh` requests originals again; '
        '`offline` and `rebuild` use explicit or retained originals without network access. '
        'Every invocation creates its own output directory and manifest. Review execution outcome and coverage '
        'before treating an output as complete.\n', encoding='utf-8')
    paths.append(readme)
    if archive is not None:
        archive = Path(archive)
        archive.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(archive, 'w', compression=ZIP_DEFLATED) as bundle:
            for path in sorted(paths):
                entry = ZipInfo(path.name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.compress_type = ZIP_DEFLATED
                entry.external_attr = 0o644 << 16
                bundle.writestr(entry, path.read_bytes())
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--archive', type=Path)
    arguments = parser.parse_args()
    paths = build(arguments.output, revision=arguments.revision, archive=arguments.archive)
    print(json.dumps({'files': len(paths), 'revision': arguments.revision,
                      'output': str(arguments.output), 'archive': str(arguments.archive)}))


if __name__ == '__main__':
    main()
