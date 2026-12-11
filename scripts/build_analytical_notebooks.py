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
        "expected_families": None,  # All 14 families, or a tuple of exact family IDs
        "allow_partial": True,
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
        'Export ten escrow measures across territories. Use ISO dates to restrict the history. '
        'Empty bounds select the available history and may leave the source inventory open.', '''
        "date_from": None,  # For example "2025-01-01"
        "date_to": None,
        "regions_mode": "latest",  # latest or custom
        "custom_regions": (),  # Exact territory labels from the publications
        "revision_policy": "reject",
        "output_format": "zip",  # zip or xlsx
        "include_originals_in_zip": True,
        "output_basename": "Escrow Accounts",
        "allow_partial": True,
        "original_inputs": None,  # Optional mapping of ISO issue dates to local workbook paths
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
        "original_inputs": None,  # Optional debt/issuance -> issue date -> local workbook path mapping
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
        "strict": True,  # Block ZIP on a conversion failure; the report still lists source gaps.
        "keep_source_archives": False,
        "zip_compression": "deflated",
        "originals_dir": None,
        "index": None,  # Optional local HTML snapshot of the publisher index
        '''),
    'banking_forms': (
        'Stratbox_CBR_Forms_Semantics_Colab.ipynb', 'Bank of Russia banking form histories',
        'http,dataframe,excel,dbf,rar', True,
        'Export analytical workbooks by form. Each form keeps its publication calendar and subject namespace.', '''
        "form_codes": ("101", "102", "123", "135", "802", "805"),
        "date_from": "2024-01-01",
        "date_to": None,
        "banks": None,  # For example ((1481, "Selected bank"),)
        "banking_groups": None,  # Exact group IDs and display names, separate from bank IDs.
        "subjects_by_form": None,  # Exact subject selections when form populations differ
        "allow_partial": True,
        "format_preference": ("rar", "zip", "dbf"),
        "probe_missing_selected_forms": True,
        "originals_dir": None,  # Original filenames such as 135-20261101.rar
        "index": None,  # Optional saved publisher index HTML
        "zip_output": True,
        '''),
}

TASK_GUIDE = {
    'frank_rg': ('Local directory of supplied reports', 'Latest reports ZIP, selection report and optional CSV',
                 'All modes use local files'),
    'cbr_originals': ('Publisher or retained copies. Optional exact source IDs', 'Original workbooks ZIP and collection report',
                      'Update and refresh check publisher; offline and rebuild use retained originals'),
    'escrow_history': ('Publisher, retained copies or local workbooks by issue',
                       'Ten-sheet XLSX or ZIP with XLSX and optional originals',
                       'Offline and rebuild use local or retained inputs'),
    'industry_apk': ('Publisher, retained copies or local workbooks by source and issue',
                     'APK and total debt and issuance books, separately or in ZIP',
                     'Offline and rebuild use local or retained inputs'),
    'kep2': ('Local KEP2 XLSX. Use an ISO issue month in its name or set issue explicitly',
             'Monthly XLSX and optional CSV',
             'Specify the issue explicitly for retained replay after removing the local file'),
    'dbf_csv': ('Publisher index, retained copies or local RAR, ZIP or DBF files',
                'CSV ZIP with preservation sidecars and manifests, plus the collection report',
                'Offline and rebuild use local or retained inputs, with an optional saved index'),
    'banking_forms': ('Publisher, retained copies or local form archives and optional saved index',
                      'Form-specific XLSX books, separately or in ZIP, and forms report',
                      'Offline and rebuild use local or retained inputs'),
}

SETTINGS = '''
from importlib.util import find_spec
from pathlib import Path

try:
    IN_COLAB = find_spec("google.colab") is not None
except ModuleNotFoundError:
    IN_COLAB = False

TASK = {task!r}
REVISION = {revision!r}
INSTALL_VERIFIED = False
WORKSPACE_READY = False
BASE_DIR = Path("/content") if IN_COLAB else Path.cwd()
# Choose a persistent mounted location to reuse retained work across Colab sessions.
# For an older receipt-format profile, choose a new WORK_DIR and point OPTIONS to your existing originals.
WORK_DIR = BASE_DIR / ".stratbox"
OUTPUT_DIR = BASE_DIR / "Stratbox Results"
RUN_MODE = "update"  # update, refresh, offline or rebuild
MAX_PARALLEL = {parallelism}  # Lower this on a constrained host.
AUTO_DOWNLOAD = True
SHOW_PROGRESS = True
LOCAL_WHEEL = None  # Optional .whl path for local verification.
LOCAL_WHEEL_RELEASE_RECORD = None  # Optional release_wheel record or local_release_check report.
{rar_settings}
OPTIONS = {{
{options}
}}
'''

INSTALL = '''
from hashlib import sha256
from importlib import invalidate_caches
from importlib.metadata import PackageNotFoundError, distribution
import json
from platform import python_version
import subprocess
import sys

INSTALL_VERIFIED = False
WORKSPACE_READY = False
EXTRAS = {extras!r}
REPOSITORY = "https://github.com/ForestTiger-GH/stratbox.git"
if REVISION != {revision!r}:
    raise RuntimeError("Settings must use the source revision embedded in this notebook.")


def current_provenance():
    try:
        return json.loads(distribution("stratbox").read_text("direct_url.json") or "{{}}")
    except PackageNotFoundError:
        return {{}}


wheel_digest = None
release_record = None
if LOCAL_WHEEL is None:
    target = f"git+{{REPOSITORY}}@{{REVISION}}"
else:
    wheel = Path(LOCAL_WHEEL).expanduser().resolve(strict=True)
    if wheel.suffix != ".whl":
        raise ValueError("LOCAL_WHEEL must point to a wheel file.")
    checksum = sha256()
    with wheel.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    wheel_digest = checksum.hexdigest()
    target = f"{{wheel.as_uri()}}#sha256={{wheel_digest}}"
    if LOCAL_WHEEL_RELEASE_RECORD is not None:
        record = json.loads(Path(LOCAL_WHEEL_RELEASE_RECORD).expanduser().read_text("utf-8"))
        release_record = record.get("release_wheel", record)
        if (not isinstance(release_record, dict) or release_record.get("source_revision") != REVISION
                or release_record.get("sha256") != wheel_digest
                or not release_record.get("build_identity")):
            raise RuntimeError("The wheel release record does not match the notebook revision and wheel bytes.")


def requested_installation(provenance):
    if wheel_digest is None:
        vcs = provenance.get("vcs_info", {{}})
        return (provenance.get("url") == REPOSITORY and vcs.get("vcs") == "git"
                and vcs.get("commit_id") == REVISION)
    archive = provenance.get("archive_info", {{}})
    return (archive.get("hashes", {{}}).get("sha256") == wheel_digest
            or archive.get("hash") == f"sha256={{wheel_digest}}")


package = "stratbox" + (f"[{{EXTRAS}}]" if EXTRAS else "")
requirement = f"{{package}} @ {{target}}"
loaded = any(name == "stratbox" or name.startswith("stratbox.") for name in sys.modules)
loaded_provenance = globals().get("LOADED_STRATBOX_PROVENANCE", current_provenance())
if loaded and (not requested_installation(loaded_provenance)
               or not requested_installation(current_provenance())):
    raise RuntimeError("Restart the Python session before replacing an already imported Stratbox package.")
pip_install = [sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check"]
subprocess.run([*pip_install, requirement], check=True)
invalidate_caches()
if not requested_installation(current_provenance()):
    if loaded:
        raise RuntimeError("Restart the Python session and run Settings and Install again.")
    subprocess.run([*pip_install, "--force-reinstall", "--no-deps", requirement], check=True)
    invalidate_caches()
if not requested_installation(current_provenance()):
    raise RuntimeError("Installed Stratbox provenance does not match the requested source or wheel hash.")

installed_dist = distribution("stratbox")
INSTALLATION = {{
    "package_version": installed_dist.version,
    "python_version": python_version(),
    "source_revision": REVISION if wheel_digest is None or release_record else None,
    "wheel_sha256": wheel_digest,
}}
INSTALL_VERIFIED = True
'''

RAR_SETUP = '''

# Probe the Stratbox adapter with a genuinely compressed member in a fresh process.
rar_check = [sys.executable, "-c", "from stratbox.core.formats.archives.members import "
             "RarArchiveReader; RarArchiveReader().verify_compressed_support()"]


def check_compressed_rar():
    try:
        return subprocess.run(rar_check, capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


rar_ready = check_compressed_rar()
install_extractor = IN_COLAB if INSTALL_SYSTEM_RAR is None else INSTALL_SYSTEM_RAR
if not rar_ready and install_extractor:
    try:
        subprocess.run(["apt-get", "-qq", "update"], check=True, timeout=180)
        if subprocess.run(["apt-get", "-qq", "install", "-y", "unrar"], timeout=180).returncode:
            subprocess.run(["apt-get", "-qq", "install", "-y", "unar"], check=True, timeout=180)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"System RAR setup did not complete: {error}")
    rar_ready = check_compressed_rar()
INSTALLATION["compressed_rar_verified"] = rar_ready
if not rar_ready:
    print("Compressed RAR requires a working extractor such as unrar or unar. "
          "ZIP and direct DBF inputs remain usable.")
'''

ENVIRONMENT = '''
if not globals().get("INSTALL_VERIFIED"):
    raise RuntimeError("Run Install successfully in this Python session before opening Workspace.")

import stratbox
from stratbox.shared.build import implementation_identity
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.sdk.notebook import display_analytical_progress

expected_package = Path(installed_dist.locate_file("stratbox/__init__.py")).resolve()
if Path(stratbox.__file__).resolve() != expected_package or stratbox.__version__ != installed_dist.version:
    raise RuntimeError("Restart the Python session and remove any source checkout shadowing the installed package.")
INSTALLATION["build_identity"] = implementation_identity()
if release_record and INSTALLATION["build_identity"] != release_record["build_identity"]:
    raise RuntimeError("The imported Stratbox build identity does not match the wheel release record.")
LOADED_STRATBOX_PROVENANCE = current_provenance()
print("Stratbox installation:", INSTALLATION)

workspace = AnalyticalWorkspace(
    WORK_DIR, output_root=OUTPUT_DIR, mode=RUN_MODE, parallelism=MAX_PARALLEL)
WORKSPACE_READY = True
'''

RUN = '''
if not globals().get("WORKSPACE_READY"):
    raise RuntimeError("Run Install and Workspace before starting the task.")
if globals().get("task_handle") is not None and not task_handle.done():
    raise RuntimeError("The previous run is still closing. Retrieve it with result = task_handle.result().")

result = None
task_handle = None
if SHOW_PROGRESS:
    task_handle = workspace.submit(TASK, **OPTIONS)
    try:
        try:
            display_analytical_progress(task_handle, detail="standard")
        except Exception as error:
            print(f"Progress display stopped ({type(error).__name__}). Waiting for the task result.")
        result = task_handle.result()
    except KeyboardInterrupt:
        task_handle.cancel()
        print("Cancellation requested. Wait for active calls to close. "
              "Resume waiting with result = task_handle.result().")
        try:
            display_analytical_progress(task_handle, detail="standard")
        except Exception:
            pass
        result = task_handle.result()
else:
    result = workspace.run(TASK, **OPTIONS)
'''

RESULTS = '''
if globals().get("result") is None:
    raise RuntimeError("Run the task or retrieve its result with result = task_handle.result().")

manifest = result.manifest
outcome = manifest["outcome"]
print("Execution:", outcome["execution"], "| Coverage:", outcome["coverage"])
if manifest.get("failure"):
    failure = manifest["failure"]
    print(failure.get("code", failure.get("type", "Failure")), failure.get("message", ""))

for name, group in manifest["coverage"].get("groups", {}).items():
    expected = group.get("expected")
    scope = f"of {expected} expected" if expected is not None else f"of {group['known']} known (open inventory)"
    print(f"{name} | {group['processed']} processed {scope} | "
          f"{group['missing']} missing | {group['failed']} failed | "
          f"{group.get('remaining') if expected is not None else 'undetermined'} remaining")

journal = manifest.get("journal", {})
if journal.get("source_state_failure"):
    print("Saved source index update:", journal["source_state_failure"]["message"])
if journal.get("diagnostic_counts"):
    print("Diagnostics:", journal["diagnostic_counts"])

metrics = manifest.get("metrics", {})
if metrics.get("phase") == "awaiting_confirmation" and metrics.get("confirmation"):
    print("Confirmation code for the published preview:", metrics["confirmation"])

try:
    from IPython.display import FileLink, display
except ImportError:
    FileLink = display = None


def show_file(path):
    print(path)
    if not IN_COLAB and display is not None and path.is_relative_to(Path.cwd()):
        display(FileLink(str(path.relative_to(Path.cwd()))))


files, downloads = result.presentation()
verified_files = {path.relative_to(result.output_dir).as_posix(): path for path in files}
for product in manifest.get("products", ()):
    name = product.get("name") or product["product_key"]
    path = verified_files.pop(product.get("name"), None)
    delivery = product.get("delivery", "pending")
    if delivery == "confirmed" and path is None:
        delivery = "unavailable"
    print(f"{name} | {product['role']} | {delivery}")
    if path is not None and delivery == "confirmed":
        show_file(path)
for path in verified_files.values():
    show_file(path)
print("Run manifest:")
show_file(result.manifest_path)

if AUTO_DOWNLOAD and IN_COLAB:
    from google.colab import files as colab_files

    for path in downloads:
        try:
            colab_files.download(str(path))
        except Exception as error:
            print(f"Browser download failed ({type(error).__name__}). Open the file manually at {path}")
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
            ('code', SETTINGS.format(task=task, revision=revision, options=options,
                                    parallelism=DEFAULT_PARALLELISM, rar_settings=(
                                        'INSTALL_SYSTEM_RAR = None  # Auto in Colab, opt in explicitly elsewhere.'
                                        if rar else ''))),
            ('markdown', '## 2. Install'),
            ('code', INSTALL.format(extras=extras, revision=revision) + (RAR_SETUP if rar else '')),
            ('markdown', '## 3. Workspace'),
            ('code', ENVIRONMENT),
            ('markdown', '## 4. Run'),
            ('code', RUN),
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
        'Colab local storage is temporary. Set `WORK_DIR` to a persistent mounted location to reuse accepted '
        'data across runtimes. Choose a new `WORK_DIR` when an older receipt-format profile exists. '
        'Your original files can still be selected through the input settings. '
        'After changing the installed Stratbox revision or wheel, start a fresh Python '
        'session and rerun Settings and Install. A local wheel can be verified against a release report through '
        '`LOCAL_WHEEL_RELEASE_RECORD`.\n\n'
        '| Task | Notebook | Required inputs | Products | Mode details |\n'
        '| --- | --- | --- | --- | --- |\n' +
        ''.join(f'| `{task}` | [{values[0]}]({values[0]}) | ' + ' | '.join(TASK_GUIDE[task]) + ' |\n'
                for task, values in TASKS.items()) +
        '\n`update` checks publishers with retained state; `refresh` requests originals again. '
        '`offline` and `rebuild` use explicit or retained originals without network access. '
        'A compressed RAR requires an external extractor. The banking notebooks test that capability '
        'and allow ZIP and direct DBF inputs when it is unavailable. '
        'Use ISO dates for date filters. An open date bound can leave the coverage denominator unknown.\n\n'
        'Every invocation creates its own output directory and manifest. Review execution outcome and coverage '
        'before treating an output as complete. The Results cell lists the verified files and their paths. '
        'Use those paths for manual download when browser transfer fails.\n', encoding='utf-8')
    paths.append(readme)
    if archive is not None:
        archive = Path(archive)
        archive.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(archive, 'w', compression=ZIP_DEFLATED) as bundle:
            for path in sorted(paths):
                entry = ZipInfo(path.name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.compress_type = ZIP_DEFLATED
                entry.create_system = 3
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
