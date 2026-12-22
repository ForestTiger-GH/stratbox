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

from stratbox.sdk.analytical.catalog import TASKS as SPECS
from stratbox.sdk.notebook_requirements import installation_extras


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

COMMON_SETTINGS = '''
from os import environ
from pathlib import Path
import sys

TASK = {task!r}
REVISION = {revision!r}
IN_COLAB = ("google.colab" in sys.modules or "google.colab._kernel" in sys.modules)
SHARED_DIRECTORY = ''  # Raw directory address. Leave empty for the host default.
HOST_DIRECTORY = environ.get("STRATBOX_HOST_DIRECTORY") == "1"
DATA_ROOT = Path(environ.get("STRATBOX_DATA_ROOT") or (
    "/content" if IN_COLAB else Path.home() / "stratbox-data"))
NETWORK = "offline" if environ.get("STRATBOX_HOST_POLICY") == "offline" else "cbr"
RUN_MODE = "offline" if NETWORK == "offline" else "update"
REUSE = "missing"  # Choose "validate" for publisher checks.
OPEN_RUN_ID = None  # Reopen saved results without installation or acquisition.
RESUME_PUBLICATION = False  # Explicitly publish this saved run to the shared directory.
PREFLIGHT_ONLY = environ.get("STRATBOX_PREVIEW_ONLY") == "1"
MAX_PARALLEL = {parallelism}
AUTO_DOWNLOAD = False  # Offer individual files to a Colab browser.
RAISE_ON_FAILURE = IN_COLAB
HTTP_POLICY = "auto"
PROVIDER_DISCOVERY = True
PROVIDERS = None
INSTALL_VERIFIED = WORKSPACE_READY = False
if IN_COLAB and DATA_ROOT == Path("/content"):
    print("Temporary Colab storage. Export your selected results before leaving this runtime.")
'''

SETTINGS = COMMON_SETTINGS + '''
DISCOVER = False  # Allow index requests during preflight if network policy permits.
FILE_PREVIEW_LIMIT = 12  # Per section. Set None for a full list.
EXTRACTED_NAMING = "original"  # Use "dated" to distinguish repeated DBF names with save_dbf=True.
# Dated names require a publication date. Keep "original" for undated sources.
ORIGINAL_NAMING = "original"  # original, year, month, day, prefix-year, prefix-month or prefix-day
ORIGINAL_PREFIX = None  # With a prefix preset, use the source slot or enter a label, e.g. "escrow".
DOWNLOAD_ZIP = False  # True to package this run's selection for a temporary download.
ZIP_FOLDER = None  # Or choose a published folder, e.g. "originals/russia/authorities/cbr/funding".
ZIP_MEMBER_IDS = None  # Optional list of full relative paths within ZIP_FOLDER.
SHOW_PROGRESS = True
PROGRESS_DETAIL = "standard"  # compact, standard, detailed
PROGRESS_POLL_SECONDS = 1.0
KEEP_OPEN = False  # Advanced interactive use only. Close with close_workspace().
OPTIONS = {{
{options}
}}
'''

REGIONAL_FILENAME = 'Stratbox_Regional_Mart.ipynb'
REGIONAL_SETTINGS = COMMON_SETTINGS + '''
PROFILE = {profile!r}  # ru-macro or ru-core
AS_OF = None  # Information cutoff, YYYY-MM-DD. Defaults to today in Moscow.
DATE_TO = None  # Last closed month to display. Example: "2026-01-31".
NETWORK_TARGETS = None  # Retry only listed targets, e.g. ["cbr.funding.funds_org"]. Preserve local inputs.
COVERAGE_ZIP = False  # Export the books and coverage.json together to a temporary directory.
ARCHIVE_FOLDER = None  # Optional dated CSV directory, Tabularium root or its data directory.
ALLOW_PARTIAL = {allow_partial!r}  # Preserve earlier complete books if inputs are missing.
REPLAY = False
OPTIONS = {{}}
'''

START = '''
def _start():
    from importlib import invalidate_caches, metadata, util
    import subprocess

    if sys.version_info < (3, 11):
        raise RuntimeError("Select Python 3.11 or newer, then run all cells.")
    if TASK != @TASK@ or REVISION != @PIN@:
        raise RuntimeError("Run Settings from this notebook first.")
    choose = ("In Jupyter select Kernel > Change Kernel > Strategy Box (or your prepared Python "
              "3.11+ kernel), then Run All. If missing, run the environment setup first.")
    if IN_COLAB and "STRATBOX_HOST_POLICY" not in environ:
        choose = "In hosted Colab disconnect and delete the runtime, reconnect, then Run All."
    hosted = (IN_COLAB and "google.colab._kernel" in sys.modules and Path("/content").is_dir()
              and bool(environ.get("COLAB_RELEASE_TAG") or environ.get("COLAB_BACKEND_VERSION"))
              and "STRATBOX_HOST_POLICY" not in environ and "STRATBOX_APPROVED_BUILD" not in environ)
    online = (NETWORK in ("registered", "cbr") and RUN_MODE in ("update", "refresh")
              and HTTP_POLICY == "auto" and OPEN_RUN_ID is None and not SHARED_DIRECTORY and not RESUME_PUBLICATION)
    provisioned = False
    try:
        dist = metadata.distribution("stratbox")
    except metadata.PackageNotFoundError:
        dist = None
    if dist is None and environ.get("STRATBOX_DEVELOPMENT") != "1":
        if not (hosted and online) or util.find_spec("stratbox") is not None:
            raise RuntimeError("Stratbox is missing or shadowed. Select a prepared Python kernel. " + choose)
        extras = @EXTRAS@
        if TASK == "regional_mart" and PROFILE == "regional-mart-pilot-1":
            extras = @PILOT@
        formats = OPTIONS.get("format_preference")
        if formats and "rar" not in formats:
            extras = tuple(x for x in extras if x != "rar")
        requirement = f"stratbox[{','.join(extras)}] @ git+https://github.com/ForestTiger-GH/stratbox.git@{REVISION}"
        print("Preparing the public package in this hosted runtime...")
        try:
            from tempfile import TemporaryDirectory
            with TemporaryDirectory() as temp:
                # A loaded binary cannot be safely upgraded in this process.
                loaded = {name.split(".")[0] for name in sys.modules}
                owners = metadata.packages_distributions()
                names = {name for mod in loaded for name in owners.get(mod, ())}
                lock = Path(temp, "loaded.txt")
                lock.write_text(chr(10).join(f"{n}=={metadata.version(n)}" for n in sorted(names)), encoding="utf-8")
                subprocess.run([sys.executable, "-m", "pip", "install", "--disable-pip-version-check",
                                "--no-input", "-q", "-c", str(lock), requirement],
                               check=True, timeout=600, capture_output=True)
        except (OSError, subprocess.SubprocessError):
            raise RuntimeError("Hosted setup failed. Check Git and package index access in a fresh runtime.") from None
        invalidate_caches()
        dist = metadata.distribution("stratbox")
        provisioned = True
    if dist is not None and environ.get("STRATBOX_DEVELOPMENT") != "1":
        # A saved notebook targets an interface generation, not one exact patch.
        fields = str(dist.version).split(".")
        if len(fields) != 3 or not all(f.isdecimal() and len(f) <= 8 for f in fields):
            raise RuntimeError("Unrecognized Stratbox installation. " + choose)
        version = tuple(map(int, fields))
        if version < (26, 1222, 1145):
            raise RuntimeError(f"Stratbox {dist.version} is too old for this notebook. " + choose)
        copies = {(d.version, str(Path(d.locate_file("")).resolve()))
                  for d in metadata.distributions(name="stratbox")}
        if len(copies) > 1:
            raise RuntimeError("Multiple Stratbox installations in this interpreter. " + choose)
        expected = Path(dist.locate_file("stratbox/__init__.py")).resolve()
        if "stratbox" in sys.modules:
            loaded = sys.modules["stratbox"]
            path = getattr(loaded, "__file__", None)
            cached = str(getattr(loaded, "__version__", "")).split(".")
            same = (len(cached) == 3 and all(f.isdecimal() and len(f) <= 8 for f in cached)
                    and tuple(map(int, cached)) == version)
            if not path or Path(path).resolve() != expected or not same:
                raise RuntimeError("Stratbox changed in memory. Restart the kernel and Run All.")
        spec = util.find_spec("stratbox")
        if not spec or not spec.origin or Path(spec.origin).resolve() != expected:
            raise RuntimeError("Another module hides Stratbox. Rename the local shadow. " + choose)
        if not (expected.parent / "sdk" / "notebook.py").is_file():
            raise RuntimeError("Incomplete Stratbox installation. Run the environment setup again. " + choose)
    try:
        from stratbox.sdk import notebook as interface
    except ModuleNotFoundError as error:
        missing = str(error.name or "").split(".")[0]
        if not missing.isidentifier():
            missing = "unknown"
        raise RuntimeError(f"Required module missing ({missing}). Run the environment setup again. " + choose) from None
    except ImportError:
        raise RuntimeError("Notebook import failed. Repair the kernel dependencies. " + choose) from None
    open_client = getattr(interface, "open_client", None)
    if not callable(open_client) or not callable(getattr(interface, "install_location_resolver", None)):
        raise RuntimeError("This build lacks notebook interface 1. " + choose)
    return open_client(globals(), task=TASK, interface=1, revision=REVISION, provisioned=provisioned)


if globals().get("client") is not None:
    client.close(globals())
client = None
INSTALL_VERIFIED = WORKSPACE_READY = False
result = task_handle = preflight = run_id = None
books = replay_books = ()
INSTALLATION = {}
client = _start()


def close_workspace():
    client.close(globals())
'''

CHECK = '## 2. Check the kernel\n\nIn Jupyter, choose **Kernel > Change Kernel > Strategy Box** or a prepared Python 3.11+ kernel and **Run All**. For a missing or outdated kernel, run the environment setup once. Only a clean hosted Colab runtime can install the pinned public source automatically. Offline runs and saved runs use the active installation.'

WORKSPACE = '''
if globals().get("client") is not None and globals().get("INSTALL_VERIFIED"):
    client.review(globals())
else:
    print("Skipped. Resolve the environment check in step 2 first.")
'''

RUN = '''
if globals().get("client") is not None and globals().get("INSTALL_VERIFIED"):
    client.run_or_reopen(globals())
else:
    print("Skipped. Resolve the environment check in step 2 first.")
'''

RESULTS = '''
if globals().get("client") is not None and globals().get("INSTALL_VERIFIED"):
    client.present(globals())
else:
    print("Skipped. Resolve the environment check in step 2 first.")
'''


def _source_setup(task, revision):
    extras = installation_extras(task)
    pilot = installation_extras("regional_mart", profile="regional-mart-pilot-1")
    return (START.replace("@TASK@", repr(task)).replace("@PIN@", repr(revision))
            .replace("@EXTRAS@", repr(extras)).replace("@PILOT@", repr(pilot)))


def _regional_sources(revision):
    return (
        ('markdown', '# Regional mart\n\nOne root, 103 territory rows and three Excel books under '
         '`wiki/regional-mart`. All calendars start at 31 December 2019. Flows cover the entire month, quarter or year. '
         'Stocks use closing dates. Missing components leave a blank. The last 30 sheets cover SMEs. '
         'The standard profiles exclude mortgage breakdowns and bank offices.'),
        ('markdown', '## 1. Choose a data root\n\nUse persistent storage in Jupyter. Colab defaults to '
         '`/content`, which is temporary. Choose `cbr` for Bank of Russia access only or '
         '`offline` for local data. Use `registered` only where other registered publishers are accessible. '
         'The first online run can download many dated publications. Excluded files are identified by name and issue.'),
        ('code', REGIONAL_SETTINGS.format(task='regional_mart', revision=revision, parallelism=_parallelism('regional_mart'),
                                         **SPECS['regional_mart'].defaults)),
        ('markdown', CHECK),
        ('code', _source_setup("regional_mart", revision)),
        ('markdown', '## 3. Review manual destinations and choose history\n\nPlace original '
         'documents directly in their displayed folders. To import existing regional CSVs, set '
         '`ARCHIVE_FOLDER` to dated files or a local Tabularium root containing `data/records`. '
         'Preflight reviews these inputs without importing them. The run admits the selected records. '
         'Skip external import by leaving the setting at `None`.'),
        ('code', WORKSPACE),
        ('markdown', '## 4. Build and list the three workbooks\n\nThe default macro profile includes '
         'project finance and comparable industrial indices in monthly and annual books. '
         'A partial edition has its own folder, displays usable values and '
         'reports missing inputs. Read the index in each workbook before using the data.'),
        ('code', RUN),
        ('markdown', '## 5. Optional offline replay\n\nSet `REPLAY = True` and run this cell after a '
         'successful or partial delivery. Keep the entire closed data root, including hidden files. '
         'To reopen saved output in a new session, set `OPEN_RUN_ID` in Settings.'),
        ('code', RESULTS),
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
    paths = []
    for task, (filename, title, extras, rar, description, options) in TASKS.items():
        options = textwrap.indent(textwrap.dedent(options).strip(), '    ')
        sources = (
            ('markdown', f'# {title}\n\n{description}'),
            ('markdown', '## 1. Settings'),
            ('code', SETTINGS.format(task=task, revision=revision, options=options,
                                    parallelism=_parallelism(task))),
            ('markdown', CHECK),
            ('code', _source_setup(task, revision)),
            ('markdown', '## 3. Workspace'),
            ('code', WORKSPACE),
            ('markdown', '## 4. Run or reopen'),
            ('code', RUN),
            ('markdown', '## 5. Results'),
            ('code', RESULTS),
        )
        paths.append(_write_notebook(output / filename, task, revision, sources))
    paths.append(_write_notebook(output / REGIONAL_FILENAME, 'regional_mart', revision, _regional_sources(revision)))
    readme = output / 'README.md'
    readme.write_text(
        '# Stratbox analytical notebooks\n\n'
        f'Target core revision: `{revision}`.\n\n'
        f'## [Regional mart]({REGIONAL_FILENAME})\n\n'
        'Share one clean notebook per task. In Jupyter select Kernel > Change Kernel > Strategy Box or a prepared Python 3.11+ kernel, then Run All. If the kernel is missing or outdated, run the environment setup once. Restarting alone keeps the installed packages. '
        'No package installation runs in Jupyter. A fresh hosted Colab runtime can install the pinned '
        'public revision once. Offline and reopen modes always use the selected installation. '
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
        '| Task | Notebook | Required inputs | Products | Mode details |\n'
        '| --- | --- | --- | --- | --- |\n' +
        ''.join(f'| `{task}` | [{values[0]}]({values[0]}) | ' + ' | '.join(TASK_GUIDE[task]) + ' |\n'
                for task, values in TASKS.items()) +
        '\n`update` follows the selected reuse policy. `refresh` requests originals again. '
        '`offline` and `rebuild` use explicit or retained originals without network access. '
        'A compressed RAR requires an external extractor. The banking notebooks test that capability '
        'and allow ZIP and direct DBF inputs when it is unavailable. '
        'The DBF client keeps verified CSV pairs across access gaps by default. '
        'Use `allow_partial=False` for closed, complete coverage. Keep `strict=True` to block invalid conversions. '
        'Use ISO dates for date filters. Discovery can leave the coverage denominator unknown.\n\n'
        'Set `OPEN_RUN_ID = None` for a new run, or enter a saved Run ID in Settings to reopen it. '
        'Opening uses the original task and data root. Results shows execution, coverage and delivery '
        'independently, with measured work and currently verified files. Use the displayed paths for '
        'manual download if a browser transfer fails.\n\n'
        'Opening verifies a saved run without publishing it or starting a replay. '
        'To publish a saved run, set `RESUME_PUBLICATION = True` with its exact `OPEN_RUN_ID` and review the workspace again. '
        'The shared location must allow publication. '
        '`PREFLIGHT_ONLY = True` skips publication and downloads. '
        'Reset both run settings before starting a new calculation.\n\n'
        '## One data root and optional downloads\n\n'
        'A prepared host can bind a shared directory before the kernel starts. '
        "In that case leave `SHARED_DIRECTORY = ''` to use the configured address, or supply an approved raw string. "
        'This setting takes priority over `DATA_ROOT`. '
        'A nonempty address requires the host binding. '
        'Keep access details out of the notebook. '
        'Use the same host scope and private state to reopen a saved run.\n\n'
        'Colab uses `/content`. Local Jupyter uses `stratbox-data` under the home directory. '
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
        'Use `KEEP_OPEN=True` to inspect `workspace.folder(ZIP_FOLDER).members` interactively. '
        'After the transfer finishes, call `download_session.close()`. Use `close_workspace()` '
        'after an interactive run. The default releases the root automatically.\n\n'
        '## Save and reopen a local run in another session\n\n'
        '1. Wait for tasks and downloads to finish. Close any interactive workspace. '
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
