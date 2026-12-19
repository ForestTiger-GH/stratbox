"""Build Jupyter and Colab clients for one explicit public source revision."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import textwrap
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from stratbox.sdk.analytical.catalog import EXTRA_MODULES, TASKS as SPECS
from stratbox.shared.build import implementation_identity


DEFAULT_PARALLELISM = 4


def _parallelism(task):
    return 12 if task == 'cbr_originals' else DEFAULT_PARALLELISM


_CLIENT_TEXT = {
    'frank_rg': (
        'Stratbox_Frank_RG_Colab.ipynb', 'Frank RG report selection',
        'Open Workspace, create the displayed folders you need, copy the reports there and run the selection. '
        'The source files remain in place. ZIP delivery is optional.', '''
        expected_families  # All 14 families, or a tuple of exact family IDs
        allow_partial
        show_catalog
        max_files
        '''),
    'cbr_originals': (
        'Stratbox_CBR_File_Archiver_Colab.ipynb', 'Bank of Russia original workbooks',
        'Save each workbook directly in its source folder. Keep `ORIGINAL_NAMING="original"` for undated sources. '
        'Folders are created on delivery. `source_ids=None` selects the catalog’s '
        'fixed workbook URLs. Coverage is measured against the selected set.', '''
        source_ids  # For one catalog entry, use ("cbr.funding.dep_corp",)
        allow_partial
        '''),
    'escrow_history': (
        'Stratbox_CBR_Escrow_Colab.ipynb', 'Bank of Russia escrow history',
        'Export ten escrow measures across territories. Explicit `issues` define the requested dates '
        'within the inclusive bounds. With automatic index selection, the total inventory can remain '
        'open even with both bounds set. Offline runs can use supplied or retained issues without an index. '
        'The latest territory set requires the newest requested issue. '
        'Escrow records use one CSV per issue, for example '
        '`records/russia/authorities/cbr/project-finance/2022/2022-07-01.csv`. '
        'To publish the source as `2022-07.xlsx`, choose `ORIGINAL_NAMING="month"`.', '''
        date_from  # For example "2025-01-01"
        date_to
        issues  # Explicit publication dates, YYYY-MM-DD. For example ("2026-06-01",)
        regions_mode  # latest or custom
        custom_regions  # Exact, unique territory labels from the publications
        revision_policy
        output_format
        allow_partial
        '''),
    'industry_apk': (
        'Stratbox_CBR_Industries_APK_Regions_Colab.ipynb', 'Bank of Russia industry and APK histories',
        'Export debt and issuance workbooks. Each series has its own publication calendar and takes '
        'its own explicit issue dates within the inclusive bounds. A missing or empty issue list uses '
        'automatic discovery for that series. For a fixed two-series comparison, set both lists.', '''
        date_from
        date_to
        series
        issues  # For example {"debt": ("2026-01-01",), "issuance": ("2026-08-01",)}
        industry_codes
        include_metadata
        geography_policy  # latest, strict or as_of
        geography_date  # Required for as_of, YYYY-MM-DD
        revision_policy
        allow_missing_values
        '''),
    'kep2': (
        'Stratbox_Rosstat_KEP_Indices_Colab.ipynb', 'Rosstat KEP2 monthly indices',
        'Upload a KEP2 workbook into the folder shown in Workspace. A filename such as `2026-09.xlsx` supplies the issue month. '
        'Set `issue` explicitly for `KEP2.xlsx` or when replaying a retained original. '
        'Choose `ORIGINAL_NAMING="month"` to publish a dated copy.', '''
        issue  # YYYY-MM, e.g. "2026-09". Specify the month for replay.
        include_evidence
        include_metadata
        include_csv
        '''),
    'dbf_csv': (
        'Stratbox_CBR_DBF_to_CSV_Colab.ipynb', 'Bank of Russia DBF to CSV',
        'Export technical CSV and field descriptions. `form_codes=None` selects discovered numeric forms. '
        'Use the displayed source folder for local files. '
        'A nonempty `dates_override` replaces both date bounds.', '''
        date_from
        date_to
        dates_override  # For example ("2026-04-01",)
        form_codes  # For example ("101",)
        probe_missing_selected_forms  # Probe each explicit form and date when using the index.
        format_preference
        default_text_encoding
        encoding_overrides  # Keys: (form, YYYY-MM-DD, DBF member name)
        strict  # Block delivery for corrupt inputs or an invalid conversion.
        allow_partial  # Keep verified exports if the publisher refuses other issues.
        save_originals  # Also keep the incoming publisher files.
        save_dbf  # Also keep the original DBF members.
        '''),
    'banking_forms': (
        'Stratbox_CBR_Forms_Semantics_Colab.ipynb', 'Bank of Russia banking form histories',
        'Export analytical workbooks by form. Forms 101, 102, 123 and 135 use bank registrations. '
        'Form 802 uses banking group registrations. Form 805 accepts both namespaces, so a bank and a '
        'group with the same registration number remain distinct subjects.', '''
        form_codes
        date_from
        date_to
        banks  # For example ((1481, "Selected bank"),)
        banking_groups  # Exact group IDs and display names, separate from bank IDs.
        # Map a selected form to (namespace, registration_id, display_label) triples.
        # For example {"135": [("cbr.bank.registration", 1481, "Selected bank")]}
        subjects_by_form
        allow_partial
        format_preference
        probe_missing_selected_forms
        save_originals  # Also keep the publisher files under originals/.
        '''),
}

def _options(task, fields):
    defaults = SPECS[task].defaults | dict(SPECS[task].forced)
    lines = []
    for field in textwrap.dedent(fields).strip().splitlines():
        name, marker, comment = field.partition('#')
        name = name.strip()
        line = f'"{name}": {defaults[name]!r},' if name else ''
        lines.append(line + ('  ' if line and marker else '') + marker + comment)
    return '\n'.join(lines)


TASKS = {
    key: (filename, title, ','.join(SPECS[key].extras), 'rar' in SPECS[key].extras,
          description, _options(key, fields))
    for key, (filename, title, description, fields) in _CLIENT_TEXT.items()
}

TASK_GUIDE = {
    'frank_rg': ('Registered source folders by report family',
                 'Selected original reports, selection report and optional CSV',
                 'All modes use local files. `expected_families=None` selects all 14 families. '
                 'Supply a tuple of exact family IDs for a subset'),
    'cbr_originals': ('Fixed catalog workbook URLs or retained copies. '
                      'For one source, set `source_ids=("cbr.funding.dep_corp",)`',
                      'Original workbooks and collection report',
                      'Use validate to recheck available files. Offline and rebuild use local inputs'),
    'escrow_history': ('Publisher, retained copies or local workbooks by issue. '
                       'For example, select `issues=("2026-06-01",)`',
                       'Ten-sheet XLSX',
                       'Index discovery gives an observed inventory. Explicit issues give a fixed selection. '
                       'Offline and rebuild use local or retained inputs'),
    'industry_apk': ('Publisher, retained copies or local workbooks by series. '
                     'Set dates per series in `issues` for a fixed comparison',
                     'APK and total debt and issuance books',
                     'Offline and rebuild use local or retained inputs'),
    'kep2': ('Local KEP2 XLSX. Use YYYY-MM.xlsx or set `issue` for KEP2.xlsx',
             'Monthly XLSX and optional CSV',
             'Specify the issue for replay. Set `ORIGINAL_NAMING="month"` to publish the workbook as YYYY-MM.xlsx'),
    'dbf_csv': ('Publisher index, retained copies or local RAR, ZIP or DBF files. '
                'Use the displayed source folder',
                'Readable CSV files with preservation sidecars and a collection report',
                '`dates_override=("2026-04-01",)` replaces the bounds and `form_codes=("101",)` '
                'selects one form. With index discovery, set `probe_missing_selected_forms=True` to check '
                'every selected form and date'),
    'banking_forms': ('Publisher, retained copies or local form files. '
                      'For `135-20261101.dbf`, set form `135` and both date bounds to `2026-11-01`',
                      'Form-specific XLSX books and forms report',
                      'Offline and rebuild use local or retained inputs. '
                      'Use `subjects_by_form` for exact namespaced registrations. Export forms 134 and 803 through DBF to CSV'),
}

SETTINGS = '''
from importlib.util import find_spec
from pathlib import Path

try:
    IN_COLAB = find_spec("google.colab") is not None
except ModuleNotFoundError:
    IN_COLAB = False

TASK = {task!r}
STRICT_INSTALL = True  # Set False only for an explicitly unverified development session.
HTTP_POLICY = "auto"  # Use "routed_only" to forbid direct publisher requests.
PROVIDER_DISCOVERY = True
PROVIDERS = None  # Optional explicit adapters owned by the caller.
REVISION = {revision!r}
INSTALL_VERIFIED = False
WORKSPACE_READY = False
# One space contains all source roles, registered data and published products.
from os import environ
DATA_ROOT = Path(environ.get("STRATBOX_DATA_ROOT") or (
    "/content/stratbox" if IN_COLAB else Path.cwd() / "stratbox-data")).expanduser()
RAISE_ON_FAILURE = IN_COLAB  # Raise after diagnostics on failed, cancelled or unresolved runs.
if IN_COLAB and DATA_ROOT == Path("/content/stratbox"):
    print("Temporary Colab storage. Preserve the entire closed DATA_ROOT including hidden files before disconnecting.")
RUN_MODE = "update"  # update, refresh, offline or rebuild
NETWORK = "cbr"  # cbr, offline, or registered for additional publishers
REUSE = "missing"  # Fill gaps. Choose "validate" for publisher checks in update mode.
PREFLIGHT_ONLY = False  # True to inspect the plan without starting a run.
DISCOVER = False  # Allow index requests during preflight if network policy permits.
FILE_PREVIEW_LIMIT = 12  # Per section. Set None for a full list.
EXTRACTED_NAMING = "original"  # Use "dated" to distinguish repeated DBF names with save_dbf=True.
# Dated names require a publication date. Keep "original" for undated sources.
ORIGINAL_NAMING = "original"  # original, year, month, day, prefix-year, prefix-month or prefix-day
ORIGINAL_PREFIX = None  # With a prefix preset, use the source slot or enter a label, e.g. "escrow".
MAX_PARALLEL = {parallelism}  # Lower this on a constrained host.
AUTO_DOWNLOAD = False  # True to send verified individual files to your Colab browser.
DOWNLOAD_ZIP = False  # True to package this run's selection for a temporary download.
ZIP_FOLDER = None  # Or choose a published folder, e.g. "originals/russia/authorities/cbr/funding".
ZIP_MEMBER_IDS = None  # Optional list of full relative paths within ZIP_FOLDER.
SHOW_PROGRESS = True
PROGRESS_DETAIL = "standard"  # compact, standard, detailed
PROGRESS_POLL_SECONDS = 1.0
OPEN_RUN_ID = None  # Set a saved run ID to reopen it instead of starting a new run.
INSTALL_FROM_GIT = IN_COLAB and RUN_MODE not in ("offline", "rebuild") and NETWORK != "offline"
LOCAL_WHEEL = None  # Offline install from a .whl and companion wheels in its folder.
LOCAL_WHEEL_RELEASE_RECORD = None  # Optional release_wheel record or local_release_check report.
{task_settings}
OPTIONS = {{
{options}
}}
'''

INSTALL_CONTEXT = '''
from hashlib import sha256
from importlib import invalidate_caches
from importlib.metadata import PackageNotFoundError, distribution
import json
from platform import python_version
import subprocess
import sys

INSTALL_VERIFIED = False
WORKSPACE_READY = False
EXPECTED_BUILD = {identity!r}
EXTRA_MODULES = {modules!r}
if type(STRICT_INSTALL) is not bool:
    raise ValueError("Choose True or False for STRICT_INSTALL.")
local = NETWORK == "offline" or RUN_MODE in ("offline", "rebuild") or HTTP_POLICY == "disabled"
formats = globals().get("OPTIONS", {{}}).get("format_preference") if TASK != "regional_mart" else None
selected_extras = ("notebooks", *{profiles!r}[local, formats is not None and "rar" not in formats])
EXTRAS = ",".join(selected_extras)
REPOSITORY = "https://github.com/ForestTiger-GH/stratbox.git"
if TASK != {task!r} or REVISION != {revision!r}:
    raise RuntimeError("Settings must use the source revision embedded in this notebook.")


def current_provenance():
    try:
        return json.loads(distribution("stratbox").read_text("direct_url.json") or "{{}}")
    except PackageNotFoundError:
        return {{}}


def archive_sha256(provenance):
    info = provenance.get("archive_info", {{}})
    return info.get("hashes", {{}}).get("sha256") or info.get("hash", "").removeprefix("sha256=")


def checked_record(digest):
    if LOCAL_WHEEL_RELEASE_RECORD is None:
        if STRICT_INSTALL:
            raise RuntimeError("Supply the release record for this distribution before opening data.")
        return None
    record = json.loads(Path(LOCAL_WHEEL_RELEASE_RECORD).expanduser().read_text("utf-8"))
    options = [record[k] for k in ("release_wheel", "release_sdist") if k in record] or [record]
    for entry in options:
        if (isinstance(entry, dict) and digest and entry.get("source_revision") == REVISION
                and entry.get("sha256") == digest and entry.get("build_identity") == EXPECTED_BUILD):
            return entry
    raise RuntimeError("The release record does not match the notebook revision, build and archive bytes.")


wheel_digest = None
release_record = None
'''

INSTALL_PACKAGE = '''
if LOCAL_WHEEL is None:
    target = f"git+{REPOSITORY}@{REVISION}"
else:
    wheel = Path(LOCAL_WHEEL).expanduser().resolve(strict=True)
    if wheel.suffix != ".whl":
        raise ValueError("LOCAL_WHEEL must point to a wheel file.")
    checksum = sha256()
    with wheel.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    wheel_digest = checksum.hexdigest()
    target = f"{wheel.as_uri()}#sha256={wheel_digest}"
    if LOCAL_WHEEL_RELEASE_RECORD is None and (wheel.parent / "release.json").is_file():
        LOCAL_WHEEL_RELEASE_RECORD = wheel.parent / "release.json"
    release_record = checked_record(wheel_digest)


def requested_installation(provenance):
    if wheel_digest is None:
        vcs = provenance.get("vcs_info", {})
        return (provenance.get("url") == REPOSITORY and vcs.get("vcs") == "git"
                and vcs.get("commit_id") == REVISION)
    archive = provenance.get("archive_info", {})
    return (archive.get("hashes", {}).get("sha256") == wheel_digest
            or archive.get("hash") == f"sha256={wheel_digest}")


package = "stratbox" + (f"[{EXTRAS}]" if EXTRAS else "")
requirement = f"{package} @ {target}"
loaded = any(name == "stratbox" or name.startswith("stratbox.") for name in sys.modules)
loaded_provenance = globals().get("LOADED_STRATBOX_PROVENANCE", current_provenance())
if loaded and (not requested_installation(loaded_provenance)
               or not requested_installation(current_provenance())):
    raise RuntimeError("Restart the Python session before replacing an already imported Stratbox package.")
pip_install = [sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check"]
if LOCAL_WHEEL is not None:
    pip_install.extend(["--no-index", "--only-binary=:all:", "--find-links", str(wheel.parent)])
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
INSTALLATION = {
    "package_version": installed_dist.version,
    "python_version": python_version(),
    "source_revision": REVISION if wheel_digest is None or release_record else None,
    "wheel_sha256": wheel_digest,
    "installation": "Git" if wheel_digest is None else "local wheel",
    "revision_verified": wheel_digest is None or bool(release_record),
}
INSTALL_VERIFIED = True
'''

RAR_SETUP = '''

# Probe the Stratbox adapter with a genuinely compressed member in a fresh process.
rar_check = [sys.executable, "-I", "-c", "from stratbox.core.formats.archives.members import "
             "RarArchiveReader; RarArchiveReader().verify_compressed_support()"]


def check_compressed_rar():
    try:
        return subprocess.run(rar_check, capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


rar_ready = check_compressed_rar()
install_extractor = (IN_COLAB and INSTALL_FROM_GIT and LOCAL_WHEEL is None) if INSTALL_SYSTEM_RAR is None else INSTALL_SYSTEM_RAR
if not rar_ready and install_extractor and LOCAL_WHEEL is None and not local:
    try:
        subprocess.run(["apt-get", "-qq", "update"], check=True, timeout=180)
        if subprocess.run(["apt-get", "-qq", "install", "-y", "unrar"], timeout=180).returncode:
            subprocess.run(["apt-get", "-qq", "install", "-y", "unar"], check=True, timeout=180)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"System RAR setup did not complete: {error}")
    rar_ready = check_compressed_rar()
INSTALLATION["compressed_rar_verified"] = rar_ready
if not rar_ready and formats and set(formats) == {"rar"}:
    raise RuntimeError("The selected RAR-only route requires a working extractor.")
if not rar_ready:
    print("Compressed RAR requires a working extractor such as unrar or unar. "
          "ZIP and direct DBF inputs remain usable.")
'''

CHECK_INSTALL = '''
WORKSPACE_READY = False
if not globals().get("INSTALL_VERIFIED"):
    raise RuntimeError("Run Install successfully in this Python session before opening Workspace.")

import stratbox
from stratbox.shared.build import implementation_identity
from stratbox.sdk import DataSpace
from stratbox.sdk.notebook import display_analytical_progress
from stratbox.sdk import notebook as notebook_api
if not hasattr(notebook_api, "publication_review"):
    raise RuntimeError("Update Stratbox using the supplied wheel or pinned revision and restart the kernel.")

if not hasattr(DataSpace, "audit_layout"):
    raise RuntimeError("Install the Stratbox data space update and restart the kernel.")
from packaging.version import Version
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
expected_package = Path(installed_dist.locate_file("stratbox/__init__.py")).resolve() if installed_dist else None
if (STRICT_INSTALL and (expected_package != Path(stratbox.__file__).resolve()
                        or Version(stratbox.__version__) != Version(installed_dist.version))):
    raise RuntimeError("Restart the Python session and remove any source checkout shadowing the installed package.")
INSTALLATION["build_identity"] = implementation_identity()
if STRICT_INSTALL and (not INSTALLATION.get("revision_verified") or expected_package is None
                       or INSTALLATION["build_identity"] != EXPECTED_BUILD):
    raise RuntimeError("Stratbox revision or build differs from the verified notebook. Restart with the matching package.")
if release_record and INSTALLATION["build_identity"] != release_record["build_identity"]:
    raise RuntimeError("The imported Stratbox build identity does not match the wheel release record.")
from stratbox.core.runtime import ProviderPolicy
from stratbox.core.runtime.dependencies import require_extra
requirements = [Requirement(row) for row in installed_dist.requires or ()] if installed_dist else []
for extra in selected_extras:
    checks = {canonicalize_name(row.name): row for row in requirements
              if not row.marker or row.marker.evaluate({"extra": extra})}
    for module in EXTRA_MODULES[extra]:
        requirement = checks.get(canonicalize_name(module))
        if STRICT_INSTALL and requirement is None:
            raise RuntimeError(f"Distribution metadata omits {module} for {extra}.")
        try:
            require_extra(module, extra, requirement=requirement if STRICT_INSTALL else None)
        except ImportError as error:
            raise RuntimeError(f"Cannot use {extra} module {module} ({error.reason}).") from None
LOADED_STRATBOX_PROVENANCE = current_provenance()
if STRICT_INSTALL and LOADED_STRATBOX_PROVENANCE != installed_provenance:
    raise RuntimeError("Installed Stratbox changed after verification. Restart the kernel.")


def provider_policy(mode):
    disabled = NETWORK == "offline" or mode in ("offline", "rebuild")
    return ProviderPolicy(discovery=PROVIDER_DISCOVERY, http="disabled" if disabled else HTTP_POLICY)

print("Stratbox installation:", INSTALLATION)
if not STRICT_INSTALL or not INSTALLATION.get("revision_verified"):
    print("Source revision unverified. For a reproducible installation use the bundled wheel and release.json.")
'''

ENVIRONMENT = CHECK_INSTALL + '''
if globals().get("task_handle") is not None and not task_handle.done():
    raise RuntimeError("The previous run is still closing. Retrieve it with result = task_handle.result().")
if globals().get("workspace") is not None:
    workspace.close()
def close_workspace():
    global WORKSPACE_READY
    if globals().get("task_handle") is not None and not task_handle.done():
        raise RuntimeError("Wait for the running task before closing the data root.")
    if globals().get("download_session") is not None:
        download_session.close()
    workspace.close()
    WORKSPACE_READY = False


workspace = DataSpace.open(DATA_ROOT, create=OPEN_RUN_ID is None, mode=RUN_MODE, parallelism=MAX_PARALLEL,
                           provider_policy=provider_policy(RUN_MODE), providers=PROVIDERS,
                           network=NETWORK, reuse=REUSE, extracted_naming=EXTRACTED_NAMING,
                           original_naming=ORIGINAL_NAMING, original_prefix=ORIGINAL_PREFIX)
print("Data root:", DATA_ROOT)
print("After tasks and downloads finish, run close_workspace() before opening this root in another notebook.")
print("Mode:", RUN_MODE, "| Publisher policy:", NETWORK, "| Reuse:", REUSE)
if OPEN_RUN_ID is None and RUN_MODE != "rebuild":
    manual_targets = {
        "kep2": ("rosstat.short_term_indicators",),
        "escrow_history": ("cbr.project_finance.escrow",),
        "industry_apk": ("cbr.corporate_lending.debt_0105a", "cbr.corporate_lending.issuance_0104a"),
        "dbf_csv": ("cbr.reporting_forms.f101",),
        "banking_forms": ("cbr.reporting_forms.f101",),
    }.get(TASK, ())
    prepare_upload = TASK == "kep2"
    if TASK == "frank_rg":
        prepare_upload = bool(OPTIONS.get("expected_families"))
        manual_targets = OPTIONS.get("expected_families") or tuple(
            route.target for route in workspace.routes.entries if route.target.startswith("frg."))
    elif TASK == "cbr_originals":
        manual_targets = OPTIONS.get("source_ids") or ()
        if not manual_targets:
            print("Manual input folders are listed by source in preflight.items. Set PREFLIGHT_ONLY = True to preview.")
    for directory in sorted({workspace.incoming(target, create=prepare_upload and not PREFLIGHT_ONLY) for target in manual_targets}):
        print("Source folder:", directory)
    if TASK == "escrow_history":
        print("For manual input use DDMMYYYY.xlsx or DDMMYYYY.html, e.g. 01062026.xlsx or 01102020.html.")
    elif TASK == "industry_apk":
        print("For manual input use the publisher filenames 01_05_A_Debt_corp_YYYYMMDD.xlsx and "
              "01_04_A_New_loans_corp_YYYYMMDD.xlsx.")
    elif TASK in ("dbf_csv", "banking_forms"):
        print("Use FORM-YYYYMMDD files, e.g. 101-20260401.dbf, .zip or .rar.")
    elif TASK == "kep2":
        print("Use YYYY-MM.xlsx, e.g. 2026-09.xlsx, or set issue explicitly for KEP2.xlsx.")
WORKSPACE_READY = True
'''

RUN = '''
from math import isfinite

if not globals().get("WORKSPACE_READY"):
    raise RuntimeError("Run Install and Workspace before starting or reopening the task.")
if globals().get("task_handle") is not None and not task_handle.done():
    raise RuntimeError("The previous run is still closing. Retrieve it with result = task_handle.result().")

result = None
task_handle = None
preflight = None
if OPEN_RUN_ID is None:
    try:
        if TASK == "banking_forms":
            from collections import Counter
            from stratbox.sdk.analytical.forms.banking import selected_subjects
            subjects = selected_subjects(**OPTIONS)
            print("Selected registrations per form and namespace:",
                  {code: dict(Counter(row[0] for row in rows)) for code, rows in subjects.items()})
        plan = workspace.prepare(TASK, **OPTIONS)
        preflight = workspace.preflight(plan, discover=True) if DISCOVER else workspace.preflight(plan)
        print("Preflight:", preflight.summary(), flush=True)
        if PREFLIGHT_ONLY:
            preview_items = getattr(preflight, "items", ())
            if isinstance(preview_items, (tuple, list)):
                for item in preview_items[:FILE_PREVIEW_LIMIT]:
                    print(item.target, item.issue, item.action, item.path, item.reason)
                print("Full review: preflight.items | Gaps: preflight.gaps")
    finally:
        if PREFLIGHT_ONLY:
            workspace.close()
            WORKSPACE_READY = False

if OPEN_RUN_ID is not None:
    try:
        result = workspace.open_result(TASK, OPEN_RUN_ID)
    except Exception as error:
        print(f"Could not reopen {TASK} run {OPEN_RUN_ID!r}: {error}")
        raise
    print(f"Reopened run {result.manifest['task']['run_id']}. Manifest: {result.manifest_path}")
elif PREFLIGHT_ONLY:
    print("Preflight only. Data root closed. Set PREFLIGHT_ONLY = False and rerun Workspace and Run to execute.")
elif SHOW_PROGRESS:
    if not isinstance(PROGRESS_DETAIL, str) or PROGRESS_DETAIL not in ("compact", "standard", "detailed"):
        raise ValueError("PROGRESS_DETAIL must be compact, standard or detailed.")
    try:
        valid_poll_interval = (type(PROGRESS_POLL_SECONDS) in (int, float)
                               and PROGRESS_POLL_SECONDS > 0 and isfinite(PROGRESS_POLL_SECONDS))
    except OverflowError:
        valid_poll_interval = False
    if not valid_poll_interval:
        raise ValueError("PROGRESS_POLL_SECONDS must be a finite positive number.")

    def show_run_progress(handle):
        try:
            display_analytical_progress(handle, detail=PROGRESS_DETAIL, poll_interval=PROGRESS_POLL_SECONDS)
        except Exception as error:
            print(f"Progress display stopped ({type(error).__name__}). Waiting for the task result.")

    task_handle = workspace.submit(plan)
    try:
        print(f"Run ID: {task_handle.run_id}")
        show_run_progress(task_handle)
        result = task_handle.result()
    except KeyboardInterrupt:
        task_handle.cancel()
        print("Cancellation requested. Wait for active calls to close. "
              "Resume waiting with result = task_handle.result().")
        show_run_progress(task_handle)
        result = task_handle.result()
else:
    result = workspace.run(plan)

if result is not None:
    status = (result.manifest.get("outcome") or {}).get("execution")
    if status in ("failed", "cancelled", "unknown", "partial"):
        print("STRATBOX", status.upper(), "· Check Results for diagnostics and verified files.")
'''

RESULTS = '''
if globals().get("result") is None:
    raise RuntimeError("Run or reopen the task, or retrieve its result with result = task_handle.result().")

from collections import Counter
from itertools import islice


preview_limit = globals().get("FILE_PREVIEW_LIMIT", 12)
if preview_limit is not None and (type(preview_limit) is not int or preview_limit < 0):
    raise ValueError("FILE_PREVIEW_LIMIT must be a nonnegative integer or None.")


def preview(items):
    yield from islice(items, preview_limit)
    if preview_limit is not None and len(items) > preview_limit:
        print(f"  +{len(items) - preview_limit} more. See the run manifest or set FILE_PREVIEW_LIMIT = None.")


def measured(value, unit=""):
    if value is None:
        return "unavailable"
    if isinstance(value, float):
        return f"{value:.6g}{unit}"
    return f"{value}{unit}"


def fields(values, keys, unit=""):
    return ", ".join(f"{key}={measured(values.get(key), unit)}" for key in keys)


def show_execution_measurements(manifest):
    if manifest.get("reused_from"):
        print("Reused verified edition from run", manifest["reused_from"], manifest.get("reuse"))
        return
    timing = manifest.get("timing") or {}
    elapsed = timing.get("total_seconds")
    if elapsed is None:
        elapsed = (manifest.get("metrics") or {}).get("elapsed_seconds")
    print("Run time before manifest publication:", measured(elapsed, " s"))
    phases = ("discovery", "acquisition", "extraction", "calculation", "rendering",
              "delivery", "reporting", "state_update")
    intervals = {phase: timing.get(f"{phase}_seconds") for phase in phases}
    print("Stage intervals (may overlap, delivery is local):", fields(intervals, phases, " s"))

    workers = timing.get("worker_time") or {}
    seconds = workers.get("seconds_by_phase") or {}
    completed = workers.get("completed_by_phase") or {}
    worker_phases = dict.fromkeys((*seconds, *completed))
    print("Summed worker time:", ", ".join(
        f"{phase}={measured(seconds.get(phase), ' s')} "
        f"({measured(completed.get(phase))} completed)" for phase in worker_phases
    ) or "unavailable")

    parallelism = manifest.get("parallelism") or {}
    print("Parallelism:", fields(parallelism, ("configured_workers", "peak_active_workers")))
    capacity = ("configured_active_runs", "configured_network", "configured_storage_write",
                "configured_http_per_origin")
    if any(parallelism.get(key) is not None for key in capacity):
        print("Pool limits:", fields(parallelism, capacity))
    http = ("peak_active_downloads", "peak_streaming_downloads")
    if any(parallelism.get(key) is not None for key in http):
        print("HTTP peaks:", fields(parallelism, (*http, "http_measurement_scope")))

    traffic = parallelism.get("http_traffic")
    if traffic:
        print("HTTP exchanges:", fields(traffic, ("calls", "responses", "not_modified", "peak_active", "capacity")))
        print("Completed HTTP bodies (excludes headers and interrupted reads):",
              fields(traffic, ("wire_bytes", "response_bytes"), " B"))

    work = manifest.get("progress_work") or {}
    units = work.get("units") or {}
    if units.get("stages"):
        print("Distinct units reaching each stage (may overlap):", fields(units["stages"], units["stages"]))
    if units.get("longest_action"):
        print("Longest completed batch action:", fields(units["longest_action"], ("key", "phase", "elapsed_seconds")))
    if units.get("journal_error"):
        print("Stage journal unavailable:", units["journal_error"])
    if manifest.get("reused_from"):
        print("Verified output reused from run", manifest["reused_from"])
    print("Logical commands:", fields(work.get("logical") or {}, (
        "total_status", "known", "settled", "succeeded", "failed", "partial",
        "cancelled", "unknown", "blocked", "skipped")))
    service = (manifest.get("physical_work") or {}).get("service") or {}
    print("Unique service invocations:", fields(service, (
        "invocations_started", "invocations_finished", "backend_raised")))
    print("Work reuse (counters can overlap):", fields(work.get("physical") or {}, (
        "scope", "cache_hits", "joined_consumers", "invocations_avoided")))

    resources = manifest.get("resources") or {}
    print("Managed memory peaks:", fields(resources.get("values") or {}, (
        "peak_resident_bytes", "peak_working_bytes", "peak_owned_bytes"), " B"))
    rss = {when: (resources.get(f"process_memory_{when}") or {}).get("peak_rss_bytes")
           for when in ("before", "after")}
    if any(value is not None for value in rss.values()):
        print("Process-lifetime RSS peak (may include earlier runs):", fields(rss, rss, " B"))
    storage = {when: (resources.get(f"storage_{when}") or {}).get("physical") or {}
               for when in ("before", "after")}
    print("Storage accounted for by its owner (excluding output files):")
    for key in ("owner_accounted_bytes", "object_bytes"):
        before, after = (storage[when].get(key) for when in ("before", "after"))
        change = f"{after - before:+d} B" if before is not None and after is not None else "unavailable"
        print(f"  {key} | before={measured(before, ' B')} | after={measured(after, ' B')} | change={change}")


def show_coverage(coverage):
    from stratbox.sdk._summary import fulfillment_summary

    fulfillment = fulfillment_summary(coverage.get("fulfillment")) or {}
    identity = ("run_id", "scope_id", "rule_id", "phase", "basis_identity", "expectation_identity")
    records = {tuple(record[field] for field in identity): record
               for record in fulfillment.get("records", ())}
    links = fulfillment.get("inventory_links", {})
    for name, group in coverage.get("groups", {}).items():
        scope = (fields(group, ("expected", "remaining")) if group.get("closed")
                 else f"{fields(group, ('known',))} (open inventory, total unknown)")
        print(f"{name} | {fields(group, ('source', 'required'))} | {scope} | "
              f"{fields(group, ('processed', 'missing', 'failed', 'not_attempted'))}")
        if group.get("closed"):
            print(f"  Processed {group.get('processed')} of {group.get('expected')} requested units.")
        else:
            print("  The observed inventory does not establish full period coverage.")
        if name in links:
            record = records.get(tuple(links[name]))
            if record is None:
                print("  Fulfillment: linked record unavailable in this page.")
            else:
                details = ("rule_id", "phase", "status") + tuple(
                    key for key in ("counts", "admission", "reason_code") if record[key] is not None)
                print("  Fulfillment:", fields(record, details))

    gaps = [(name, key, unit) for name, inventory in (coverage.get("units_by_group") or {}).items()
            for key, unit in inventory.items() if unit.get("status") != "processed"]
    if gaps:
        print("Coverage gaps:", len(gaps))
        for name, key, unit in preview(gaps):
            details = [str(d.get("code") or d.get("message") or d) if isinstance(d, dict) else str(d)
                       for d in unit.get("diagnostics", ())]
            detail = unit.get("detail")
            if detail and hasattr(detail, "get"):
                details.extend(item["code"] for item in detail.get("failures", ())
                               if hasattr(item, "get") and item.get("code"))
                if not details:
                    details.append(str(detail))
            elif detail:
                details.append(str(detail))
            details = list(dict.fromkeys(details))
            print(f"  {name} | {key} | {unit.get('status')} | {', '.join(details)[:320]}")
    related = coverage.get("related_obligations") or ()
    if related:
        print("Related obligations (up to 5 shown, see run manifest):")
        for record in related[:5]:
            print(" ", fields(record, ("run_id", "rule_id", "phase", "status", "coverage_status")))


manifest = result.manifest
run_id = manifest["task"]["run_id"]
outcome = manifest["outcome"]
print("Run ID:", run_id, "| Execution:", outcome["execution"], "| Coverage:", outcome["coverage"], flush=True)

files, downloads = result.presentation()
main_products, reports = [], []
if "space_members" in manifest:
    # The verified paths follow the saved selection. Earlier revisions can share a public name.
    verified_files = {}
    verified_reports = {path.name: path for path in result.reports()}
    downloadable = set(downloads)
    layers = Counter()
    companions = 0
    for ref, path in zip(result.selection, files, strict=True):
        layers[ref.role] += 1
        if path not in downloadable:
            if result.member_role(ref) == "metadata":
                companions += 1
            verified_files[ref.key] = path
            continue
        role = result.member_role(ref)
        group = reports if role == "report" else main_products
        group.append({"name": ref.relative_path, "role": role, "required": True,
                      "path": path, "delivery": "confirmed"})
    for product in manifest.get("products") or ():
        if product["role"] == "report":
            path = verified_reports.pop(product.get("name"), None)
            delivery = product["delivery"]
            if delivery == "confirmed" and path is None:
                delivery = "unavailable"
            reports.append({**product, "path": path, "delivery": delivery})
        elif product["delivery"] != "confirmed":
            main_products.append(product)
    for name, path in verified_reports.items():
        reports.append({"name": name, "role": "report", "delivery": "confirmed",
                        "required": False, "path": path})
    print("Verified space members by layer:", dict(layers))
    print("Primary files:", len(downloads), "| Companion metadata:", companions,
          "| Verified reports:", sum(item["delivery"] == "confirmed" for item in reports))
else:
    verified_files = {path.relative_to(result.output_dir).as_posix(): path for path in files}
    for product in manifest.get("products") or ():
        path = verified_files.pop(product.get("name"), None)
        delivery = product["delivery"]
        if delivery == "confirmed" and path is None:
            delivery = "unavailable"
        group = reports if product["role"] == "report" else main_products
        group.append({**product, "delivery": delivery, "path": path})

delivery_counts = Counter(product["delivery"] for product in main_products)
delivery_summary = ", ".join(f"{count} {status}" for status, count in sorted(delivery_counts.items()))
print("Delivery (main products):", delivery_summary or "no main products")
from stratbox.sdk.notebook import publication_review
for line in publication_review(manifest):
    print(line)
if manifest.get("failure"):
    failure = manifest["failure"]
    print(failure.get("code", failure.get("type", "Failure")), failure.get("message", ""))

show_coverage(manifest.get("coverage") or {})
show_execution_measurements(manifest)

journal = manifest.get("journal", {})
if journal.get("source_state_failure"):
    print("Saved source index update:", journal["source_state_failure"]["message"])
if journal.get("diagnostic_counts"):
    print("Diagnostics:", journal["diagnostic_counts"])

metrics = manifest.get("metrics", {})
if metrics.get("forms") and not manifest.get("reused_from"):
    if metrics.get("first_workbook"):
        print("First workbook prepared:", metrics["first_workbook"],
              measured(metrics["first_workbook_seconds"], " s"))
    for code, report in metrics["forms"].items():
        calendar = report.get("calendar") or {}
        sources = Counter()
        for issue in report.get("issues", {}).values():
            original = issue.get("original") or {}
            sources["http" if original.get("http_status") else original.get("kind") or "unavailable"] += 1
        print("Form", code, "|", report.get("status", "pending"), "| Inputs:", dict(sources),
              "| Prepared after:", measured(report.get("ready_after_seconds"), " s"))
        print("  Calendar:", fields(calendar, ("requested_date_to", "date_to", "observed_through",
                                              "freshness", "closed")))
    if metrics.get("index_error"):
        print("Publication index error:", metrics["index_error"].get("code"))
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


def show_products(title, products):
    available = sum(product["delivery"] == "confirmed" for product in products)
    print(f"{title}: {available} available and confirmed")
    for product in preview(products):
        name = product.get("name") or product["product_key"]
        delivery = product["delivery"]
        if delivery == "confirmed":
            show_file(product["path"])
        else:
            print(f"{name} | {product['role']} | {delivery}")


if outcome["coverage"] in {"unknown", "partial", "none", "conflicted"} or (
        files and outcome["execution"] != "succeeded"):
    print("Coverage or execution is limited. Review coverage and delivery before using the files.")

show_products("Main products", main_products)
show_products("Reports", reports)
if verified_files:
    print("Other verified files:")
    for path in preview(verified_files.values()):
        show_file(path)
print("Run manifest:")
show_file(result.manifest_path)

if globals().get("DOWNLOAD_ZIP", False) and ZIP_FOLDER is None and not downloads:
    print("ZIP skipped. This run has no downloadable results. Choose a published folder to export separately.")
elif globals().get("DOWNLOAD_ZIP", False):
    from contextlib import ExitStack

    if ZIP_MEMBER_IDS is not None and ZIP_FOLDER is None:
        raise ValueError("Select ZIP_FOLDER before choosing individual ZIP_MEMBER_IDS.")
    if ZIP_FOLDER is not None:
        selection = workspace.folder(ZIP_FOLDER)
        if ZIP_MEMBER_IDS is not None:
            selection = selection.select(member_ids=ZIP_MEMBER_IDS)
        zip_mode = "folder"
    else:
        selection = result
        zip_mode = "replay" if manifest.get("task", {}).get("name") in ("dbf_csv", "cbr_originals") else "exact"
    if globals().get("download_session") is not None:
        download_session.close()
    # Colab reads asynchronously. Retain the temporary file until the host is done.
    with ExitStack() as pending:
        download = pending.enter_context(workspace.export_zip(selection, mode=zip_mode))
        print("Selected for ZIP:", download.descriptor.count, "files |", download.descriptor.input_bytes, "bytes")
        print("Temporary ZIP:", len(download.members), "members |", download.size, "bytes |", download.sha256)
        show_file(download.path)
        download_session = pending.pop_all()
    print("After downloading, call download_session.close() to remove the temporary ZIP.")
    downloads = (download.path,)
if (AUTO_DOWNLOAD or globals().get("DOWNLOAD_ZIP", False)) and IN_COLAB and downloads:
    try:
        from google.colab import files as colab_files
    except Exception as error:
        print(f"Browser downloads unavailable ({type(error).__name__}). Run ID {run_id}. "
              "Use the paths shown above.")
    else:
        for path in downloads:
            try:
                colab_files.download(str(path))
                print("Offered to the browser. Receipt is unconfirmed.")
            except Exception as error:
                print(f"Browser download failed ({type(error).__name__}). Run ID {run_id}. "
                      f"Open the file manually at {path}")
if globals().get("RAISE_ON_FAILURE", False) and outcome["execution"] in ("failed", "cancelled", "unknown"):
    raise RuntimeError(f"Stratbox {outcome['execution']} · {run_id} · {result.manifest_path}")
'''


RESULTS = (
    'if globals().get("PREFLIGHT_ONLY") and globals().get("result") is None:\n'
    '    print("Preflight only. No run output was requested.")\n'
    'else:\n' + textwrap.indent(RESULTS.strip(), '    ')
)


REGIONAL_FILENAME = 'Stratbox_Regional_Mart.ipynb'
REGIONAL_SETTINGS = '''
from importlib.util import find_spec
from pathlib import Path

try:
    IN_COLAB = find_spec("google.colab") is not None
except ModuleNotFoundError:
    IN_COLAB = False

from os import environ
DATA_ROOT = Path(environ.get("STRATBOX_DATA_ROOT") or (
    "/content/stratbox" if IN_COLAB else Path.cwd() / "stratbox-data")).expanduser()
RAISE_ON_FAILURE = IN_COLAB  # Raise after diagnostics on failed, cancelled or unresolved runs.
if IN_COLAB and DATA_ROOT == Path("/content/stratbox"):
    print("Temporary Colab storage. Preserve the entire closed DATA_ROOT including hidden files before disconnecting.")
NETWORK = "cbr"  # cbr, offline, or registered for additional publishers
PROFILE = {profile!r}  # ru-macro or ru-core
AS_OF = None  # Information cutoff, YYYY-MM-DD. Defaults to today in Moscow.
DATE_TO = None  # Last closed month to display. Example: "2026-01-31".
NETWORK_TARGETS = None  # Retry only listed targets, e.g. ["cbr.funding.funds_org"]. Preserve local inputs.
COVERAGE_ZIP = False  # Export the books and coverage.json together to a temporary directory.
REUSE = "missing"  # Fill gaps or use "validate" for publisher checks.
PREFLIGHT_ONLY = False  # Skip imports and execution. Inspect the local plan only.
MAX_PARALLEL = {parallelism}
ARCHIVE_FOLDER = None  # Optional dated CSV directory, Tabularium root or its data directory.
ALLOW_PARTIAL = {allow_partial!r}  # Preserve earlier complete books if inputs are missing.
AUTO_DOWNLOAD = False  # Colab only
REPLAY = False
STRICT_INSTALL = True  # Set False only for an explicitly unverified development session.
HTTP_POLICY = "auto"  # Use "routed_only" to forbid direct publisher requests.
PROVIDER_DISCOVERY = True
TASK = "regional_mart"
INSTALL_SYSTEM_RAR = None
RUN_MODE = "offline" if NETWORK == "offline" else "update"
REVISION = {revision!r}
INSTALL_FROM_GIT = IN_COLAB and NETWORK != "offline"
LOCAL_WHEEL = None  # Local wheel, with its dependencies in the same directory.
LOCAL_WHEEL_RELEASE_RECORD = None
READY = False
'''

REGIONAL_IMPORT = '''
if not READY:
    raise RuntimeError("Run the environment cell first.")
with DataSpace.open(DATA_ROOT, mode="offline", network="offline", provider_policy=provider_policy("offline")) as space:
    for target in ("cbr.project_finance.escrow", "fns.1yur", "fns.sme", "rosstat.population_municipalities",
                   "rosstat.socioeconomic_regions.industrial_production"):
        print(target, space.incoming(target, create=False))
    if ARCHIVE_FOLDER is not None:
        print("Historical records to review with the plan:", ARCHIVE_FOLDER)
'''

REGIONAL_RUN = '''
if not READY or NETWORK not in {"cbr", "offline", "registered"}:
    raise RuntimeError("Check the environment and network setting.")
result = None
books = ()
mode = "offline" if NETWORK == "offline" else "update"
print("Regional data root:", DATA_ROOT, "| Publisher policy:", NETWORK, "| Reuse:", REUSE, flush=True)
with DataSpace.open(DATA_ROOT, mode=mode, network=NETWORK, reuse=REUSE, parallelism=MAX_PARALLEL,
                    provider_policy=provider_policy(mode)) as space:
    inputs = {} if ARCHIVE_FOLDER is None else {"archive_folder": ARCHIVE_FOLDER}
    inputs.update({key: value for key, value in (("as_of", AS_OF), ("date_to", DATE_TO),
                   ("network_targets", NETWORK_TARGETS)) if value is not None})
    plan = space.prepare("regional_mart", profile=PROFILE, prepare="missing",
                         allow_partial=ALLOW_PARTIAL, **inputs)
    preflight = space.preflight(plan)
    print("Preflight:", preflight.summary(), flush=True)
    from collections import Counter
    for publisher in sorted({i.target.partition(".")[0] for i in preflight.items}):
        rows = [i for i in preflight.items if i.target.partition(".")[0] == publisher]
        print(publisher.upper(), "| targets", len({i.target for i in rows}),
              "| decisions", dict(Counter(i.action for i in rows)))
    if NETWORK == "cbr":
        print("FNS and Rosstat use local inputs only under this policy.")
    if ARCHIVE_FOLDER is not None:
        archive = [item for item in preflight.items
                   if item.role == "records" and item.target in {"fns.1yur", "fns.sme"}]
        print("FNS records:", dict(Counter(item.action for item in archive)))
        for reason in dict.fromkeys(item.reason for item in archive if item.reason):
            print(reason)
    if PREFLIGHT_ONLY:
        for item in getattr(preflight, "gaps", ())[:12]:
            print(item.target, item.issue, item.action, item.path)
        print("Full review: preflight.items | Gaps: preflight.gaps")
    if not PREFLIGHT_ONLY:
        result = space.run(plan)
        books = result.downloads()
        if COVERAGE_ZIP and books:
            from contextlib import ExitStack
            if globals().get("download_session") is not None:
                download_session.close()
            with ExitStack() as pending:
                download = pending.enter_context(space.export_zip(result, mode="edition", include_coverage=True))
                coverage_zip = download.path
                print("Verified books and coverage.json:", coverage_zip, "SHA256", download.sha256)
                print("Call download_session.close() after downloading.")
                download_session = pending.pop_all()
if result is not None:
    print("Outcome", result.outcome, "· Run", result.run_id)
    print("Run manifest:", result.manifest_path)
    from stratbox.sdk.notebook import publication_review
    for line in publication_review(result.manifest):
        print(line)
    for warning in result.manifest.get("warnings", ()):
        print(warning)
    if books:
        print("Result snapshot", result.snapshot_id)
        print("Input snapshot", result.manifest.get("input_snapshot"))
        print("Use books for the saved paths. Reopen the run inside DataSpace for additional verified reads.")
        if not COVERAGE_ZIP:
            print("Set COVERAGE_ZIP = True and rerun to export the verified books with coverage.json.")
        for book in books:
            print(book)
    else:
        print("No books delivered. Inspect the inputs and the run manifest.")
else:
    print("Preflight only. No archive import or edition requested.")
if IN_COLAB and AUTO_DOWNLOAD and books:
    from google.colab import files
    for book in ((coverage_zip,) if COVERAGE_ZIP else books):
        files.download(str(book))
        print("Offered to the browser. Receipt is unconfirmed.")
if (result is not None and globals().get("RAISE_ON_FAILURE", False)
        and result.outcome in ("failed", "cancelled", "unknown")):
    raise RuntimeError(f"Stratbox {result.outcome} · {result.run_id} · {result.manifest_path}")
'''

REGIONAL_REPLAY = '''
replay_books = ()
if REPLAY and not PREFLIGHT_ONLY:
    if result is None or not books:
        raise RuntimeError("Build an edition before replaying its snapshot.")
    with DataSpace.open(DATA_ROOT, create=False, mode="offline", network="offline", provider_policy=provider_policy("offline")) as space:
        replay = space.run("regional_mart", profile=PROFILE, snapshot_id=result.snapshot_id,
                           allow_partial=ALLOW_PARTIAL)
        replay_books = replay.downloads()
        print(replay.outcome, *replay_books, sep="\\n")
'''


def _source_setup(task, revision, identity):
    spec = SPECS[task]
    profiles = {(local, skip_rar): spec.installation_extras(
        mode='offline' if local else 'update', formats=('zip', 'dbf') if skip_rar else None)
        for local in (True, False) for skip_rar in (True, False)}
    prelude = INSTALL_CONTEXT.format(task=task, profiles=profiles, revision=revision, identity=identity,
                                    modules={key: EXTRA_MODULES[key] for key in ('notebooks', *spec.extras)})
    return (prelude + 'if LOCAL_WHEEL is not None or INSTALL_FROM_GIT:\n'
            + textwrap.indent(INSTALL_PACKAGE.strip(), '    ') + '''
else:
    try:
        installed_dist = distribution("stratbox")
    except PackageNotFoundError as exc:
        if STRICT_INSTALL:
            raise RuntimeError("Install Stratbox locally or set LOCAL_WHEEL and restart this kernel.") from exc
        installed_dist = None
    provenance = current_provenance()
    vcs = provenance.get("vcs_info", {})
    git_verified = (provenance.get("url") == REPOSITORY and vcs.get("vcs") == "git"
                    and vcs.get("commit_id") == REVISION)
    archive_digest = archive_sha256(provenance)
    if not git_verified:
        release_record = checked_record(archive_digest)
    verified = git_verified or bool(release_record)
    INSTALLATION = {
        "installation": "current environment",
        "revision_verified": verified,
        "package_version": installed_dist.version if installed_dist else None,
        "python_version": python_version(),
        "source_revision": REVISION if verified else None,
        "archive_sha256": archive_digest,
    }
    INSTALL_VERIFIED = True
installed_provenance = current_provenance()
''' + ('if "rar" in selected_extras:\n' + textwrap.indent(RAR_SETUP.strip(), '    ') if 'rar' in spec.extras else ''))


def _regional_sources(revision, identity):
    environment = ('READY = False\n' + _source_setup('regional_mart', revision, identity)
                   + '\n' + CHECK_INSTALL + '''
if not hasattr(DataSpace, "preview_regional_archive"):
    raise RuntimeError("Install the regional edition of Stratbox and restart the kernel.")
READY = True
''')
    return (
        ('markdown', '# Regional mart\n\nOne root, 103 territory rows and three Excel books under '
         '`wiki/regional-mart`. All calendars start at 31 December 2019. Flows cover the entire month, quarter or year. '
         'Stocks use closing dates. Missing components leave a blank. The last 30 sheets cover SMEs. '
         'The standard profiles exclude mortgage breakdowns and bank offices.'),
        ('markdown', '## 1. Choose a data root\n\nUse persistent storage in Jupyter. Colab defaults to '
         '`/content/stratbox`, which is temporary. Choose `cbr` for Bank of Russia access only or '
         '`offline` for local data. Use `registered` only where other registered publishers are accessible. '
         'The first online run can download many dated publications. Excluded files are identified by name and issue.'),
        ('code', REGIONAL_SETTINGS.format(revision=revision, parallelism=_parallelism('regional_mart'),
                                         **SPECS['regional_mart'].defaults)),
        ('markdown', '## 2. Check the environment\n\nJupyter checks the installed package against the pinned revision and release record. '
         'For offline installation set `LOCAL_WHEEL` and place the required wheels beside it. '
         'Colab can install the pinned public revision. This requires Git and package index access.'),
        ('code', environment),
        ('markdown', '## 3. Review manual destinations and choose history\n\nPlace original '
         'documents directly in their displayed folders. To import existing regional CSVs, set '
         '`ARCHIVE_FOLDER` to dated files or a local Tabularium root containing `data/records`. '
         'Preflight reviews these inputs without importing them. The run admits the selected records. '
         'Skip external import by leaving the setting at `None`.'),
        ('code', REGIONAL_IMPORT),
        ('markdown', '## 4. Build and list the three workbooks\n\nThe default macro profile includes '
         'project finance and comparable industrial indices in monthly and annual books. '
         'A partial edition has its own folder, displays usable values and '
         'reports missing inputs. Read the index in each workbook before using the data.'),
        ('code', REGIONAL_RUN),
        ('markdown', '## 5. Optional offline replay\n\nSet `REPLAY = True` and run this cell after a '
         'successful or partial delivery. Keep the entire closed data root, including hidden files. '
         'To reopen saved output in a new session, use `space.open_result("regional_mart", run_id)`.'),
        ('code', REGIONAL_REPLAY),
    )


def _cell(kind, source, identifier):
    source = textwrap.dedent(source).strip() + '\n'
    if kind == 'code':
        compile(source, identifier, 'exec')
    cell = {'cell_type': kind, 'id': identifier, 'metadata': {}, 'source': source.splitlines(True)}
    if kind == 'code':
        cell.update(execution_count=None, outputs=[])
    return cell


def _write_notebook(path, task, revision, sources):
    notebook = {
        'nbformat': 4, 'nbformat_minor': 5,
        'metadata': {
            'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'},
            'language_info': {'name': 'python'}, 'colab': {'provenance': []},
            'stratbox': {'task': task, 'revision': revision, 'default_parallelism': _parallelism(task)},
        },
        'cells': [_cell(kind, source, f'{task}-{index:02}')
                  for index, (kind, source) in enumerate(sources, start=1)],
    }
    path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return path


def build(output, *, revision, archive=None):
    """Write portable notebook JSON, with no executed output or mutable pin."""
    if re.fullmatch(r'[0-9a-f]{40}', revision) is None:
        raise ValueError('Supply the complete lowercase 40-character source commit.')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    if set(SPECS) != set(TASKS) | {'regional_mart'}:
        raise ValueError('Analytical client set differs from the installed task catalog.')
    identity = implementation_identity()
    paths = []
    for task, (filename, title, extras, rar, description, options) in TASKS.items():
        options = textwrap.indent(textwrap.dedent(options).strip(), '    ')
        task_settings = ''
        if rar:
            task_settings = 'INSTALL_SYSTEM_RAR = None  # Auto in Colab, opt in explicitly elsewhere.'
        sources = (
            ('markdown', f'# {title}\n\n{description}'),
            ('markdown', '## 1. Settings'),
            ('code', SETTINGS.format(task=task, revision=revision, options=options,
                                    parallelism=_parallelism(task), task_settings=task_settings)),
            ('markdown', '## 2. Install'),
            ('code', _source_setup(task, revision, identity)),
            ('markdown', '## 3. Workspace'),
            ('code', ENVIRONMENT),
            ('markdown', '## 4. Run or reopen'),
            ('code', RUN),
            ('markdown', '## 5. Results'),
            ('code', RESULTS),
        )
        paths.append(_write_notebook(output / filename, task, revision, sources))
    paths.append(_write_notebook(output / REGIONAL_FILENAME, 'regional_mart', revision, _regional_sources(revision, identity)))
    readme = output / 'README.md'
    readme.write_text(
        '# Stratbox analytical notebooks\n\n'
        f'Target core revision: `{revision}`.\n\n'
        f'## [Regional mart]({REGIONAL_FILENAME})\n\n'
        'Choose one data root. All notebooks verify package origin and code identity by default. '
        'For an installed distribution set LOCAL_WHEEL_RELEASE_RECORD to its matching release record. '
        'Only set STRICT_INSTALL=False for explicitly unverified development. '
        'Use HTTP_POLICY="routed_only" to require routed HTTP access. '
        'Online Colab installs the pinned core. Local wheels can supply offline installations. '
        'Use `NETWORK="cbr"` for Bank of Russia access, `"offline"` for local data only '
        'or `"registered"` for all supported publishers. '
        'Set `ARCHIVE_FOLDER` to an optional Tabularium checkout or a folder of historical CSVs. '
        'Use `NETWORK_TARGETS` to retry named sources while keeping all eligible local inputs. '
        'Set `COVERAGE_ZIP = True` for a verified three-book ZIP with coverage.json. '
        'Use `PREFLIGHT_ONLY` to review the plan without importing those files. Monthly, quarterly and annual '
        'books share a snapshot. Flows require complete periods. The final sheets cover SMEs. '
        'The last cell can rebuild the snapshot offline.\n\n'
        '## Source and calculation notebooks\n\n'
        'Open one notebook in Google Colab or local Jupyter, adjust Settings, and run the cells in order. '
        '`MAX_PARALLEL` defaults to 4, or 12 for the original workbook archiver. '
        'Reduce it on a constrained host. A preflight summary precedes execution. '
        'The notebook reports HTTP 403 responses separately from local skips. '
        'After repeated denials, check access before retrying or provide local data. '
        'Colab raises on failed runs after diagnostics. Partial deliveries remain available. '
        'The optional STRATBOX_DATA_ROOT environment variable sets a shared local root. '
        'Set `PREFLIGHT_ONLY = True` to skip processing and downloads. '
        'For source clients, `DISCOVER = True` allows publisher index requests during preflight. '
        '`REUSE = "missing"` fills gaps. Choose `"validate"` to check current publisher data. '
        '`FILE_PREVIEW_LIMIT` limits displayed paths without changing delivery or download selection. '
        '`EXTRACTED_NAMING = "dated"` distinguishes repeated extracted DBF filenames across dates. '
        '`SHOW_PROGRESS` enables live progress. `PROGRESS_DETAIL` accepts `compact`, `standard` or '
        '`detailed`. `PROGRESS_POLL_SECONDS` controls the display refresh interval.\n\n'
        'Use `INSTALL_FROM_GIT = True` for a verified Git install. For a qualified local wheel, set `LOCAL_WHEEL` and '
        '`LOCAL_WHEEL_RELEASE_RECORD` to the matching wheel and release record. The record binds the revision, '
        'wheel SHA-256 and build identity. After changing the installed revision or wheel, start a fresh '
        'Python session and rerun Settings and Install.\n\n'
        '| Task | Notebook | Required inputs | Products | Mode details |\n'
        '| --- | --- | --- | --- | --- |\n' +
        ''.join(f'| `{task}` | [{values[0]}]({values[0]}) | ' + ' | '.join(TASK_GUIDE[task]) + ' |\n'
                for task, values in TASKS.items()) +
        '\n`update` follows the selected reuse policy. `refresh` requests originals again. '
        '`offline` and `rebuild` use explicit or retained originals without network access. '
        'For offline installation, point `LOCAL_WHEEL` to the trusted Stratbox wheel and put '
        'wheels for any missing dependencies beside it. This disables the public package index and '
        'automatic system installs. The data source policy is separate from package installation. '
        'A compressed RAR requires an external extractor. The banking notebooks test that capability '
        'and allow ZIP and direct DBF inputs when it is unavailable. '
        'The DBF client keeps verified CSV pairs across access gaps by default. '
        'Use `allow_partial=False` for closed, complete coverage. Keep `strict=True` to block invalid conversions. '
        'Use ISO dates for date filters. Discovery can leave the coverage denominator unknown.\n\n'
        'Set `OPEN_RUN_ID = None` for a new run, or enter a saved Run ID in Settings to reopen it. '
        'Opening uses the original task and data root. Results shows execution, coverage and delivery '
        'independently, with measured work and currently verified files. Use the displayed paths for '
        'manual download if a browser transfer fails.\n\n'
        '## One data root and optional downloads\n\n'
        'Colab uses `/content/stratbox`. Local Jupyter uses `stratbox-data` under the working directory. '
        'Workspace previews source folders under `originals/`. For a manual delivery, create the required '
        'folder if absent and put the files directly inside it before Run. Online deliveries create their '
        'own folders and keep publisher filenames by default.\n\n'
        '`ORIGINAL_NAMING="original"` keeps the supplied name. For dated publications, choose '
        '`year`, `month` or `day` for `YYYY`, `YYYY-MM` or `YYYY-MM-DD`. '
        'The `prefix-year`, `prefix-month` and `prefix-day` presets use a source-specific prefix. '
        'For example, `ORIGINAL_NAMING="prefix-month"` and `ORIGINAL_PREFIX="escrow"` '
        'publish `escrow-2022-07.xlsx`. Choose a precision that separates issues and use '
        'the default source-specific prefix when several series share one folder. '
        'Date presets require a publication date of the requested precision. '
        'For a per-source choice, set `ORIGINAL_NAMING = {"cbr.project_finance.escrow": "month"}`. '
        'Other sources keep their names. '
        'Manual uploads stay in place.\n\n'
        'The task routes publisher bytes to `originals/`, technical conversions to `readables/`, '
        'source-specific tables to `records/` and finished products to `wiki/`. '
        'Escrow records use `records/russia/authorities/cbr/project-finance/YYYY/YYYY-MM-DD.csv` '
        'regardless of the workbook naming preset. The `_registry/` folder '
        'holds registries. The `universe/` folder is for the integrated database. Colab storage is temporary.\n\n'
        'Set `DOWNLOAD_ZIP` to package the saved selection. For a folder, set `ZIP_FOLDER` to its relative '
        'path. Use `ZIP_MEMBER_IDS` for a subset of the full relative paths in that folder. '
        'Inspect `workspace.folder(ZIP_FOLDER).members` for eligible files and use each file’s '
        '`relative_path` as its selection ID. '
        'After the transfer finishes, call `download_session.close()`. Use `close_workspace()` before switching notebooks. Preview closes the root automatically.\n\n'
        '## Save and reopen a run in another session\n\n'
        '1. Wait for tasks and downloads to finish. Close the space with `workspace.close()`. '
        'Record the task, run ID, core revision and absolute `DATA_ROOT`.\n'
        '2. Save the complete closed data root including hidden state and registries to durable storage '
        'outside the space. Verify file checksums. A product download alone cannot restore the run.\n'
        '3. Restore the complete root in a fresh session and set `DATA_ROOT` to its location. '
        'Install the matching core, set `OPEN_RUN_ID` and run the cells in order. '
        'Compare the ID and the checksums of the verified products.\n', encoding='utf-8')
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
